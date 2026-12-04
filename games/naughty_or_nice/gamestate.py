"""Naughty or Nice: spin flow for base/feature spins, bonus buys and the Naughty vs Nice Duel."""

from game_override import GameStateOverride
from game_config import ROUND_WINCAP, DUEL_WINCAP, BONUS_TIERS, BONUS_SPINS
from game_events import duel_start_event, duel_result_event


class GameState(GameStateOverride):
    """Gamestate for a single round (one book)."""

    def run_spin(self, sim: int, simulation_seed=None):
        self.reset_seed(sim)
        self.repeat = True
        while self.repeat:
            self.reset_book()
            if self.get_current_distribution_conditions().get("duel"):
                self.run_duel()
            else:
                self.run_base_round()
            self.evaluate_finalwin()
            self.check_repeat()
        self.imprint_wins()

    def run_base_round(self):
        self.draw_board()
        self.play_tumble_sequence()
        if (
            not self.wincap_triggered
            and not self.get_current_distribution_conditions().get("no_bonus")
            and self.check_fs_condition()
            and self.check_freespin_entry()
        ):
            self.run_freespin_from_base()

    def run_freespin(self):
        """Called by the SDK's run_freespin_from_base after the trigger event."""
        self.play_bonus_round(self.bonus_tier_for_trigger())

    # ------------------------------------------------------------------
    # Naughty vs Nice Duel
    # ------------------------------------------------------------------

    def run_duel(self):
        tier = self.get_current_distribution_conditions()["bonus_tier"]
        duel_start_event(self, tier, BONUS_TIERS[tier]["name"])

        round_wins = []
        round_events = []
        for side in ("player", "opponent"):
            self.win_manager.reset_end_round_wins()
            self.wincap_triggered = False
            self.tot_fs = BONUS_SPINS
            start = len(self.book.events)
            self.play_bonus_round(tier)
            # Compare in cents, as paid: equal-to-the-cent totals are a tie (and ties go to the player).
            round_wins.append(round(min(self.win_manager.freegame_wins, ROUND_WINCAP), 2))
            events = self.book.events[start:]
            del self.book.events[start:]
            for e in events:
                e["side"] = side
            round_events.append(events)

        self.book.events.extend(interleave_rounds(*round_events))
        for i, e in enumerate(self.book.events):
            e["index"] = i

        player, opponent = round_wins
        player_wins = player >= opponent  # tiebreaker goes to the player
        total = round(player + opponent, 2) if player_wins else 0.0

        self.win_manager.reset_end_round_wins()
        self.win_manager.freegame_wins = total
        self.win_manager.running_bet_win = total
        self.wincap_triggered = total >= DUEL_WINCAP
        self.record({"duelWin": int(player_wins), "tier": tier})
        duel_result_event(self, player, opponent, player_wins, total)
        self.config.wincap = DUEL_WINCAP  # final payout may combine two capped rounds


def interleave_rounds(a: list, b: list) -> list:
    """Alternate the two rounds spin by spin (chunks start at each updateFreeSpin)."""

    def chunks(events):
        out = [[]]
        for e in events:
            if e["type"] == "updateFreeSpin":
                out.append([])
            out[-1].append(e)
        return out

    ca, cb = chunks(a), chunks(b)
    merged = []
    for i in range(max(len(ca), len(cb))):
        if i < len(ca):
            merged.extend(ca[i])
        if i < len(cb):
            merged.extend(cb[i])
    return merged
