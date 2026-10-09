#!/usr/bin/env python3
"""Pawa featured/OG banner, 1200x630: the approved Pawa hero scene (read-only copy) with the
title set in the empty sky on the right. Not the KITAMEN dark+red look: these posts are about Pawa.

Usage: og_pawa.py OUT.png EYEBROW HEADLINE SUBLINE

Source art: /Users/hazman/edventure/simple/public/art/marketing/mkt-hero.webp (an approved
marketing asset per gtm/00-truth.md section 11). The Pawa repo is read-only; this only reads it.
Keep headlines SHORT (<= ~22 chars per line, 2 lines): the text column is ~520px wide.
"""
import sys
from PIL import Image, ImageDraw, ImageFont

W, H = 1200, 630
SRC = "/Users/hazman/edventure/simple/public/art/marketing/mkt-hero.webp"
INK = (11, 61, 77)          # deep teal, reads on the pale sky
ACCENT = (232, 104, 76)     # coral from the foliage in the art
WHITE = (255, 255, 255)
BLACK_F = "/System/Library/Fonts/Supplemental/Arial Black.ttf"
BOLD_F = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"
FALLBACK = "/System/Library/Fonts/Helvetica.ttc"
PX0 = 592                   # panel left edge (right of the palm fronds)
X0 = PX0 + 30
COLW = W - 34 - 30 - X0


def font(path, size):
    try:
        return ImageFont.truetype(path, size)
    except Exception:
        return ImageFont.truetype(FALLBACK, size)


def wrap(d, text, f, maxw):
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) <= maxw:
            cur = t
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def main():
    out, eyebrow, headline, subline = sys.argv[1:5]
    art = Image.open(SRC).convert("RGB")
    scale = W / art.width
    art = art.resize((W, round(art.height * scale)), Image.LANCZOS)
    top = max(0, (art.height - H) // 2 - 10)
    img = art.crop((0, top, W, top + H)).convert("RGBA")

    # translucent panel keeps the text legible and clear of the boats / sea edge
    panel = Image.new("RGBA", img.size, (0, 0, 0, 0))
    pd = ImageDraw.Draw(panel)
    pd.rounded_rectangle([PX0, 46, W - 34, 362], radius=28, fill=(255, 255, 255, 178))
    img = Image.alpha_composite(img, panel).convert("RGB")
    d = ImageDraw.Draw(img)

    ef = font(BOLD_F, 21)
    et = eyebrow.upper()
    tw = d.textlength(et, font=ef)
    py = 72
    d.rounded_rectangle([X0, py, X0 + tw + 38, py + 40], radius=20, fill=ACCENT)
    d.text((X0 + 19, py + 8), et, font=ef, fill=WHITE)

    size, lines, hf = 64, [], None
    while size >= 40:
        hf = font(BLACK_F, size)
        lines = wrap(d, headline, hf, COLW)
        if len(lines) <= 2 or (size <= 44 and len(lines) <= 3):
            break
        size -= 2
    y = py + 40 + 26
    for ln in lines:
        d.text((X0, y), ln, font=hf, fill=INK)
        y += int(size * 1.18)

    y += 16
    d.rectangle([X0, y, X0 + 84, y + 6], fill=ACCENT)
    sf = font(BOLD_F, 25)
    for i, ln in enumerate(wrap(d, subline, sf, COLW)[:2]):
        d.text((X0, y + 24 + i * 33), ln, font=sf, fill=INK)

    ff = font(BLACK_F, 28)
    d.text((W - 60 - d.textlength("pawa.world", font=ff), H - 62), "pawa.world", font=ff, fill=WHITE)
    img.save(out, "PNG", optimize=True)
    print("wrote", out, img.size)


if __name__ == "__main__":
    main()
