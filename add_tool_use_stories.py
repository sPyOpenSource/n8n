"""
Add short tool-use stories to the SLM training data.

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
    "She needed to reach a high shelf, so she used a step stool. The tool let her do what she could not do alone.",
    "The screw was tight, so he picked up a screwdriver. The right tool turned hard work into easy work.",
    "He drew a map before walking to the park. The map was a tool that kept him from getting lost.",
    "She added seven and eight on a calculator. The tool answered fast, and she wrote it down.",
    "The nail would not go in by hand, so she used a hammer. One tap and the nail was in the wood.",
    "He cut the string with scissors instead of tearing it. The tool made a clean edge.",
    "She measured the table with a ruler before buying a cloth. The tool told her the true size.",
    "The door was stuck, so he oiled the hinge. A little oil was the tool that made it swing again.",
    "He wrote a list so he would not forget the groceries. The list was a tool for his memory.",
    "She swept the floor with a broom. The tool gathered the dust into one pile.",
    "The dark room needed light, so she turned on a lamp. The tool pushed the shadows away.",
    "He tightened the loose bolt with a wrench. The right tool made the job fit just right.",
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
        description="Add tool-use stories to the SLM training data."
    )
    parser.add_argument(
        "--out",
        default=os.path.join(DATA_DIR, "tool_use-00000-of-00001.parquet"),
        help="Output parquet path",
    )
    args = parser.parse_args()

    os.makedirs(os.path.dirname(args.out), exist_ok=True)

    kept = [s for s in STORIES if passes_filter(s)]
    random.shuffle(kept)

    table = pa.table({"text": pa.array(kept, type=pa.string())})
    pq.write_table(table, args.out)
    print(f"Wrote {len(kept)} tool-use stories to {args.out}")


if __name__ == "__main__":
    main()
