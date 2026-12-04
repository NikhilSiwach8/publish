"""Naughty or Nice: overrides of the SDK's universal state functions."""

from game_executables import GameExecutables
from game_config import LADDER, ROUND_WINCAP
from src.calculations.statistics import get_random_outcome


class GameStateOverride(GameExecutables):
    """Extend universal state.py behaviour for this game."""

    def reset_book(self):
        super().reset_book()
        self.config.wincap = ROUND_WINCAP
        self.banned = set()
        self.ladder_level = 0
        self.ladder_meter = 0
        self.bonus_tier = None
        self.draw_pos = [0] * self.config.num_reels

    def reset_fs_spin(self):
        super().reset_fs_spin()
        self.ladder_level = 0
        self.ladder_meter = 0

    def assign_special_sym_function(self):
        self.special_symbol_functions = {"M": [self.assign_mult_property]}

    def assign_mult_property(self, symbol):
        """Wreath value from the mode's weights, never below the current minimum."""
        values = self.get_current_distribution_conditions()["mult_values"][self.gametype]
        minimum = self.current_mult_minimum() if hasattr(self, "ladder_level") else 0
        allowed = {v: w for v, w in values.items() if v >= minimum} if minimum else values
        if not allowed:
            allowed = {max(values): 1}
        symbol.assign_attribute({"multiplier": get_random_outcome(allowed)})

    def check_repeat(self) -> None:
        super().check_repeat()
        if not self.repeat and self.get_current_distribution_conditions().get("require_win") and self.final_win <= 0:
            self.repeat = True
