"""One-off: apply the December 2026 Homaclo price list. Run from the repo root."""
import pathlib
import re
import subprocess

P = pathlib.Path


def sub(f, old, new):
    t = P(f).read_text(encoding="utf-8")
    assert old in t, (f, old)
    P(f).write_text(t.replace(old, new), encoding="utf-8")


TANK = {"1,000": "799", "1,500": "999", "1,800": "1,299", "2,000": "1,599", "2,500": "1,999"}
RAW = {"1000": "799", "1500": "999", "1800": "1299", "2000": "1599", "2500": "1999"}
SIZES = ["500", "750", "1000", "1500", "2000"]

# derived amounts, third-party figure and review text
cost = "web/site/solar-panel-cleaning-cost-and-frequency-satna/index.html"
sub(cost, "10 × ₹100 = ₹1,000", "10 × ₹80 = ₹800")
sub(cost, "8 × ₹100 = ₹800. With 12 panels it is ₹1,200", "8 × ₹80 = ₹640. With 12 panels it is ₹960")
sub(cost, "About ₹1,800 a year", "@@THIRDPARTY@@")
sub("web/site/solar-panel-ki-safai-aur-repair-satna/index.html", "10 × ₹100 = ₹1,000", "10 × ₹80 = ₹800")
sub("web/site/solar-panel-cleaning-satna/index.html", "10 panels = ₹1,000", "10 panels = ₹800")
blog = "web/site/blog/water-tank-cleaning-cost-satna/index.html"
for size, price, old, new in zip(SIZES, TANK, ["2.00", "2.00", "1.80", "1.33", "1.25"],
                                 ["1.60", "1.33", "1.30", "1.07", "1.00"]):
    sub(blog, f"<td>{size} litres</td><td>₹{price}</td><td>₹{old}</td>",
        f"<td>{size} litres</td><td>₹{TANK[price]}</td><td>₹{new}</td>")
for f in ["web/site/reviews.js", "lib/presentation/reviews_screen/reviews_screen.dart"]:
    sub(f, " ₹100 per panel ka rate bilkul theek laga.", "")
    sub(f, "The ₹1,000 service charge was reasonable. ", "")

# text amounts and structured data
for f in subprocess.check_output(["git", "ls-files", "web", "lib", "tool"]).decode().split():
    if f == "tool/update_prices.py" or not f.endswith((".html", ".js", ".dart", ".py")):
        continue
    o = t = P(f).read_text(encoding="utf-8")
    t = re.sub(r"(₹|Rs )(1,000|1,500|1,800|2,000|2,500)(?!\d|,\d)", lambda m: m[1] + TANK[m[2]], t)
    t = re.sub(r"₹100(?= per panel| प्रति पैनल| per Panel| / panel)", "₹80", t)
    if f.endswith(".html"):
        t = re.sub(r'"price":"(1000|1500|1800|2000|2500)"', lambda m: f'"price":"{RAW[m[1]]}"', t)
        t = t.replace('"price":"100"', '"price":"80"')
        t = t.replace('"priceRange":"₹1000 - ₹2500"', '"priceRange":"₹799 - ₹1999"')
    if t != o:
        P(f).write_text(t, encoding="utf-8")
sub(cost, "@@THIRDPARTY@@", "About ₹1,800 a year")

# price constants
sub("web/site/app.js", "'500L':1000,'750L':1500,'1000L':1800,'1500L':2000,'2000L':2500",
    "'500L':799,'750L':999,'1000L':1299,'1500L':1599,'2000L':1999")
sub("web/site/repair.js", "PRICE=1000;", "PRICE=799;")
sub("web/site/final.js", "panels x ₹100", "panels x ₹80")
sub("web/site/final.js", "PP=100,", "PP=80,")
chips = "lib/presentation/home_screen/widgets/home_price_chips_widget.dart"
for s, (o, n) in zip(SIZES, RAW.items()):
    for i in (1, 4, 5):
        sub(f"lib/presentation/booking_screen/widgets/booking_step{i}_widget.dart",
            f"'{s}L': {o},", f"'{s}L': {n},")
    sub(chips, f"'size': '{s}L', 'price': {o}}}", f"'size': '{s}L', 'price': {n}}}")
# old formatter printed 1299 as "1.3,299"
t, count = re.subn(
    r"return '₹\$\{\(price / 1000\).*?\n",
    lambda m: "return '₹${price ~/ 1000},${(price % 1000).toString().padLeft(3, '0')}';\n",
    P(chips).read_text(encoding="utf-8"))
assert count == 1
P(chips).write_text(t, encoding="utf-8")
sub("lib/presentation/home_screen/widgets/home_web_sections.dart",
    "value: 1000, label: 'Starting price'", "value: 799, label: 'Starting price'")
cart = "lib/services/solar_cart.dart"
sub(cart, "pricePerPanel = 100;", "pricePerPanel = 80;")
sub(cart, "repairPrice = 1000;", "repairPrice = 799;")
sub(cart, "panels x ₹100", "panels x ₹80")

# web cache, app build number, old helper script
sub("web/site/sw.js", "mx-static-v23", "mx-static-v24")
sub("pubspec.yaml", "version: 1.0.0+68", "version: 1.0.0+69")
P("tool/update_prices.py").unlink()
