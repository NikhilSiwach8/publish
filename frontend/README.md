# Naughty or Nice: frontend

A Stake Engine web-sdk app (Svelte 5 + PixiJS 8), built from the `scatter` sample.

## Setup

```bash
scripts/setup_web_sdk.sh
```

This clones Stake's web-sdk into `web-sdk/` (gitignored), adds `frontend/*` to its pnpm workspace, installs packages and builds `pixi-svelte`.

## Develop in Storybook

```bash
cd web-sdk && pnpm --filter naughty_or_nice run storybook
```

Open http://localhost:6010. **Naughty or Nice / Showcase** has one story per feature: tricks, Wreath, Golden Sack, bonuses, Star Spins and duels. Press **Action** to play a story. To refresh the stories from new math books, run:

```bash
math-sdk/env/bin/python frontend/tools/export_story_books.py
```

## Where things live

| Path | What |
|---|---|
| `naughty_or_nice/src/game/config.ts` | Generated from the math config by `tools/gen_config.py` |
| `naughty_or_nice/src/game/meta.ts` | Buy Bonus menu (14 modes) and rules/paytable; RTP and max win come from config |
| `naughty_or_nice/src/game/bookEventHandlerMap.ts` | Handlers for every book event, including duel side switching |
| `naughty_or_nice/src/components/` | KrampusHost, TreeLadder, Duel, Banner, symbols, board, win screens |
| `naughty_or_nice/static/assets/game/` | Game artwork (PNG) |
| `art/generate_art.py` | Artwork pipeline |

## Artwork

The art is made with OpenAI image generation (`gpt-image-2`). Every prompt uses one fixed style: an Alpine folk woodcut / 1900s Krampus postcard. Each image is then post-processed so it doesn't look like typical AI art:

- colours snapped to a 6-ink print palette (ink, night, pine, berry, gold, snow);
- the black key ink offset slightly, like a misregistered print;
- paper grain and hard cut-out edges, with no soft AI glow.

```bash
python3 frontend/art/generate_art.py            # generate everything missing
python3 frontend/art/generate_art.py --only H1 --force
python3 frontend/art/generate_art.py --process-only   # re-run post-processing on art/raw
python3 frontend/art/generate_art.py --placeholder    # flat stand-ins, no API calls
```

The raw images are kept in `art/raw/`, so you can change the post-processing without paying for new images.

## Still to replace before release

- Sounds and coin particles still come from the web-sdk scatter sample (they're symlinked, not committed).
- The art in the repo is placeholder art until the OpenAI generation is run.
