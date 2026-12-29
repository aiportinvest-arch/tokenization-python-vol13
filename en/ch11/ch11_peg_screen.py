# Ch 11: check where the numbers on the peg check screen come from, against the code and the data file.
import json, math, os, re, sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Without the site source, read the saved output files in ch11/out/.")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
APP = next(p for p in (ROOT / "app" / "en", ROOT.parent / "site" / "app" / "en") if p.exists())  # screen code of this language
src = (APP / "token.js").read_text(encoding="utf-8")
item = json.loads((ROOT / "data" / "token.json").read_text(encoding="utf-8"))["items"]


def peg(price):
    """LABF.peg: deviation from one dollar (%)."""
    return (price - 1) * 100


# 1) the one-line conclusion on screen is computed from a constant in the code
const = float(re.search(r"\['USDC','Fixed at \$1',([\d.]+)", src).group(1))
print(f"code constant USDC {const} -> deviation {peg(const):+.3f}%")
print("times the constant appears:", src.count(str(const)))
print("lines that overwrite AN.peg with the data file:", len(re.findall(r"AN\.peg\s*=", src)))

# 2) the data file has a separate price per coin
print()
print("Prices and deviations in the data file")
for c in item["stable.coins"]["v"]:
    print(f"  {c['sym']:<5} {c['price']:.5f} USD  {peg(c['price']):+.3f}%  supply {c['now']:.2f}B")

# 3) slider: dollars and won for 100 tokens
fx = item["fx.usdkrw"]["v"]
print()
print(f"Slider (rate {fx:,.2f})")
for dev in (1.0, 0.0, -0.3, -1.5, -3.0, -5.0):
    usd = 100 * (1 + dev / 100)
    print(f"  {dev:+.1f}%  ${usd:.2f}  {math.floor(usd * fx + 0.5):,} KRW")

# 4) won price gap and publication time difference
kr = item["kr.usdt_krw"]["v"]
print()
print(f"domestic {kr:,.0f} / rate {fx:,.2f} - 1 = {(kr / fx - 1) * 100:+.3f}%")
print(f"rate date {item['fx.usdkrw']['as_of']}, domestic price date {item['kr.usdt_krw']['as_of']}")
base = re.search(r"Date\.UTC\((\d+),(\d+),(\d+)\)-Date\.UTC\(y", src).groups()
print(f"the end date of the time-difference calculation is written in the code: {base[0]}-{int(base[1]) + 1:02d}-{base[2]}")
