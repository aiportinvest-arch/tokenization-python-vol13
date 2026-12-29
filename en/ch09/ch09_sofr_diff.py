# Ch 9: rebuild the numbers of the yield-vs-rate screen from the data files.
import json, os, sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Without the site source, read the saved output files in ch09/out/.")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
hist = json.loads((ROOT / "data" / "history.json").read_text(encoding="utf-8"))
tok = json.loads((ROOT / "data" / "token.json").read_text(encoding="utf-8"))
sofr = hist["sofr"]
days = [d for d, _ in sofr]
val = [v for _, v in sofr]


def card(i):
    """The three cards of hxPaintSofr: current value, change from start, high and low up to the replay point."""
    seen = val[: i + 1]
    return val[i], val[i] - val[0], max(seen), min(seen)


def diff(text, i):
    """Text in the input cell minus SOFR at the replay point. Empty gives None (the screen's 'Unconfirmed')."""
    if text == "":
        return None
    return float(text) - val[i]


def show(d):
    return "Unconfirmed" if d is None else f"{d:+.2f}%p"


print(f"SOFR {len(sofr)} business days: {days[0]} {val[0]:.2f}% -> {days[-1]} {val[-1]:.2f}%")
print()
print("Cards by replay point")
for i in (0, 4, len(val) - 31, len(val) - 1):
    now, ch, hi, lo = card(i)
    print(f"  {i + 1:2d}/{len(val)} {days[i]}  {now:.2f}%  vs start {ch:+.2f}  high {hi:.2f} low {lo:.2f}")

print()
print("Same input, different replay point")
points = (4, len(val) - 31, len(val) - 1)
print("  input   " + "  ".join(days[i] for i in points))
for text in ("4.3", "3.9", ""):
    cells = "  ".join(f"{show(diff(text, i)):>9}" for i in points)
    print(f"  {text or '(none)':<6}{cells}")

print()
print("Counting the gap of an input 3.9 over all 90 business days")
signs = [round(3.9 - v, 2) for v in val]
print(f"  plus {sum(s > 0 for s in signs)} days, zero {sum(s == 0 for s in signs)} days, "
      f"minus {sum(s < 0 for s in signs)} days")

print()
print("Cross-check of SOFR in the two data files")
long = dict(sofr)
for d, v in tok["items"]["rates.sofr"]["v"]:
    print(f"  {d}: token.json {v:.2f}  history.json {long[d]:.2f}  {'same' if long[d] == v else 'differs'}")
print(f"  last day: token.json {tok['items']['rates.sofr']['as_of']}, history.json {days[-1]}")
