# Ch 9: count the daily changes of 90 business days of SOFR and the missing weekdays.
import datetime as dt
import json, os, sys
from pathlib import Path
from statistics import mean

if "AIPORT_ROOT" not in os.environ:
    print("Without the site source, read the saved output files in ch09/out/.")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
sofr = json.loads((ROOT / "data" / "history.json").read_text(encoding="utf-8"))["sofr"]
rows = [(dt.date.fromisoformat(d), v) for d, v in sofr]

# 1) daily change (bp)
step = [(b[0], round((b[1] - a[1]) * 100)) for a, b in zip(rows, rows[1:])]
big = max(step, key=lambda x: abs(x[1]))
rest = [abs(s) for d, s in step if d != big[0]]
print(f"{len(step)} daily changes")
print(f"  largest single day: {big[0]} {big[1]:+d}bp")
print(f"  the other {len(rest)}: average size {mean(rest):.1f}bp, max {max(rest)}bp")
total = round((rows[-1][1] - rows[0][1]) * 100)
print(f"  of the total change {total:+d}bp, that day is {big[1]:+d}bp and the other days sum to {total - big[1]:+d}bp")

# 2) averages before and after the step
before = [v for d, v in rows if d < big[0]]
after = [v for d, v in rows if d >= big[0]]
print()
print("Before and after the step")
print(f"  {len(before)} days before: mean {mean(before):.3f}%  range {min(before):.2f}~{max(before):.2f}")
print(f"  {len(after)} days after:  mean {mean(after):.3f}%  range {min(after):.2f}~{max(after):.2f}")
print(f"  difference of means {(mean(after) - mean(before)) * 100:+.1f}bp")

# 3) weekdays not in the series
have = {d for d, _ in rows}
day, missing = rows[0][0], []
while day <= rows[-1][0]:
    if day.weekday() < 5 and day not in have:
        missing.append(day)
    day += dt.timedelta(days=1)
print()
print(f"calendar {(rows[-1][0] - rows[0][0]).days + 1} days, weekdays {len(rows) + len(missing)}, data {len(rows)}")
print("  missing weekdays:", ", ".join(d.isoformat() for d in missing))

# 4) bar width on screen: |gap| x 40 (%), capped at 100
print()
print("Width of the gap bar")
for d in (0.02, 0.38, 1.00, 2.50, 4.00):
    print(f"  gap {d:.2f}%p -> bar {min(100, abs(d) * 40):.1f}%")
