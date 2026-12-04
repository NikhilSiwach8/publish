"""Stats from optimised lookup tables (library/publish_files/lookUpTable_<mode>_0.csv).

Usage: env/bin/python games/naughty_or_nice/tools/lut_stats.py [mode ...]   (default: all modes)
Prints RTP, hit rate, max-win odds and RTP share by payout size, per unit of mode cost.
"""

import csv
import os
import sys

GAME = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, GAME)
sys.path.insert(0, os.path.dirname(os.path.dirname(GAME)))

from game_config import GameConfig  # noqa: E402
from run import ALL_MODES  # noqa: E402

BUCKETS = [0, 1, 2, 5, 10, 25, 100, 1000, 10000, float("inf")]


def stats(mode, cfg):
    bm = next(b for b in cfg.bet_modes if b.get_name() == mode)
    cost, cap = bm.get_cost(), bm.get_wincap()
    path = os.path.join(GAME, "library", "publish_files", f"lookUpTable_{mode}_0.csv")
    if not os.path.exists(path):
        print(f"{mode:20s} (not optimised)")
        return None
    rows = [(int(w), int(p) / 100) for _, w, p in csv.reader(open(path))]
    total = sum(w for w, _ in rows)
    rtp = sum(w * p for w, p in rows) / total / cost
    hit = sum(w for w, p in rows if p > 0) / total
    pmax = sum(w for w, p in rows if p >= cap) / total
    share = [0.0] * (len(BUCKETS) - 1)
    for w, p in rows:
        x = p / cost
        if x <= 0:
            continue
        for i in range(len(BUCKETS) - 1):
            if BUCKETS[i] < x <= BUCKETS[i + 1] or (i == 0 and x <= BUCKETS[1]):
                share[i] += w * p / total / cost
                break
    odds = f"1 in {1/pmax:,.0f}" if pmax else "never"
    shares = " ".join(f"{s/rtp*100:4.0f}%" for s in share)
    print(f"{mode:20s} cost={cost:6g} RTP={rtp*100:7.3f}% hit={hit*100:6.2f}% maxwin({cap:g}x) {odds:>16s} | {shares}")
    return rtp


def main():
    cfg = GameConfig()
    modes = sys.argv[1:] or ALL_MODES
    labels = " ".join(f"{('<=' + format(b, 'g')) if b != float('inf') else '>1e4':>5s}" for b in BUCKETS[1:])
    print(f"{'':95s}RTP share by payout (x cost): {labels}")
    for m in modes:
        stats(m, cfg)


if __name__ == "__main__":
    main()
