#!/usr/bin/env python3
"""Kreafy carousel builder - same style as published LinkedIn.pdf carousels.
Q17: Ek prompt mein poori app? (600 QA, Module 1)"""
from PIL import Image, ImageDraw, ImageFont
import textwrap, os

W, H = 1080, 1350
OUT = "."
ANTON = "/home/hatch/workspace/kreafy-social/fonts/ArchivoBlack.ttf"
SANS = "/home/hatch/workspace/kreafy-social/fonts/Poppins-Regular.ttf"
SANSB = "/home/hatch/workspace/kreafy-social/fonts/Poppins-Bold.ttf"
SEMI = "/home/hatch/workspace/kreafy-social/fonts/Poppins-SemiBold.ttf"
SCRIPT = "/home/hatch/workspace/kreafy-social/fonts/Pacifico.ttf"

CREAM = (253, 248, 238); GRID = (240, 227, 203); FADED = (250, 222, 196)
ORANGE = (249, 80, 0); BLACK = (20, 20, 20); GREY = (92, 92, 92)
GOLD = (255, 184, 0); PEACH = (255, 238, 220); SHADOW = (232, 219, 193)

def F(path, size): return ImageFont.truetype(path, size)

def wrap(draw, text, font, width):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=font) <= width: cur = t
        else: lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines

def base(page):
    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img)
    for x in range(0, W + 1, 54): d.line([(x, 0), (x, H)], fill=GRID, width=2)
    for y in range(0, H + 1, 54): d.line([(0, y), (W, y)], fill=GRID, width=2)
    d.text((64, H - 62), "TheAleBuilds × Kreafy", font=F(SANSB, 30), fill=(51, 51, 51))
    pg = f"{page:02d} / 05"
    d.text((W - 64 - d.textlength(pg, font=F(SANSB, 30)), H - 62), pg, font=F(SANSB, 30), fill=BLACK)
    return img, d

def header(d, label, faded, line_orange, line_black, sub=None):
    d.text((-10, 60), faded, font=F(ANTON, 235), fill=FADED)
    d.text((64, 168), label, font=F(SANSB, 37), fill=ORANGE)
    y = 235
    def hline(txt, color):
        global_y = None
        size = 104
        while d.textlength(txt, font=F(ANTON, size)) > W - 128 and size > 40: size -= 4
        d.text((64, y), txt, font=F(ANTON, size), fill=color)
        return size + 26
    y += hline(line_orange, ORANGE)
    if line_black:
        y += hline(line_black, BLACK)
    if sub:
        for ln in wrap(d, sub, F(SANS, 40), W - 128):
            d.text((64, y), ln, font=F(SANS, 40), fill=GREY); y += 52
    return y

def card(d, x, y, w, num, title, body, body_size=34):
    tf, bf = F(SANSB, 38), F(SEMI, body_size)
    lines = wrap(d, body, bf, w - 190)
    h = 44 + 52 + len(lines) * (body_size + 13) + 26
    d.rounded_rectangle([x + 7, y + 9, x + w + 7, y + h + 9], 26, fill=SHADOW)
    d.rounded_rectangle([x, y, x + w, y + h], 26, fill=(255, 255, 255))
    d.rounded_rectangle([x + w - 16, y + 8, x + w, y + h - 8], 8, fill=GOLD)
    d.ellipse([x + 26, y + 28, x + 98, y + 100], fill=ORANGE)
    nt = str(num); nf = F(SANSB, 34)
    d.text((x + 62 - d.textlength(nt, font=nf) / 2, y + 47), nt, font=nf, fill=(255, 255, 255))
    d.text((x + 122, y + 38), title, font=tf, fill=BLACK)
    ly = y + 102
    for ln in lines:
        d.text((x + 122, ly), ln, font=bf, fill=GREY); ly += body_size + 13
    return y + h

def misaal(d, x, y, w, text):
    f1, f2 = F(SANSB, 32), F(SANS, 36)
    lines = wrap(d, text, f2, w - 104)
    h = 40 + 44 + len(lines) * 50 + 22
    d.rounded_rectangle([x, y, x + w, y + h], 22, fill=PEACH)
    d.text((x + 52, y + 26), "MISAAL", font=f1, fill=ORANGE)
    ly = y + 78
    for ln in lines:
        d.text((x + 52, ly), ln, font=f2, fill=(51, 51, 51)); ly += 50
    return y + h

def punch(d, y, text):
    f = F(SANSB, 42)
    lines = wrap(d, text, f, W - 190)
    if y + len(lines) * 56 > 1268: y = 1268 - len(lines) * 56
    d.rounded_rectangle([64, y + 4, 78, y + 4 + len(lines) * 56 - 12], 7, fill=ORANGE)
    ly = y
    for ln in lines:
        d.text((104, ly), ln, font=f, fill=BLACK); ly += 56
    return ly


def sparkle(d, cx, cy, r, color=(255, 184, 0)):
    d.polygon([(cx, cy - r), (cx + r * 0.22, cy - r * 0.22), (cx + r, cy), (cx + r * 0.22, cy + r * 0.22),
               (cx, cy + r), (cx - r * 0.22, cy + r * 0.22), (cx - r, cy), (cx - r * 0.22, cy - r * 0.22)], fill=color)

def header_mix(d, label, faded, lines, sub=None, hs0=100, ss0=122):
    d.text((-10, 60), faded, font=F(ANTON, 235), fill=FADED)
    d.text((64, 168), label, font=F(SANSB, 37), fill=ORANGE)
    y = 238
    for line in lines:
        hs, ss = hs0, ss0
        def total(hs, ss):
            return sum(d.textlength(t, font=F(ANTON if st == "head" else SCRIPT, hs if st == "head" else ss)) for t, st, c in line)
        while total(hs, ss) > W - 128 and hs > 40: hs -= 4; ss -= 5
        x = 64
        for t, st, c in line:
            if st == "head":
                d.text((x, y), t, font=F(ANTON, hs), fill=c); x += d.textlength(t, font=F(ANTON, hs))
            else:
                d.text((x, y - 26), t, font=F(SCRIPT, ss), fill=c); x += d.textlength(t, font=F(SCRIPT, ss))
        y += 148 if any(st == 'script' for _, st, _ in line) else 132
    if sub:
        for ln in wrap(d, sub, F(SANS, 40), W - 128):
            d.text((64, y), ln, font=F(SANS, 40), fill=GREY); y += 52
    return y

def punch_sticker(d, y, text):
    f = F(SANSB, 42)
    lines = wrap(d, text, f, W - 220)
    if y + len(lines) * 58 > 1268: y = 1268 - len(lines) * 58
    ly = y
    for ln in lines:
        w = d.textlength(ln, font=f)
        d.rounded_rectangle([88, ly + 4, 100 + w + 14, ly + 54], 10, fill=ORANGE)
        d.text((104, ly), ln, font=f, fill=(255, 255, 255)); ly += 58
    return ly

def sticker(img, x, y, text, angle=-6):
    f = F(SANSB, 28)
    tmp = Image.new("RGBA", (520, 90), (0, 0, 0, 0))
    td = ImageDraw.Draw(tmp)
    w = td.textlength(text, font=f)
    td.rounded_rectangle([10, 10, 26 + w, 72], 31, fill=(20, 20, 20))
    td.text((28, 26), text, font=f, fill=(255, 184, 0))
    tmp = tmp.crop((0, 0, int(36 + w), 90)).rotate(angle, expand=True, resample=Image.BICUBIC)
    img.paste(tmp, (x, y), tmp)



def hookline(d, y, lines):
    """Psychology hook line: bold black text, key word orange highlight par white mein."""
    f = F(SANSB, 43)
    for line in lines:
        x = 64
        for text, hl in line:
            w = d.textlength(text, font=f)
            if hl:
                d.rounded_rectangle([x - 4, y + 2, x + w + 6, y + 54], 9, fill=ORANGE)
                d.text((x, y), text, font=f, fill=(255, 255, 255))
            else:
                d.text((x, y), text, font=f, fill=BLACK)
            x += w
        y += 58
    return y
