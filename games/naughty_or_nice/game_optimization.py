"""Naughty or Nice: optimiser targets for all 14 modes (every mode 96.01% RTP).

ConstructConditions semantics (per unit of mode cost):
  rtp       share of the mode's RTP that comes from this criteria
  hr        1 in `hr` rounds land in this criteria ("x" = the remaining probability)
  av_win    average payout (x bet) of those rounds
  wincap probability = rtp * cost / max_win
"""

from game_config import ROUND_WINCAP, DUEL_WINCAP, TARGET_RTP
from optimization_program.optimization_config import (
    ConstructScaling,
    ConstructParameters,
    ConstructFenceBias,
    ConstructConditions,
    verify_optimization_input,
)

RTP = TARGET_RTP


def params(test_spins, m2m=(4, 8)):
    return ConstructParameters(
        num_show=5000,
        num_per_fence=10000,
        min_m2m=m2m[0],
        max_m2m=m2m[1],
        pmb_rtp=1.0,
        sim_trials=5000,
        test_spins=test_spins,
        test_weights=[0.3, 0.4, 0.3],
        score_type="rtp",
        max_trial_dist=15,
    ).return_dict()


def wincap(rtp, cap=ROUND_WINCAP):
    return ConstructConditions(rtp=rtp, av_win=cap, search_conditions=cap).return_dict()


def zero():
    return ConstructConditions(rtp=0, av_win=0, search_conditions=0).return_dict()


def spin_mode(wincap_rtp, free_rtp, free_hr, base_hr, test_spins):
    """Base / hunts / Present Drop: wincap + bonus + base wins + zero (remainder)."""
    base_rtp = round(RTP - wincap_rtp - free_rtp, 5)
    return {
        "conditions": {
            "wincap": wincap(wincap_rtp),
            "0": zero(),
            "freegame": ConstructConditions(
                rtp=free_rtp, hr=free_hr, search_conditions={"symbol": "scatter"}
            ).return_dict(),
            "basegame": ConstructConditions(hr=base_hr, rtp=base_rtp).return_dict(),
        },
        # Keep a healthy spread of everyday wins (1-20x) instead of a few big base hits.
        "scaling": ConstructScaling(
            [
                {"criteria": "basegame", "scale_factor": 1.5, "win_range": (1, 2), "probability": 1.0},
                {"criteria": "basegame", "scale_factor": 2.0, "win_range": (2, 5), "probability": 1.0},
                {"criteria": "basegame", "scale_factor": 1.5, "win_range": (5, 20), "probability": 1.0},
                {"criteria": "basegame", "scale_factor": 0.6, "win_range": (100, 1000), "probability": 1.0},
            ]
        ).return_dict(),
        "parameters": params(test_spins, m2m=(1.2, 3)),
        "distribution_bias": ConstructFenceBias([], [], []).return_dict(),
    }


def buy_mode(wincap_rtp=0.01):
    """Direct bonus buys: wincap + bonus (remainder)."""
    return {
        "conditions": {
            "wincap": wincap(wincap_rtp),
            "freegame": ConstructConditions(rtp=round(RTP - wincap_rtp, 5), hr="x").return_dict(),
        },
        "scaling": ConstructScaling([]).return_dict(),
        "parameters": params([10, 20, 50]),
        "distribution_bias": ConstructFenceBias([], [], []).return_dict(),
    }


def duel_mode(win_hr, wincap_rtp=0.01):
    """Duel: wincap (both rounds max) + player wins (1 in win_hr) + player loses (remainder)."""
    return {
        "conditions": {
            "wincap": wincap(wincap_rtp, DUEL_WINCAP),
            "0": zero(),
            "freegame": ConstructConditions(rtp=round(RTP - wincap_rtp, 5), hr=win_hr).return_dict(),
        },
        "scaling": ConstructScaling([]).return_dict(),
        "parameters": params([10, 20, 50]),
        "distribution_bias": ConstructFenceBias([], [], []).return_dict(),
    }


class OptimizationSetup:
    """Handle all game mode optimization parameters."""

    def __init__(self, game_config):
        self.game_config = game_config
        self.game_config.opt_params = {
            # Base: max win ~1 in 6.7M, bonus ~1 in 400 spins, base wins ~1 in 3.5.
            "base": spin_mode(0.01, 0.36, 400, 3.5, [50, 100, 200]),
            # Stocking Stuffer (2x): bonus about twice as often per spin.
            "stocking": spin_mode(0.01, 0.6, 220, 3.5, [25, 50, 100]),
            # Big Stocking (4x): 4+ Present bonuses only.
            "big_stocking": spin_mode(0.01, 0.75, 170, 3.0, [25, 50, 100]),
            # Giant Stocking (12x): 5+ Present bonuses only.
            "giant_stocking": spin_mode(0.01, 0.85, 100, 2.5, [10, 25, 50]),
            # Present Drop (50x): roughly 1 in 6 spins triggers a bonus.
            "present_drop": spin_mode(0.03, 0.9, 6, 1.5, [10, 20, 50]),
            # Star Spins (500x): no bonus; wins x (500x+ wreaths).
            "star_spins": {
                "conditions": {
                    "wincap": wincap(0.02),
                    "0": zero(),
                    "basegame": ConstructConditions(hr=1.4, rtp=round(RTP - 0.02, 5)).return_dict(),
                },
                "scaling": ConstructScaling([]).return_dict(),
                "parameters": params([10, 20, 50]),
                "distribution_bias": ConstructFenceBias([], [], []).return_dict(),
            },
            # Gold or Coal (1000x): the whole RTP is the max win, 1 in ~69.4.
            "gold_or_coal": {
                "conditions": {"wincap": wincap(RTP), "0": zero()},
                "scaling": ConstructScaling([]).return_dict(),
                "parameters": params([10, 20, 50]),
                "distribution_bias": ConstructFenceBias([], [], []).return_dict(),
            },
            "silent_night": buy_mode(),
            "sleigh_ride": buy_mode(),
            "krampusnacht": buy_mode(),
            "secret_santa": buy_mode(),
            "silent_night_duel": duel_mode(1.98),
            "sleigh_ride_duel": duel_mode(1.98),
            "krampusnacht_duel": duel_mode(1.98),
        }

        verify_optimization_input(self.game_config, self.game_config.opt_params)
