"""
Tests a saved arithmetic model from cot_arith.py.

Scores it on random problems of each size (greedy decoding, exact answer),
shows one failure per size, then optionally lets you type your own problems.

Usage:
  uv run test_arith.py                       # score the tool-use multiplication model
  uv run test_arith.py --sizes 3x3,7x7 -n 50 # pick sizes and problems per size
  uv run test_arith.py -i                    # then ask your own problems, like 347*26
"""

import argparse
import random
import re

import mlx.core as mx

from cot_arith import GPT, GPTConfig, ask, generate, generate_with_tool, make_example, random_number

DEFAULT_SIZES = "1x1,2x2,3x3,4x4,5x5,6x6,7x7,8x8"


def answer_of(output):
    match = re.search(r"A: ([0-9]+)\n", output)
    return int(match.group(1)) if match else None


def score(model, mode, task, da, db, n, rng):
    """Returns (correct count, list of (prompt, output, expected answer) failures)."""
    pairs = [(random_number(rng, da), random_number(rng, db)) for _ in range(n)]
    examples = [make_example(a, b, mode, task) for a, b in pairs]
    prompts = [prompt.encode() for prompt, _ in examples]  # same length within a size
    expected = [completion for _, completion in examples]
    if mode == "tool":
        outputs = generate_with_tool(model, prompts, expected)
    else:
        max_new = max(len(e) for e in expected) + 8
        outputs = [out.decode("utf-8", "replace") for out in generate(model, prompts, max_new)]
    correct, failures = 0, []
    for (a, b), prompt, out in zip(pairs, prompts, outputs):
        truth = a * b if task == "mul" else a + b
        if answer_of(out) == truth:
            correct += 1
        else:
            failures.append((prompt.decode(), out, truth))
    return correct, failures


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--model", default="saved_models/arith_mul_tool.safetensors")
    parser.add_argument("--task", choices=["add", "mul"], default="mul", help="what the model was trained on")
    parser.add_argument("--mode", choices=["answer", "steps", "tool"], default="tool", help="its training format")
    parser.add_argument("--sizes", default=DEFAULT_SIZES, help="digits of each number, like 3x3 (or 3 for 3x3)")
    parser.add_argument("-n", type=int, default=100, help="problems per size")
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("-i", "--interactive", action="store_true", help="ask your own problems afterwards")
    args = parser.parse_args()

    model = GPT(GPTConfig())
    model.load_weights(args.model)
    mx.eval(model.parameters())
    print(f"model: {args.model} ({args.task}, {args.mode} format)\n")

    rng = random.Random(args.seed)
    print(f" size  correct  (of {args.n})")
    examples = {}
    for size in args.sizes.split(","):
        da, db = (int(d) for d in (size.split("x") if "x" in size else (size, size)))
        correct, failures = score(model, args.mode, args.task, da, db, args.n, rng)
        print(f"{da}x{db:<3}  {correct / args.n:>7.1%}", flush=True)
        if failures:
            examples[f"{da}x{db}"] = failures[0]

    for size, (prompt, out, truth) in examples.items():
        print(f"\n--- first failure at {size} (correct answer {truth}) ---")
        print((prompt + out).strip())

    if args.interactive:
        print("\nType a problem like 347*26 (empty line to quit).")
        while True:
            try:
                question = input("> ").strip()
            except EOFError:
                break
            if not question:
                break
            if not re.fullmatch(r"\s*\d+\s*[*+x]\s*\d+\s*", question):
                print("enter two whole numbers with * or +, like 347*26")
                continue
            print(ask(model, question, args.mode, args.task).rstrip() + "\n")


if __name__ == "__main__":
    main()
