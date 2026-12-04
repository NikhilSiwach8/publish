#!/usr/bin/env bash
# Clone Stake's math-sdk next to this repo's games and link our games into it.
# Usage: scripts/setup_math_sdk.sh
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
if [ ! -d math-sdk ]; then
  git clone --depth=1 https://github.com/StakeEngine/math-sdk.git math-sdk
fi
(cd math-sdk && [ -d env ] || make setup)
for game in games/*/; do
  name="$(basename "$game")"
  [ -e "math-sdk/games/$name" ] || ln -s "../../games/$name" "math-sdk/games/$name"
done
echo "Ready. Example: cd math-sdk && env/bin/python games/naughty_or_nice/run.py --sims 100000"
