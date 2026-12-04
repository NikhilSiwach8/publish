"""Generate reel strips for Naughty or Nice.

Run from anywhere:  python games/naughty_or_nice/reels/generate_reels.py
Deterministic (fixed seed), so the CSVs can be regenerated exactly.

Strips:
  BR0   base game
  BR1   base game without Presents (Star Spins, Gold or Coal)
  FR0   free spins
Presents are spaced at least MIN_SCATTER_GAP apart on every strip, so a 5-row
window (plus padding) never shows two on the same reel.
"""

import os
import random

NUM_REELS = 6
STRIP_LEN = 300
MIN_SCATTER_GAP = 8

PAYING_WEIGHTS = {
    "L5": 18,
    "L4": 16,
    "L3": 15,
    "L2": 13,
    "L1": 11,
    "H4": 8,
    "H3": 7,
    "H2": 6,
    "H1": 5,
}

STRIPS = {
    # name: (presents per strip, wreaths per strip)
    "BR0": (7, 1),
    "BR1": (0, 2),
    "FR0": (3, 9),
}


def make_strip(rng: random.Random, n_scatter: int, n_mult: int) -> list:
    names = list(PAYING_WEIGHTS)
    weights = list(PAYING_WEIGHTS.values())
    strip = rng.choices(names, weights, k=STRIP_LEN)

    # Place Presents with a minimum gap (circular strip).
    placed = []
    attempts = 0
    while len(placed) < n_scatter:
        attempts += 1
        assert attempts < 100000, "could not place presents"
        pos = rng.randrange(STRIP_LEN)
        if all(min(abs(pos - p), STRIP_LEN - abs(pos - p)) >= MIN_SCATTER_GAP for p in placed):
            placed.append(pos)
    for p in placed:
        strip[p] = "S"

    free = [i for i in range(STRIP_LEN) if strip[i] != "S"]
    for p in rng.sample(free, n_mult):
        strip[p] = "M"
    return strip


def main():
    rng = random.Random(20261224)
    here = os.path.dirname(os.path.abspath(__file__))
    for name, (n_scatter, n_mult) in STRIPS.items():
        reels = [make_strip(rng, n_scatter, n_mult) for _ in range(NUM_REELS)]
        with open(os.path.join(here, f"{name}.csv"), "w", encoding="UTF-8") as f:
            for row in range(STRIP_LEN):
                f.write(",".join(reels[r][row] for r in range(NUM_REELS)) + "\n")
        print(f"wrote {name}.csv")


if __name__ == "__main__":
    main()
