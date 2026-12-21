r"""
Teaches the chat model to call a calculator tool, by fine-tuning it in place.

The chat model answers in one line after "Assistant:". For arithmetic it now
writes a command, the runner executes it and pastes the output back, and the
model finishes the line with the answer:

  User: What is 347*26?
  Assistant: <cmd>expr 347 \* 26</cmd><out>9022</out>9022.

The model is never trained on <out>...</out>: the runner supplies it. Half of
each batch is the normal training data (stories plus the chat shards in the
data cache) and the other half is chat: tool calls mixed with the plain chat
lines from add_chat_stories.py, so the model keeps what it knew.

The runner never uses a shell: it runs only "expr A + B", "expr A - B" or
"expr A \* B" with whole numbers of up to 9 digits, and refuses anything else.

Usage:
  uv run chat_tool.py                      # fine-tune saved_models/model.safetensors, report, save to --out
  uv run chat_tool.py --budget 300 --out saved_models/model.safetensors
  uv run infer.py --chat --tools           # then chat with it
"""

import argparse
import random
import re
import shlex
import subprocess
import time

import mlx.core as mx
import mlx.nn as nn
import mlx.optimizers as optim

from prepare import MAX_SEQ_LEN, evaluate_bpb, make_dataloader

MAX_DIGITS = 6        # operand lengths seen in training; longer numbers are not copied reliably
BATCH_STORY = 4       # rows of normal training data per batch
BATCH_CHAT = 4        # rows of chat (tool calls and plain chat) per batch
LEARNING_RATE = 3e-4
WARMUP_STEPS = 20
FINAL_LR_FRAC = 0.1

OPS = {"+": ("+", "plus"), "-": ("-", "minus"), "*": ("\\*", "times")}
QUESTIONS = [
    "What is {a}{op}{b}?", "What is {a} {op} {b}?", "{a}{op}{b}", "{a} {op} {b}", "{a}{op}{b}=?",
    "What is {a} {word} {b}?", "Can you work out {a}{op}{b}?", "Calculate {a} {op} {b}.",
]

# The start of every chat prompt (infer.py --chat --tools uses the same one).
TOOL_PRIMER = [
    ("user", "Hello!"),
    ("assistant", "Hi! How can I help you?"),
    ("user", "What is 1+1?"),
    ("assistant", "<cmd>expr 1 + 1</cmd><out>2</out>2."),
    ("user", "Give me a programming tip."),
    ("assistant", "Make small changes and test after each one."),
]


# ---------------------------------------------------------------------------
# The tool
# ---------------------------------------------------------------------------

def run_tool(command):
    """Runs `expr A + B`, `expr A - B` or `expr A \\* B` without a shell; refuses anything else."""
    try:
        args = shlex.split(command)
    except ValueError:
        return "error: cannot parse command"
    number = re.compile(r"[0-9]{1,9}")
    if not (len(args) == 4 and args[0] == "expr" and args[2] in ("+", "-", "*")
            and number.fullmatch(args[1]) and number.fullmatch(args[3])):
        return "error: only 'expr A + B', 'expr A - B' or 'expr A \\* B' is allowed"
    result = subprocess.run(args, capture_output=True, text=True, timeout=5)
    return (result.stdout or result.stderr).strip()


# ---------------------------------------------------------------------------
# Training data
# ---------------------------------------------------------------------------

def random_number(rng, digits):
    return rng.randrange(10) if digits == 1 else rng.randrange(10 ** (digits - 1), 10 ** digits)


def tool_example(rng, op=None, digits=None):
    """Returns (question, reply, answer) for one random arithmetic question."""
    op = op or rng.choice("+-**")  # multiplication twice as often: it is the hard one
    a = random_number(rng, digits or rng.randint(1, MAX_DIGITS))
    b = random_number(rng, digits or rng.randint(1, MAX_DIGITS))
    shell_op, word = OPS[op]
    answer = {"+": a + b, "-": a - b, "*": a * b}[op]
    question = rng.choice(QUESTIONS).format(a=a, b=b, op=op, word=word)
    return question, f"<cmd>expr {a} {shell_op} {b}</cmd><out>{answer}</out>{answer}.", answer


def plain_chat():
    """Chat lines from add_chat_stories.py, minus the ones that answer arithmetic directly."""
    from add_chat_stories import STORIES
    arithmetic = re.compile(r"\d\s*[-+*/]\s*\d")
    return [story for story in STORIES if not arithmetic.search(story)]


def chat_rows(rng, chats):
    """Rows of chat turns packed end to end; tool output and padding are not trained on."""
    row_len = MAX_SEQ_LEN + 1
    rows, masks = [], []
    for _ in range(BATCH_CHAT):
        text = ""
        while True:
            if rng.random() < 0.5:
                question, reply, _ = tool_example(rng)
                turn = f"User: {question}\nAssistant: {reply}\n"
            else:
                turn = rng.choice(chats) + "\n"
            if len((text + turn).encode()) > row_len:
                break
            text += turn
        row = list(text.encode())
        mask = [True] * len(row)
        for out in re.finditer(rb"<out>.*?</out>", bytes(row)):
            mask[out.start():out.end()] = [False] * (out.end() - out.start())
        pad = row_len - len(row)
        rows.append(row + [10] * pad)
        masks.append(mask + [False] * pad)
    tokens = mx.array(rows, dtype=mx.int32)
    keep = mx.array(masks)
    return tokens[:, :-1], mx.where(keep[:, 1:], tokens[:, 1:], -1)


# ---------------------------------------------------------------------------
# Chatting with tools (greedy)
# ---------------------------------------------------------------------------

def render(history):
    return "\n".join(f"{'User' if role == 'user' else 'Assistant'}: {text}" for role, text in history) + "\nAssistant:"


def continue_until(model, text, stops, limit, block_size):
    """Greedy continuation until one of `stops` is written; returns (new text, stop hit or None)."""
    tokens = list(text.encode())
    new = b""
    for _ in range(limit):
        logits = model(mx.array([tokens[-block_size:]], dtype=mx.int32))[0, -1]
        byte = int(mx.argmax(logits).item())
        tokens.append(byte)
        new += bytes([byte])
        for stop in stops:
            if new.endswith(stop.encode()):
                return new.decode("utf-8", "replace"), stop
    return new.decode("utf-8", "replace"), None


def reply_with_tools(model, prompt, block_size, limit=120):
    """Writes the assistant's line, running any <cmd> it writes. Returns the full line."""
    line, stop = continue_until(model, prompt, ("\n", "</cmd>"), limit, block_size)
    if stop == "</cmd>" and "<cmd>" in line:
        command = line[line.rfind("<cmd>") + len("<cmd>"):-len("</cmd>")]
        line += f"<out>{run_tool(command)}</out>"
        rest, _ = continue_until(model, prompt + line, ("\n",), limit, block_size)
        line += rest
    return line.rstrip("\n").strip()


def final_answer(line):
    match = re.search(r"</out>\s*(-?\d+)", line)
    return int(match.group(1)) if match else None


def score_tools(model, block_size, n, seed=1234):
    rng = random.Random(seed)
    groups = [("*", d) for d in range(1, MAX_DIGITS + 2)] + [("+", 4), ("-", 4)]
    results, failures = {}, {}
    for op, digits in groups:
        correct = 0
        for _ in range(n):
            question, _, answer = tool_example(rng, op, digits)
            line = reply_with_tools(model, render(TOOL_PRIMER + [("user", question)]), block_size)
            if final_answer(line) == answer:
                correct += 1
            else:
                failures.setdefault(f"{digits}{op}{digits}", (question, line, answer))
        results[f"{digits}{op}{digits}"] = correct / n
    return results, failures


def show_samples(model, block_size):
    for question in ["Hello!", "Who are you?", "What is Python?", "What is 347*26?", "Thanks!"]:
        line = reply_with_tools(model, render(TOOL_PRIMER + [("user", question)]), block_size)
        print(f"  User: {question}\n  Assistant:{'' if line.startswith(' ') else ' '}{line}")
    story, _ = continue_until(model, "Once upon a time", (), 200, block_size)
    print(f"  Once upon a time{story}")


# ---------------------------------------------------------------------------
# Fine-tuning
# ---------------------------------------------------------------------------

def finetune(model, budget, seed=42):
    rng = random.Random(seed)
    chats = plain_chat()
    optimizer = optim.AdamW(learning_rate=LEARNING_RATE, betas=(0.9, 0.95), weight_decay=0.0)

    def loss_fn(inputs, targets):
        return model(inputs, targets)

    def train_step(inputs, targets):
        loss, grads = nn.value_and_grad(model, loss_fn)(inputs, targets)
        optimizer.update(model, grads)
        return loss

    state = [model.state, optimizer.state]
    step_fn = mx.compile(train_step, inputs=state, outputs=state)

    stories = make_dataloader(BATCH_STORY, MAX_SEQ_LEN, "train")
    elapsed, step, smooth = 0.0, 0, 0.0
    while elapsed < budget:
        t0 = time.time()
        progress = elapsed / budget
        warm = min(1.0, (step + 1) / WARMUP_STEPS)
        optimizer.learning_rate = LEARNING_RATE * warm * (FINAL_LR_FRAC + (1 - FINAL_LR_FRAC) * (1 - progress))
        xs, ys, _ = next(stories)
        xc, yc = chat_rows(rng, chats)
        loss = step_fn(mx.concatenate([xs, xc]), mx.concatenate([ys, yc]))
        mx.eval(loss, state)
        if step > 0:  # the first step includes compilation
            elapsed += time.time() - t0
        smooth = 0.95 * smooth + 0.05 * loss.item()
        step += 1
        if step % 50 == 0:
            print(f"\rstep {step} | loss {smooth / (1 - 0.95 ** step):.4f} | {elapsed:.0f}/{budget:.0f}s   ",
                  end="", flush=True)
    print(f"\nfine-tuned {step} steps in {elapsed:.0f}s")


def main():
    from infer import load_model

    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--model", default="saved_models/model.safetensors", help="chat model to start from")
    parser.add_argument("--out", required=True, help="where to save the fine-tuned model")
    parser.add_argument("--budget", type=float, default=180, help="fine-tuning seconds")
    parser.add_argument("-n", type=int, default=20, help="arithmetic questions per size when scoring")
    args = parser.parse_args()

    model, config = load_model(args.model)
    block = config.block_size

    print(f"before ({args.model}):")
    before_bpb = evaluate_bpb(model, 64)
    before_tools, _ = score_tools(model, block, args.n)
    show_samples(model, block)

    finetune(model, args.budget)
    model.save_weights(args.out)
    print(f"saved {args.out}\n")

    print("after:")
    after_bpb = evaluate_bpb(model, 64)
    after_tools, failures = score_tools(model, block, args.n)
    show_samples(model, block)

    print(f"\nstory val_bpb: {before_bpb:.4f} -> {after_bpb:.4f}")
    print(f"arithmetic in chat ({args.n} per size, trained on 1-{MAX_DIGITS} digits):")
    for group in after_tools:
        flag = "  (longer than training)" if int(re.match(r"\d+", group).group()) > MAX_DIGITS else ""
        print(f"  {group:>6}  {before_tools[group]:>6.0%} -> {after_tools[group]:>6.0%}{flag}")
    for group, (question, line, answer) in failures.items():
        print(f"\nfirst failure at {group} (correct answer {answer}):\n  User: {question}\n  Assistant: {line}")


if __name__ == "__main__":
    main()
