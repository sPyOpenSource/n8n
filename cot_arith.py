"""
Chain-of-thought experiment: does writing out the steps help a tiny byte-level
model learn multi-digit addition?

Trains two models with the same architecture and the same time budget:

  answer:  Q: 4827+3596=
           A: 8423

  steps:   Q: 4827+3596=
           <think>7+6=13, 2+9+1=12, 8+5+1=14, 4+3+1=8</think>
           A: 8423

Each step adds one column, right to left, including the carry from the previous
column. Training uses numbers with 1 to TRAIN_MAX_DIGITS digits; evaluation also
tries longer numbers to see whether the procedure generalizes.

Problems are generated on the fly. Nothing is written to ~/.cache/autoresearch,
because train.py trains on every parquet file found there.

Usage: uv run cot_arith.py [--budget SECONDS] [--mode answer|steps|both]
"""

import argparse
import random
import re
import time
from dataclasses import dataclass

import mlx.core as mx
import mlx.nn as nn
import mlx.optimizers as optim
from mlx.utils import tree_map

SEQ_LEN = 256
BATCH_SIZE = 16
N_LAYER, N_HEAD, N_EMBD = 4, 4, 256
MUON_LR, ADAM_LR = 3e-3, 1e-3
WEIGHT_DECAY = 0.1
BETAS = (0.9, 0.95)
WARMUP_RATIO, WARMDOWN_RATIO, FINAL_LR_FRAC = 0.05, 0.6, 0.05
COMPUTE_DTYPE = mx.float16
LOSS_SCALE = 1024.0
TRAIN_MAX_DIGITS = 5
EVAL_DIGITS = range(1, 8)
EVAL_PER_LENGTH = 200


# ---------------------------------------------------------------------------
# Data
# ---------------------------------------------------------------------------

def random_number(rng, digits):
    if digits == 1:
        return rng.randrange(10)
    return rng.randrange(10 ** (digits - 1), 10 ** digits)


def steps_text(a, b):
    """Column-by-column addition, least significant digit first."""
    da, db = str(a)[::-1], str(b)[::-1]
    carry, parts = 0, []
    for i in range(max(len(da), len(db))):
        x = int(da[i]) if i < len(da) else 0
        y = int(db[i]) if i < len(db) else 0
        s = x + y + carry
        parts.append(f"{x}+{y}+{carry}={s}" if carry else f"{x}+{y}={s}")
        carry = s // 10
    return ", ".join(parts)


def make_example(a, b, mode):
    """Returns (prompt, completion). The model is only trained on the completion."""
    prompt = f"Q: {a}+{b}=\n"
    think = f"<think>{steps_text(a, b)}</think>\n" if mode == "steps" else ""
    return prompt, f"{think}A: {a + b}\n"


def batches(mode, seed):
    """Rows of whole examples packed end to end; prompt bytes and padding are not trained on."""
    rng = random.Random(seed)
    row_len = SEQ_LEN + 1
    while True:
        rows, masks = [], []
        for _ in range(BATCH_SIZE):
            row, mask = [], []
            while True:
                a = random_number(rng, rng.randint(1, TRAIN_MAX_DIGITS))
                b = random_number(rng, rng.randint(1, TRAIN_MAX_DIGITS))
                prompt, completion = (s.encode() for s in make_example(a, b, mode))
                if len(row) + len(prompt) + len(completion) > row_len:
                    break
                row.extend(prompt + completion)
                mask.extend([False] * len(prompt) + [True] * len(completion))
            pad = row_len - len(row)
            rows.append(row + [10] * pad)
            masks.append(mask + [False] * pad)
        tokens = mx.array(rows, dtype=mx.int32)
        keep = mx.array(masks)
        yield tokens[:, :-1], mx.where(keep[:, 1:], tokens[:, 1:], -1)


# ---------------------------------------------------------------------------
# Model (same architecture as train.py)
# ---------------------------------------------------------------------------

@dataclass
class GPTConfig:
    vocab_size: int = 256
    n_layer: int = N_LAYER
    n_head: int = N_HEAD
    n_embd: int = N_EMBD


def norm(x):
    return mx.fast.rms_norm(x, None, 1e-5)


class CausalSelfAttention(nn.Module):
    def __init__(self, config):
        super().__init__()
        self.n_head = config.n_head
        self.head_dim = config.n_embd // config.n_head
        self.c_attn = nn.Linear(config.n_embd, 3 * config.n_embd, bias=False)
        self.c_proj = nn.Linear(config.n_embd, config.n_embd, bias=False)
        self.rope = nn.RoPE(self.head_dim, traditional=True, base=10000)

    def __call__(self, x):
        B, T, C = x.shape
        qkv = self.c_attn(x).reshape(B, T, 3, self.n_head, self.head_dim)
        q, k, v = qkv[:, :, 0], qkv[:, :, 1], qkv[:, :, 2]
        q = norm(self.rope(q.transpose(0, 2, 1, 3)))
        k = norm(self.rope(k.transpose(0, 2, 1, 3)))
        v = v.transpose(0, 2, 1, 3)
        y = mx.fast.scaled_dot_product_attention(q, k, v, scale=self.head_dim**-0.5, mask="causal")
        return self.c_proj(y.transpose(0, 2, 1, 3).reshape(B, T, C))


class MLP(nn.Module):
    def __init__(self, config):
        super().__init__()
        self.c_fc = nn.Linear(config.n_embd, 4 * config.n_embd, bias=False)
        self.c_proj = nn.Linear(4 * config.n_embd, config.n_embd, bias=False)

    def __call__(self, x):
        return self.c_proj(mx.maximum(self.c_fc(x), 0) ** 2)


class Block(nn.Module):
    def __init__(self, config):
        super().__init__()
        self.attn = CausalSelfAttention(config)
        self.mlp = MLP(config)

    def __call__(self, x):
        x = x + self.attn(norm(x))
        return x + self.mlp(norm(x))


class GPT(nn.Module):
    def __init__(self, config):
        super().__init__()
        self.wte = nn.Embedding(config.vocab_size, config.n_embd)
        self.blocks = [Block(config) for _ in range(config.n_layer)]
        self.x0_scale = mx.zeros((config.n_layer,))
        self.lm_head = nn.Linear(config.n_embd, config.vocab_size, bias=False)

    def init_weights(self):
        scale = 0.02
        self.wte.weight = mx.random.normal(self.wte.weight.shape) * scale
        for block in self.blocks:
            block.attn.c_attn.weight = mx.random.uniform(-scale, scale, block.attn.c_attn.weight.shape)
            block.attn.c_proj.weight = mx.zeros_like(block.attn.c_proj.weight)
            block.mlp.c_fc.weight = mx.random.uniform(-scale, scale, block.mlp.c_fc.weight.shape)
            block.mlp.c_proj.weight = mx.zeros_like(block.mlp.c_proj.weight)

    def __call__(self, idx, targets=None):
        x = x0 = self.wte(idx)
        for i, block in enumerate(self.blocks):
            x = block(x + self.x0_scale[i] * x0)
        logits = self.lm_head(norm(x)).astype(mx.float32)
        logits = 15.0 * mx.tanh(logits / 15.0)
        if targets is None:
            return logits
        valid = targets != -1
        ce = nn.losses.cross_entropy(logits, mx.where(valid, targets, 0), reduction="none")
        return mx.sum(ce * valid) / mx.maximum(mx.sum(valid), 1)


# ---------------------------------------------------------------------------
# Training
# ---------------------------------------------------------------------------

def lr_multiplier(progress):
    if progress < WARMUP_RATIO:
        return progress / WARMUP_RATIO
    if progress < 1.0 - WARMDOWN_RATIO:
        return 1.0
    cooldown = (1.0 - progress) / WARMDOWN_RATIO
    return cooldown + (1 - cooldown) * FINAL_LR_FRAC


def train(mode, budget, seed=42):
    mx.random.seed(seed)
    model = GPT(GPTConfig())
    model.init_weights()
    mx.eval(model.parameters())

    muon = optim.Muon(learning_rate=0.0, momentum=0.95, weight_decay=0.0)
    adamw = optim.AdamW(learning_rate=0.0, betas=BETAS, weight_decay=WEIGHT_DECAY, bias_correction=True)
    optimizer = optim.MultiOptimizer([muon, adamw], [lambda path, _: path.startswith("blocks")])
    optimizer.init(model.trainable_parameters())

    def loss_fn(params, inputs, targets):
        model.update(tree_map(lambda p: p.astype(COMPUTE_DTYPE), params))
        return model(inputs, targets) * LOSS_SCALE

    def train_step(inputs, targets):
        params = model.trainable_parameters()
        loss, grads = mx.value_and_grad(loss_fn)(params, inputs, targets)
        grads = tree_map(lambda g: g / LOSS_SCALE, grads)
        model.update(optimizer.apply_gradients(grads, params))
        return loss / LOSS_SCALE

    state = [model.state, optimizer.state]
    train_step = mx.compile(train_step, inputs=state, outputs=state)

    loader = batches(mode, seed)
    elapsed, step, smooth = 0.0, 0, 0.0
    while elapsed < budget:
        t0 = time.time()
        lrm = lr_multiplier(elapsed / budget)
        muon.learning_rate = MUON_LR * lrm
        adamw.learning_rate = ADAM_LR * lrm
        x, y = next(loader)
        loss = train_step(x, y)
        mx.eval(loss, state)
        if step > 0:  # the first step includes compilation
            elapsed += time.time() - t0
        smooth = 0.95 * smooth + 0.05 * loss.item()
        step += 1
        if step % 100 == 0:
            print(f"\r[{mode}] step {step} | loss {smooth / (1 - 0.95 ** step):.4f} | {elapsed:.0f}/{budget:.0f}s   ",
                  end="", flush=True)
    print(f"\n[{mode}] trained {step} steps in {elapsed:.0f}s")
    return model


# ---------------------------------------------------------------------------
# Evaluation: greedy decoding, exact match on the final answer
# ---------------------------------------------------------------------------

def evaluate(model, mode, seed=1234):
    rng = random.Random(seed)
    accuracy, samples = {}, {}
    for d in EVAL_DIGITS:
        pairs = [(random_number(rng, d), random_number(rng, d)) for _ in range(EVAL_PER_LENGTH)]
        prompts = [make_example(a, b, mode)[0].encode() for a, b in pairs]
        expected = [make_example(a, b, mode)[1] for a, b in pairs]
        max_new = d + 8 + ((d + 1) * 11 + 20 if mode == "steps" else 0)
        x = mx.array([list(p) for p in prompts], dtype=mx.int32)  # all prompts for one d have equal length
        for _ in range(max_new):
            next_byte = mx.argmax(model(x[:, -SEQ_LEN:])[:, -1, :], axis=-1).astype(mx.int32)
            x = mx.concatenate([x, next_byte[:, None]], axis=1)
            mx.eval(x)
        outputs = [bytes(row[len(prompts[0]):]).decode("utf-8", "replace") for row in x.tolist()]
        correct = 0
        for (a, b), out in zip(pairs, outputs):
            match = re.search(r"A: (\d+)\n", out)
            correct += bool(match) and int(match.group(1)) == a + b
        accuracy[d] = correct / len(pairs)
        exact = sum(out.startswith(exp) for out, exp in zip(outputs, expected)) / len(pairs)
        first = re.search(r"A: \d*\n", outputs[0])  # show the first sample up to its answer
        samples[d] = (prompts[0].decode() + (outputs[0][:first.end()] if first else outputs[0]), exact)
    return accuracy, samples


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--budget", type=float, default=300, help="training seconds per model")
    parser.add_argument("--mode", choices=["answer", "steps", "both"], default="both")
    args = parser.parse_args()

    modes = ["answer", "steps"] if args.mode == "both" else [args.mode]
    results = {}
    for mode in modes:
        model = train(mode, args.budget)
        results[mode] = evaluate(model, mode)

    print(f"\nAnswer accuracy (greedy, {EVAL_PER_LENGTH} problems per length; trained on 1-{TRAIN_MAX_DIGITS} digits)")
    print("digits  " + "  ".join(f"{m:>7}" for m in modes))
    for d in EVAL_DIGITS:
        flag = "" if d <= TRAIN_MAX_DIGITS else "  (longer than training)"
        print(f"{d:>6}  " + "  ".join(f"{results[m][0][d]:>7.1%}" for m in modes) + flag)
    for mode in modes:
        print(f"\n--- {mode}: sample outputs (first problem per length; full-output exact match rate) ---")
        for d in EVAL_DIGITS:
            text, exact = results[mode][1][d]
            print(f"[{d} digits, exact {exact:.0%}]\n{text.strip()}")
