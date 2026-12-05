#!/usr/bin/env bash
# Set up Stake's web-sdk next to this repo and wire in the Naughty or Nice frontend.
# Safe to re-run. Needs Node 22+ and pnpm 10.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
SDK="$ROOT/web-sdk"

[ -d "$SDK/.git" ] || git clone --depth 1 https://github.com/StakeEngine/web-sdk.git "$SDK"

# Register frontend/* as workspace packages (the app's source lives in this repo).
grep -q '"../frontend/\*"' "$SDK/pnpm-workspace.yaml" || printf '  - "../frontend/*"\n' >> "$SDK/pnpm-workspace.yaml"

# Let the app resolve web-sdk's hoisted packages as if it lived inside web-sdk/apps.
ln -sfn ../web-sdk/node_modules "$ROOT/frontend/node_modules"

# Placeholder sound and coin particles still come from the web-sdk scatter sample.
A="$ROOT/frontend/naughty_or_nice/static/assets"
mkdir -p "$A/sprites"
ln -sfn ../../../../web-sdk/apps/scatter/static/assets/audio "$A/audio"
ln -sfn ../../../../../web-sdk/apps/scatter/static/assets/sprites/coin "$A/sprites/coin"

cd "$SDK"
pnpm install --no-frozen-lockfile
pnpm turbo run build --filter=pixi-svelte

echo
echo "Done. Storybook: cd frontend/naughty_or_nice && pnpm run storybook"
