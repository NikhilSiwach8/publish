"""In-memory simulation for tuning (no book files written).

Usage: env/bin/python games/naughty_or_nice/tools/quick_sim.py <mode> <criteria> <n> [--free]
  Unconstrained: the criteria's win_criteria / require_win / force flags for repeats are ignored
  except force_freegame (so buys still trigger). Prints mean, hit rate and percentiles.
"""

import os
import statistics
import sys
import time
from collections import Counter

GAME = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, GAME)
sys.path.insert(0, os.path.dirname(os.path.dirname(GAME)))

from game_config import GameConfig  # noqa: E402
from gamestate import GameState  # noqa: E402
from src.wins.win_manager import WinManager  # noqa: E402


def run(mode, criteria, n):
    config = GameConfig()
    gs = GameState(config)
    bm = gs.get_betmode(mode)
    dist = next(d for d in bm.get_distributions() if d.get_criteria() == criteria)
    dist._win_criteria = None
    dist._conditions["require_win"] = False
    gs.win_manager = WinManager(config.basegame_type, config.freegame_type, bm.get_wincap())
    gs.betmode = mode
    gs.criteria = criteria
    wins, levels, tiers, spins, repeats = [], Counter(), Counter(), [], 0
    t = time.time()
    for sim in range(n):
        gs.run_spin(sim)
        repeats += gs.repeat_count - 1
        wins.append(gs.final_win)
        top = None
        nfs = 0
        for e in gs.book.events:
            if e["type"] == "ladderUpdate":
                top = e["level"]
            if e["type"] == "bonusStart":
                tiers[e["tier"]] += 1
                top = e["level"] if top is None else top
            if e["type"] == "updateFreeSpin":
                nfs += 1
        if top is not None:
            levels[top] += 1
            spins.append(nfs)
    cost = bm.get_cost()
    s = sorted(wins)
    q = lambda p: s[min(len(s) - 1, int(p * len(s)))]
    print(
        f"{mode}/{criteria} n={n} cost={cost} mean={statistics.fmean(wins):.3f} "
        f"(x cost {statistics.fmean(wins)/cost:.3f}) hit={sum(w>0 for w in wins)/n:.3f} "
        f"p50={q(.5):.2f} p90={q(.9):.2f} p99={q(.99):.2f} max={s[-1]:.2f} repeats/sim={repeats/n:.2f} "
        f"t={time.time()-t:.1f}s"
    )
    if tiers:
        print("  tiers", dict(sorted(tiers.items())), "final ladder level", dict(sorted(levels.items())),
              "avg spins", round(statistics.fmean(spins), 2))


if __name__ == "__main__":
    run(sys.argv[1], sys.argv[2], int(sys.argv[3]))
