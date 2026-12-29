# Ch 11: split the gap between the domestic USDT price and the exchange rate into two layers (dollar deviation, domestic premium).
import json, os, sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Without the site source, read the saved output files in ch11/out/.")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
APP = next(p for p in (ROOT / "app" / "en", ROOT.parent / "site" / "app" / "en") if p.exists())  # screen code of this language
item = json.loads((ROOT / "data" / "token.json").read_text(encoding="utf-8"))["items"]
fx = item["fx.usdkrw"]["v"]
kr = item["kr.usdt_krw"]["v"]
px = next(c["price"] for c in item["stable.coins"]["v"] if c["sym"] == "USDT")

gap = kr / fx - 1                 # the value the screen shows
dollar = px - 1                   # deviation from one dollar on the dollar market
local = kr / (fx * px) - 1        # domestic premium with the dollar deviation removed
print(f"USDT {px} USD, rate {fx:,.2f}, domestic price {kr:,.0f} KRW")
print(f"  gap on screen     {gap:+.3%}")
print(f"  dollar deviation  {dollar:+.3%}")
print(f"  domestic premium  {local:+.3%}")
print(f"  multiplied back   {(1 + dollar) * (1 + local) - 1:+.3%}")

print()
print("If the rate had moved after publication (domestic price fixed)")
for move in (-1.0, -0.5, 0.0, 0.5, 1.0, 1.5):
    f = fx * (1 + move / 100)
    print(f"  rate {move:+.1f}% ({f:,.2f}) -> gap {kr / f - 1:+.2%}")
print(f"  rate at which the gap is 0: {kr:,.2f} KRW, {kr / fx - 1:+.2%} from the published value")

print()
print("If the dollar deviation is -5% and the domestic premium stays")
print(f"  theoretical domestic price {fx * 0.95 * (1 + local):,.0f} KRW, {0.95 * (1 + local) - 1:+.2%} vs the rate")
