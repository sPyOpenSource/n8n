"""
Add short maths stories to the SLM training data.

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
    "Two apples and three apples make five apples. The girl counted them one by one and smiled. Math is just counting things carefully.",
    "A baker had twelve cookies and put them on three plates. Four cookies on each plate made them fair. Sharing is division.",
    "The pattern went 2, 4, 6, 8. The boy guessed ten, and he was right. Patterns tell you what comes next.",
    "She folded a paper in half, then half again. One fold made two parts, two folds made four. Each fold doubled the pieces.",
    "A snail climbed three steps up and slid one step down. On day ten it reached the top. Small steps add up over time.",
    "Three friends shared one chocolate bar. Each friend got one third. Fair shares make everyone happy.",
    "The clock showed three fifteen. The short hand pointed past three, the long hand at three. Time is math you can see.",
    "He lined up ten blocks and took away three. Seven blocks were left. Taking away is subtraction.",
    "A rectangle was five steps long and three steps wide. Fifteen square steps filled it. Area is length times width.",
    "The dice showed four and two. Four plus two made six. Luck and math rolled together.",
    "She saved one coin each day. After seven days she had seven coins. Saving is adding over days.",
    "A recipe needed two cups of flour. She doubled it and used four. Doubling means multiplying by two.",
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
        description="Add maths stories to the SLM training data."
    )
    parser.add_argument(
        "--out",
        default=os.path.join(DATA_DIR, "maths-00000-of-00001.parquet"),
        help="Output parquet path",
    )
    args = parser.parse_args()

    os.makedirs(os.path.dirname(args.out), exist_ok=True)

    kept = [s for s in STORIES if passes_filter(s)]
    random.shuffle(kept)

    table = pa.table({"text": pa.array(kept, type=pa.string())})
    pq.write_table(table, args.out)
    print(f"Wrote {len(kept)} maths stories to {args.out}")


if __name__ == "__main__":
    main()
