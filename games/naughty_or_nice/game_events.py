"""Naughty or Nice: game-specific book events.

All board positions are emitted with padded rows (row + 1), matching the SDK's
reveal/winInfo/tumbleBoard events when include_padding is True.
"""

from src.events.events import json_ready_sym

BOARD_MULT_INFO = "boardMultiplierInfo"
KRAMPUS_TRICK = "krampusTrick"
GOLDEN_SACK = "goldenSack"
BONUS_START = "bonusStart"
LADDER_UPDATE = "ladderUpdate"
DUEL_START = "duelStart"
DUEL_RESULT = "duelResult"


def _pad(gamestate, reel, row):
    return {"reel": reel, "row": row + (1 if gamestate.config.include_padding else 0)}


def _sym(gamestate, symbol):
    return json_ready_sym(symbol, list(gamestate.config.special_symbols.keys()))


def _add(gamestate, event):
    event = {"index": len(gamestate.book.events), **event}
    gamestate.book.add_event(event)


def send_mult_info_event(gamestate, board_mult, mult_info, base_win, updated_win):
    cap = gamestate.config.wincap
    _add(
        gamestate,
        {
            "type": BOARD_MULT_INFO,
            "multInfo": {
                "positions": [
                    {**_pad(gamestate, m["reel"], m["row"]), "multiplier": m["value"]} for m in mult_info
                ]
            },
            "winInfo": {
                "tumbleWin": int(round(min(base_win, cap) * 100)),
                "boardMult": board_mult,
                "totalWin": int(round(min(updated_win, cap) * 100)),
            },
        },
    )


def krampus_chimney_drop_event(gamestate, placed):
    """placed: list of (reel, row) that received a Wreath or the Golden Sack."""
    _add(
        gamestate,
        {
            "type": KRAMPUS_TRICK,
            "trick": "chimneyDrop",
            "positions": [_pad(gamestate, r, w) for r, w in placed],
            "symbols": [_sym(gamestate, gamestate.board[r][w]) for r, w in placed],
        },
    )


def krampus_gift_wrap_event(gamestate, from_sym, to_sym, positions):
    _add(
        gamestate,
        {
            "type": KRAMPUS_TRICK,
            "trick": "giftWrap",
            "from": from_sym,
            "to": to_sym,
            "positions": [_pad(gamestate, r, w) for r, w in positions],
        },
    )


def krampus_snowplow_event(gamestate, symbol, positions, padding_replaced):
    """Apply order for the client: 1) swap paddingReplaced into the top padding row,
    2) remove `positions`, 3) drop newSymbols exactly like a tumbleBoard event."""
    new_symbols = [[_sym(gamestate, s) for s in reel] for reel in gamestate.new_symbols_from_tumble]
    _add(
        gamestate,
        {
            "type": KRAMPUS_TRICK,
            "trick": "snowplow",
            "symbol": symbol,
            "positions": [_pad(gamestate, r, w) for r, w in positions],
            "paddingReplaced": [{"reel": r, "symbol": _sym(gamestate, s)} for r, s in padding_replaced],
            "newSymbols": new_symbols,
        },
    )


def golden_sack_event(gamestate, position, amount):
    _add(
        gamestate,
        {
            "type": GOLDEN_SACK,
            "position": _pad(gamestate, *position),
            "amount": int(round(amount * 100)),
        },
    )


def bonus_start_event(gamestate, tier, name, level, minimum):
    _add(gamestate, {"type": BONUS_START, "tier": tier, "name": name, "level": level, "minimum": minimum})


def ladder_update_event(gamestate, collected, meter, level, minimum, extra_spins, maxed):
    _add(
        gamestate,
        {
            "type": LADDER_UPDATE,
            "collected": collected,
            "meter": meter,
            "level": level,
            "minimum": minimum,
            "extraSpins": extra_spins,
            "maxed": maxed,
        },
    )


def duel_start_event(gamestate, tier, name):
    _add(gamestate, {"type": DUEL_START, "tier": tier, "name": name})


def duel_result_event(gamestate, player_win, opponent_win, player_wins, amount):
    _add(
        gamestate,
        {
            "type": DUEL_RESULT,
            "playerWin": int(round(player_win * 100)),
            "opponentWin": int(round(opponent_win * 100)),
            "playerWins": player_wins,
            "amount": int(round(amount * 100)),
        },
    )
