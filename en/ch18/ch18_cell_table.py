# Pull the types that fit three portfolio boxes (cash, crypto, private) and set custody, liquidity and access side by side.
import json, os, subprocess, sys
from pathlib import Path

if not os.environ.get("AIPORT_ROOT"):
    print("AIPORT_ROOT is not set. Without the site source, read the output files in ch18/out/.")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
JS = r"""
const fs=require('fs'),vm=require('vm');
const T=vm.runInNewContext(fs.readFileSync(process.argv[1]+'/app/types_data.js','utf8')+';TYPES');
process.stdout.write(JSON.stringify(T.map(t=>({id:t.id,n:t.n,v:t.v,basis:t.basis,asof:t.asof,acc:t.accKind,risk:t.risk,verify:t.verify}))));
"""
T = {t["id"]: t for t in json.loads(subprocess.run(["node", "-e", JS, ROOT.as_posix()], capture_output=True, check=True).stdout)}
# Data strings are shown with the site's own English strings.
TR = json.loads((ROOT / "i18n" / "en_dyn.json").read_text(encoding="utf-8"))
for t_ in T.values():
    for key in ("n", "basis", "verify"):
        t_[key] = TR.get(t_[key], t_[key])
LAB = {"ok": "Yes", "warn": "Partial", "neu": "Unconfirmed", "bad": "Low"}
ACC = {"some": "partly possible", "limited": "limited", "unk": "Unconfirmed"}
# This book decides the boxes (the site has no such field)
CELLS = {"Cash": ["dep", "stb", "tsy"], "Crypto": ["cetf", "lst", "yield"], "Private": ["pcred", "pe", "infra"]}

for cell, ids in CELLS.items():
    print(f"[{cell} box]")
    for i in ids:
        t = T[i]
        size = "no aggregate" if t["v"] is None else f"{t['v']}B({t['basis']}, {t['asof']})"
        print(f"  {t['n']}\n    size {size} · basis {t['verify']} · access {ACC.get(t['acc'], t['acc'])}"
              f" · liquidity {LAB[t['risk']['l'][0]]} · custody {LAB[t['risk']['c'][0]]}")
used = [i for ids in CELLS.values() for i in ids]
blank = [T[i]["n"] for i in used if T[i]["risk"]["c"][0] == "neu"]
print(f"\nOf nine types, custody 'Unconfirmed' in {len(blank)}: " + ", ".join(blank))
print("Liquidity 'Yes':", [T[i]["n"] for i in used if T[i]["risk"]["l"][0] == "ok"] or "none")
bases = {T[i]["basis"] for i in used if T[i]["v"] is not None}
print(f"Sized types use {len(bases)} tally methods → no total is made: " + " / ".join(sorted(bases)))
