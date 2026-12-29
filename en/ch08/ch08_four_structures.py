# The four redemption structures of the analysis screen: call S4 from analysis2.js as is in node, port the two calendar functions to Python and compare.
import json, os, re, subprocess, sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Without the site source, read the saved output files in ch08/out/.")
    sys.exit(2)
APP = Path(os.environ["AIPORT_ROOT"]) / "app"
DAY, DAYS = 86400, ("Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun")


def next_biz9(t):
    c = t // DAY * DAY + 9 * 3600
    if c <= t:
        c += DAY
    while c // DAY % 7 >= 5:
        c += DAY
    return c


def add_biz(t, n):
    while n > 0:
        t += DAY
        n -= t // DAY % 7 < 5
    return t


def structures(t0, req=7, liq=40):
    a, b, c = next_biz9(t0), next_biz9(t0 + 21 * DAY), next_biz9(t0 + 45 * DAY)
    return {"mmf": [1, a, add_biz(a, 1)], "feeder": [1, b, add_biz(b, 3)],
            "bdc": [1 if req <= 0 else min(1, 5 / req), c, add_biz(c, 5)], "pool": [min(1, liq / 100), a, add_biz(a, 1)]}


def grab(name, start):
    return next(x for x in (APP / name).read_text(encoding="utf-8").split("\n") if x.startswith(start))


s4 = re.search(r"const S4=\{.*?\};", (APP / "analysis2.js").read_text(encoding="utf-8")).group(0)
JS = grab("token.js", "function nextBiz9") + "\n" + grab("panels_dyn.js", "function addBiz") + """
const o=[];for(const [t0,req,liq] of JSON.parse(process.argv[2])){const c={req,liq};""" + s4 + """
o.push(Object.fromEntries(Object.entries(S4).map(([k,[n,f]])=>[k,f()])))}console.log(JSON.stringify(o))"""
stamp = lambda t: f"{DAYS[t // DAY % 7]} {t % DAY // 3600:02d}:00"
cases = [(d * DAY + h * 3600, r, q) for d in range(7) for h in range(24) for r, q in ((7, 40), (0, 100), (20, 5))]
js = json.loads(subprocess.run(["node", "-e", JS.replace("process.argv[2]", "process.argv[1]"), json.dumps(cases)], capture_output=True, check=True).stdout)
same = sum(structures(*c) == j for c, j in zip(cases, js))
print(f"7 weekdays x 24 hours x 3 conditions = {len(cases)} cases, same as JavaScript: {same}")

T0 = 4 * DAY + 15 * 3600
print("A 1,000-dollar request on Friday 15:00 (request 7%, pool liquidity 40%)")
for k, (rate, nav, pay) in structures(T0).items():
    days = lambda t: round((t - T0) / DAY)
    print(f"  {k:<7} paid {rate * 100:5.1f}% ${1000 * rate:6.0f} | settle {stamp(nav)} +{days(nav)} d | deposit {stamp(pay)} +{days(pay)} d | elapsed {(pay - T0) / DAY:.2f} d")
print("The same MMF request, changing only the time")
for d, h in ((0, 8), (0, 9), (0, 15), (3, 15), (4, 8), (4, 15), (5, 12), (6, 23)):
    t = d * DAY + h * 3600
    _, nav, pay = structures(t)["mmf"]
    print(f"  request {stamp(t)} -> settle {stamp(nav)} -> deposit {stamp(pay)} | {(pay - t) / 3600:.0f} h")
