"""Replay every book the way a frontend would and check game invariants.

Usage: env/bin/python games/naughty_or_nice/tools/validate_books.py <mode> [<mode> ...]

Checks per book:
  - event indices are 0..n-1; payoutMultiplier == finalWin amount
  - board replay (reveal -> krampusTrick -> tumbleBoard) is consistent with every winInfo:
    each winning position holds the winning symbol, cluster size matches the paytable entry
  - at most 1 Present per reel on every visible board; no Presents where banned
  - every Wreath is >= the minimum in force (Tree Ladder / Star Spins)
  - spin win == sum(tumble wins) * sum(wreaths), unless the Golden Sack paid
  - Golden Sack only pays when the spin has a win; at most one Sack on the grid
  - duel: payout == player + opponent if player >= opponent else 0
  - gold_or_coal pays 0 or 66,666x only
"""

import os
import sys
from collections import Counter

GAME = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, GAME)
sys.path.insert(0, os.path.dirname(os.path.dirname(GAME)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from game_config import GameConfig, LADDER, BONUS_TIERS, ROUND_WINCAP  # noqa: E402
from inspect_books import load  # noqa: E402

CFG = GameConfig()
PAY = CFG.paytable


class Side:
    def __init__(self):
        self.board = None  # list of reels, each [pad_top, r1..r5, pad_bottom] symbol dicts
        self.minimum = 0
        self.pending_minimum = None
        self.tumble_sum = 0
        self.sack_paid = False
        self.in_free = False


def names(col):
    return [s["name"] for s in col]


def check_board(book, side, mode, where, errors):
    for r, col in enumerate(side.board):
        visible = col[1:-1]
        n_s = sum(1 for s in visible if s["name"] == "S")
        if n_s > 1:
            errors.append(f"{where}: reel {r} has {n_s} presents")
        for s in visible:
            if s["name"] == "M" and s.get("multiplier", 0) < side.minimum:
                errors.append(f"{where}: wreath {s.get('multiplier')} below minimum {side.minimum}")
    n_x = sum(1 for col in side.board for s in col[1:-1] if s["name"] == "X")
    if n_x > 1:
        errors.append(f"{where}: {n_x} golden sacks")


def validate_book(mode, book):
    errors = []
    ev = book["events"]
    for i, e in enumerate(ev):
        if e["index"] != i:
            errors.append(f"index {i} != {e['index']}")
            break
    final = [e for e in ev if e["type"] == "finalWin"]
    if len(final) != 1 or final[0]["amount"] != book["payoutMultiplier"]:
        errors.append("finalWin mismatch")

    sides = {}
    duel = None
    star = mode == "star_spins"
    for e in ev:
        side = sides.setdefault(e.get("side", "main"), Side())
        t = e["type"]
        where = f"book {book['id']} ev {e['index']} ({t})"
        if t == "bonusStart":
            side.in_free = True
            side.minimum = e["minimum"]
            if LADDER[BONUS_TIERS[e["tier"]]["start_level"]] != e["minimum"]:
                errors.append(f"{where}: wrong start minimum")
        elif t == "ladderUpdate":
            side.pending_minimum = e["minimum"]
        elif t == "updateFreeSpin":
            if side.pending_minimum is not None:
                side.minimum = side.pending_minimum
                side.pending_minimum = None
        elif t == "reveal":
            side.board = [list(col) for col in e["board"]]
            side.tumble_sum = 0
            if star:
                side.minimum = 500
            check_board(book, side, mode, where, errors)
            if (star or mode == "gold_or_coal") and any(
                s["name"] == "S" for col in side.board for s in col
            ):
                errors.append(f"{where}: present in no-bonus mode")
        elif t == "krampusTrick":
            if e["trick"] == "chimneyDrop":
                for p, s in zip(e["positions"], e["symbols"]):
                    side.board[p["reel"]][p["row"]] = s
            elif e["trick"] == "giftWrap":
                for p in e["positions"]:
                    if side.board[p["reel"]][p["row"]]["name"] != e["from"]:
                        errors.append(f"{where}: giftWrap position not {e['from']}")
                    side.board[p["reel"]][p["row"]] = {"name": e["to"]}
                if sum(1 for col in side.board for s in col[1:-1] if s["name"] == e["to"]) < 8:
                    errors.append(f"{where}: giftWrap did not create a win")
            else:
                for pr in e["paddingReplaced"]:
                    side.board[pr["reel"]][0] = pr["symbol"]
                apply_tumble(side, e["positions"], e["newSymbols"], where, errors, expect=e["symbol"])
                for col in side.board:
                    if any(s["name"] == e["symbol"] for s in col[:-1]):
                        errors.append(f"{where}: plowed symbol still present")
                        break
            check_board(book, side, mode, where, errors)
        elif t == "winInfo":
            total = 0
            for w in e["wins"]:
                pos = w["positions"]
                for p in pos:
                    if side.board[p["reel"]][p["row"]]["name"] != w["symbol"]:
                        errors.append(f"{where}: board/win mismatch at {p}")
                        break
                visible_count = sum(1 for col in side.board for s in col[1:-1] if s["name"] == w["symbol"])
                if visible_count != len(pos):
                    errors.append(f"{where}: {w['symbol']} count {visible_count} != {len(pos)}")
                if round(PAY[(len(pos), w["symbol"])] * 100) != w["win"]:
                    errors.append(f"{where}: pay mismatch {w['symbol']}x{len(pos)}")
                total += w["win"]
            if total != e["totalWin"]:
                errors.append(f"{where}: totalWin mismatch")
            side.tumble_sum += total
            side.last_wins = e["wins"]
        elif t == "tumbleBoard":
            apply_tumble(side, e["explodingSymbols"], e["newSymbols"], where, errors)
            check_board(book, side, mode, where, errors)
        elif t == "goldenSack":
            side.sack_paid = True
            if side.tumble_sum <= 0:
                errors.append(f"{where}: sack paid without a win")
            p = e["position"]
            if side.board[p["reel"]][p["row"]]["name"] != "X":
                errors.append(f"{where}: no sack at position")
        elif t == "boardMultiplierInfo":
            mult = sum(p["multiplier"] for p in e["multInfo"]["positions"])
            for p in e["multInfo"]["positions"]:
                if side.board[p["reel"]][p["row"]]["name"] != "M":
                    errors.append(f"{where}: multiplier position not a wreath")
            if mult != e["winInfo"]["boardMult"]:
                errors.append(f"{where}: boardMult mismatch")
            if abs(side.tumble_sum * mult - e["winInfo"]["totalWin"]) > 1 and e["winInfo"]["totalWin"] < ROUND_WINCAP * 100:
                errors.append(f"{where}: wreath total mismatch {side.tumble_sum}*{mult} != {e['winInfo']['totalWin']}")
            side.tumble_sum = e["winInfo"]["totalWin"]
        elif t == "setWin":
            if not side.sack_paid and abs(e["amount"] - side.tumble_sum) > 1 and e["amount"] < ROUND_WINCAP * 100:
                errors.append(f"{where}: setWin {e['amount']} != tumbles {side.tumble_sum}")
            side.sack_paid = False
        elif t == "duelResult":
            duel = e

    if duel is not None:
        p, o = duel["playerWin"], duel["opponentWin"]
        expect = p + o if p >= o else 0
        if duel["playerWins"] != (p >= o) or abs(duel["amount"] - expect) > 1:
            errors.append("duel result inconsistent")
        if abs(book["payoutMultiplier"] - duel["amount"]) > 1:
            errors.append("duel payout mismatch")
    if mode == "gold_or_coal" and book["payoutMultiplier"] not in (0, int(ROUND_WINCAP * 100)):
        errors.append(f"gold_or_coal paid {book['payoutMultiplier']}")
    return errors


def apply_tumble(side, removed, new_symbols, where, errors, expect=None):
    by_reel = {}
    for p in removed:
        by_reel.setdefault(p["reel"], set()).add(p["row"])
        if expect is not None and side.board[p["reel"]][p["row"]]["name"] != expect:
            errors.append(f"{where}: removed position not {expect}")
    for reel, rows in by_reel.items():
        col = side.board[reel]
        kept = [s for i, s in enumerate(col[1:-1], start=1) if i not in rows]
        new = new_symbols[reel]
        n = len(rows)
        if len(new) == n:  # old padding fell in
            visible = new[1:] + [col[0]] + kept
        else:
            errors.append(f"{where}: reel {reel} new symbols {len(new)} for {n} removed")
            return
        side.board[reel] = [new[0]] + visible + [col[-1]]
        if len(visible) != 5:
            errors.append(f"{where}: reel {reel} length {len(visible)}")


def main():
    for mode in sys.argv[1:]:
        books = load(mode)
        bad = 0
        sample = []
        kinds = Counter()
        for b in books:
            errs = validate_book(mode, b)
            if errs:
                bad += 1
                for err in errs:
                    kinds[err.split(":")[-1].split(" at ")[0].strip()[:60]] += 1
                if len(sample) < 5:
                    sample.extend(errs[:2])
        status = "OK" if bad == 0 else "FAIL"
        print(f"{status} {mode}: {len(books)} books, {bad} with errors")
        for s in sample:
            print("   ", s)
        for k, v in kinds.most_common(8):
            print(f"    [{v}] {k}")


if __name__ == "__main__":
    main()
