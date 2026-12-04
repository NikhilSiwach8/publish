"""Quick stats over raw (pre-optimisation) books.

Usage: env/bin/python games/naughty_or_nice/tools/inspect_books.py <mode> [<mode> ...]
Reads library/books/books_<mode>.json (uncompressed) or .jsonl.zst.
"""

import json
import os
import statistics
import sys
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BOOKS = os.path.join(HERE, "library", "books")


def load(mode):
    path = os.path.join(BOOKS, f"books_{mode}.json")
    if os.path.exists(path):
        with open(path) as f:
            text = f.read().strip()
        if text.startswith("["):
            return json.loads(text)
        return [json.loads(line) for line in text.splitlines() if line.strip()]
    import zstandard

    with open(os.path.join(BOOKS, f"books_{mode}.jsonl.zst"), "rb") as f:
        data = zstandard.ZstdDecompressor().stream_reader(f).read().decode()
    return [json.loads(line) for line in data.splitlines() if line.strip()]


def pct(xs, q):
    xs = sorted(xs)
    return xs[min(len(xs) - 1, int(q * len(xs)))]


def main():
    for mode in sys.argv[1:]:
        books = load(mode)
        by_crit = defaultdict(list)
        events = Counter()
        tricks = Counter()
        tiers = Counter()
        ladder_max = Counter()
        for b in books:
            win = b["payoutMultiplier"] / 100
            by_crit[b["criteria"]].append(win)
            top_level = None
            for e in b["events"]:
                events[e["type"]] += 1
                if e["type"] == "krampusTrick":
                    tricks[e["trick"]] += 1
                if e["type"] == "bonusStart":
                    tiers[e["tier"]] += 1
                if e["type"] == "ladderUpdate":
                    top_level = e["level"]
            if top_level is not None:
                ladder_max[top_level] += 1
        print(f"\n=== {mode}: {len(books)} books")
        for crit, wins in sorted(by_crit.items()):
            nz = [w for w in wins if w > 0]
            print(
                f"  {crit:10s} n={len(wins):6d} mean={statistics.fmean(wins):10.2f} "
                f"hit={len(nz)/len(wins):.3f} p50={pct(wins,.5):8.2f} p90={pct(wins,.9):9.2f} "
                f"p99={pct(wins,.99):9.2f} max={max(wins):9.2f}"
            )
        print("  tiers:", dict(sorted(tiers.items())), " ladder top level:", dict(sorted(ladder_max.items())))
        print("  tricks:", dict(tricks))
        print("  events:", dict(events.most_common()))


if __name__ == "__main__":
    main()
