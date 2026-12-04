"""Generate books / lookup tables for Naughty or Nice.

Usage (from math-sdk/):
    env/bin/python games/naughty_or_nice/run.py [--sims N] [--modes base,stocking,...]
                                               [--no-sims] [--optimize] [--analyze] [--checks]
"""

import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from gamestate import GameState
from game_config import GameConfig
from src.state.run_sims import create_books
from src.write_data.write_configs import generate_configs

ALL_MODES = [
    "base",
    "stocking",
    "big_stocking",
    "giant_stocking",
    "present_drop",
    "star_spins",
    "gold_or_coal",
    "silent_night",
    "silent_night_duel",
    "sleigh_ride",
    "sleigh_ride_duel",
    "krampusnacht",
    "krampusnacht_duel",
    "secret_santa",
]

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--sims", type=int, default=int(1e5))
    parser.add_argument("--modes", type=str, default=",".join(ALL_MODES))
    parser.add_argument("--threads", type=int, default=4)
    parser.add_argument("--no-sims", action="store_true")
    parser.add_argument("--optimize", action="store_true")
    parser.add_argument("--analyze", action="store_true")
    parser.add_argument("--checks", action="store_true")
    parser.add_argument("--uncompressed", action="store_true")
    args = parser.parse_args()

    modes = [m for m in args.modes.split(",") if m]
    num_sim_args = {m: args.sims for m in modes}
    batching_size = max(1000, min(10000, args.sims // args.threads))

    config = GameConfig()
    gamestate = GameState(config)
    if args.optimize or args.analyze or args.no_sims or set(modes) == set(ALL_MODES):
        from game_optimization import OptimizationSetup

        OptimizationSetup(config)  # must precede generate_configs: it writes math_config.json

    if not args.no_sims:
        create_books(
            gamestate,
            config,
            num_sim_args,
            batching_size,
            args.threads,
            not args.uncompressed,
            False,
        )
    if set(modes) == set(ALL_MODES) or args.no_sims:
        generate_configs(gamestate)

    if args.optimize:
        from optimization_program.run_script import OptimizationExecution

        OptimizationExecution().run_all_modes(config, modes, 2 * args.threads)
        generate_configs(gamestate)

    if args.analyze:
        from utils.game_analytics.run_analysis import create_stat_sheet

        create_stat_sheet(gamestate, custom_keys=[{"symbol": "scatter"}])

    if args.checks:
        from utils.rgs_verification import execute_all_tests

        execute_all_tests(config)
