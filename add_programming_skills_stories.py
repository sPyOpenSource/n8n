"""
Add short programming-skills stories to the SLM training data.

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
    "The code crashed, so she read the error message first. The message pointed to the broken line, and the fix was small.",
    "He wrote a test before changing the function. When the test passed, he knew the new code worked.",
    "The program was hard to read, so she renamed the variables. Clear names made the logic easy to follow.",
    "A bug hid in a long function, so he split it into small parts. Each part did one job and was easier to check.",
    "She printed the value of x at each step. Seeing the numbers change helped her find the mistake.",
    "The loop never stopped because the count never changed. He added one each time and the program finished.",
    "Before pushing his code, he read his own changes. A quick review caught a missing comma.",
    "She copied code twice, then made a helper function. One function in one place was easier to fix later.",
    "The test failed after the change, so he undid the last edit. Going back to a working version saved time.",
    "He wrote a comment to explain why the rule was needed. The code showed what, but the comment showed why.",
    "She checked the input before using it. A simple guard stopped bad data from breaking the program.",
    "The build failed, so he fixed one error at a time. Step by step, the red messages turned green.",
]

PASSES_FILTER_MIN_LEN = 40
PASSES_FILTER_MAX_LEN = 800


def passes_filter(story):
    if len(story) < PASSES_FILTER_MIN_LEN or len(story) > PASSES_FILTER_MAX_LEN:
        return False
    words = story.lower().split()
    if len(words) < 8:
        return False
    if "." not in story:
        return False
    unique_ratio = len(set(story.lower())) / max(len(story), 1)
    if unique_ratio < 0.05:
        return False
    return True


def main():
    import argparse

    parser = argparse.ArgumentParser(
        description="Add programming-skills stories to the SLM training data."
    )
    parser.add_argument(
        "--out",
        default=os.path.join(DATA_DIR, "programming_skills-00000-of-00001.parquet"),
        help="Output parquet path",
    )
    args = parser.parse_args()

    os.makedirs(os.path.dirname(args.out), exist_ok=True)

    kept = [s for s in STORIES if passes_filter(s)]
    random.shuffle(kept)

    table = pa.table({"text": pa.array(kept, type=pa.string())})
    pq.write_table(table, args.out)
    print(f"Wrote {len(kept)} programming-skills stories to {args.out}")


if __name__ == "__main__":
    main()
