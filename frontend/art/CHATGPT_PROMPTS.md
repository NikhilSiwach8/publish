# Naughty or Nice: artwork prompts for ChatGPT

Generated from `generate_art.py`, so these are the same prompts the API would use. There are 23 images.

## How to make them

1. Open a **new ChatGPT chat** and do every image in that one chat, so the style stays consistent.
2. Paste the **first message** below once. Then send one asset prompt per message.
3. Ask for the shape listed with each asset. Transparent assets must come back as a **PNG with a transparent background**. If one comes back on a solid colour, reply: *"Same image, but as a PNG with a fully transparent background."*
4. If an image has text, numbers, a gradient, glow or a shiny 3D look, ask ChatGPT to redo it without that. Those are what make art look AI-made.
5. Download each image and name it **exactly** as shown, for example `H1.png` (case matters).
6. Put all the files in `frontend/art/raw/`, or send them to me. Then I run:

```bash
python3 frontend/art/generate_art.py --process-only
```

That applies the print look to every image: the 6-ink palette, the slightly offset black outline, paper grain and hard cut-out edges. It also resizes them for the game. You don't need to do any of that in ChatGPT.

## First message (paste once)

```
I'm making artwork for a Christmas slot game. I'll send one image request per message. Use this exact style for every image:

Style: an Alpine folk-art woodcut printed like an early-1900s Krampus postcard. Flat areas of colour only, printed with exactly these inks: near-black, midnight blue, pine green, cranberry red, ochre gold and cream. Bold, slightly uneven hand-carved outlines; carved hatching lines for shading instead of gradients; simple, chunky, slightly naive shapes; a little asymmetry, like it was cut by hand. Avoid: gradients, glow, lens flare, bokeh, glossy or metallic reflections, 3D rendering, photorealism, airbrushing, hyper-detail, sparkles, text, letters, numbers, signatures, watermarks, borders.

Generate one image per message. Never add text, letters or numbers to an image.
```

## High symbols

### `H1.png`: Square (1:1), transparent PNG

```
A proud golden reindeer head with big branching antlers and a small red harness bell. A single slot-game symbol, centred, front view, filling about 85% of a square frame, isolated on a fully transparent background, with a thick cream outline around the whole silhouette so it reads at small size. Square image, same woodcut style as before.
```

### `H2.png`: Square (1:1), transparent PNG

```
A snow globe holding a tiny alpine chalet and fir trees, on a carved wooden base. A single slot-game symbol, centred, front view, filling about 85% of a square frame, isolated on a fully transparent background, with a thick cream outline around the whole silhouette so it reads at small size. Square image, same woodcut style as before.
```

### `H3.png`: Square (1:1), transparent PNG

```
A gingerbread man cookie with cream icing squiggles and red gumdrop buttons, mid-wave. A single slot-game symbol, centred, front view, filling about 85% of a square frame, isolated on a fully transparent background, with a thick cream outline around the whole silhouette so it reads at small size. Square image, same woodcut style as before.
```

### `H4.png`: Square (1:1), transparent PNG

```
A hooked candy cane with red and cream stripes tied with a small green ribbon. A single slot-game symbol, centred, front view, filling about 85% of a square frame, isolated on a fully transparent background, with a thick cream outline around the whole silhouette so it reads at small size. Square image, same woodcut style as before.
```

## Low symbols (baubles)

### `L1.png`: Square (1:1), transparent PNG

```
A round red Christmas bauble with a simple carved star pattern and a gold cap. A single slot-game symbol, centred, front view, filling about 85% of a square frame, isolated on a fully transparent background, with a thick cream outline around the whole silhouette so it reads at small size. Square image, same woodcut style as before.
```

### `L2.png`: Square (1:1), transparent PNG

```
A teardrop-shaped gold Christmas bauble with carved zig-zag bands and a dark cap. A single slot-game symbol, centred, front view, filling about 85% of a square frame, isolated on a fully transparent background, with a thick cream outline around the whole silhouette so it reads at small size. Square image, same woodcut style as before.
```

### `L3.png`: Square (1:1), transparent PNG

```
A long ribbed cream-coloured icicle bauble with a gold cap. A single slot-game symbol, centred, front view, filling about 85% of a square frame, isolated on a fully transparent background, with a thick cream outline around the whole silhouette so it reads at small size. Square image, same woodcut style as before.
```

### `L4.png`: Square (1:1), transparent PNG

```
A green bell-shaped Christmas ornament with a carved holly leaf pattern and a gold cap. A single slot-game symbol, centred, front view, filling about 85% of a square frame, isolated on a fully transparent background, with a thick cream outline around the whole silhouette so it reads at small size. Square image, same woodcut style as before.
```

### `L5.png`: Square (1:1), transparent PNG

```
A midnight-blue onion-dome Christmas ornament with cream dots and a gold cap. A single slot-game symbol, centred, front view, filling about 85% of a square frame, isolated on a fully transparent background, with a thick cream outline around the whole silhouette so it reads at small size. Square image, same woodcut style as before.
```

## Special symbols

### `S.png`: Square (1:1), transparent PNG

```
A wrapped Christmas present box with a big cranberry ribbon bow, wrapping paper with a pine-tree pattern. A single slot-game symbol, centred, front view, filling about 85% of a square frame, isolated on a fully transparent background, with a thick cream outline around the whole silhouette so it reads at small size. Square image, same woodcut style as before.
```

### `M.png`: Square (1:1), transparent PNG

```
An empty round evergreen wreath with red berries and a small gold bow at the bottom, the centre hole left open and plain. A single slot-game symbol, centred, front view, filling about 85% of a square frame, isolated on a fully transparent background, with a thick cream outline around the whole silhouette so it reads at small size. Square image, same woodcut style as before.
```

### `X.png`: Square (1:1), transparent PNG

```
Santa's overflowing golden sack tied with red rope, spilling gold coins and small gifts. A single slot-game symbol, centred, front view, filling about 85% of a square frame, isolated on a fully transparent background, with a thick cream outline around the whole silhouette so it reads at small size. Square image, same woodcut style as before.
```

## Characters and emblems

### `krampus.png`: Tall portrait (2:3), transparent PNG

```
Krampus, the horned Alpine Christmas demon: shaggy dark fur, long curling goat horns, a long red tongue, carrying birch switches and a chain, grinning mischievously; full body, standing, three-quarter view. Isolated on a fully transparent background. Tall portrait image, same woodcut style as before.
```

### `krampus_cheer.png`: Tall portrait (2:3), transparent PNG

```
Krampus, the horned Alpine Christmas demon with shaggy dark fur and long curling horns, laughing with both arms raised, birch switches in one hand; full body, dynamic pose. Isolated on a fully transparent background. Tall portrait image, same woodcut style as before.
```

### `nice_emblem.png`: Square (1:1), transparent PNG

```
A round badge emblem: Santa's sleigh with a single reindeer under a crescent moon, cream and gold on pine green. Isolated on a fully transparent background. Square image, same woodcut style as before.
```

### `naughty_emblem.png`: Square (1:1), transparent PNG

```
A round badge emblem: Krampus' sack and crossed birch switches with a lump of coal, cream and red on midnight blue. Isolated on a fully transparent background. Square image, same woodcut style as before.
```

## Tree Ladder

### `tree.png`: Tall portrait (2:3), transparent PNG

```
A tall stylised Christmas fir tree with six clear tiers of branches, a plain unlit star on top, small empty round hooks along each tier, no ornaments on it. Isolated on a fully transparent background. Tall portrait image, same woodcut style as before.
```

## Board frame

### `frame.png`: Wide landscape (3:2), transparent PNG

```
A carved wooden rectangular frame for a game grid, folk-art carving of fir branches, holly and little stars, the inside of the frame completely empty and transparent, wide landscape proportions. Isolated on a fully transparent background. Wide landscape image, same woodcut style as before.
```

## Backgrounds

### `bg_base.png`: Wide landscape (3:2), no transparency

```
A wide winter night scene: a snowy Alpine village with steep-roofed chalets, warm lit windows, fir forest, mountains and a big pale moon; the middle of the image is calm and simple so a game grid can sit over it. Fill the whole image edge to edge, no transparency. Wide landscape image, same woodcut style as before.
```

### `bg_bonus.png`: Wide landscape (3:2), no transparency

```
A wide Krampusnacht scene: the same snowy Alpine village at night but under a deep red sky, torches, horned silhouettes in the distance and falling snow; the middle is calm and simple. Fill the whole image edge to edge, no transparency. Wide landscape image, same woodcut style as before.
```

### `bg_base_portrait.png`: Tall portrait (2:3), no transparency

```
A tall winter night scene: a snowy Alpine village with steep-roofed chalets, warm lit windows, fir forest and a big pale moon; the middle is calm and simple so a game grid can sit over it. Fill the whole image edge to edge, no transparency. Tall portrait image, same woodcut style as before.
```

### `bg_bonus_portrait.png`: Tall portrait (2:3), no transparency

```
A tall Krampusnacht scene: a snowy Alpine village under a deep red night sky with torches and distant horned silhouettes; the middle is calm and simple. Fill the whole image edge to edge, no transparency. Tall portrait image, same woodcut style as before.
```
