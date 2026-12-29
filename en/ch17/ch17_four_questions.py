# Count the four-question states in the 18-type data and find where the first change records live.
import json, os, subprocess, sys
from collections import Counter
from pathlib import Path

if not os.environ.get("AIPORT_ROOT"):
    print("AIPORT_ROOT is not set. Without the site source, read the output files in ch17/out/.")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
JS = r"""
const fs=require('fs'),vm=require('vm');const R=process.argv[1];
const types=vm.runInNewContext(fs.readFileSync(R+'/app/types_data.js','utf8')+';TYPES');
const src=fs.readFileSync(R+'/app/panels_dyn.js','utf8');
const dyn=vm.runInNewContext(src.slice(src.indexOf('const dyn='),src.indexOf('function simStr'))+';dyn');
process.stdout.write(JSON.stringify({types:types.map(t=>({id:t.id,n:t.n,g:t.g,acc:t.accKind,risk:t.risk})),log:dyn.log}));
"""
D = json.loads(subprocess.run(["node", "-e", JS, ROOT.as_posix()], capture_output=True, check=True).stdout)
# Names are shown with the site's own English strings.
TR = json.loads((ROOT / "i18n" / "en_dyn.json").read_text(encoding="utf-8"))
Q = {"i": "Issuer", "l": "Liquidity", "g": "Legal status", "c": "Custody"}
LAB = {"ok": "Yes", "warn": "Partial", "neu": "Unconfirmed", "bad": "Low"}
types = D["types"]

print(f"{len(types)} types x four questions = {len(types) * 4} cells")
tot = Counter()
for k, q in Q.items():
    c = Counter(LAB[t["risk"][k][0]] for t in types)
    tot += c
    print(f"  {q:<12} " + " · ".join(f"{s} {c[s]}" for s in LAB.values()))
print("  Total        " + " · ".join(f"{s} {tot[s]}" for s in LAB.values()))

print("\nTypes where individual access is partly possible (some)")
for t in types:
    if t["acc"] == "some":
        print(f"  {TR[t['n']]}: " + " · ".join(f"{q} {LAB[t['risk'][k][0]]}" for k, q in Q.items()))
full = [TR[t["n"]] for t in types if all(t["risk"][k][0] == "ok" for k in Q)]
none = [TR[t["n"]] for t in types if all(t["risk"][k][0] == "neu" for k in Q)]
print("All four cells 'Yes':", full or "none")
print("All four cells 'Unconfirmed':", ", ".join(none))

print("\nFirst records of the change alerts")
names = {t["n"] for t in types}
man = (ROOT / "data" / "manual.json").read_text(encoding="utf-8")
tok = (ROOT / "data" / "token.json").read_text(encoding="utf-8")
for x in D["log"]:
    print(f"  {x['d']} | {TR[x['t']]} | status {TR[x['s']]} | same as a type name {x['t'] in names}"
          f" | in manual.json {x['c'] in man} | in token.json {x['c'] in tok}")
