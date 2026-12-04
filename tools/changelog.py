#!/usr/bin/env python3
"""Add a noticeable change to the changelog, grouped by date (default: today, Riyadh time).
    python3 tools/changelog.py "Slower engineer voice." ["Another change."] [--date YYYY-MM-DD] [--title "Short title"]
Entries on the same date join one block; the page shows newest dates first. Rebuild afterwards."""
import argparse, datetime as dt, json
from pathlib import Path
P = Path(__file__).resolve().parent.parent / "src" / "changelog.json"
ap = argparse.ArgumentParser()
ap.add_argument("items", nargs="+")
ap.add_argument("--date", default=(dt.datetime.utcnow() + dt.timedelta(hours=3)).date().isoformat())
ap.add_argument("--title")
a = ap.parse_args()
log = json.loads(P.read_text()) if P.exists() else []
block = next((b for b in log if b["date"] == a.date), None)
if block is None:
    block = {"date": a.date, "title": a.title or "Updates", "items": []}
    log.append(block)
elif a.title:
    block["title"] = a.title
for it in a.items:
    if it not in block["items"]:
        block["items"].append(it)
log.sort(key=lambda b: b["date"], reverse=True)
P.write_text(json.dumps(log, ensure_ascii=False, indent=1))
print(f"{a.date}: {len(block['items'])} item(s)")
