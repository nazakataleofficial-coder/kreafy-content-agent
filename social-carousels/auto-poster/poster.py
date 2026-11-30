#!/usr/bin/env python3
"""Kreafy Auto-Poster — Route 2 (GitHub Actions + official APIs).

Kaam: posting_schedule_200.csv se wo posts uthata hai jo due hain
(date/time PKT guzar chuka, status READY), har platform ki official API se
post karta hai, receipt mehfooz karta hai, aur jab chaaron platforms ho
jayen to folder queue/ -> uploaded/ move karke CSV status POSTED kar deta hai.

Usool:
- Koi per-post permission NAHI. Yeh script GitHub ke cloud par khud chalta hai.
- Dobara post NAHI: posted_state.json har platform ki kamyabi yaad rakhta hai.
- Ek platform fail ho to baqi rukte NAHI; fail wala agle run mein retry hota hai.
- Catch-up: missed post (masalan token mara hua tha) agle run mein khud uth jati hai.
- Default mode DRY-RUN hai. Live sirf tab jab AUTO_POSTER_MODE=live ho
  (GitHub repo variable) — setup mukammal honay tak kuch live nahi jayega.
- Secret missing ho to wo platform SKIP hota hai, crash nahi.

Paths (env se override ho sakte hain, local test ke liye):
  CONTENT_BASE  — wo folder jisme posting_schedule_200.csv aur queue/ hain
                  (default: is file ke parent ka parent = social-carousels/)
  STATE_FILE, RECEIPTS_FILE, ALERTS_FILE — default: isi auto-poster folder mein
"""

import csv
import json
import os
import shutil
import sys
from datetime import datetime
from zoneinfo import ZoneInfo

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from platforms import linkedin, meta, x as x_platform  # noqa: E402
from platforms.common import MissingSecret, PosterError  # noqa: E402

PKT = ZoneInfo("Asia/Karachi")
AUTO_DIR = os.path.dirname(os.path.abspath(__file__))
SOCIAL_DIR = os.path.dirname(AUTO_DIR)
CONTENT_BASE = os.environ.get("CONTENT_BASE", SOCIAL_DIR)
SCHEDULE_CSV = os.environ.get("SCHEDULE_CSV", os.path.join(CONTENT_BASE, "posting_schedule_200.csv"))
STATE_FILE = os.environ.get("STATE_FILE", os.path.join(AUTO_DIR, "posted_state.json"))
RECEIPTS_FILE = os.environ.get("RECEIPTS_FILE", os.path.join(AUTO_DIR, "receipts.jsonl"))
ALERTS_FILE = os.environ.get("ALERTS_FILE", os.path.join(AUTO_DIR, "alerts.json"))

# CSV ke "platforms" column ke naam -> (key, caption file, post function)
PLATFORMS = {
    "LinkedIn": ("linkedin", "linkedin_caption.txt", linkedin.post),
    "Facebook": ("facebook", "facebook_caption.txt", meta.post_facebook),
    "Instagram": ("instagram", "instagram_caption.txt", meta.post_instagram),
    "X": ("x", "x_caption.txt", x_platform.post),
}

alerts = []


def alert(message):
    print(f"  [ALERT] {message}")
    alerts.append({"at": datetime.now(PKT).isoformat(), "message": message})


def load_state():
    if os.path.exists(STATE_FILE):
        with open(STATE_FILE, encoding="utf-8") as f:
            return json.load(f)
    return {}


def save_state(state):
    with open(STATE_FILE, "w", encoding="utf-8") as f:
        json.dump(state, f, ensure_ascii=False, indent=1)


def append_receipt(receipt):
    with open(RECEIPTS_FILE, "a", encoding="utf-8") as f:
        f.write(json.dumps(receipt, ensure_ascii=False) + "\n")


def load_package(folder_rel):
    """queue ke ek folder se captions + slides uthata hai."""
    folder_abs = os.path.join(CONTENT_BASE, folder_rel)
    if not os.path.isdir(folder_abs):
        return None
    slides = sorted(
        os.path.join(folder_abs, name)
        for name in os.listdir(folder_abs)
        if name.startswith("slide-") and name.endswith(".png")
    )
    repo_paths = [
        f"social-carousels/{folder_rel}/{os.path.basename(p)}" for p in slides
    ]
    captions = {}
    for _name, (key, caption_file, _fn) in PLATFORMS.items():
        path = os.path.join(folder_abs, caption_file)
        captions[key] = ""
        if os.path.exists(path):
            with open(path, encoding="utf-8") as f:
                captions[key] = f.read().strip()
    return {"folder_abs": folder_abs, "slides": slides, "repo_paths": repo_paths, "captions": captions}


def check_linkedin_token_age():
    """Din-50 warning: LinkedIn token 60 din mein expire hota hai."""
    issued = os.environ.get("LINKEDIN_TOKEN_ISSUED_ON", "").strip()
    if not issued:
        return
    try:
        issued_date = datetime.strptime(issued, "%Y-%m-%d").date()
    except ValueError:
        alert(f"LINKEDIN_TOKEN_ISSUED_ON ki date ghalat format mein hai: {issued}")
        return
    age = (datetime.now(PKT).date() - issued_date).days
    if age >= 50:
        alert(
            f"LinkedIn token {age} din purana hai — 60 din par expire ho jayega. "
            "README-SETUP.md ke LinkedIn hisse se 2-minute re-connect kar lo."
        )


def main():
    live = os.environ.get("AUTO_POSTER_MODE", "dry-run").strip().lower() == "live" or "--live" in sys.argv
    now = datetime.now(PKT)
    print(f"Auto-Poster run — {now.strftime('%Y-%m-%d %H:%M')} PKT — mode: {'LIVE' if live else 'DRY-RUN'}")

    check_linkedin_token_age()

    if not os.path.exists(SCHEDULE_CSV):
        print(f"Schedule CSV nahi mili: {SCHEDULE_CSV}")
        return 1

    with open(SCHEDULE_CSV, encoding="utf-8") as f:
        rows = list(csv.DictReader(f))

    state = load_state()
    changed_csv = False
    posted_count = 0

    for row in rows:
        if row.get("status", "").strip() != "READY":
            continue
        try:
            slot = datetime.combine(
                datetime.strptime(row["date"].strip(), "%Y-%m-%d").date(),
                datetime.strptime(row["time_pkt"].strip(), "%H:%M").time(),
                tzinfo=PKT,
            )
        except (ValueError, KeyError) as e:
            alert(f"CSV ki ek row ki date/time parhi nahi gayi: {row} ({e})")
            continue
        if slot > now:
            continue  # abhi due nahi

        key = f"{row['date']}|{row['time_pkt']}|{row['q_no']}"
        label = f"Q{row['q_no']} ({row['date']} {row['time_pkt']}) — {row.get('title', '')}"
        package = load_package(row["folder"].strip())
        if package is None:
            alert(f"{label}: package folder nahi mila ({row['folder']}) — content repo mein sync karna baqi hai?")
            continue
        if not package["slides"]:
            alert(f"{label}: folder mein slides nahi milein")
            continue

        wanted = [p.strip() for p in row.get("platforms", "").split(",") if p.strip()]
        row_state = state.setdefault(key, {})
        all_done = True

        for platform_name in wanted:
            if platform_name not in PLATFORMS:
                print(f"  [?] {label}: naamaloom platform '{platform_name}' — skip")
                continue
            pkey, _caption_file, post_fn = PLATFORMS[platform_name]
            if row_state.get(pkey, {}).get("status") == "posted":
                continue  # pehle ho chuka hai, dobara nahi
            caption = package["captions"].get(pkey, "")
            if not caption:
                alert(f"{label}: {platform_name} ki caption file khali/missing hai")
                all_done = False
                continue
            if not live:
                print(f"  [DRY-RUN] {label} -> {platform_name} post hoti (caption {len(caption)} chars, {len(package['slides'])} slides)")
                continue
            try:
                receipt = post_fn(
                    {"caption": caption, "slides": package["slides"], "repo_paths": package["repo_paths"]}
                )
            except MissingSecret as e:
                print(f"  [SKIP] {label} -> {platform_name}: {e}")
                all_done = False
                continue
            except PosterError as e:
                alert(f"{label} -> {platform_name} FAIL: {e}")
                all_done = False
                continue
            row_state[pkey] = {
                "status": "posted",
                "id": receipt.get("id", ""),
                "url": receipt.get("url", ""),
                "at": datetime.now(PKT).isoformat(),
            }
            append_receipt({"key": key, "platform": pkey, **row_state[pkey]})
            print(f"  [OK] {label} -> {platform_name}: {receipt.get('url') or receipt.get('id')}")
            posted_count += 1

        if live and all_done and wanted:
            # Chaaron platforms mukammal — folder archive + CSV status update
            dest = os.path.join(CONTENT_BASE, "uploaded", os.path.basename(row["folder"].strip()))
            try:
                os.makedirs(os.path.dirname(dest), exist_ok=True)
                shutil.move(package["folder_abs"], dest)
            except OSError as e:
                alert(f"{label}: folder uploaded/ mein move nahi hua: {e}")
                continue
            row["status"] = "POSTED"
            changed_csv = True
            print(f"  [DONE] {label}: folder uploaded/ mein gaya, CSV status POSTED")

    if live:
        save_state(state)
        if changed_csv:
            tmp = SCHEDULE_CSV + ".tmp"
            with open(SCHEDULE_CSV, encoding="utf-8") as f:
                fieldnames = next(csv.reader(f))
            with open(tmp, "w", encoding="utf-8", newline="") as f:
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                writer.writeheader()
                writer.writerows(rows)
            os.replace(tmp, SCHEDULE_CSV)
        with open(ALERTS_FILE, "w", encoding="utf-8") as f:
            json.dump(alerts, f, ensure_ascii=False, indent=1)

    print(f"Run khatam. Is run mein {posted_count} posts huin, {len(alerts)} alerts.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
