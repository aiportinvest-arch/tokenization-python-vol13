# Ch 12: cut series out of the collection code, run it on a made-up response with a gap, and count who reads the failure flag.
import datetime, os, re, sys, warnings
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Without the site source, read the saved output files in ch12/out/.")
    sys.exit(2)
warnings.simplefilter("ignore", DeprecationWarning)
ROOT = Path(os.environ["AIPORT_ROOT"])
hist = (ROOT / "pipeline" / "build_history.py").read_text(encoding="utf-8")
data = (ROOT / "pipeline" / "build_data.py").read_text(encoding="utf-8")

# 1) cut out and run only the series function (the lines that call it are not run)
ns = {"datetime": datetime, "DAYS": 90}
exec(re.search(r"^def series\(.*?^    return o$", hist, re.S | re.M).group(0), ns)
T0 = 1893456000                       # 2030-01-01, synthetic data
full = [{"date": T0 + k * 86400, "totalCirculating": {"peggedUSD": (100 + k) * 1e9}} for k in range(6)]
hole = [dict(x) for x in full]
hole[2] = {"date": hole[2]["date"], "totalCirculating": {}}     # the third day has no value
a, b = ns["series"](full), ns["series"](hole)
print("slot     complete series     series with a gap")
for i in range(6):
    right = f"{b[i][0]} {b[i][1]:.0f}" if i < len(b) else "none"
    print(f"   {i}     {a[i][0]} {a[i][1]:.0f}    {right}")

# 2) items that keep the previous value on failure, and items that cannot
items = set(re.findall(r'^\s+item\("([\w.]+)"', data, re.M))
keeps = set(re.findall(r'keep\("([\w.]+)"', data))
print()
print("automatic items:", len(items), " items with keep:", len(keeps))
print("items without keep:", ", ".join(sorted(items - keeps)) or "none")
print("does build_history.py read the previous history.json:", "OUT.read_text" in hist)
write, leave = hist.index("OUT.write_text"), hist.index("sys.exit(0 if")
print("does saving come before the exit-code check:", write < leave)

# 3) is there screen code that reads the stale flag
users = [p.name for p in sorted((ROOT / "app").glob("*.js"))
         if re.search(r"\bstale\b", p.read_text(encoding="utf-8"))]
print()
print("app/*.js files that read stale:", users or "none")
