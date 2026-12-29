# The card above the table, 'Rank 1 of 12 · vs average 34.35',
# puts values with different counting bases into one average.
# Compute the overall average and the average by basis side by side.
import json, math, os, subprocess, sys
from collections import defaultdict
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Without the site source, read the output"
          " files in ch13/out/.")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
APP = next(p for p in (ROOT / "app" / "en", ROOT.parent / "site" / "app" / "en") if p.exists())  # screen code of this language
JS = ("const s=require('fs').readFileSync("
      "process.argv[1],'utf8');console.log(JSON.stringify("
      "new Function(s+';return TYPES')()))")
r = subprocess.run(
    ["node", "-e", JS, str(APP / "types_data.js")],
    capture_output=True, text=True, encoding="utf-8",
    check=True)
T = json.loads(r.stdout)

# the screen table cells go to three decimals
have = [(t["n"], round(t["v"], 3), t["basis"], t["asof"])
        for t in T if t["v"] is not None]
have.sort(key=lambda x: -x[1])
avg = sum(v for _, v, *_ in have) / len(have)
top = have[0]
print(f"types with a value: {len(have)}, average {avg:.2f}")
print(f"{top[0]}: rank 1, vs average {(top[1]/avg-1)*100:+.1f}%")
rest = [v for _, v, *_ in have[1:]]
print(f"average without rank 1: {sum(rest)/len(rest):.2f}")
print("types above the average:",
      [n for n, v, *_ in have if v > avg])

def color(b):       # color families, line 5 of types_ui.js
    for k in ("Distribution", "TVL", "Net assets", "Market cap"):
        if b.startswith(k):
            return k
    return "Other"

G = defaultdict(list)
for n, v, b, a in have:
    G[color(b)].append((n, v))
print("\nSplit by basis")
for k, xs in G.items():
    m = sum(v for _, v in xs) / len(xs)
    print(f"  {k}: {len(xs)} type(s), average {m:.2f},"
          f" first {xs[0][0]}")
print("as-of dates:", sorted({a for *_, a in have}))

# bar width: linear and log (line 17 of types_ui.js)
mx = have[0][1]
lin = lambda v: max(1.5, v / mx * 100)
log = lambda v: max(2, math.log10(v * 1000 + 1)
                    / math.log10(mx * 1000 + 1) * 100)
print("\nbar width(%) linear    log")
for n, v, *_ in (have[0], have[1], have[3], have[-1]):
    print(f"  {v:8.3f}  {lin(v):6.1f} {log(v):6.1f}  {n}")
small = [n for n, v, *_ in have if v / mx * 100 < 1.5]
print("types drawn at the 1.5% minimum on the linear scale:", len(small))
