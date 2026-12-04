# Naughty or Nice — Game Design

Christmas-themed 6×5 pay-anywhere tumble slot for Stake Engine.
Krampus has broken into Santa's workshop on Christmas Eve.

## Grid and wins

- 6 reels × 5 rows.
- 8 or more matching symbols anywhere on the grid pay (scatter pays). No wilds.
- **Snowfall (tumbles):** winning symbols are removed, everything above drops down, new symbols fall in from the top. Repeats while there are wins.
- Presents (scatter), Wreaths (multipliers) and the Golden Sack are never removed by tumbles; they drop down and stay until the tumbles end.
- Max win: **66,666×** the bet in every mode except the Naughty vs Nice Duel, where it is **133,332×**.

## Symbols

| ID | Symbol | 8–9 | 10–11 | 12–13 | 14–15 | 16–17 | 18–19 | 20–30 |
|----|--------|-----|-------|-------|-------|-------|-------|-------|
| H1 | Golden Reindeer | 5.00 | 7.00 | 10.00 | 14.00 | 18.00 | 23.00 | 30.00 |
| H2 | Snow Globe | 2.50 | 3.50 | 5.00 | 7.00 | 9.00 | 12.00 | 15.00 |
| H3 | Gingerbread Man | 1.50 | 2.00 | 3.00 | 4.00 | 5.50 | 7.00 | 9.00 |
| H4 | Candy Cane | 1.00 | 1.50 | 2.00 | 3.00 | 4.00 | 5.50 | 7.00 |
| L1 | Red Bauble | 0.50 | 0.80 | 1.20 | 1.70 | 2.40 | 3.20 | 4.50 |
| L2 | Gold Bauble | 0.40 | 0.60 | 0.90 | 1.30 | 1.80 | 2.50 | 3.50 |
| L3 | Silver Bauble | 0.30 | 0.50 | 0.70 | 1.00 | 1.40 | 2.00 | 2.50 |
| L4 | Green Bauble | 0.20 | 0.30 | 0.50 | 0.70 | 1.00 | 1.40 | 2.00 |
| L5 | Blue Bauble | 0.10 | 0.20 | 0.30 | 0.50 | 0.70 | 1.00 | 1.50 |

Pays are multiples of the bet.

### Special symbols

- **S — Wrapped Present (scatter).** Lands in base and bonus games, at most 1 per reel. Not removed by tumbles.
- **M — Wreath multiplier.** Values: 2, 3, 4, 5, 6, 8, 10, 12, 15, 20, 25, 50, 100, 250, 500, 1,000, 2,500×. Not removed by tumbles. When a tumble sequence ends with a win, the values of all Wreaths on the grid are **added together** and applied to the total win of that spin.
- **X — Santa's Golden Sack.** Only added by Krampus' Chimney Drop. If it is on the grid and the spin has a win, the maximum win is awarded immediately and the round ends. Only one can be on the grid at a time.

## Krampus' Tricks

After the symbols land, and after every tumble, Krampus may activate one trick at random before wins are evaluated. Only one trick activates at a time.

- **Chimney Drop:** 1–3 Wreaths replace paying symbols that are not part of a win. It can also add the Golden Sack if none is on the grid.
- **Gift Wrap:** every copy of one bauble is wrapped into the same high symbol, always creating a win of at least 8.
- **Snowplow:** every copy of one bauble is cleared from the grid. New symbols fall into the gaps, and the cleared bauble cannot land again until the tumbles end.

## The Tree Ladder (bonus games)

A meter shaped like a Christmas tree collects Presents and sets a minimum Wreath value. Wreaths below the minimum cannot land or be dropped by Krampus. The minimum does not guarantee that a Wreath lands.

- Every 3 Presents collected moves the minimum one level up the tree and awards **+2 free spins**.
- Presents are collected when the tumbles end, so a new minimum applies from the next free spin. Leftover Presents stay in the meter.
- Levels: (none) → 10× → 25× → 50× → 100× → 250× → **500× (the star)**.
- The minimum never goes down. Once the star is lit (500×), the meter stops and no more Presents land.
- Wreath multipliers do not carry over between free spins; only the ladder level does.

## Bonus games (10 free spins each)

| Presents | Bonus | Ladder starts at |
|---|---|---|
| 3 | Silent Night | no minimum |
| 4 | Sleigh Ride | 10× |
| 5 | Krampusnacht | 25× |
| 6 | Christmas Miracle (secret) | 100× — only via 6 Presents or Secret Santa |

## Feature buy (all modes 96.01% RTP)

| Mode ID | Name | Cost | What it does |
|---|---|---|---|
| `base` | Base spin | 1× | Normal play |
| `stocking` | Stocking Stuffer | 2× | Higher chance of triggering a bonus |
| `big_stocking` | Big Stocking | 4× | Bonus chance boosted; only 4+ Present bonuses |
| `giant_stocking` | Giant Stocking | 12× | Bonus chance boosted; only 5+ Present bonuses |
| `present_drop` | Present Drop | 50× | A spin loaded with Presents; large bonus chance |
| `star_spins` | Star Spins | 500× | A single spin where every Wreath is 500× or more; no bonus |
| `gold_or_coal` | Gold or Coal | 1000× | Pays the full 66,666× (gold) or nothing (coal) |
| `silent_night` | Silent Night | 150× | Instantly trigger Silent Night |
| `silent_night_duel` | Silent Night — Naughty vs Nice Duel | 150× | Silent Night as a duel |
| `sleigh_ride` | Sleigh Ride | 400× | Instantly trigger Sleigh Ride |
| `sleigh_ride_duel` | Sleigh Ride — Naughty vs Nice Duel | 400× | Sleigh Ride as a duel |
| `krampusnacht` | Krampusnacht | 1000× | Instantly trigger Krampusnacht |
| `krampusnacht_duel` | Krampusnacht — Naughty vs Nice Duel | 1000× | Krampusnacht as a duel |
| `secret_santa` | Secret Santa | 520× | A random bonus: Sleigh Ride, Krampusnacht or Christmas Miracle |

### Naughty vs Nice Duel

1. Buy the duel version of a bonus.
2. Pick Santa's Sleigh (Nice) or Krampus' Sack (Naughty). The opponent gets the other.
3. Both sides play their own bonus round, alternating spins.
4. If your total is higher, you win the combined total of both rounds. If the opponent's is higher, you get nothing.
5. Tiebreaker: a tie goes to you.

The result is decided by the server when the bet is placed; the side choice is presentation only.

## Book events (frontend contract)

Standard SDK events: `reveal`, `winInfo`, `tumbleBoard`, `updateTumbleWin`, `setWin`, `setTotalWin`, `wincap`, `freeSpinTrigger`, `updateFreeSpin`, `freeSpinEnd`, `finalWin`.

Game events (positions use padded rows, i.e. row + 1):

| Event | Fields | When |
|---|---|---|
| `krampusTrick` | `trick` (`chimneyDrop` / `giftWrap` / `snowplow`), `positions`, plus `from`/`to` (giftWrap), `symbol` + `newSymbols` (snowplow), `symbols` (chimneyDrop) | Before a win evaluation |
| `boardMultiplierInfo` | `multInfo.positions`, `winInfo.tumbleWin`, `boardMult`, `totalWin` | End of a winning tumble sequence with Wreaths on the grid |
| `goldenSack` | `position`, `amount` | Golden Sack pays the max win |
| `bonusStart` | `tier`, `name`, `level`, `minimum` | Start of a bonus round |
| `ladderUpdate` | `collected`, `meter`, `level`, `minimum`, `extraSpins`, `maxed` | End of each free spin that collected Presents |
| `duelStart` | `tier`, `name` | Start of a duel |
| `duelResult` | `playerWin`, `opponentWin`, `playerWins`, `amount` | End of a duel |

In duel books every event inside a round carries `side`: `"player"` or `"opponent"`. Rounds are interleaved spin by spin.

## Development

Setup (clones Stake's math-sdk into `math-sdk/` and links this game into it):

```bash
scripts/setup_math_sdk.sh
```

All commands below run from `math-sdk/`.

| Task | Command |
|---|---|
| Regenerate reel strips | `env/bin/python games/naughty_or_nice/reels/generate_reels.py` |
| Simulate all modes | `env/bin/python games/naughty_or_nice/run.py --sims 100000` |
| Optimise to 96.01% | `env/bin/python games/naughty_or_nice/run.py --no-sims --optimize` |
| Format / RGS checks | `env/bin/python games/naughty_or_nice/run.py --no-sims --checks` |
| Replay-validate books | `env/bin/python games/naughty_or_nice/tools/validate_books.py base silent_night_duel ...` (needs `--uncompressed` books) |
| Quick in-memory tuning | `env/bin/python games/naughty_or_nice/tools/quick_sim.py <mode> <criteria> <n>` |

Files: `game_config.py` (symbols, paytable, modes), `game_executables.py` (mechanics), `gamestate.py` (spin and duel flow), `game_events.py` (book events), `game_optimization.py` (RTP targets).
