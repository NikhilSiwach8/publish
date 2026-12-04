"""Naughty or Nice: game configuration (symbols, paytable, reels, bet modes)."""

import os
from copy import deepcopy
from src.config.config import Config
from src.config.distributions import Distribution
from src.config.betmode import BetMode

# Round max win (one bonus round / one base round) and the duel max win (two rounds).
ROUND_WINCAP = 66666.0
DUEL_WINCAP = 133332.0
TARGET_RTP = 0.9601

# Tree Ladder: minimum Wreath value per level. Level 0 = no minimum.
LADDER = [0, 10, 25, 50, 100, 250, 500]
LADDER_MAX_LEVEL = len(LADDER) - 1
PRESENTS_PER_LEVEL = 3
SPINS_PER_LEVEL = 2
BONUS_SPINS = 10

# Bonus tier = number of Presents that triggered it.
BONUS_TIERS = {
    3: {"name": "silentNight", "start_level": 0},
    4: {"name": "sleighRide", "start_level": 1},
    5: {"name": "krampusnacht", "start_level": 2},
    6: {"name": "christmasMiracle", "start_level": 4},
}

LOW_SYMBOLS = ["L1", "L2", "L3", "L4", "L5"]
HIGH_SYMBOLS = ["H1", "H2", "H3", "H4"]


class GameConfig(Config):
    """Load all game specific parameters and elements."""

    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        super().__init__()
        self.game_id = "naughty_or_nice"
        self.game_name = "naughty_or_nice"
        self.provider_numer = 0
        self.working_name = "Naughty or Nice"
        self.wincap = ROUND_WINCAP
        self.win_type = "scatter"
        self.rtp = TARGET_RTP
        self.construct_paths()

        self.num_reels = 6
        self.num_rows = [5] * self.num_reels

        groups = [(8, 9), (10, 11), (12, 13), (14, 15), (16, 17), (18, 19), (20, 30)]
        pays = {
            "H1": [5.0, 7.0, 10.0, 14.0, 18.0, 23.0, 30.0],
            "H2": [2.5, 3.5, 5.0, 7.0, 9.0, 12.0, 15.0],
            "H3": [1.5, 2.0, 3.0, 4.0, 5.5, 7.0, 9.0],
            "H4": [1.0, 1.5, 2.0, 3.0, 4.0, 5.5, 7.0],
            "L1": [0.5, 0.8, 1.2, 1.7, 2.4, 3.2, 4.5],
            "L2": [0.4, 0.6, 0.9, 1.3, 1.8, 2.5, 3.5],
            "L3": [0.3, 0.5, 0.7, 1.0, 1.4, 2.0, 2.5],
            "L4": [0.2, 0.3, 0.5, 0.7, 1.0, 1.4, 2.0],
            "L5": [0.1, 0.2, 0.3, 0.5, 0.7, 1.0, 1.5],
        }
        pay_group = {}
        for sym, values in pays.items():
            for group, value in zip(groups, values):
                pay_group[(group, sym)] = value
        self.paytable = self.convert_range_table(pay_group)

        self.include_padding = True
        self.special_symbols = {"wild": [], "scatter": ["S"], "multiplier": ["M"], "maxwin": ["X"]}

        # Every bonus starts with 10 free spins; the tier (3-6 Presents) sets the ladder start.
        self.freespin_triggers = {
            self.basegame_type: {3: BONUS_SPINS, 4: BONUS_SPINS, 5: BONUS_SPINS, 6: BONUS_SPINS},
            self.freegame_type: {3: 0},  # unused: Presents in bonus feed the Tree Ladder instead
        }
        self.anticipation_triggers = {self.basegame_type: 2, self.freegame_type: 99}

        reels = {"BR0": "BR0.csv", "BR1": "BR1.csv", "FR0": "FR0.csv"}
        self.reels = {}
        for r, f in reels.items():
            self.reels[r] = self.read_reels_csv(os.path.join(self.reels_path, f))
        self.padding_reels[self.basegame_type] = self.reels["BR0"]
        self.padding_reels[self.freegame_type] = self.reels["FR0"]

        self.bet_modes = build_bet_modes(self)


# ---------------------------------------------------------------------------
# Shared condition blocks
# ---------------------------------------------------------------------------

BASE_MULTS = {
    2: 200, 3: 150, 4: 120, 5: 100, 6: 80, 8: 60, 10: 50, 12: 30, 15: 25,
    20: 20, 25: 15, 50: 8, 100: 4, 250: 1.5, 500: 0.6, 1000: 0.2, 2500: 0.05,
}
FREE_MULTS = {
    2: 150, 3: 120, 4: 100, 5: 90, 6: 80, 8: 70, 10: 60, 12: 45, 15: 40,
    20: 30, 25: 25, 50: 14, 100: 8, 250: 3, 500: 1.2, 1000: 0.4, 2500: 0.1,
}
TRICK_WEIGHTS = {"chimneyDrop": 50, "giftWrap": 25, "snowplow": 25}
SPAWN_COUNT = {1: 60, 2: 30, 3: 10}


def krampus(base_prob=0.08, free_prob=0.25, sack_base=0.0, sack_free=0.0, free_spawn=None):
    return {
        "basegame": {"prob": base_prob, "tricks": TRICK_WEIGHTS, "spawn_count": SPAWN_COUNT, "sack_prob": sack_base},
        "freegame": {
            "prob": free_prob,
            "tricks": TRICK_WEIGHTS,
            "spawn_count": free_spawn or SPAWN_COUNT,
            "sack_prob": sack_free,
        },
    }


def cond(**kwargs):
    """Default conditions; keyword args override."""
    c = {
        "reel_weights": {"basegame": {"BR0": 1}, "freegame": {"FR0": 1}},
        "mult_values": {"basegame": BASE_MULTS, "freegame": FREE_MULTS},
        "krampus": krampus(),
        "mult_min": 0,
        "no_bonus": False,
        "require_win": False,
        "force_wincap": False,
        "force_freegame": False,
    }
    c.update(deepcopy(kwargs))
    return c


def wincap_dist(quota, cap, **kwargs):
    """Max-win books: Krampus drops the Golden Sack with high probability; repeat until max win."""
    return Distribution(
        criteria="wincap",
        quota=quota,
        win_criteria=cap,
        conditions=cond(force_wincap=True, **kwargs),
    )


def spin_mode_dists(cfg, freegame_quota, scatter_triggers, wincap_quota=0.001):
    """Base / hunt / present-drop style modes: a base spin that may trigger a bonus."""
    return [
        wincap_dist(
            wincap_quota,
            ROUND_WINCAP,
            krampus=krampus(base_prob=0.9, sack_base=1.0),
            scatter_triggers=scatter_triggers,
        ),
        Distribution(
            criteria="freegame",
            quota=freegame_quota,
            conditions=cond(force_freegame=True, scatter_triggers=scatter_triggers),
        ),
        Distribution(criteria="0", quota=0.4, win_criteria=0.0, conditions=cond()),
        Distribution(criteria="basegame", quota=max(0.6 - freegame_quota, 0.05), conditions=cond(require_win=True)),
    ]


def buy_dists(tier):
    """Direct bonus buy: forced trigger with exactly `tier` Presents."""
    trig = {tier: 1}
    return [
        wincap_dist(0.001, ROUND_WINCAP, force_freegame=True, scatter_triggers=trig,
                    krampus=krampus(sack_free=0.3)),
        Distribution(
            criteria="freegame",
            quota=0.999,
            conditions=cond(force_freegame=True, scatter_triggers=trig),
        ),
    ]


def duel_dists(tier):
    """Naughty vs Nice Duel: two bonus rounds of the same tier, winner takes both."""
    return [
        wincap_dist(0.001, DUEL_WINCAP, duel=True, bonus_tier=tier, krampus=krampus(sack_free=0.3)),
        Distribution(criteria="0", quota=0.45, win_criteria=0.0, conditions=cond(duel=True, bonus_tier=tier)),
        Distribution(
            criteria="freegame",
            quota=0.549,
            conditions=cond(duel=True, bonus_tier=tier, require_win=True),
        ),
    ]


def build_bet_modes(cfg):
    def mode(name, cost, dists, cap=ROUND_WINCAP, buy=False):
        return BetMode(
            name=name,
            cost=cost,
            rtp=cfg.rtp,
            max_win=cap,
            auto_close_disabled=False,
            is_feature=not buy,
            is_buybonus=buy,
            distributions=dists,
        )

    all_tiers = {3: 60, 4: 12, 5: 3, 6: 0.5}
    return [
        mode("base", 1.0, spin_mode_dists(cfg, 0.1, all_tiers)),
        mode("stocking", 2.0, spin_mode_dists(cfg, 0.2, all_tiers)),
        mode("big_stocking", 4.0, spin_mode_dists(cfg, 0.25, {4: 20, 5: 4, 6: 1})),
        mode("giant_stocking", 12.0, spin_mode_dists(cfg, 0.3, {5: 6, 6: 1})),
        mode("present_drop", 50.0, spin_mode_dists(cfg, 0.45, {3: 30, 4: 10, 5: 3, 6: 0.5})),
        # Star Spins: one base spin, no bonus, every Wreath >= 500x, Krampus drops more Wreaths.
        mode(
            "star_spins",
            500.0,
            [
                wincap_dist(0.002, ROUND_WINCAP, reel_weights={"basegame": {"BR1": 1}}, no_bonus=True,
                            mult_min=500, krampus=krampus(base_prob=0.9, sack_base=1.0)),
                Distribution(criteria="0", quota=0.2, win_criteria=0.0,
                             conditions=cond(reel_weights={"basegame": {"BR1": 1}}, no_bonus=True, mult_min=500,
                                             krampus=krampus(base_prob=0.5))),
                Distribution(criteria="basegame", quota=0.798,
                             conditions=cond(reel_weights={"basegame": {"BR1": 1}}, no_bonus=True, mult_min=500,
                                             require_win=True, krampus=krampus(base_prob=0.5))),
            ],
            buy=True,
        ),
        # Gold or Coal: max win (Golden Sack) or nothing.
        mode(
            "gold_or_coal",
            1000.0,
            [
                wincap_dist(0.05, ROUND_WINCAP, reel_weights={"basegame": {"BR1": 1}}, no_bonus=True,
                            krampus=krampus(base_prob=1.0, sack_base=1.0)),
                Distribution(criteria="0", quota=0.95, win_criteria=0.0,
                             conditions=cond(reel_weights={"basegame": {"BR1": 1}}, no_bonus=True)),
            ],
            buy=True,
        ),
        mode("silent_night", 150.0, buy_dists(3), buy=True),
        mode("silent_night_duel", 150.0, duel_dists(3), cap=DUEL_WINCAP, buy=True),
        mode("sleigh_ride", 400.0, buy_dists(4), buy=True),
        mode("sleigh_ride_duel", 400.0, duel_dists(4), cap=DUEL_WINCAP, buy=True),
        mode("krampusnacht", 1000.0, buy_dists(5), buy=True),
        mode("krampusnacht_duel", 1000.0, duel_dists(5), cap=DUEL_WINCAP, buy=True),
        mode(
            "secret_santa",
            520.0,
            [
                wincap_dist(0.001, ROUND_WINCAP, force_freegame=True, scatter_triggers={4: 6, 5: 3, 6: 1},
                            krampus=krampus(sack_free=0.3)),
                Distribution(criteria="freegame", quota=0.999,
                             conditions=cond(force_freegame=True, scatter_triggers={4: 6, 5: 3, 6: 1})),
            ],
            buy=True,
        ),
    ]
