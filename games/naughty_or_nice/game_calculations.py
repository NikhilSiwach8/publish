"""Naughty or Nice: board queries."""

from collections import Counter
from src.executables.executables import Executables


class GameCalculations(Executables):
    """Read-only helpers over self.board."""

    def get_board_multipliers(self):
        """Sum of all Wreath values on the grid (0 if none) and their positions."""
        total = 0
        info = []
        for reel, column in enumerate(self.board):
            for row, sym in enumerate(column):
                if sym.name == "M":
                    total += sym.multiplier
                    info.append({"reel": reel, "row": row, "value": sym.multiplier})
        return total, info

    def paying_counts(self) -> Counter:
        return Counter(sym.name for column in self.board for sym in column if sym.defn.is_paying)

    def winning_symbols(self) -> set:
        """Paying symbols that currently form a win (8+ anywhere)."""
        return {name for name, n in self.paying_counts().items() if (n, name) in self.config.paytable}

    def positions_of(self, name: str) -> list:
        return [(r, w) for r, column in enumerate(self.board) for w, sym in enumerate(column) if sym.name == name]

    def find_symbol(self, name: str):
        pos = self.positions_of(name)
        return pos[0] if pos else None

    def reel_has(self, reel: int, name: str) -> bool:
        return any(sym.name == name for sym in self.board[reel])
