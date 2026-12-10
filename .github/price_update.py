"""One-off: apply the December 2026 Homaclo price list. Run from the repo root.

Safe version of the original script:
  * a text that is not found is REPORTED (not fatal) so one miss cannot block the rest
  * if anything unexpected crashes, every change is rolled back (git checkout)
  * a report with every miss and every leftover OLD price is written to
    .github/price_update_report.txt
New prices: tanks 500L 799 / 750L 999 / 1000L 1299 / 1500L 1599 / 2000L 1999,
solar panel 80 per panel (min 5 panels), solar repair 799.
"""
import pathlib
import re
import subprocess
import traceback

P = pathlib.Path
MISSING = []
APPLIED = []


def sub(f, old, new):
    p = P(f)
    if not p.exists():
        MISSING.append(f"{f}: FILE NOT FOUND")
        return False
    t = p.read_text(encoding="utf-8")
    if old not in t:
        MISSING.append(f"{f}: text not found -> {old[:80]!r}")
        return False
    p.write_text(t.replace(old, new), encoding="utf-8")
    APPLIED.append(f"{f}: {old[:60]!r} -> {new[:60]!r}")
    return True


TANK = {"1,000": "799", "1,500": "999", "1,800": "1,299", "2,000": "1,599", "2,500": "1,999"}
RAW = {"1000": "799", "1500": "999", "1800": "1299", "2000": "1599", "2500": "1999"}
SIZES = ["500", "750", "1000", "1500", "2000"]


def apply_all():
    # derived amounts, third-party figure and review text
    cost = "web/site/solar-panel-cleaning-cost-and-frequency-satna/index.html"
    sub(cost, "10 \u00d7 \u20b9100 = \u20b91,000", "10 \u00d7 \u20b980 = \u20b9800")
    sub(cost, "8 \u00d7 \u20b9100 = \u20b9800. With 12 panels it is \u20b91,200",
        "8 \u00d7 \u20b980 = \u20b9640. With 12 panels it is \u20b9960")
    held = sub(cost, "About \u20b91,800 a year", "@@THIRDPARTY@@")
    sub("web/site/solar-panel-ki-safai-aur-repair-satna/index.html",
        "10 \u00d7 \u20b9100 = \u20b91,000", "10 \u00d7 \u20b980 = \u20b9800")
    sub("web/site/solar-panel-cleaning-satna/index.html", "10 panels = \u20b91,000", "10 panels = \u20b9800")
    blog = "web/site/blog/water-tank-cleaning-cost-satna/index.html"
    for size, price, old, new in zip(SIZES, TANK, ["2.00", "2.00", "1.80", "1.33", "1.25"],
                                     ["1.60", "1.33", "1.30", "1.07", "1.00"]):
        sub(blog, f"<td>{size} litres</td><td>\u20b9{price}</td><td>\u20b9{old}</td>",
            f"<td>{size} litres</td><td>\u20b9{TANK[price]}</td><td>\u20b9{new}</td>")
    for f in ["web/site/reviews.js", "lib/presentation/reviews_screen/reviews_screen.dart"]:
        sub(f, " \u20b9100 per panel ka rate bilkul theek laga.", "")
        sub(f, "The \u20b91,000 service charge was reasonable. ", "")

    # text amounts and structured data
    for f in subprocess.check_output(["git", "ls-files", "web", "lib", "tool"]).decode().split("\n"):
        f = f.strip()
        if not f or f == "tool/update_prices.py" or not f.endswith((".html", ".js", ".dart", ".py")):
            continue
        o = t = P(f).read_text(encoding="utf-8")
        t = re.sub(r"(\u20b9|Rs )(1,000|1,500|1,800|2,000|2,500)(?!\d|,\d)",
                   lambda m: m[1] + TANK[m[2]], t)
        t = re.sub(r"\u20b9100(?= per panel| \u092a\u094d\u0930\u0924\u093f \u092a\u0948\u0928\u0932| per Panel| / panel)", "\u20b980", t)
        if f.endswith(".html"):
            t = re.sub(r'"price":"(1000|1500|1800|2000|2500)"', lambda m: f'"price":"{RAW[m[1]]}"', t)
            t = t.replace('"price":"100"', '"price":"80"')
            t = t.replace('"priceRange":"\u20b91000 - \u20b92500"', '"priceRange":"\u20b9799 - \u20b91999"')
        if t != o:
            P(f).write_text(t, encoding="utf-8")
            APPLIED.append(f"{f}: text prices rewritten")
    if held:
        sub(cost, "@@THIRDPARTY@@", "About \u20b91,800 a year")

    # price constants
    sub("web/site/app.js", "'500L':1000,'750L':1500,'1000L':1800,'1500L':2000,'2000L':2500",
        "'500L':799,'750L':999,'1000L':1299,'1500L':1599,'2000L':1999")
    sub("web/site/repair.js", "PRICE=1000;", "PRICE=799;")
    sub("web/site/final.js", "panels x \u20b9100", "panels x \u20b980")
    sub("web/site/final.js", "PP=100,", "PP=80,")
    chips = "lib/presentation/home_screen/widgets/home_price_chips_widget.dart"
    for s, (o, n) in zip(SIZES, RAW.items()):
        for i in (1, 4, 5):
            sub(f"lib/presentation/booking_screen/widgets/booking_step{i}_widget.dart",
                f"'{s}L': {o},", f"'{s}L': {n},")
        sub(chips, f"'size': '{s}L', 'price': {o}}}", f"'size': '{s}L', 'price': {n}}}")
    # old formatter printed 1299 as "1.3,299"
    t, count = re.subn(
        r"return '\u20b9\$\{\(price / 1000\).*?\n",
        lambda m: "return '\u20b9${price ~/ 1000},${(price % 1000).toString().padLeft(3, '0')}';\n",
        P(chips).read_text(encoding="utf-8"))
    if count == 1:
        P(chips).write_text(t, encoding="utf-8")
        APPLIED.append(f"{chips}: price formatter fixed")
    else:
        MISSING.append(f"{chips}: price formatter line not found")
    sub("lib/presentation/home_screen/widgets/home_web_sections.dart",
        "value: 1000, label: 'Starting price'", "value: 799, label: 'Starting price'")
    cart = "lib/services/solar_cart.dart"
    sub(cart, "pricePerPanel = 100;", "pricePerPanel = 80;")
    sub(cart, "repairPrice = 1000;", "repairPrice = 799;")
    sub(cart, "panels x \u20b9100", "panels x \u20b980")

    # web cache, app build number, old helper script
    sub("web/site/sw.js", "mx-static-v23", "mx-static-v24")
    sub("pubspec.yaml", "version: 1.0.0+68", "version: 1.0.0+69")
    P("tool/update_prices.py").unlink(missing_ok=True)


def leftovers():
    old = re.compile(
        r"(?:\u20b9|Rs\.? ?)(?:1,?000|1,?500|1,?800|2,?000|2,?500)(?![\d])"
        r"|\"[A-Za-z]*[pP]rice\"\s*:\s*\"?(?:1000|1500|1800|2000|2500|100)\"?(?![\d.])"
        r"|\u20b9\s?100(?=[^\d,\n]{0,30}(?:panel|Panel|\u092a\u0948\u0928\u0932))"
        r"|(?:panel|Panel|\u092a\u0948\u0928\u0932)[^\n]{0,30}\u20b9\s?100(?![\d,])"
    )
    out = []
    for f in subprocess.check_output(["git", "ls-files", "web", "lib", "tool", "supabase"]).decode().split("\n"):
        f = f.strip()
        if not f or not f.endswith((".html", ".js", ".dart", ".py", ".sql", ".json", ".md", ".xml")):
            continue
        try:
            lines = P(f).read_text(encoding="utf-8").split("\n")
        except Exception:
            continue
        for n, line in enumerate(lines, 1):
            if old.search(line):
                out.append(f"{f}:{n}: {line.strip()[:160]}")
    return out


def main():
    status = "OK"
    try:
        apply_all()
    except Exception:
        status = "CRASHED - all changes rolled back"
        subprocess.call(["git", "checkout", "--", "."])
        MISSING.append(traceback.format_exc())
        APPLIED.clear()
    left = leftovers()
    rep = [f"STATUS: {status}", "", f"APPLIED ({len(APPLIED)}):"] + APPLIED
    rep += ["", f"NOT FOUND / PROBLEMS ({len(MISSING)}):"] + MISSING
    rep += ["", f"LEFTOVER OLD-PRICE LINES ({len(left)}):"] + left[:400]
    P(".github/price_update_report.txt").write_text("\n".join(rep) + "\n", encoding="utf-8")
    print("\n".join(rep[:60]))


main()
