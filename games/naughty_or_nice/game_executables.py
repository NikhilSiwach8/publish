"""Naughty or Nice: game mechanics.

- Snowfall tumbles with symbol bans (Snowplow, max 1 Present per reel, no Presents when banned).
- Krampus' Tricks (Chimney Drop, Gift Wrap, Snowplow) before every win evaluation.
- Golden Sack: max win as soon as the spin has a win.
- Wreaths: summed and applied to the spin win at the end of the tumble sequence.
- Tree Ladder: Presents collected per free spin raise the minimum Wreath value.
"""

import random
from copy import copy

from game_calculations import GameCalculations
from game_config import (
    LADDER,
    LADDER_MAX_LEVEL,
    PRESENTS_PER_LEVEL,
    SPINS_PER_LEVEL,
    BONUS_TIERS,
    LOW_SYMBOLS,
    HIGH_SYMBOLS,
)
from game_events import (
    send_mult_info_event,
    krampus_chimney_drop_event,
    krampus_gift_wrap_event,
    krampus_snowplow_event,
    golden_sack_event,
    bonus_start_event,
    ladder_update_event,
)
from src.calculations.scatter import Scatter
from src.calculations.statistics import get_random_outcome
from src.events.events import (
    reveal_event,
    set_win_event,
    set_total_event,
    update_freespin_event,
)

# Gift Wrap prefers the cheaper high symbols.
GIFT_WRAP_TARGET_WEIGHTS = {"H4": 4, "H3": 3, "H2": 2, "H1": 1}


class GameExecutables(GameCalculations):
    """Game-specific actions."""

    # ------------------------------------------------------------------
    # Mode / state helpers
    # ------------------------------------------------------------------

    def conditions(self) -> dict:
        return self.get_current_distribution_conditions()

    def current_mult_minimum(self) -> int:
        if self.gametype == self.config.freegame_type:
            return LADDER[self.ladder_level]
        return self.conditions().get("mult_min", 0)

    def presents_banned(self) -> bool:
        """Presents cannot land: no-bonus modes, forced trigger spins (fixed tier) and a lit star."""
        cond = self.conditions()
        if cond.get("no_bonus"):
            return True
        if self.gametype == self.config.basegame_type:
            return bool(cond.get("force_freegame"))
        return self.ladder_level >= LADDER_MAX_LEVEL

    def is_banned(self, name: str, reel_has_present: bool) -> bool:
        if name in self.banned:
            return True
        if name == "S" and (reel_has_present or self.presents_banned()):
            return True
        return False

    # ------------------------------------------------------------------
    # Board drawing and tumbling
    # ------------------------------------------------------------------

    def draw_board(self, emit_event: bool = True, trigger_symbol: str = "scatter") -> None:
        self.banned = set()
        super().draw_board(emit_event=False, trigger_symbol=trigger_symbol)
        self.draw_pos = [
            (self.reel_positions[r] - 1) % len(self.reelstrip[r]) for r in range(self.config.num_reels)
        ]
        # A lit star (or a no-bonus mode) means Presents cannot appear on a fresh free-spin board.
        if self.gametype == self.config.freegame_type and self.presents_banned():
            self._replace_presents_on_board()
        # Never leave a banned symbol waiting in the padding row (e.g. a Present above a forced trigger board).
        self.refresh_top_padding()
        if emit_event:
            reveal_event(self)

    def _random_paying_from_strip(self, reel: int) -> str:
        strip = self.reelstrip[reel]
        while True:
            name = strip[random.randrange(len(strip))]
            if name not in ("S", "M") and name not in self.banned:
                return name

    def _replace_presents_on_board(self) -> None:
        for reel, column in enumerate(self.board):
            for row, sym in enumerate(column):
                if sym.name == "S":
                    column[row] = self.create_symbol(self._random_paying_from_strip(reel))
            if self.config.include_padding and self.top_symbols[reel].name == "S":
                self.top_symbols[reel] = self.create_symbol(self._random_paying_from_strip(reel))
        self.get_special_symbols_on_board()

    def _draw_next(self, reel: int, reel_has_present: bool) -> str:
        """Move one step up the strip, skipping banned symbols."""
        strip = self.reelstrip[reel]
        for _ in range(len(strip)):
            self.draw_pos[reel] = (self.draw_pos[reel] - 1) % len(strip)
            name = strip[self.draw_pos[reel]]
            if not self.is_banned(name, reel_has_present):
                return name
        raise RuntimeError("no allowed symbol on reel strip")

    def refresh_top_padding(self) -> list:
        """Replace banned symbols waiting above the reels. Returns [(reel, new symbol)] so it can be emitted."""
        replaced = []
        if not self.config.include_padding:
            return replaced
        for reel in range(self.config.num_reels):
            has_present = self.reel_has(reel, "S")
            if self.is_banned(self.top_symbols[reel].name, has_present):
                self.top_symbols[reel] = self.create_symbol(self._draw_next(reel, has_present))
                replaced.append((reel, self.top_symbols[reel]))
        return replaced

    def tumble_board(self) -> None:
        """Remove exploding symbols; survivors drop, new symbols fall from the strip (bans respected)."""
        self.board_before_tumble = copy(self.board)
        self.new_symbols_from_tumble = [[] for _ in range(self.config.num_reels)]
        new_board = []
        for reel, column in enumerate(self.board):
            kept = [s for s in column if not s.explode]
            n_explode = len(column) - len(kept)
            has_present = any(s.name == "S" for s in kept)
            falling = []
            for i in range(n_explode):
                top = self.top_symbols[reel] if self.config.include_padding else None
                if i == 0 and top is not None and not self.is_banned(top.name, has_present):
                    sym = top  # already visible in the padding row
                else:
                    sym = self.create_symbol(self._draw_next(reel, has_present))
                    self.new_symbols_from_tumble[reel].insert(0, sym)
                has_present = has_present or sym.name == "S"
                falling.append(sym)
            new_column = falling[::-1] + kept
            assert len(new_column) == self.config.num_rows[reel]
            new_board.append(new_column)
            if self.config.include_padding and n_explode > 0:
                self.top_symbols[reel] = self.create_symbol(self._draw_next(reel, has_present))
                self.new_symbols_from_tumble[reel].insert(0, self.top_symbols[reel])
            self.reel_positions[reel] = (self.draw_pos[reel] + 1) % len(self.reelstrip[reel])
        self.board = new_board
        self.get_special_symbols_on_board()

    # ------------------------------------------------------------------
    # Krampus' Tricks
    # ------------------------------------------------------------------

    def krampus_step(self) -> None:
        kc = self.conditions()["krampus"][self.gametype]
        if random.random() >= kc["prob"]:
            return
        counts = self.paying_counts()
        winners = self.winning_symbols()

        drop_spots = [
            (r, w)
            for r, column in enumerate(self.board)
            for w, sym in enumerate(column)
            if sym.defn.is_paying and sym.name not in winners
        ]
        wrap_options = [
            (lo, hi)
            for lo in LOW_SYMBOLS
            if counts.get(lo, 0) > 0
            for hi in HIGH_SYMBOLS
            if counts.get(lo, 0) + counts.get(hi, 0) >= 8
        ]
        plow_options = [lo for lo in LOW_SYMBOLS if counts.get(lo, 0) > 0]

        feasible = {}
        for trick, weight in kc["tricks"].items():
            if trick == "chimneyDrop" and drop_spots:
                feasible[trick] = weight
            elif trick == "giftWrap" and wrap_options:
                feasible[trick] = weight
            elif trick == "snowplow" and plow_options:
                feasible[trick] = weight
        if not feasible:
            return
        trick = get_random_outcome(feasible)
        if trick == "chimneyDrop":
            self.chimney_drop(drop_spots, kc)
        elif trick == "giftWrap":
            self.gift_wrap(wrap_options)
        else:
            self.snowplow(plow_options)

    def chimney_drop(self, spots: list, kc: dict) -> None:
        n = min(get_random_outcome(kc["spawn_count"]), len(spots))
        chosen = random.sample(spots, n)
        placed = []
        for reel, row in chosen:
            self.board[reel][row] = self.create_symbol("M")
            placed.append((reel, row))
        remaining = [p for p in spots if p not in chosen]
        if remaining and self.find_symbol("X") is None and random.random() < kc["sack_prob"]:
            reel, row = random.choice(remaining)
            self.board[reel][row] = self.create_symbol("X")
            placed.append((reel, row))
            self.record({"goldenSackDrop": 1, "gametype": self.gametype})
        self.get_special_symbols_on_board()
        krampus_chimney_drop_event(self, placed)

    def gift_wrap(self, options: list) -> None:
        weights = [GIFT_WRAP_TARGET_WEIGHTS[hi] for _, hi in options]
        lo, hi = random.choices(options, weights)[0]
        positions = self.positions_of(lo)
        for reel, row in positions:
            self.board[reel][row] = self.create_symbol(hi)
        krampus_gift_wrap_event(self, lo, hi, positions)

    def snowplow(self, options: list) -> None:
        lo = random.choice(options)
        positions = self.positions_of(lo)
        for reel, row in positions:
            self.board[reel][row].explode = True
        self.banned.add(lo)
        padding = self.refresh_top_padding()
        self.tumble_board()
        krampus_snowplow_event(self, lo, positions, padding)

    # ------------------------------------------------------------------
    # Wins
    # ------------------------------------------------------------------

    def round_cap(self) -> float:
        return self.config.wincap

    def evaluate_wins(self) -> None:
        self.win_data = Scatter.get_scatterpay_wins(self.config, self.board)
        Scatter.record_scatter_wins(self)
        self.win_manager.tumble_win = self.win_data["totalWin"]
        self.win_manager.update_spinwin(self.win_data["totalWin"])
        self.emit_tumble_win_events()
        self.check_golden_sack()

    def check_golden_sack(self) -> None:
        if self.wincap_triggered or self.win_manager.spin_win <= 0:
            return
        pos = self.find_symbol("X")
        if pos is None:
            return
        amount = self.round_cap() - self.win_manager.running_bet_win
        if amount > 0:
            self.win_manager.update_spinwin(amount)
        golden_sack_event(self, pos, self.round_cap())
        self.record({"goldenSack": 1, "gametype": self.gametype})
        self.evaluate_wincap()

    def apply_wreaths(self) -> None:
        if self.wincap_triggered or self.win_manager.spin_win <= 0:
            return
        board_mult, info = self.get_board_multipliers()
        if board_mult <= 0:
            return
        base_win = self.win_manager.spin_win
        self.win_manager.set_spin_win(base_win * board_mult)
        send_mult_info_event(self, board_mult, info, base_win, self.win_manager.spin_win)
        self.evaluate_wincap()

    def play_tumble_sequence(self) -> None:
        """Krampus -> evaluate -> tumble ... until no win; then Wreaths; then spin-end events."""
        self.krampus_step()
        self.evaluate_wins()
        while self.win_data["totalWin"] > 0 and not self.wincap_triggered:
            self.tumble_game_board()
            self.krampus_step()
            self.evaluate_wins()
        self.apply_wreaths()
        if self.win_manager.spin_win > 0:
            set_win_event(self)
        set_total_event(self)
        self.banned = set()
        self.win_manager.update_gametype_wins(self.gametype)

    # ------------------------------------------------------------------
    # Free spins and the Tree Ladder
    # ------------------------------------------------------------------

    def bonus_tier_for_trigger(self) -> int:
        tier = self.conditions().get("bonus_tier")
        if tier is None:
            tier = min(self.count_special_symbols("scatter"), 6)
        return tier

    def start_bonus(self, tier: int) -> None:
        self.bonus_tier = tier
        self.ladder_level = BONUS_TIERS[tier]["start_level"]
        self.ladder_meter = 0
        bonus_start_event(
            self, tier, BONUS_TIERS[tier]["name"], self.ladder_level, LADDER[self.ladder_level]
        )

    def collect_presents(self) -> None:
        collected = self.count_special_symbols("scatter")
        if collected == 0 or self.ladder_level >= LADDER_MAX_LEVEL:
            return
        self.ladder_meter += collected
        extra = 0
        while self.ladder_meter >= PRESENTS_PER_LEVEL and self.ladder_level < LADDER_MAX_LEVEL:
            self.ladder_meter -= PRESENTS_PER_LEVEL
            self.ladder_level += 1
            extra += SPINS_PER_LEVEL
        maxed = self.ladder_level >= LADDER_MAX_LEVEL
        if maxed:
            self.ladder_meter = 0
        self.tot_fs += extra
        if extra:
            self.record({"ladderLevel": self.ladder_level, "tier": self.bonus_tier})
        ladder_update_event(
            self, collected, self.ladder_meter, self.ladder_level, LADDER[self.ladder_level], extra, maxed
        )

    def update_freespin(self) -> None:
        self.fs += 1
        update_freespin_event(self)
        self.win_manager.reset_spin_win()
        self.win_data = {"totalWin": 0, "wins": []}

    def play_bonus_round(self, tier: int) -> None:
        self.reset_fs_spin()
        self.start_bonus(tier)
        while self.fs < self.tot_fs and not self.wincap_triggered:
            self.update_freespin()
            self.draw_board()
            self.play_tumble_sequence()
            self.collect_presents()
        self.end_freespin()
