"""Naughty or Nice: artwork pipeline.

Generates every game image with OpenAI's image API in one shared house style, then post-processes
each image so the set reads as hand-printed rather than AI-rendered:
  1. snap every pixel to a fixed 6-ink palette (kills smooth AI gradients / gloss, unifies the set),
  2. offset the dark "key" ink by a pixel or two (print misregistration),
  3. add paper grain.

Usage (from the repo root):
  python3 frontend/art/generate_art.py                  # generate missing raw images, then process all
  python3 frontend/art/generate_art.py --only H1 S       # just these assets
  python3 frontend/art/generate_art.py --force H1        # regenerate H1 even if a raw image exists
  python3 frontend/art/generate_art.py --process-only    # re-run post-processing on existing raw images
  python3 frontend/art/generate_art.py --placeholder     # draw simple local placeholders (no API, no cost)

Raw API outputs are kept in frontend/art/raw/ (so re-processing never costs credits again);
final images go to frontend/naughty_or_nice/static/assets/game/.
"""

import argparse
import base64
import json
import math
import os
import random
import sys
import urllib.error
import urllib.request

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "raw")
OUT = os.path.join(os.path.dirname(HERE), "naughty_or_nice", "static", "assets", "game")

MODEL = os.environ.get("ART_MODEL", "gpt-image-2")
QUALITY = os.environ.get("ART_QUALITY", "high")

# ---------------------------------------------------------------------------------------------
# House style
# ---------------------------------------------------------------------------------------------

# The six inks. Every final pixel is one of these (plus transparency).
INKS = {
    "ink": (27, 22, 24),  # near-black key line
    "night": (32, 41, 74),  # midnight blue
    "pine": (46, 94, 74),  # pine green
    "berry": (178, 46, 52),  # cranberry red
    "gold": (217, 162, 64),  # ochre gold
    "snow": (242, 231, 210),  # snow / paper cream
}

STYLE = (
    "Style: an Alpine folk-art woodcut printed like an early-1900s Krampus postcard. "
    "Flat areas of colour only, printed with exactly these inks: near-black, midnight blue, pine green, "
    "cranberry red, ochre gold and cream. Bold, slightly uneven hand-carved outlines; carved hatching "
    "lines for shading instead of gradients; simple, chunky, slightly naive shapes; a little "
    "asymmetry, like it was cut by hand. "
    "Avoid: gradients, glow, lens flare, bokeh, glossy or metallic reflections, 3D rendering, "
    "photorealism, airbrushing, hyper-detail, sparkles, text, letters, numbers, signatures, watermarks, borders."
)

SYMBOL_FRAMING = (
    "A single slot-game symbol, centred, front view, filling about 85% of a square frame, "
    "isolated on a fully transparent background, with a thick cream outline around the whole silhouette "
    "so it reads at small size."
)

# id: (subject, size, transparent, output name)
ASSETS = {
    # High symbols
    "H1": ("a proud golden reindeer head with big branching antlers and a small red harness bell", "1024x1024", True, "h1.png"),
    "H2": ("a snow globe holding a tiny alpine chalet and fir trees, on a carved wooden base", "1024x1024", True, "h2.png"),
    "H3": ("a gingerbread man cookie with cream icing squiggles and red gumdrop buttons, mid-wave", "1024x1024", True, "h3.png"),
    "H4": ("a hooked candy cane with red and cream stripes tied with a small green ribbon", "1024x1024", True, "h4.png"),
    # Low symbols: five baubles, each a different shape so they read without colour
    "L1": ("a round red Christmas bauble with a simple carved star pattern and a gold cap", "1024x1024", True, "l1.png"),
    "L2": ("a teardrop-shaped gold Christmas bauble with carved zig-zag bands and a dark cap", "1024x1024", True, "l2.png"),
    "L3": ("a long ribbed cream-coloured icicle bauble with a gold cap", "1024x1024", True, "l3.png"),
    "L4": ("a green bell-shaped Christmas ornament with a carved holly leaf pattern and a gold cap", "1024x1024", True, "l4.png"),
    "L5": ("a midnight-blue onion-dome Christmas ornament with cream dots and a gold cap", "1024x1024", True, "l5.png"),
    # Specials
    "S": ("a wrapped Christmas present box with a big cranberry ribbon bow, wrapping paper with a pine-tree pattern", "1024x1024", True, "s.png"),
    "M": ("an empty round evergreen wreath with red berries and a small gold bow at the bottom, the centre hole left open and plain", "1024x1024", True, "m.png"),
    "X": ("Santa's overflowing golden sack tied with red rope, spilling gold coins and small gifts", "1024x1024", True, "x.png"),
    # Characters
    "krampus": (
        "Krampus, the horned Alpine Christmas demon: shaggy dark fur, long curling goat horns, a long red tongue, "
        "carrying birch switches and a chain, grinning mischievously; full body, standing, three-quarter view",
        "1024x1536", True, "krampus.png",
    ),
    "krampus_cheer": (
        "Krampus, the horned Alpine Christmas demon with shaggy dark fur and long curling horns, laughing with both arms "
        "raised, birch switches in one hand; full body, dynamic pose",
        "1024x1536", True, "krampus_cheer.png",
    ),
    "nice_emblem": ("a round badge emblem: Santa's sleigh with a single reindeer under a crescent moon, cream and gold on pine green", "1024x1024", True, "nice_emblem.png"),
    "naughty_emblem": ("a round badge emblem: Krampus' sack and crossed birch switches with a lump of coal, cream and red on midnight blue", "1024x1024", True, "naughty_emblem.png"),
    # Tree ladder
    "tree": (
        "a tall stylised Christmas fir tree with six clear tiers of branches, a plain unlit star on top, "
        "small empty round hooks along each tier, no ornaments on it",
        "1024x1536", True, "tree.png",
    ),
    # Backgrounds (no transparency)
    "bg_base": (
        "a wide winter night scene: a snowy Alpine village with steep-roofed chalets, warm lit windows, fir forest, "
        "mountains and a big pale moon; the middle of the image is calm and simple so a game grid can sit over it",
        "1536x1024", False, "bg_base.png",
    ),
    "bg_bonus": (
        "a wide Krampusnacht scene: the same snowy Alpine village at night but under a deep red sky, "
        "torches, horned silhouettes in the distance and falling snow; the middle is calm and simple",
        "1536x1024", False, "bg_bonus.png",
    ),
    "bg_base_portrait": (
        "a tall winter night scene: a snowy Alpine village with steep-roofed chalets, warm lit windows, fir forest "
        "and a big pale moon; the middle is calm and simple so a game grid can sit over it",
        "1024x1536", False, "bg_base_portrait.png",
    ),
    "bg_bonus_portrait": (
        "a tall Krampusnacht scene: a snowy Alpine village under a deep red night sky with torches and distant horned "
        "silhouettes; the middle is calm and simple",
        "1024x1536", False, "bg_bonus_portrait.png",
    ),
    "frame": (
        "a carved wooden rectangular frame for a game grid, folk-art carving of fir branches, holly and little stars, "
        "the inside of the frame completely empty and transparent, wide landscape proportions",
        "1536x1024", True, "frame.png",
    ),
    # Title and UI pieces (the game draws all text over the plain areas, so none of these contain text,
    # except the logo)
    "logo": (
        "the game title lettering for a slot game called Naughty or Nice, set out as three lines: "
        "the word NAUGHTY on the top line in big cranberry-red carved letters, a small word OR in the middle, "
        "and the word NICE on the bottom line in big ochre-gold carved letters; spelled exactly like that "
        "and in that order, NAUGHTY on top and NICE underneath; a small Krampus head with curling horns peeks "
        "from behind the left end and a small Santa head from behind the right end; snow on top of the letters",
        "1536x1024", True, "logo.png",
    ),
    "sign_panel": (
        "an empty carved wooden sign board for game pop-up messages: a wide rectangular plank board with "
        "carved fir-branch corners and two small hanging chains at the top; the middle of the board is a large "
        "plain flat midnight-blue area with nothing on it, so text can be written over it later",
        "1536x1024", True, "sign_panel.png",
    ),
    "ribbon_banner": (
        "an empty wide cranberry-red ribbon banner with folded, notched ends, gently curved; the middle of "
        "the ribbon is plain flat red with nothing on it, so a word can be written over it later",
        "1536x1024", True, "ribbon_banner.png",
    ),
    "speech_scroll": (
        "an empty cream parchment scroll used as a speech bubble: a wide unrolled scroll with curled ends "
        "and a small pointed tail at the bottom-right corner; the middle is plain flat cream with nothing on it",
        "1536x1024", True, "speech_scroll.png",
    ),
    "win_plaque": (
        "an empty small wide brass-and-wood plaque for showing a win amount: a rounded wooden board with a gold "
        "carved rim and a sprig of holly on each end; the middle is plain flat near-black with nothing on it",
        "1536x1024", True, "win_plaque.png",
    ),
    "badge_silent_night": (
        "a round badge emblem for the Silent Night bonus: a quiet snowy chalet under a crescent moon and stars, "
        "cream and gold on midnight blue, with a carved wooden rim",
        "1024x1024", True, "badge_silent_night.png",
    ),
    "badge_sleigh_ride": (
        "a round badge emblem for the Sleigh Ride bonus: a red sleigh full of presents pulled by one reindeer "
        "over snowy hills, with a carved wooden rim",
        "1024x1024", True, "badge_sleigh_ride.png",
    ),
    "badge_krampusnacht": (
        "a round badge emblem for the Krampusnacht bonus: a grinning horned Krampus face with birch switches "
        "crossed behind it, cranberry red and near-black, with a carved wooden rim",
        "1024x1024", True, "badge_krampusnacht.png",
    ),
    "badge_miracle": (
        "a round badge emblem for the Christmas Miracle bonus: a big shining Christmas star over a fir tree, "
        "ochre gold and cream on pine green, with a carved wooden rim and small rays around the star",
        "1024x1024", True, "badge_miracle.png",
    ),
    "coin": (
        "a single thick gold coin seen from the front, stamped with a small fir tree, used as a falling-coin "
        "particle",
        "1024x1024", True, "coin.png",
    ),
    "snowflake": (
        "a single six-pointed snowflake carved from a woodblock, cream coloured, used as a falling-snow particle",
        "1024x1024", True, "snowflake.png",
    ),
}


def prompt_for(key):
    subject, _, transparent, _ = ASSETS[key]
    framing = SYMBOL_FRAMING if transparent and key in SYMBOL_KEYS else ""
    if transparent and key not in SYMBOL_KEYS:
        framing = "Isolated on a fully transparent background."
    style = STYLE.replace(" text, letters, numbers,", "") if key == "logo" else STYLE
    return f"{subject}. {framing} {style}"


SYMBOL_KEYS = {"H1", "H2", "H3", "H4", "L1", "L2", "L3", "L4", "L5", "S", "M", "X"}

# ---------------------------------------------------------------------------------------------
# Generation
# ---------------------------------------------------------------------------------------------


def generate(key):
    subject, size, transparent, _ = ASSETS[key]
    body = {
        "model": MODEL,
        "prompt": prompt_for(key),
        "size": size,
        "quality": QUALITY,
        "output_format": "png",
        "n": 1,
    }
    if transparent:
        body["background"] = "transparent"
    req = urllib.request.Request(
        "https://api.openai.com/v1/images/generations",
        data=json.dumps(body).encode(),
        headers={
            "Content-Type": "application/json",
            # The session proxy injects the real key; the placeholder only satisfies the header format.
            "Authorization": "Bearer " + os.environ.get("OPENAI_API_KEY", "sk-placeholder"),
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=600) as r:
            data = json.load(r)
    except urllib.error.HTTPError as e:
        err = json.loads(e.read() or b"{}").get("error", {})
        raise SystemExit(f"{key}: OpenAI error {e.code}: {err.get('message', e)}")
    os.makedirs(RAW, exist_ok=True)
    path = os.path.join(RAW, f"{key}.png")
    with open(path, "wb") as f:
        f.write(base64.b64decode(data["data"][0]["b64_json"]))
    print(f"  generated {key} -> {os.path.relpath(path)}")


# ---------------------------------------------------------------------------------------------
# Post-processing: palette snap, misregistration, paper grain
# ---------------------------------------------------------------------------------------------


def _to_lab(rgb):
    rgb = rgb / 255.0
    rgb = np.where(rgb > 0.04045, ((rgb + 0.055) / 1.055) ** 2.4, rgb / 12.92)
    m = np.array([[0.4124, 0.3576, 0.1805], [0.2126, 0.7152, 0.0722], [0.0193, 0.1192, 0.9505]])
    xyz = rgb @ m.T / np.array([0.95047, 1.0, 1.08883])
    f = np.where(xyz > 0.008856, np.cbrt(xyz), 7.787 * xyz + 16 / 116)
    return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], -1)


PALETTE = np.array(list(INKS.values()), dtype=np.float64)
PALETTE_LAB = _to_lab(PALETTE)


def _knock_out_background(img):
    """ChatGPT sometimes returns a 'transparent' asset on solid black or white. If all four corners are
    opaque and the same colour, flood-fill that colour away from the edges (tight tolerance, so a dark
    outline next to a black background survives)."""
    w, h = img.size
    corners = [img.getpixel(p) for p in ((0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1))]
    if any(c[3] < 250 for c in corners) or max(max(c[:3]) for c in corners) - min(min(c[:3]) for c in corners) > 6:
        return img
    bg = corners[0][:3]
    thresh = 3 if max(bg) < 40 else 24
    rgb = img.convert("RGB")
    marker = (255, 0, 255) if bg != (255, 0, 255) else (0, 255, 0)
    for p in ((0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1)):
        if rgb.getpixel(p) != marker:
            ImageDraw.floodfill(rgb, p, marker, thresh=thresh)
    mask = np.all(np.asarray(rgb) == marker, axis=-1)
    a = np.asarray(img).copy()
    a[mask, 3] = 0
    print(f"  removed a solid {bg} background")
    return Image.fromarray(a, "RGBA")


def process(key):
    _, _, transparent, out_name = ASSETS[key]
    src = os.path.join(RAW, f"{key}.png")
    if not os.path.exists(src):
        return False
    img = Image.open(src).convert("RGBA")
    if transparent:
        img = _knock_out_background(img)
    rng = np.random.default_rng(abs(hash(key)) % 2**32)

    # Light smoothing first so carved hatching survives but AI micro-noise does not.
    rgb = np.asarray(img.convert("RGB").filter(ImageFilter.MedianFilter(3)), dtype=np.float64)
    alpha = np.asarray(img.getchannel("A"), dtype=np.float64)

    lab = _to_lab(rgb)
    d = ((lab[..., None, :] - PALETTE_LAB[None, None]) ** 2).sum(-1)
    idx = d.argmin(-1)
    out = PALETTE[idx]

    # Misregistration: the key ink layer (index 0) is printed 1-2 px off.
    key_mask = idx == 0
    dx, dy = int(rng.integers(1, 3)), int(rng.integers(0, 2))
    shifted = np.roll(np.roll(key_mask, dy, 0), dx, 1)
    out[shifted] = PALETTE[0]

    # Paper grain: tiny luminance noise plus sparse ink speckle loss.
    grain = rng.normal(0, 6, out.shape[:2])[..., None]
    out = np.clip(out + grain, 0, 255)
    speckle = rng.random(out.shape[:2]) < 0.004
    out[speckle & ~key_mask] = np.clip(out[speckle & ~key_mask] + 25, 0, 255)

    # Alpha: hard-ish edges like a cut print, no soft AI halo.
    if transparent:
        a = np.where(alpha > 110, 255, 0).astype(np.uint8)
        a_img = Image.fromarray(a).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.MaxFilter(3))
    else:
        a_img = Image.new("L", img.size, 255)

    res = Image.fromarray(out.astype(np.uint8), "RGB")
    res.putalpha(a_img)
    if transparent:
        res = res.crop(res.getbbox() or (0, 0, *res.size))
        res = _pad_square(res) if key in SYMBOL_KEYS else res
    res = _fit(res, key)
    os.makedirs(OUT, exist_ok=True)
    res.save(os.path.join(OUT, out_name), optimize=True)
    print(f"  processed {key} -> {out_name} {res.size}")
    return True


def _pad_square(im):
    s = max(im.size)
    canvas = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    canvas.paste(im, ((s - im.width) // 2, (s - im.height) // 2))
    return canvas


def _fit(im, key):
    """Final sizes: symbols 256 px, backgrounds 2048 px wide/tall, others 1024 px max."""
    if key in SYMBOL_KEYS or key in ("coin", "snowflake"):
        target = 256
    elif key.startswith("bg_"):
        target = 2048
    else:
        target = 1024
    scale = target / max(im.size)
    if scale < 1:
        im = im.resize((round(im.width * scale), round(im.height * scale)), Image.LANCZOS)
    return im


# ---------------------------------------------------------------------------------------------
# Placeholders (no API): simple shapes in the same inks so the game is playable meanwhile
# ---------------------------------------------------------------------------------------------

PLACEHOLDER_STYLE = {
    "H1": ("gold", "deer"), "H2": ("night", "globe"), "H3": ("gold", "man"), "H4": ("berry", "cane"),
    "L1": ("berry", "round"), "L2": ("gold", "drop"), "L3": ("snow", "icicle"), "L4": ("pine", "bell"),
    "L5": ("night", "onion"), "S": ("berry", "box"), "M": ("pine", "ring"), "X": ("gold", "sack"),
}


def placeholder(key):
    _, size, transparent, out_name = ASSETS[key]
    w, h = map(int, size.split("x"))
    if key in SYMBOL_KEYS:
        w = h = 256
    else:
        w, h = w // 2, h // 2
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0) if transparent else INKS["night"] + (255,))
    dr = ImageDraw.Draw(im)
    ink, snow = INKS["ink"], INKS["snow"]
    if key in SYMBOL_KEYS:
        col, shape = PLACEHOLDER_STYLE[key]
        c = INKS[col]
        if shape in ("round", "globe"):
            dr.ellipse((40, 52, 216, 228), fill=c, outline=snow, width=10)
            dr.rectangle((108, 28, 148, 58), fill=INKS["gold"], outline=snow, width=6)
        elif shape == "drop":
            dr.polygon([(128, 30), (210, 160), (128, 230), (46, 160)], fill=c, outline=snow, width=10)
        elif shape == "icicle":
            dr.polygon([(90, 40), (166, 40), (128, 235)], fill=c, outline=ink, width=10)
        elif shape == "bell":
            dr.polygon([(128, 36), (196, 196), (60, 196)], fill=c, outline=snow, width=10)
            dr.ellipse((110, 186, 146, 222), fill=INKS["gold"])
        elif shape == "onion":
            dr.ellipse((50, 70, 206, 220), fill=c, outline=snow, width=10)
            dr.polygon([(128, 26), (160, 84), (96, 84)], fill=c, outline=snow, width=6)
        elif shape == "box":
            dr.rectangle((44, 80, 212, 226), fill=c, outline=snow, width=10)
            dr.rectangle((116, 80, 140, 226), fill=INKS["gold"])
            dr.ellipse((84, 40, 128, 84), outline=INKS["gold"], width=12)
            dr.ellipse((128, 40, 172, 84), outline=INKS["gold"], width=12)
        elif shape == "ring":
            dr.ellipse((30, 30, 226, 226), outline=c, width=44)
            dr.ellipse((30, 30, 226, 226), outline=snow, width=6)
            for a in range(0, 360, 45):
                x, y = 128 + 88 * math.cos(math.radians(a)), 128 + 88 * math.sin(math.radians(a))
                dr.ellipse((x - 9, y - 9, x + 9, y + 9), fill=INKS["berry"])
        elif shape == "sack":
            dr.ellipse((40, 80, 216, 236), fill=c, outline=snow, width=10)
            dr.polygon([(96, 92), (160, 92), (184, 40), (72, 40)], fill=c, outline=snow, width=8)
        elif shape == "cane":
            dr.arc((70, 30, 190, 150), 180, 360, fill=c, width=34)
            dr.line((176, 92, 176, 236), fill=c, width=34)
        elif shape == "man":
            dr.ellipse((92, 26, 164, 98), fill=c, outline=snow, width=8)
            dr.rounded_rectangle((70, 92, 186, 236), 30, fill=c, outline=snow, width=8)
        else:  # deer
            dr.ellipse((70, 90, 186, 230), fill=c, outline=snow, width=10)
            dr.line((100, 96, 60, 30), fill=c, width=16)
            dr.line((156, 96, 196, 30), fill=c, width=16)
        try:
            font = ImageFont.truetype("DejaVuSans-Bold.ttf", 34)
        except OSError:
            font = ImageFont.load_default()
        dr.text((128, 140), key, fill=ink if col in ("snow", "gold") else snow, font=font, anchor="mm")
    elif key.startswith("bg_"):
        top = INKS["berry"] if "bonus" in key else INKS["night"]
        for y in range(h):
            t = y / h
            dr.line((0, y, w, y), fill=tuple(int(top[i] * (1 - t) + INKS["ink"][i] * t) for i in range(3)))
        rnd = random.Random(key)
        for _ in range(400):
            x, y = rnd.random() * w, rnd.random() * h
            dr.ellipse((x, y, x + 3, y + 3), fill=snow)
        dr.rectangle((0, int(h * 0.82), w, h), fill=snow)
    elif key == "frame":
        dr.rounded_rectangle((8, 8, w - 8, h - 8), 30, outline=INKS["gold"], width=26)
        dr.rounded_rectangle((8, 8, w - 8, h - 8), 30, outline=ink, width=6)
    elif key == "tree":
        for i in range(6):
            y0 = 120 + i * 100
            half = 60 + i * 40
            dr.polygon([(w // 2, y0 - 70), (w // 2 + half, y0 + 50), (w // 2 - half, y0 + 50)], fill=INKS["pine"], outline=snow)
        dr.rectangle((w // 2 - 30, 700, w // 2 + 30, 760), fill=INKS["gold"])
        dr.regular_polygon((w // 2, 50, 40), 5, fill=INKS["gold"])
    elif "emblem" in key:
        c = INKS["pine"] if key.startswith("nice") else INKS["night"]
        dr.ellipse((20, 20, w - 20, h - 20), fill=c, outline=INKS["gold"], width=20)
        try:
            font = ImageFont.truetype("DejaVuSans-Bold.ttf", 80)
        except OSError:
            font = ImageFont.load_default()
        dr.text((w // 2, h // 2), "NICE" if key.startswith("nice") else "NAUGHTY", fill=snow, font=font, anchor="mm")
    else:  # krampus
        dr.ellipse((w * 0.25, h * 0.15, w * 0.75, h * 0.45), fill=INKS["ink"])
        dr.polygon([(w * 0.3, h * 0.2), (w * 0.15, h * 0.02), (w * 0.38, h * 0.16)], fill=INKS["gold"])
        dr.polygon([(w * 0.7, h * 0.2), (w * 0.85, h * 0.02), (w * 0.62, h * 0.16)], fill=INKS["gold"])
        dr.rounded_rectangle((w * 0.2, h * 0.42, w * 0.8, h * 0.95), 60, fill=INKS["ink"])
        dr.ellipse((w * 0.38, h * 0.26, w * 0.45, h * 0.31), fill=INKS["berry"])
        dr.ellipse((w * 0.55, h * 0.26, w * 0.62, h * 0.31), fill=INKS["berry"])
    os.makedirs(OUT, exist_ok=True)
    im.save(os.path.join(OUT, out_name), optimize=True)
    print(f"  placeholder {key} -> {out_name}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", nargs="*", help="asset ids to work on (default: all)")
    ap.add_argument("--force", nargs="*", default=[], help="regenerate these even if raw images exist")
    ap.add_argument("--process-only", action="store_true")
    ap.add_argument("--placeholder", action="store_true")
    ap.add_argument("--list", action="store_true", help="print every prompt and exit")
    a = ap.parse_args()
    keys = a.only or list(ASSETS)
    unknown = [k for k in keys + a.force if k not in ASSETS]
    if unknown:
        sys.exit(f"unknown asset ids: {unknown}. Known: {list(ASSETS)}")
    if a.list:
        for k in keys:
            print(f"[{k}] {prompt_for(k)}\n")
        return
    if a.placeholder:
        for k in keys:
            placeholder(k)
        return
    if not a.process_only:
        for k in keys:
            if k in a.force or not os.path.exists(os.path.join(RAW, f"{k}.png")):
                generate(k)
    for k in keys:
        if not process(k):
            print(f"  (no raw image for {k} yet)")


if __name__ == "__main__":
    main()
