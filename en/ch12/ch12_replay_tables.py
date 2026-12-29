# Ch 12: rebuild the cards and tables of the supply and chain screen from the data file and match them with the screen code.
import json, os, re, subprocess, sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Without the site source, read the saved output files in ch12/out/.")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
H = json.loads((ROOT / "data" / "history.json").read_text(encoding="utf-8"))
total = [v for _, v in H["total"]]
days = [d for d, _ in H["total"]]


def pct(a, b):
    return (a / b - 1) * 100 if b else None


def rows(group, i):
    """Same table as hxRows: current value, 1, 7 and 30 day changes, change since start."""
    out = []
    for name, s in H[group].items():
        v = [x[1] for x in s]
        back = lambda n: pct(v[i], v[i - n]) if i >= n else None
        out.append((name, v[i], back(1), back(7), back(30), pct(v[i], v[0]) if i >= 1 else None))
    return sorted(out, key=lambda r: -r[1])


def f(p):
    return "      -" if p is None else f"{p:+6.2f}%"


def cards(i):
    ch = rows("chains", i)
    now, peak = total[i], max(total[: i + 1])
    et = sum(r[1] for r in ch if r[0] in ("Ethereum", "Tron")) / sum(r[1] for r in ch)
    usdt = H["coins"]["USDT"][i][1] / now
    chg = pct(now, total[i - 30]) if i >= 30 else pct(now, total[0])
    return f"{days[i]}  ${now:.1f}B  30d {chg:+.2f}%  vs peak {pct(now, peak):+.2f}%\n      USDT {usdt:.0%}  Ethereum+Tron {et:.0%}"


last = len(total) - 1
print(f"90-day total {total[0]:.1f} -> {total[-1]:.1f} ($B)  {pct(total[-1], total[0]):+.2f}%")
print("Cards (start, as first opened, end)")
for i in (0, last - 30, last):
    print("  " + cards(i))
for g, title in (("chains", "Chain"), ("coins", "Coin")):
    t = rows(g, last)
    s = sum(r[1] for r in t)
    print()
    print(f"{title:<11} $B  share      1d      7d     30d   vs day 1")
    for n, v, *c in t:
        print(f"{n[:11]:<11} {v:6.2f} {v / s:6.1%} " + " ".join(f(x) for x in c))

# cut hxPct and hxRows out of the screen code and run them on the same data
APP = next(p for p in (ROOT / "app" / "en", ROOT.parent / "site" / "app" / "en") if p.exists())  # screen code of this language
src = (APP / "analysis2.js").read_text(encoding="utf-8")
pick = "\n".join(re.findall(r"^(?:const hxPct=.*|const HXCN=.*|function hxRows\(\).*(?:\n .*)*)$", src, re.M))
js = f"""{pick.replace('const HXCN', 'var HXCN')}
const HX = {{ d: JSON.parse(require('fs').readFileSync(process.argv[1], 'utf8')), i: {last} }};
console.log(JSON.stringify(hxRows().map(r => [r.k, r.now, r.d1, r.d7, r.d30, r.d90])));"""
r = subprocess.run(["node", "-e", js, str(ROOT / "data" / "history.json")],
                   capture_output=True, encoding="utf-8", check=True)
node = {x[0]: x[1:] for x in json.loads(r.stdout)}
mine = {x[0]: list(x[1:]) for g in ("chains", "coins") for x in rows(g, last)}
worst = max(abs(a - b) for k in mine for a, b in zip(mine[k], node[k]))
print()
print(f"compared with the screen formulas: {len(node)} rows, largest difference {worst:.1e}")
same = all([d for d, _ in s] == days for g in ("chains", "coins") for s in H[g].values())
print("all series have the same dates as the total series:", same)
