#!/usr/bin/env python3
"""Update Homaclo prices. Run from the repo root: python3 tool/update_prices.py
Discounts are not changed. Leftover matches are saved to tool/price_report.txt."""
import pathlib
import re

TANKS = [("500L", 1000, 799), ("750L", 1500, 999), ("1000L", 1800, 1299),
         ("1500L", 2000, 1599), ("2000L", 2500, 1999)]

EDITS = {
    "web/site/app.js": [
        (",".join(f"'{s}':{o}" for s, o, _ in TANKS),
         ",".join(f"'{s}':{n}" for s, _, n in TANKS)),
        ('<b>₹1,000</b><span class="muted">Starting price',
         '<b>₹799</b><span class="muted">Starting price'),
    ],
    "lib/presentation/booking_screen/widgets/booking_step1_widget.dart": [
        (f"'{s}': {o},", f"'{s}': {n},") for s, o, n in TANKS
    ],
    "lib/services/solar_cart.dart": [
        ("pricePerPanel = 100;", "pricePerPanel = 80;"),
        ("repairPrice = 1000;", "repairPrice = 799;"),
        ("panels x ₹100", "panels x ₹80"),
        ("flat ₹1,000", "flat ₹799"),
    ],
}

for name, pairs in EDITS.items():
    path = pathlib.Path(name)
    text = path.read_text(encoding="utf-8")
    for old, new in pairs:
        if old in text:
            text = text.replace(old, new)
        elif new not in text:
            print(f"NOT FOUND in {name}: {old}")
    path.write_text(text, encoding="utf-8")
    print(f"done: {name}")

# List every other place that may still show an old price.
OLD = r"(?:1,?000|1,?500|1,?800|2,?000|2,?500|100|400|500)(?![\d,])"
LEFT = re.compile(
    r"(?:₹|&#8377;|\\u20b9|Rs\.?|(?:price|rate)\w*[\"']?\s*[:=])\s*[\"']?" + OLD,
    re.IGNORECASE)
SKIP = {".git", "build", "node_modules", "attached_assets", ".dart_tool", "tool"}
TYPES = {".dart", ".js", ".ts", ".html", ".json", ".xml", ".md", ".sql"}

report = []
for path in sorted(pathlib.Path(".").rglob("*")):
    if path.suffix not in TYPES or SKIP & set(path.parts) or not path.is_file():
        continue
    lines = path.read_text(encoding="utf-8", errors="ignore").splitlines()
    for number, line in enumerate(lines, 1):
        for match in LEFT.finditer(line):
            start = max(match.start() - 40, 0)
            report.append(f"{path}:{number}: {line[start:match.end() + 40].strip()}")

pathlib.Path("tool/price_report.txt").write_text("\n".join(report) + "\n", encoding="utf-8")
print(f"\n{len(report)} lines to check, saved in tool/price_report.txt")
