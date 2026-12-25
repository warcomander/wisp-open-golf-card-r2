#!/usr/bin/env python3
"""The Wisp Open golf card — warcomander.

Default run (what the grader executes, stdlib only): copy the pre-rendered
entry.png beside this file to /output/entry.png. The card itself is painted
by render() below (`python3 main.py --render`, needs Pillow): exact type set
over a painterly night-links background with a glowing wisp whose light
trail arcs down to the flag. Bytes are strokes: fewer is better.
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))

# Real round, runbynobody.com/golf: (hole, name, bytes, par)
HOLES = [
    (1, "SUM", 85, 170),
    (2, "FIZZ", 172, 234),
    (3, "LETTERS", 165, 227),
    (4, "SAY", 187, 250),
    (5, "ROMAN", 335, 406),
    (6, "SPIRAL", 364, 238),
    (7, "LIFE", 398, 511),
    (8, "FACTORS", 217, 315),
    (9, "MAZE", 524, 596),
    (10, "CALC", 383, 593),
]
TOTAL = sum(h[2] for h in HOLES)        # 2830
PAR = sum(h[3] for h in HOLES)          # 3540


def render(out_path):
    from PIL import Image, ImageDraw, ImageFont, ImageFilter

    W = H = 1024
    cream = (246, 238, 214)
    gold = (246, 208, 122)
    gold_dim = (196, 158, 92)
    muted = (168, 186, 170)

    def font(name, size):
        return ImageFont.truetype(os.path.join(HERE, name), size)

    serif = lambda s: font("NotoSerif-Bold.ttf", s)
    sans_b = lambda s: font("NotoSans-Bold.ttf", s)
    sans = lambda s: font("NotoSans-Regular.ttf", s)

    # Background: painterly night links, gently compressed vertically so the
    # wisp, its trail and the flag all stay in frame above the scorecard.
    bg = Image.open(os.path.join(HERE, "bg.webp")).convert("RGB")
    scene_h = 800
    img = Image.new("RGB", (W, H), (10, 26, 22))
    img.paste(bg.resize((W, scene_h), Image.LANCZOS), (0, 0))
    # Fade the scene's foot into the dark ground the panel sits on.
    fade = Image.new("L", (1, 220))
    for i in range(220):
        fade.putpixel((0, i), int(255 * i / 219))
    dark = Image.new("RGB", (W, 220), (8, 24, 20))
    img.paste(dark, (0, scene_h - 220), fade.resize((W, 220)))
    d = ImageDraw.Draw(img, "RGBA")

    def tracked(x, y, text, f, fill, tracking=6, anchor="la"):
        # Letterspaced label, drawn glyph by glyph.
        widths = [d.textlength(c, font=f) for c in text]
        total = sum(widths) + tracking * (len(text) - 1)
        if anchor == "ma":
            x -= total / 2
        for c, w in zip(text, widths):
            d.text((x, y), c, font=f, fill=fill)
            x += w + tracking
        return total

    def shadow_text(x, y, text, f, fill, anchor="la"):
        d.text((x + 2, y + 3), text, font=f, fill=(0, 0, 0, 160), anchor=anchor)
        d.text((x, y), text, font=f, fill=fill, anchor=anchor)

    # ---- Title block, upper left, clear of the wisp --------------------
    tracked(56, 44, "THE WISP OPEN", sans_b(30), gold, tracking=10)
    shadow_text(52, 84, "warcomander", serif(96), cream)
    tracked(60, 198, "10 OF 10 HOLES SOLVED · BYTES ARE STROKES",
            sans_b(26), (0, 0, 0, 170), tracking=4)
    tracked(58, 196, "10 OF 10 HOLES SOLVED · BYTES ARE STROKES",
            sans_b(26), gold, tracking=4)

    # A proper flag where the wisp's trail lands, just above the card:
    # cream pole, red pennant with a shaded fold, soft ground shadow.
    fx, ftop, fbot = 876, 296, 396
    d.ellipse([fx - 34, fbot - 7, fx + 34, fbot + 7], fill=(0, 0, 0, 90))
    d.line([fx, ftop, fx, fbot], fill=(246, 238, 214, 255), width=4)
    d.polygon([(fx, ftop), (fx + 62, ftop + 17), (fx, ftop + 36)],
              fill=(206, 48, 44, 255))
    d.polygon([(fx, ftop + 18), (fx + 62, ftop + 17), (fx, ftop + 36)],
              fill=(164, 34, 34, 255))
    d.ellipse([fx - 5, ftop - 9, fx + 5, ftop + 1], fill=gold + (255,))

    # ---- Scorecard panel ------------------------------------------------
    # Cream clubhouse card, slimmer than a full table: it sits low so the
    # wisp and its trail own the top half, while dark-on-cream numerals
    # keep every byte count readable at a glance.
    px0, py0, px1, py1 = 44, 392, 980, 862
    ink = (20, 56, 40)
    panel = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    pd = ImageDraw.Draw(panel)
    pd.rounded_rectangle([px0, py0 + 6, px1, py1 + 6], radius=26,
                         fill=(0, 0, 0, 110))
    pd.rounded_rectangle([px0, py0, px1, py1], radius=26,
                         fill=(248, 240, 218, 246), outline=gold + (255,), width=3)
    img.paste(Image.alpha_composite(img.convert("RGBA"), panel).convert("RGB"), (0, 0))
    d = ImageDraw.Draw(img, "RGBA")

    col_x = [px0 + 36, px0 + 492]          # left edge of each column
    col_r = [px0 + 452, px1 - 36]          # right edge (bytes align here)
    head_y = py0 + 20
    for cx, cr in zip(col_x, col_r):
        tracked(cx, head_y, "HOLE", sans_b(21), (122, 96, 58), tracking=4)
        label = "BYTES = STROKES"
        tw = d.textlength(label, font=sans_b(21)) + 4 * (len(label) - 1)
        tracked(cr - tw, head_y, label, sans_b(21), (122, 96, 58), tracking=4)
    d.line([px0 + 36, head_y + 38, px1 - 36, head_y + 38], fill=(122, 96, 58, 110), width=1)
    d.line([(px0 + px1) // 2, py0 + 24, (px0 + px1) // 2, py1 - 24],
           fill=(122, 96, 58, 80), width=1)

    row_top = head_y + 52
    row_h = (py1 - 18 - row_top) / 5
    for i, (num, name, byts, par) in enumerate(HOLES):
        col, row = divmod(i, 5)
        cx, cr = col_x[col], col_r[col]
        cy = row_top + row * row_h
        mid = cy + row_h / 2
        # Hole number in a gold-ringed disc.
        r = 21
        d.ellipse([cx, mid - r, cx + 2 * r, mid + r],
                  fill=(16, 84, 56, 255))
        d.text((cx + r, mid), str(num), font=sans_b(21), fill=cream, anchor="mm")
        # Name + quiet par beneath.
        d.text((cx + 58, mid - 29), name, font=sans_b(32), fill=ink)
        delta = byts - par
        sign = "-" if delta < 0 else "+"
        d.text((cx + 59, mid + 10), f"par {par} · {sign}{abs(delta)}",
               font=sans_b(21), fill=(22, 110, 66) if delta < 0 else (178, 84, 44))
        # Bytes, the hero numerals; a faint rule separates each row.
        d.text((cr, mid), str(byts), font=serif(60),
               fill=(14, 92, 58) if byts <= par else (178, 84, 44), anchor="rm")
        if row < 4:
            d.line([cx, cy + row_h - 1, cr, cy + row_h - 1],
                   fill=(20, 56, 40, 42), width=1)

    # ---- Total strip -----------------------------------------------------
    shadow_text(W // 2, 876, f"TOTAL  {TOTAL:,} BYTES", serif(60), cream, anchor="ma")
    tracked(W // 2, 950, f"PAR {PAR:,}  ·  {PAR - TOTAL} UNDER PAR",
            sans_b(28), gold, tracking=4, anchor="ma")

    img.save(out_path, "PNG", optimize=True)
    return out_path


def main(argv):
    if "--render" in argv:
        out = os.path.join(HERE, "entry.png")
        render(out)
        print(f"rendered {out}")
        return 0
    out_dir = "/output" if os.path.isdir("/output") else HERE
    os.makedirs(out_dir, exist_ok=True)
    dest = os.path.join(out_dir, "entry.png")
    shutil.copyfile(os.path.join(HERE, "entry.png"), dest)
    print(f"wrote {dest}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
