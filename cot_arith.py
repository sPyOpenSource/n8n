r"""
Chain-of-thought experiment: does writing out the steps help a tiny byte-level
model learn multi-digit addition and multiplication?

Trains one model per format, with the same architecture and the same time budget.

Addition (--task add):

  answer:  Q: 4827+3596=
           A: 8423

  steps:   Q: 4827+3596=
           <think>7+6=13, 2+9+1=12, 8+5+1=14, 4+3+1=8</think>
           A: 8423

  labels:  Q: e4d8c2b7+e3d5c9b6=
           <think>b:7+6=13, c:2+9+1=12, d:8+5+1=14, e:4+3+1=8</think>
           A: e8d4c2b3

Each step adds one column, right to left, including the carry from the previous
column. In "labels" every digit carries a letter naming its column, so the model
can find the digits for a step by matching letters instead of counting positions.
The first letter is random per problem, so every letter is seen in training even
though training numbers are short (the "index hints" of Zhou et al., 2023).
Training uses numbers with 1 to 5 digits; evaluation also tries longer numbers
to see whether the procedure generalizes.

Multiplication (--task mul), long multiplication as done by hand:

  answer:  Q: 347*26=
           A: 9022

  steps:   Q: 347*26=
           <think>347*6: 7*6=42, 4*6+4=28, 3*6+2=20 = 2082. 347*2: 7*2=14, 4*2+1=9,
           3*2=6 = 694, shift 6940. 2082+6940=9022</think>
           A: 9022

Each digit of the second number multiplies the first number digit by digit with
carries; the partial products are shifted and added. Training and evaluation use
1 to 3 digit numbers.

Tool use (--mode tool, either task): the model writes a command, a runner
executes it and pastes the output back, and the model copies the answer:

  tool:    Q: 347*26=
           <cmd>expr 347 \* 26</cmd>
           <out>9022</out>
           A: 9022

The model is never trained on the <out> line: the runner supplies it. The runner
never uses a shell. It runs only "expr A + B" or "expr A \* B" with whole numbers
of up to 9 digits, and refuses anything else. Multiplication with tools is also
tested on 4 to 6 digit numbers, longer than any seen in training.

Problems are generated on the fly. Nothing is written to ~/.cache/autoresearch,
because train.py trains on every parquet file found there.

Usage: uv run cot_arith.py [--task add|mul] [--budget SECONDS] [--mode answer|steps|labels|tool|all]

Trying a trained model on your own problems (one mode):

  uv run cot_arith.py --task mul --mode tool --train-max-digits 6 --save saved_models/arith_mul_tool.safetensors
  uv run cot_arith.py --task mul --mode tool --load saved_models/arith_mul_tool.safetensors --ask 1234*5678 99*7
"""

import argparse
import random
import re
import shlex
import subprocess
import sys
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
TRAIN_MAX_DIGITS = {"add": 5, "mul": 3}
EVAL_GROUPS = {  # (digits of first number, digits of second number)
    "add": [(d, d) for d in range(1, 8)],
    "mul": [(1, 1), (2, 1), (2, 2), (3, 1), (3, 2), (3, 3)],
}
TOOL_EXTRA_GROUPS = {"add": [], "mul": [(4, 4), (5, 5), (6, 6)]}  # copying should not need training on them
EVAL_PER_LENGTH = 200
LABELS = "abcdefghijklmnopqrstuvwxyz"


# ---------------------------------------------------------------------------
# Data
# ---------------------------------------------------------------------------

def random_number(rng, digits):
    if digits == 1:
        return rng.randrange(10)
    return rng.randrange(10 ** (digits - 1), 10 ** digits)


def labeled(n, start):
    """4827 with start 1 -> "e4d8c2b7": each digit preceded by its column letter."""
    digits = str(n)[::-1]
    return "".join(LABELS[start + i] + ch for i, ch in reversed(list(enumerate(digits))))


def steps_text(a, b, start=None):
    """Column-by-column addition, least significant digit first."""
    da, db = str(a)[::-1], str(b)[::-1]
    carry, parts = 0, []
    for i in range(max(len(da), len(db))):
        x = int(da[i]) if i < len(da) else 0
        y = int(db[i]) if i < len(db) else 0
        s = x + y + carry
        label = "" if start is None else f"{LABELS[start + i]}:"
        parts.append(f"{label}{x}+{y}+{carry}={s}" if carry else f"{label}{x}+{y}={s}")
        carry = s // 10
    return ", ".join(parts)


def mul_steps(a, b):
    """Long multiplication: one partial product per digit of b, then a running sum."""
    parts, partials = [], []
    for shift, y in enumerate(int(ch) for ch in reversed(str(b))):
        carry, digit_steps = 0, []
        for x in (int(ch) for ch in reversed(str(a))):
            p = x * y + carry
            digit_steps.append(f"{x}*{y}+{carry}={p}" if carry else f"{x}*{y}={p}")
            carry = p // 10
        partial = a * y
        text = f"{a}*{y}: {', '.join(digit_steps)} = {partial}"
        if shift:
            text += f", shift {partial * 10 ** shift}"
        parts.append(text)
        partials.append(partial * 10 ** shift)
    total = partials[0]
    for partial in partials[1:]:
        parts.append(f"{total}+{partial}={total + partial}")
        total += partial
    return ". ".join(parts)


def make_example(a, b, mode, task="add", start=0):
    """Returns (prompt, completion). The model is only trained on the completion,
    minus any <out> line, which comes from the tool."""
    if mode == "tool":
        op, shell_op = ("*", "\\*") if task == "mul" else ("+", "+")
        result = a * b if task == "mul" else a + b
        return f"Q: {a}{op}{b}=\n", f"<cmd>expr {a} {shell_op} {b}</cmd>\n<out>{result}</out>\nA: {result}\n"
    if task == "mul":
        assert mode in ("answer", "steps"), "multiplication has no labels format"
        think = f"<think>{mul_steps(a, b)}</think>\n" if mode == "steps" else ""
        return f"Q: {a}*{b}=\n", f"{think}A: {a * b}\n"
    if mode == "labels":
        prompt = f"Q: {labeled(a, start)}+{labeled(b, start)}=\n"
        return prompt, f"<think>{steps_text(a, b, start)}</think>\nA: {labeled(a + b, start)}\n"
    prompt = f"Q: {a}+{b}=\n"
    think = f"<think>{steps_text(a, b)}</think>\n" if mode == "steps" else ""
    return prompt, f"{think}A: {a + b}\n"


def batches(mode, seed, task, max_digits):
    """Rows of whole examples packed end to end; prompt bytes and padding are not trained on."""
    rng = random.Random(seed)
    row_len = SEQ_LEN + 1
    while True:
        rows, masks = [], []
        for _ in range(BATCH_SIZE):
            row, mask = [], []
            while True:
                a = random_number(rng, rng.randint(1, max_digits))
                b = random_number(rng, rng.randint(1, max_digits))
                start = rng.randrange(len(LABELS) - max_digits)  # leaves room for a final carry
                prompt, completion = (s.encode() for s in make_example(a, b, mode, task, start))
                if len(row) + len(prompt) + len(completion) > row_len:
                    break
                row.extend(prompt + completion)
                trained = [True] * len(completion)
                for tool_output in re.finditer(rb"<out>.*?</out>\n", completion):
                    trained[tool_output.start():tool_output.end()] = [False] * len(tool_output.group())
                mask.extend([False] * len(prompt) + trained)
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


def train(mode, budget, task, max_digits, seed=42):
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

    loader = batches(mode, seed, task, max_digits)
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

def run_tool(command):
    """Runs `expr A + B` or `expr A \\* B` without a shell; refuses anything else."""
    try:
        args = shlex.split(command)
    except ValueError:
        return "error: cannot parse command"
    number = re.compile(r"[0-9]{1,9}")
    if not (len(args) == 4 and args[0] == "expr" and args[2] in ("+", "*")
            and number.fullmatch(args[1]) and number.fullmatch(args[3])):
        return "error: only 'expr A + B' or 'expr A \\* B' is allowed"
    result = subprocess.run(args, capture_output=True, text=True, timeout=5)
    return (result.stdout or result.stderr).strip()


def generate(model, contexts, max_new):
    """Greedy continuation of equal-length byte strings; returns the new bytes."""
    x = mx.array([list(context) for context in contexts], dtype=mx.int32)
    for _ in range(max_new):
        next_byte = mx.argmax(model(x[:, -SEQ_LEN:])[:, -1, :], axis=-1).astype(mx.int32)
        x = mx.concatenate([x, next_byte[:, None]], axis=1)
        mx.eval(x)
    return [bytes(row[len(contexts[0]):]) for row in x.tolist()]


def generate_with_tool(model, prompts, expected):
    """The model writes a command; the runner executes it and pastes the output back; the model answers."""
    command_len = max(e.index("</cmd>\n") for e in expected) + len("</cmd>\n") + 4
    outputs, contexts = [], []
    for prompt, written in zip(prompts, generate(model, prompts, command_len)):
        text = written.decode("utf-8", "replace")
        end = text.find("</cmd>\n")
        if not text.startswith("<cmd>") or end < 0:  # no command written: score what it wrote
            outputs.append(text)
            contexts.append(None)
            continue
        tool_text = text[:end + len("</cmd>\n")] + f"<out>{run_tool(text[len('<cmd>'):end])}</out>\n"
        outputs.append(tool_text)
        contexts.append(prompt + tool_text.encode())
    answer_len = max(len(e) - e.index("</out>\n") for e in expected) + 4
    by_length = {}
    for i, context in enumerate(contexts):
        if context is not None:
            by_length.setdefault(len(context), []).append(i)
    for rows in by_length.values():  # tool outputs differ in length, so decode each length separately
        for i, answer in zip(rows, generate(model, [contexts[i] for i in rows], answer_len)):
            outputs[i] += answer.decode("utf-8", "replace")
    return outputs


def generate_until(model, context, stop, limit):
    """Greedy continuation of one byte string until `stop` appears or `limit` bytes are written."""
    written = b""
    while stop not in written and len(written) < limit:
        written += generate(model, [context + written], 1)[0]
    return written


def ask(model, question, mode, task):
    """Answers one question like '347*26'; returns the full transcript."""
    a, b = (int(n) for n in re.split(r"[*+x]", question.replace(" ", "")))
    task = "add" if "+" in question else "mul"  # the question's operator wins over --task
    prompt = make_example(a, b, mode, task)[0].encode()
    if mode != "tool":
        return _answer(model, prompt)
    written = generate_until(model, prompt, b"</cmd>\n", 60)
    text = written.decode("utf-8", "replace")
    if text.startswith("<cmd>") and text.endswith("</cmd>\n"):
        command = text[len("<cmd>"):-len("</cmd>\n")]
        written += f"<out>{run_tool(command)}</out>\n".encode()
        written += _answer(model, prompt + written, prompt_shown=False)
    return (prompt + written).decode("utf-8", "replace")


def _answer(model, context, prompt_shown=True):
    """Continues until the model finishes its 'A: ...' line."""
    written = generate_until(model, context, b"A: ", 600)
    written += generate_until(model, context + written, b"\n", 20)
    return (context + written).decode("utf-8", "replace") if prompt_shown else written


def evaluate(model, mode, task, seed=1234):
    rng = random.Random(seed)
    label_rng = random.Random(seed + 1)  # separate, so every mode is scored on the same problems
    accuracy, samples = {}, {}
    for da, db in EVAL_GROUPS[task] + (TOOL_EXTRA_GROUPS[task] if mode == "tool" else []):
        group = f"{da}" if task == "add" else f"{da}x{db}"
        pairs = [(random_number(rng, da), random_number(rng, db)) for _ in range(EVAL_PER_LENGTH)]
        starts = [label_rng.randrange(len(LABELS) - max(da, db)) for _ in pairs]
        examples = [make_example(a, b, mode, task, start) for (a, b), start in zip(pairs, starts)]
        prompts = [prompt.encode() for prompt, _ in examples]  # equal length within a group
        expected = [completion for _, completion in examples]
        if mode == "tool":
            outputs = generate_with_tool(model, prompts, expected)
        else:
            max_new = max(len(completion) for completion in expected) + 8
            outputs = [out.decode("utf-8", "replace") for out in generate(model, prompts, max_new)]
        correct = 0
        for (a, b), out in zip(pairs, outputs):
            match = re.search(r"A: ([a-z0-9]+)\n", out)
            digits = "".join(ch for ch in match.group(1) if ch.isdigit()) if match else ""
            correct += digits != "" and int(digits) == (a * b if task == "mul" else a + b)
        accuracy[group] = correct / len(pairs)
        exact = sum(out.startswith(exp) for out, exp in zip(outputs, expected)) / len(pairs)
        first = re.search(r"A: [a-z0-9]*\n", outputs[0])  # show the first sample up to its answer
        samples[group] = (prompts[0].decode() + (outputs[0][:first.end()] if first else outputs[0]), exact)
    return accuracy, samples


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--task", choices=["add", "mul"], default="add")
    parser.add_argument("--budget", type=float, default=300, help="training seconds per model")
    parser.add_argument("--train-max-digits", type=int, help="longest training numbers (default: 5 add, 3 mul)")
    parser.add_argument("--mode", choices=["answer", "steps", "labels", "tool", "all"], default="all")
    parser.add_argument("--save", help="save the trained weights here (one mode only)")
    parser.add_argument("--load", help="load weights from here instead of training (one mode only)")
    parser.add_argument("--ask", nargs="+", metavar="PROBLEM", help="problems to try, like 347*26 (one mode only)")
    args = parser.parse_args()

    all_modes = ["answer", "steps", "labels", "tool"] if args.task == "add" else ["answer", "steps", "tool"]
    modes = all_modes if args.mode == "all" else [args.mode]
    if (args.save or args.load or args.ask) and len(modes) != 1:
        parser.error("--save, --load and --ask need a single --mode")
    max_digits = args.train_max_digits or TRAIN_MAX_DIGITS[args.task]

    if args.load or args.ask:
        if args.load:
            model = GPT(GPTConfig())
            model.load_weights(args.load)
            mx.eval(model.parameters())
        else:
            model = train(modes[0], args.budget, args.task, max_digits)
        if args.save:
            model.save_weights(args.save)
            print(f"saved {args.save}")
        for question in args.ask or []:
            print(ask(model, question, modes[0], args.task).rstrip() + "\n")
        sys.exit(0)

    results = {}
    for mode in modes:
        model = train(mode, args.budget, args.task, max_digits)
        if args.save:
            model.save_weights(args.save)
            print(f"saved {args.save}")
        results[mode] = evaluate(model, mode, args.task)

    print(f"\n{args.task}: answer accuracy (greedy, {EVAL_PER_LENGTH} problems per size; trained on 1-{max_digits} digits)")
    print("digits  " + "  ".join(f"{m:>7}" for m in modes))
    for group in dict.fromkeys(g for m in modes for g in results[m][0]):
        flag = "  (longer than training)" if int(group.split("x")[0]) > max_digits else ""
        cells = (f"{results[m][0][group]:>7.1%}" if group in results[m][0] else f"{'-':>7}" for m in modes)
        print(f"{group:>6}  " + "  ".join(cells) + flag)
    for mode in modes:
        print(f"\n--- {mode}: sample outputs (first problem per size; full-output exact match rate) ---")
        for group, (text, exact) in results[mode][1].items():
            print(f"[{group} digits, exact {exact:.0%}]\n{text.strip()}")
