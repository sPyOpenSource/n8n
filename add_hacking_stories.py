"""
Add short hacking / cybersecurity stories to the SLM training data.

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
    "A teenager found an open port on her school's library computer. She wrote down what she saw and told the principal instead of exploiting it. Curiosity without harm is how good hackers start.",
    "An old terminal glowed in a dusty attic. The hacker typed commands into the dark, piece by piece, until the machine answered back. Some secrets are just forgotten passwords waiting to be remembered.",
    "She scanned her own home network and found the router still used the factory password. She changed it, locked the door, and slept better knowing her own house was secure.",
    "The capture-the-flag challenge had one hidden file. He didn't brute-force it; he read the error messages until they told him the path. The computer was already talking, he just had to listen.",
    "A hacker broke into a server and found only pictures of someone's cat. She left a note saying the system needed a stronger lock, then logged off and never looked back.",
    "He wrote a script that guessed passwords by trying every word in the dictionary. It took three seconds. The lesson was not that the script was clever, but that the password was not.",
    "Two kids argued whether a computer could think. One said it only followed rules. The other said, 'Write the rules and watch what happens.' They spent the night doing just that.",
    "A company offered money to anyone who could break into their website. A student found a flaw, reported it quietly, and collected the reward. The safest systems are the ones tested by friends.",
    "She followed the wires from her laptop to the wall, then to the street, then to a building miles away. The internet felt smaller once she could see where it actually lived.",
    "The debug screen showed a memory leak no one could explain. She traced it byte by byte and found a single misplaced character in a million lines. Small things break big machines.",
    "He built a honeypot, a fake server full of tempting files, and watched who knocked on the door. The best way to learn how attackers think is to invite them in safely.",
    "A ghost in the machine turned out to be a forgotten cron job from ten years ago, still running, still printing. The network was haunted by its own history.",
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
        description="Add hacking stories to the SLM training data."
    )
    parser.add_argument(
        "--out",
        default=os.path.join(DATA_DIR, "hacking-00000-of-00001.parquet"),
        help="Output parquet path",
    )
    args = parser.parse_args()

    os.makedirs(os.path.dirname(args.out), exist_ok=True)

    kept = [s for s in STORIES if passes_filter(s)]
    random.shuffle(kept)

    table = pa.table({"text": pa.array(kept, type=pa.string())})
    pq.write_table(table, args.out)
    print(f"Wrote {len(kept)} hacking stories to {args.out}")


if __name__ == "__main__":
    main()
