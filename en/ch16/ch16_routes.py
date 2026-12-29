# Port the private-access route verdict (paEval) to Python and check
# that it equals the original (node) for every combination of inputs.
import json, os, re, subprocess, sys
from collections import Counter
from itertools import product
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Without the site source, read the saved"
          " output files in ch16/out/.")
    sys.exit(2)
APP = Path(os.environ["AIPORT_ROOT"]) / "app"
JS = r"""
const s=require('fs').readFileSync(process.argv[1],'utf8');
const m=new Function('document',
 s+';return {PA,PA_ROUTES,paEval}')({addEventListener(){}});
const g=JSON.parse(process.argv[2]);
console.log(JSON.stringify({R:m.PA_ROUTES,O:g.map(p=>{
 Object.assign(m.PA,p);
 return m.PA_ROUTES.map(r=>m.paEval(r).t)})}));
"""
GRID = [dict(res=r, q=q, amt=a, hz=h) for r, q, a, h in
        product(("us", "non"), (0, 1, 2),
                (10, 25_000, 6_000_000), (0, 2, 6))]
r = subprocess.run(
    ["node", "-e", JS, str(APP / "priv_access.js"),
     json.dumps(GRID)], capture_output=True, text=True,
    encoding="utf-8", check=True)
D = json.loads(r.stdout); R = D["R"]
# Show labels and route names in English (the site's own strings).
TR = json.loads((APP.parent / "i18n" / "en_dyn.json").read_text(encoding="utf-8"))
LABEL = {"가능": "Eligible", "조건부": "Conditional",
         "제한": "Restricted", "미확인": "Unconfirmed"}
D["O"] = [[LABEL[x] for x in row] for row in D["O"]]
for route in R:
    route["n"] = TR[route["n"]]

def pa_eval(r, p):
    note = r.get("note", "")
    if r["need"] < 0:
        return "Unconfirmed", "data"
    if (r["res"] == "us" and p["res"] != "us") or \
       (r["res"] == "non" and p["res"] == "us"):
        return "Restricted", "residence"
    if p["q"] < r["need"]:
        return "Restricted", "eligibility"
    if p["amt"] < r["min"]:
        return "Restricted", "amount"
    if r["cyc"] > p["hz"]:
        return "Conditional", "cash-out cycle"
    if r["tag"] == "neu" or re.search("미확인|막은", note):
        return "Conditional", "note"
    return "Eligible", "-"

same = sum(pa_eval(r, p)[0] == o
           for p, row in zip(GRID, D["O"])
           for r, o in zip(R, row))
print(f"{len(GRID)} inputs x {len(R)} routes ="
      f" {len(GRID) * len(R)} cells, same as original {same}")

def show(title, p, ref=None):   # with ref, changed rows only
    rows = [(r["n"], *pa_eval(r, p)) for r in R]
    print(f"\n{title}", dict(Counter(t for _, t, _ in rows)))
    for i, (n, t, w) in enumerate(rows):
        if ref is None or ref[i] != rows[i]:
            print(f"  {t} ({w}) {n}")
    return rows
base = dict(res="us", q=0, amt=25_000, hz=6)
b0 = show("Base inputs", base)
print("\nThe next two list only rows that differ from base")
show("Only the horizon to 0 months", dict(base, hz=0), b0)
show("Outside US, qualified purchaser, $6M",
     dict(res="non", q=2, amt=6_000_000, hz=6), b0)
best = max(GRID, key=lambda p: sum(
    pa_eval(r, p)[0] == "Eligible" for r in R))
print("\nInputs with the most 'Eligible':", best)
tm = [r["n"] for r in R if r["tag"] == "warn"
      and pa_eval(r, base)[0] == "Eligible"]
print("'Eligible' although not cross-checked:", tm)

# The English screen runs the same code on translated notes.
shown = [dict(r, note=TR.get(r.get("note", ""), r.get("note", "")))
         for r in R]
rows = [(r["n"], pa_eval(r, base)[0]) for r in shown]
print("\nBase inputs with translated notes",
      dict(Counter(t for _, t in rows)))
for (n, t), old in zip(rows, b0):
    if t != old[1]:
        print(f"  {old[1]} -> {t}: {n}")
