"""
Add short philosophical stories (parables) to the SLM training data.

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
    "Two wolves fight inside every one of us. One is anger and fear. The other is kindness and courage. The grandson asked which wolf wins. The grandfather said, the one you feed.",
    "A farmer's horse ran away. His neighbors said it was bad luck. The farmer said, maybe. The next day the horse returned with a wild horse. They said good luck. He said, maybe. His son broke his leg riding it. They said bad luck. He said, maybe. Then the army came and passed over his son because of the broken leg. Good and bad fortune are never certain.",
    "A man was sailing across a lake when an empty boat bumped into his. He shouted in anger, then saw no one was in the boat. Anger needs someone to blame. Sometimes the boat is just empty.",
    "A monk saw a scorpion drowning in the river. He reached in to save it, and the scorpion stung him. He pulled back, then reached in again. It stung him once more. A bystander asked why he kept trying. The monk said, it is the scorpion's nature to sting, and my nature to save.",
    "A water bearer carried two pots, one perfect and one cracked. The cracked pot leaked water all along the path. It felt ashamed, but the bearer showed it the flowers blooming only on its side of the road. Our flaws can water something beautiful.",
    "A Buddhist teacher spoke of two arrows. The first arrow brings pain. The second arrow is our reaction to the pain. We cannot always stop the first, but we can lay down the second.",
    "Three bricklayers were asked what they were doing. The first said, laying bricks. The second said, building a wall. The third said, building a cathedral. The same work looks different through different eyes.",
    "Baby elephants are tied with a thin rope. They pull and pull but cannot break free. When they grow strong, they still believe the rope holds them. We carry old limits long after we have outgrown them.",
    "A professor visited a Zen master for tea. The master poured until the cup overflowed. The professor said the cup was full. The master said, you are like this cup. You must empty yourself before you can learn.",
    "A stonecutter wished to be rich, then he was rich. He wished to be king, then he was king. He wished to be the sun, then the cloud, then the stone. Each time he wanted more, until he wished to be a stonecutter again and found contentment.",
    "A turtle and a scorpion needed to cross a river. The scorpion asked for a ride. The turtle said, you will sting me. The scorpion said, if I sting you, we both drown. Halfway across, the turtle felt a sting. As they sank, he asked why. The scorpion said, it is my nature.",
    "A man found a butterfly struggling to emerge from its cocoon. He snipped the shell to help. The butterfly came out with shriveled wings and could not fly. The struggle was pushing fluid into its wings. Some hardships are what make us strong.",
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
        description="Add philosophical stories to the SLM training data."
    )
    parser.add_argument(
        "--out",
        default=os.path.join(DATA_DIR, "philosophy-00000-of-00001.parquet"),
        help="Output parquet path",
    )
    args = parser.parse_args()

    os.makedirs(os.path.dirname(args.out), exist_ok=True)

    kept = [s for s in STORIES if passes_filter(s)]
    random.shuffle(kept)

    table = pa.table({"text": pa.array(kept, type=pa.string())})
    pq.write_table(table, args.out)
    print(f"Wrote {len(kept)} philosophical stories to {args.out}")


if __name__ == "__main__":
    main()
