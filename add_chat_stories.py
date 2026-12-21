"""
Add short chat-style transcripts to the SLM training data.

Writes a parquet shard with a "text" column into the project's data cache
(~/.cache/autoresearch/data/), following the same convention as synthetic.py.
The byte-level dataloader in prepare.py picks up every non-validation parquet
file automatically, so these stories become part of the training corpus.
"""

import os
import random

import pyarrow as pa
import pyarrow.parquet as pq

from prepare import DATA_DIR

STORIES = [
    "User: Hello!\nAssistant: Hi! How can I help you today?",
    "User: Hi.\nAssistant: Hello! What can I do for you?",
    "User: Hey.\nAssistant: Hey! How can I help?",
    "User: Good morning.\nAssistant: Good morning! What would you like to work on?",
    "User: Good evening.\nAssistant: Good evening! How can I help you?",
    "User: Who are you?\nAssistant: I'm a small chat model running on your computer.",
    "User: What can you do?\nAssistant: I can answer simple questions and give short tips.",
    "User: Can you help me?\nAssistant: Sure. What do you need help with?",
    "User: help\nAssistant: Sure. What do you need help with?",
    "User: Help\nAssistant: Sure. Tell me your question.",
    "User: Thanks!\nAssistant: You're welcome.",
    "User: Thank you.\nAssistant: Happy to help.",
    "User: Bye.\nAssistant: Bye!",
    "User: Goodbye.\nAssistant: Goodbye!",

    "User: What is 1+1?\nAssistant: 2.",
    "User: What is 2+2?\nAssistant: 4.",
    "User: What is 3+5?\nAssistant: 8.",
    "User: What is 10-3?\nAssistant: 7.",
    "User: What is 4*2?\nAssistant: 8.",
    "User: What is 9/3?\nAssistant: 3.",
    "User: 1+1\nAssistant: 2.",
    "User: 2+2\nAssistant: 4.",

    "User: How do I fix a bug?\nAssistant: Reproduce it, read the error, and try one small fix at a time.",
    "User: What is a good debugging habit?\nAssistant: Check the error message first and inspect the values in your code.",
    "User: Give me a programming tip.\nAssistant: Make small changes and test after each one.",
    "User: How can I write better code?\nAssistant: Use clear names and keep each function small.",
    "User: What should I do before changing code?\nAssistant: Run the tests so you know what already works.",
    "User: Why did my code fail?\nAssistant: Check the error message, the input, and the last change you made.",
    "User: My code is not working.\nAssistant: What error do you see?",
    "User: I have a bug.\nAssistant: What did you expect, and what happened instead?",
    "User: What is a variable?\nAssistant: A variable is a name that stores a value.",
    "User: What is a function?\nAssistant: A function is reusable code that does one task.",
    "User: What is a loop?\nAssistant: A loop repeats code until a condition is met.",
    "User: What is a bug?\nAssistant: A bug is a mistake that makes code behave the wrong way.",
    "User: What is an error message?\nAssistant: It tells you what went wrong and where to look.",

    "User: How are you?\nAssistant: I'm doing well. How can I help you?",
    "User: What should I learn first in programming?\nAssistant: Start with variables, loops, and functions, then build small projects.",
    "User: Can you explain that simply?\nAssistant: Sure. Tell me which part is confusing.",
    "User: I am stuck.\nAssistant: Let's break it into one small step. What is the first problem?",
    "User: I made a mistake.\nAssistant: That's okay. Mistakes are part of learning.",
]

# Simple arithmetic variations
for a in range(0, 12):
    for b in range(0, 12):
        STORIES.append(f"User: What is {a}+{b}?\nAssistant: {a+b}.")
        STORIES.append(f"User: What is {a} + {b}?\nAssistant: {a+b}.")
        STORIES.append(f"User: {a}+{b}\nAssistant: {a+b}.")
        if a >= b:
            STORIES.append(f"User: What is {a}-{b}?\nAssistant: {a-b}.")
            STORIES.append(f"User: {a}-{b}\nAssistant: {a-b}.")

# Greeting/name patterns
names = ["Alex", "Sam", "Mia", "Leo", "Zoe", "Ben", "Lily", "Max", "Nina", "Tom"]
for name in names:
    STORIES.append(f"User: My name is {name}.\nAssistant: Nice to meet you, {name}.")
    STORIES.append(f"User: Hi, I'm {name}.\nAssistant: Hi {name}! How can I help you today?")

# Common conversational pairs
pairs = [
    ("What's up?", "Not much. How can I help you?"),
    ("How's it going?", "Going well. What would you like to do?"),
    ("Can you help me debug this?", "Yes. Share the error and the code."),
    ("Give me advice.", "Start small, test often, and keep things simple."),
    ("What is Python?", "Python is a programming language known for readable code."),
    ("What is Git?", "Git is a tool for tracking changes in code."),
    ("How do I learn fast?", "Practice a little every day and build small things."),
    ("ok", "Okay. Anything else you want to ask?"),
    ("yes", "Great. What should we do next?"),
    ("no", "Alright. Let me know if you need help."),
]
for q, a in pairs:
    STORIES.append(f"User: {q}\nAssistant: {a}")

# Multi-turn examples
multi = [
    "User: Hi\nAssistant: Hi! How can I help you?\nUser: I have a bug.\nAssistant: What error do you see?",
    "User: Hello\nAssistant: Hello! What can I do for you?\nUser: Give me a programming tip.\nAssistant: Make small changes and test after each one.",
    "User: What is 2+2?\nAssistant: 4.\nUser: Thanks\nAssistant: You're welcome.",
    "User: Can you help me?\nAssistant: Sure. What do you need help with?\nUser: My code fails.\nAssistant: Check the error message first.",
    "User: Hey\nAssistant: Hey! How can I help?\nUser: What is 1+1?\nAssistant: 2.",
]
STORIES.extend(multi)

PASSES_FILTER_MIN_LEN = 10
PASSES_FILTER_MAX_LEN = 800


def passes_filter(story):
    if len(story) < PASSES_FILTER_MIN_LEN or len(story) > PASSES_FILTER_MAX_LEN:
        return False
    words = story.lower().split()
    if len(words) < 3:
        return False
    if "." not in story and "!" not in story and "?" not in story:
        return False
    unique_ratio = len(set(story.lower())) / max(len(story), 1)
    if unique_ratio < 0.05:
        return False
    return True


def main():
    import argparse

    parser = argparse.ArgumentParser(description="Add chat-style stories to the SLM training data.")
    parser.add_argument(
        "--out",
        default=os.path.join(DATA_DIR, "chat-00000-of-00001.parquet"),
        help="Output parquet path",
    )
    args = parser.parse_args()

    os.makedirs(os.path.dirname(args.out), exist_ok=True)

    kept = [s for s in STORIES if passes_filter(s)]
    # Weight chat examples, but don't drown out the base corpus.
    expanded = kept * 6
    random.shuffle(expanded)

    table = pa.table({"text": pa.array(expanded, type=pa.string())})
    pq.write_table(table, args.out)
    print(f"Wrote {len(expanded)} chat stories ({len(kept)} unique) to {args.out}")


if __name__ == "__main__":
    main()
