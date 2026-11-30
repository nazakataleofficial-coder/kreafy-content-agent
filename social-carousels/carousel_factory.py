#!/usr/bin/env python3
"""Kreafy carousel factory — locked v4 style + psychology hook covers.
Usage: python3 carousel_factory.py <content.json> <outdir>"""
import sys, os, json
sys.path.insert(0, "/home/hatch/workspace/kreafy-social")
from carousel_template import *
import carousel_template as T

C = {"O": ORANGE, "B": BLACK}

def lines(spec):
    return [[(t, k, C[c]) for (t, k, c) in line] for line in spec]

def hook(spec):
    return [[(t, bool(h)) for (t, h) in line] for line in spec]

def cta(d, y, label, big, small1):
    d.rounded_rectangle([71, y + 9, 71 + W - 135, y + 219], 26, fill=SHADOW)
    d.rounded_rectangle([64, y, 64 + W - 128, y + 210], 26, fill=(255, 255, 255))
    d.rounded_rectangle([64, y + 8, 80, y + 202], 8, fill=GOLD)
    d.text((118, y + 28), label, font=F(SANSB, 31), fill=ORANGE)
    d.text((118, y + 68), big, font=F(ANTON, 66), fill=BLACK)
    d.text((118, y + 152), small1, font=F(SANSB, 34), fill=GREY)
    return y + 210

def build(cfg, outdir):
    os.makedirs(outdir, exist_ok=True)
    q = cfg["q"]
    # Page 1 cover
    img, d = base(1)
    y = header_mix(d, f"AI SE APP BANANA \u2022 SAWAL {q:02d}", cfg["faded"],
                   lines(cfg["cover_head"]), None, hs0=112, ss0=134)
    sparkle(d, 978, 210, 30); sparkle(d, 920, 268, 18)
    y = hookline(d, y + cfg.get("hook_gap", 30), hook(cfg["hook"]))
    y += 22
    top1 = y
    y = card(d, 64, y, W - 128, "01", cfg["a_title"], cfg["a_short"], 36)
    y += 28
    y = card(d, 64, y, W - 128, "02", cfg["b_title"], cfg["b_short"], 36)
    if cfg.get("sticker"):
        sticker(img, cfg.get("sticker_x", 560), top1 - 30, cfg["sticker"])
    d.rounded_rectangle([64, y + 44, 400, y + 108], 32, fill=ORANGE)
    d.text((94, y + 58), "SWIPE KAREIN »", font=F(SANSB, 32), fill=(255, 255, 255))
    d.text((424, y + 50), "farq samjhein!", font=F(SCRIPT, 40), fill=ORANGE)
    img.save(f"{outdir}/slide-1.png")
    # Page 2 (A side)
    img, d = base(2)
    y = header_mix(d, cfg["p2_kicker"], cfg["p2_faded"], lines(cfg["p2_head"]))
    sparkle(d, 962, 196, 26)
    y += 18
    y = card(d, 64, y, W - 128, "01", cfg["a_title"], cfg["p2_body"])
    y += 30
    y = misaal(d, 64, y, W - 128, cfg["p2_misaal"])
    if cfg.get("p2_sticker"):
        punch_sticker(d, max(1090, y + 42), cfg["p2_punch"])
    else:
        punch(d, max(1090, y + 42), cfg["p2_punch"])
    img.save(f"{outdir}/slide-2.png")
    # Page 3 (B side)
    img, d = base(3)
    y = header_mix(d, cfg["p3_kicker"], cfg["p3_faded"], lines(cfg["p3_head"]))
    sparkle(d, 962, 196, 26); sparkle(d, 908, 250, 16)
    y += 18
    y = card(d, 64, y, W - 128, "02", cfg["b_title"], cfg["p3_body"])
    y += 30
    y = misaal(d, 64, y, W - 128, cfg["p3_misaal"])
    if cfg.get("p3_sticker"):
        punch_sticker(d, max(1090, y + 42), cfg["p3_punch"])
    else:
        punch(d, max(1090, y + 42), cfg["p3_punch"])
    img.save(f"{outdir}/slide-3.png")
    # Page 4 (Farq)
    img, d = base(4)
    y = header_mix(d, "ASAAN MISAAL", "FARQ",
                   [[("FARQ ", "head", ORANGE), ("saaf", "script", BLACK), (" HAI.", "head", ORANGE)],
                    [(cfg["p4_line2"], "head", BLACK)]])
    sparkle(d, 962, 196, 26)
    y += 16
    y = card(d, 64, y, W - 128, "01", cfg["a_title"], cfg["p4_a"], 35)
    y += 28
    y = card(d, 64, y, W - 128, "02", cfg["b_title"], cfg["p4_b"], 35)
    punch_sticker(d, max(1090, y + 42), cfg["p4_question"])
    img.save(f"{outdir}/slide-4.png")
    # Page 5 CTA
    img, d = base(5)
    y = header_mix(d, "CONCEPT CLEAR?", "SEEKHO",
                   [[("CONCEPT", "head", ORANGE)], [("clear?", "script", BLACK)]],
                   "AI se apps, SaaS aur websites banana seekhein.")
    sparkle(d, 962, 196, 26); sparkle(d, 908, 250, 16)
    y += 30
    y = cta(d, y, "YOUTUBE PAR SUBSCRIBE KAREIN", "TheAleBuilds", "youtube.com/@TheAleBuilds")
    y += 30
    y = cta(d, y, "BUSINESS KE LIYE WEBSITE, APP YA AI AUTOMATION?", "Kreafy visit karein", "kreafy.online  |  Nazakat Ale")
    punch(d, y + 36, "Full 600 Q&A chahiye? Comment mein START likho.")
    img.save(f"{outdir}/slide-5.png")
    slides = [Image.open(f"{outdir}/slide-{i}.png") for i in range(1, 6)]
    slides[0].save(f"{outdir}/LinkedIn.pdf", save_all=True, append_images=slides[1:])
    # Captions
    tags = cfg.get("tags", "#VibeCoding #AIAppDevelopment #TheAleBuilds #Kreafy")
    li = f"""{cfg['cap_hook']}

{cfg['cap_body']}

{cfg['cap_q']}

AI se apps, SaaS aur websites banana seekhein.
YouTube: youtube.com/@TheAleBuilds
Business: kreafy.online

Full 600 Q&A guide chahiye to comment mein START likho.

{tags}
"""
    open(f"{outdir}/linkedin_caption.txt", "w").write(li)
    ig = f"""{cfg['cap_hook']}

{cfg['cap_body']}

{cfg['cap_q']}
Full 600 Q&A chahiye to START likho.

AI se apps, SaaS aur websites banana seekhein.
YouTube: @TheAleBuilds
Business: kreafy.online

{tags}
"""
    open(f"{outdir}/instagram_caption.txt", "w").write(ig)
    open(f"{outdir}/facebook_caption.txt", "w").write(li.replace("Full 600 Q&A guide chahiye to comment mein START likho.\n\n", ""))
    x = f"""{cfg['cap_hook']}

{cfg['cap_x']}

{cfg['cap_q']}

#VibeCoding #TheAleBuilds
"""
    open(f"{outdir}/x_caption.txt", "w").write(x)
    print("built", outdir)

if __name__ == "__main__":
    cfgs = json.load(open(sys.argv[1]))
    if isinstance(cfgs, dict): cfgs = [cfgs]
    for cfg in cfgs:
        build(cfg, os.path.join(sys.argv[2], cfg["slug"]))
