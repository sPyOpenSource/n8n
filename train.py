"""
Byte-level nanoGPT-style pretraining on TinyStories with MLX.
No tokenizer — raw UTF-8 bytes are model input directly.
"""

import gc
import math
import os
import time
from dataclasses import dataclass
from queue import Queue
from threading import Thread

import mlx.core as mx
import mlx.nn as nn
import mlx.optimizers as optim
import numpy as np
from mlx.utils import tree_flatten, tree_map

from prepare import MAX_SEQ_LEN, TIME_BUDGET, evaluate_bpb, make_dataloader

os.environ["HF_HUB_DISABLE_PROGRESS_BARS"] = "1"


@dataclass
class GPTConfig:
    block_size: int = 512
    vocab_size: int = 256  # one token per raw UTF-8 byte
    n_layer: int = 6
    n_head: int = 6
    n_embd: int = 384


def norm(x):
    return mx.fast.rms_norm(x, None, 1e-5)


def get_peak_memory_mb():
    return mx.get_peak_memory() / 1024 / 1024


def prefetch_loader(loader, depth=2):
    """Load the next batches on a background thread to overlap CPU work with GPU eval."""
    queue = Queue(maxsize=depth)

    def worker():
        try:
            for batch in loader:
                queue.put(batch)
        except Exception as exc:
            queue.put(exc)

    Thread(target=worker, daemon=True).start()
    return queue


def next_batch(queue):
    batch = queue.get()
    if isinstance(batch, Exception):
        raise batch
    return batch


class CausalSelfAttention(nn.Module):
    def __init__(self, config):
        super().__init__()
        assert config.n_embd % config.n_head == 0
        self.n_head = config.n_head
        self.n_embd = config.n_embd
        self.head_dim = config.n_embd // config.n_head
        self.c_attn = nn.Linear(config.n_embd, 3 * config.n_embd, bias=False)
        self.c_proj = nn.Linear(config.n_embd, config.n_embd, bias=False)
        self.rope = nn.RoPE(self.head_dim, traditional=True, base=10000)

    def __call__(self, x):
        B, T, C = x.shape
        qkv = self.c_attn(x).reshape(B, T, 3, self.n_head, self.head_dim)
        q, k, v = (
            qkv[:, :, 0, :, :],
            qkv[:, :, 1, :, :],
            qkv[:, :, 2, :, :],
        )
        q = norm(self.rope(q.transpose(0, 2, 1, 3)))
        k = norm(self.rope(k.transpose(0, 2, 1, 3)))
        v = v.transpose(0, 2, 1, 3)
        y = mx.fast.scaled_dot_product_attention(q, k, v, scale=self.head_dim**-0.5, mask="causal")
        y = y.transpose(0, 2, 1, 3).reshape(B, T, C)
        return self.c_proj(y)


class MLP(nn.Module):
    def __init__(self, config):
        super().__init__()
        hidden = ((8 * config.n_embd // 3 + 63) // 64) * 64
        self.c_fc = nn.Linear(config.n_embd, hidden, bias=False)
        self.c_gate = nn.Linear(config.n_embd, hidden, bias=False)
        self.c_proj = nn.Linear(hidden, config.n_embd, bias=False)

    def __call__(self, x):
        x = nn.silu(self.c_gate(x)) * self.c_fc(x)
        return self.c_proj(x)


class Block(nn.Module):
    def __init__(self, config):
        super().__init__()
        self.attn_norm = nn.RMSNorm(config.n_embd)
        self.mlp_norm = nn.RMSNorm(config.n_embd)
        self.attn = CausalSelfAttention(config)
        self.mlp = MLP(config)

    def __call__(self, x):
        x = x + self.attn(self.attn_norm(x))
        x = x + self.mlp(self.mlp_norm(x))
        return x


class GPT(nn.Module):
    def __init__(self, config):
        super().__init__()
        self.config = config
        self.wte = nn.Embedding(config.vocab_size, config.n_embd)
        self.blocks = [Block(config) for _ in range(config.n_layer)]
        self.x0_scale = mx.zeros((config.n_layer,))
        self.final_norm = nn.RMSNorm(config.n_embd)
        self.lm_head = nn.Linear(config.n_embd, config.vocab_size, bias=False)

    def init_weights(self):
        vocab_size, n_embd = self.config.vocab_size, self.config.n_embd
        scale = 0.02
        self.wte.weight = (mx.random.normal(self.wte.weight.shape) * scale)
        for block in self.blocks:
            block.attn.c_attn.weight = mx.random.uniform(-scale, scale, block.attn.c_attn.weight.shape)
            block.attn.c_proj.weight = mx.zeros_like(block.attn.c_proj.weight)
            block.mlp.c_fc.weight = mx.random.uniform(-scale, scale, block.mlp.c_fc.weight.shape)
            block.mlp.c_gate.weight = mx.random.uniform(-scale, scale, block.mlp.c_gate.weight.shape)
            block.mlp.c_proj.weight = mx.zeros_like(block.mlp.c_proj.weight)

    def __call__(self, idx, targets=None, reduction="mean"):
        x = x0 = self.wte(idx)
        for i, block in enumerate(self.blocks):
            x = block(x + self.x0_scale[i] * x0)
        x = self.final_norm(x)
        logits = self.lm_head(x).astype(mx.float32)
        logits = 15.0 * mx.tanh(logits / 15.0)

        if targets is None:
            return logits

        valid = targets != -1
        targets_safe = mx.where(valid, targets, mx.zeros_like(targets))
        ce = nn.losses.cross_entropy(logits, targets_safe, reduction="none")
        ce = ce * valid
        if reduction == "none":
            return ce
        denom = mx.maximum(mx.sum(valid), 1)
        return mx.sum(ce) / denom


# ---------------------------------------------------------------------------
# Hyperparameters
# ---------------------------------------------------------------------------

LEARNING_RATE = 1e-3
MUON_LR = 3.1e-3
WEIGHT_DECAY = 0.055
BETAS = (0.9, 0.95)
WARMUP_RATIO = 0.05
WARMDOWN_RATIO = 0.6
FINAL_LR_FRAC = 0.05

N_LAYER = 4
N_HEAD = 4
N_EMBD = 256
BATCH_SIZE = 8
COMPUTE_DTYPE = mx.float16  # M1 has no native bfloat16; master weights stay float32
LOSS_SCALE = 1024.0  # keeps small float16 gradients from underflowing
FINAL_EVAL_BATCH_SIZE = 64
STARTUP_EXCLUDE_STEPS = 1
FIXED_STEPS = int(os.environ.get("FIXED_STEPS", "0"))  # for noise tests: train this many steps instead of TIME_BUDGET


def get_lr_multiplier(progress):
    if progress < WARMUP_RATIO:
        return progress / WARMUP_RATIO if WARMUP_RATIO > 0 else 1.0
    if progress < 1.0 - WARMDOWN_RATIO:
        return 1.0
    cooldown = (1.0 - progress) / WARMDOWN_RATIO
    return cooldown * 1.0 + (1 - cooldown) * FINAL_LR_FRAC


def main():
    t_start = time.time()
    mx.random.seed(int(os.environ.get("SEED", "42")))

    batch_queue = prefetch_loader(make_dataloader(BATCH_SIZE, MAX_SEQ_LEN, "train"))
    x, y, epoch = next_batch(batch_queue)
    t_data = time.time()
    print(f"Data loaded in {t_data - t_start:.1f}s")

    config = GPTConfig(
        block_size=MAX_SEQ_LEN,
        vocab_size=256,
        n_layer=N_LAYER,
        n_head=N_HEAD,
        n_embd=N_EMBD,
    )

    model = GPT(config)
    model.init_weights()
    mx.eval(model.parameters())
    num_params = sum(param.size for _, param in tree_flatten(model.parameters()))

    tokens_per_step = BATCH_SIZE * MAX_SEQ_LEN
    muon = optim.Muon(learning_rate=0.0, momentum=0.95, weight_decay=0.0)
    adamw = optim.AdamW(learning_rate=0.0, betas=BETAS, weight_decay=WEIGHT_DECAY, bias_correction=True)
    optimizer = optim.MultiOptimizer([muon, adamw], [lambda path, value: path.startswith("blocks") and value.ndim == 2])
    optimizer.init(model.trainable_parameters())

    def loss_fn(params, inputs, targets):
        model.update(tree_map(lambda p: p.astype(COMPUTE_DTYPE), params))
        return model(inputs, targets=targets) * LOSS_SCALE

    def train_step(inputs, targets):
        params = model.trainable_parameters()
        loss, grads = mx.value_and_grad(loss_fn)(params, inputs, targets)
        grads = tree_map(lambda g: g / LOSS_SCALE, grads)
        model.update(optimizer.apply_gradients(grads, params))
        return loss / LOSS_SCALE

    state = [model.state, optimizer.state]
    compiled_train_step = mx.compile(train_step, inputs=state, outputs=state)

    print(f"Time budget: {TIME_BUDGET}s")
    print("Vocab size: 256 (byte-level)")

    smooth_train_loss = 0.0
    total_training_time = 0.0
    step = 0
    t_compiled = None

    while True:
        t0 = time.time()
        if FIXED_STEPS:
            progress = min(step / FIXED_STEPS, 1.0)
        else:
            progress = min(total_training_time / TIME_BUDGET, 1.0)
        lrm = get_lr_multiplier(progress)
        muon.learning_rate = MUON_LR * lrm
        adamw.learning_rate = LEARNING_RATE * lrm
        train_loss = compiled_train_step(x, y)
        mx.eval(train_loss, state)
        if t_compiled is None:
            t_compiled = time.time()
            print(f"Model compiled in {t_compiled - t_data:.1f}s")
        x, y, epoch = next_batch(batch_queue)

        train_loss_f = float(train_loss.item())
        if not train_loss_f < 100:  # also catches NaN
            print("FAIL")
            raise SystemExit(1)

        dt = time.time() - t0
        if step >= STARTUP_EXCLUDE_STEPS:
            total_training_time += dt

        ema_beta = 0.9
        smooth_train_loss = ema_beta * smooth_train_loss + (1 - ema_beta) * train_loss_f
        debiased_smooth_loss = smooth_train_loss / (1 - ema_beta ** (step + 1))
        pct_done = 100 * progress
        tok_per_sec = int(tokens_per_step / dt) if dt > 0 else 0
        remaining = max(0.0, TIME_BUDGET - total_training_time) if not FIXED_STEPS else FIXED_STEPS - step

        print(
            f"\rstep {step:05d} ({pct_done:.1f}%) | loss: {debiased_smooth_loss:.6f} | "
            f"lrm: {lrm:.2f} | dt: {dt*1000:.0f}ms | tok/sec: {tok_per_sec:,} | "
            f"epoch: {epoch} | remaining: {remaining:.0f}s    ",
            end="",
            flush=True,
        )

        if step == 0:
            gc.collect()
            gc.freeze()
            gc.disable()
        elif (step + 1) % 5000 == 0:
            gc.collect()

        step += 1
        if FIXED_STEPS:
            if step >= FIXED_STEPS:
                break
        elif step >= STARTUP_EXCLUDE_STEPS and total_training_time >= TIME_BUDGET:
            break

    print()
    t_train = time.time()
    print(f"Training completed in {t_train - t_compiled:.1f}s")

    total_tokens = step * tokens_per_step
    print("Starting final eval...")
    print(f"Final eval batch size: {FINAL_EVAL_BATCH_SIZE}")
    val_bpb = evaluate_bpb(model, FINAL_EVAL_BATCH_SIZE)
    t_eval = time.time()
    print(f"Final eval completed in {t_eval - t_train:.1f}s")

    steady_state_mfu = 0.0
    peak_vram_mb = get_peak_memory_mb()

    print("---")
    print(f"val_bpb:          {val_bpb:.6f}")
    print(f"training_seconds: {total_training_time:.1f}")
    print(f"total_seconds:    {t_eval - t_start:.1f}")
    print(f"peak_vram_mb:     {peak_vram_mb:.1f}")
    print(f"mfu_percent:      {steady_state_mfu:.2f}")
    print(f"total_tokens_M:   {total_tokens / 1e6:.1f}")
    print(f"num_steps:        {step}")
    print(f"num_params_M:     {num_params / 1e6:.1f}")
    print(f"n_layer:          {N_LAYER}")
    print(f"n_embd:           {N_EMBD}")

    # Save model
    import json

    from safetensors.numpy import save_file

    os.makedirs("saved_models", exist_ok=True)
    params = dict(tree_flatten(model.parameters()))
    params_np = {k: np.array(v) for k, v in params.items()}
    save_file(params_np, "saved_models/model.safetensors")
    config_dict = {
        "block_size": config.block_size,
        "vocab_size": config.vocab_size,
        "n_layer": config.n_layer,
        "n_head": config.n_head,
        "n_embd": config.n_embd,
        "val_bpb": val_bpb,
        "num_steps": step,
        "total_tokens_M": total_tokens / 1e6,
    }
    with open("saved_models/config.json", "w") as f:
        json.dump(config_dict, f, indent=2)
    print(f"Model saved to saved_models/ (val_bpb={val_bpb:.6f})")


if __name__ == "__main__":
    main()
