#!/usr/bin/env python3
"""KITAMEN house OG/featured banner: text-only 1200x630, dark + red.
Usage: og_gen.py OUT.png EYEBROW HEADLINE SUBLINE TAG
Layout (per docs house style): 8px red top bar -> red rounded-pill eyebrow ->
auto-fit Arial Black headline (<=3 lines) -> short red rule -> muted subline ->
footer: white KITAMEN wordmark + muted kitamen.my (left), red tag (right).
"""
import sys
from PIL import Image, ImageDraw, ImageFont

W, H = 1200, 630
BG = (14, 15, 18)
ACCENT = (255, 59, 70)
WHITE = (245, 246, 248)
MUTED = (150, 154, 162)
M = 74

BLACK_F = "/System/Library/Fonts/Supplemental/Arial Black.ttf"
BOLD_F = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"
FALLBACK = "/System/Library/Fonts/Helvetica.ttc"


def font(path, size):
    try:
        return ImageFont.truetype(path, size)
    except Exception:
        return ImageFont.truetype(FALLBACK, size)


def wrap(draw, text, f, maxw):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=f) <= maxw:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def main():
    out, eyebrow, headline, subline, tag = sys.argv[1:6]
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)

    # top bar
    d.rectangle([0, 0, W, 8], fill=ACCENT)

    # eyebrow pill
    ef = font(BOLD_F, 24)
    et = eyebrow.upper()
    tw = d.textlength(et, font=ef)
    px, py, ph = M, 132, 46
    d.rounded_rectangle([px, py, px + tw + 44, py + ph], radius=ph // 2, fill=ACCENT)
    d.text((px + 22, py + 9), et, font=ef, fill=(255, 255, 255))

    # headline, auto-fit to <=3 lines
    maxw = W - 2 * M
    size = 86
    while size >= 44:
        hf = font(BLACK_F, size)
        lines = wrap(d, headline, hf, maxw)
        if len(lines) <= 3:
            break
        size -= 4
    lh = int(size * 1.16)
    y = py + ph + 44
    for ln in lines:
        d.text((M, y), ln, font=hf, fill=WHITE)
        y += lh

    # red rule
    ry = y + 18
    d.rectangle([M, ry, M + 120, ry + 7], fill=ACCENT)

    # subline (guard against the footer)
    if subline and (ry + 30 + 30) <= (H - 96):
        d.text((M, ry + 30), subline, font=font(BOLD_F, 29), fill=MUTED)

    # footer
    fy = H - 72
    wf = font(BLACK_F, 30)
    d.text((M, fy), "KITAMEN", font=wf, fill=WHITE)
    wlen = d.textlength("KITAMEN", font=wf)
    d.text((M + wlen + 16, fy + 8), "kitamen.my", font=font(BOLD_F, 22), fill=MUTED)
    if tag:
        tf = font(BLACK_F, 26)
        tl = d.textlength(tag, font=tf)
        d.text((W - M - tl, fy + 3), tag, font=tf, fill=ACCENT)

    img.save(out, "PNG")
    print("wrote", out, img.size)


if __name__ == "__main__":
    main()
