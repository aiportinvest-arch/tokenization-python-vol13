# Port the filters and sorting of the 18-type table to Python
# and check they match the original tyRows (run in node) down to the order.
import json, os, subprocess, sys
from collections import Counter
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Without the site source, read the output"
          " files in ch13/out/.")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
APP = next(p for p in (ROOT / "app" / "en", ROOT.parent / "site" / "app" / "en") if p.exists())  # screen code of this language

JS = r"""
const fs=require('fs');const [d,u,q]=process.argv.slice(1);
const rd=f=>fs.readFileSync(f,'utf8');
const document={addEventListener(){}};
const fetch=()=>Promise.reject(0);const window={};
const f=new Function('document','fetch','window',
 rd(d)+rd(u)+';return {TYPES,STDLV,ty,tyRows}');
const m=f(document,fetch,window);
const runs=JSON.parse(q).map(s=>{
 Object.assign(m.ty,s);return m.tyRows().map(t=>t.id)});
console.log(JSON.stringify({T:m.TYPES,S:m.STDLV,runs}));
"""
BASE = {"g": "all", "a": "all", "v": "all", "k": "v", "d": -1}
CASES = [("all", {}), ("group=Crypto assets", {"g": "Crypto assets"}),
         ("basis=Unconfirmed", {"v": "Unconfirmed"}),
         ("basis=Verified", {"v": "Verified"}),
         ("access=Limited", {"a": "limited"}),
         ("access=Partially possible", {"a": "some"}),
         ("size ascending", {"d": 1}),
         ("standardization descending", {"k": "std"})]
q = [dict(BASE, **c) for _, c in CASES]
r = subprocess.run(
    ["node", "-e", JS, str(APP / "types_data.js"),
     str(APP / "types_ui.js"), json.dumps(q)],
    capture_output=True, text=True, encoding="utf-8",
    check=True)
D = json.loads(r.stdout); T = D["T"]; STD = D["S"]
NAME = {t["id"]: t["n"] for t in T}

def ty_rows(s):
    hit = [t for t in T
           if s["g"] in ("all", t["g"])
           and s["a"] in ("all", t["accKind"])
           and s["v"] in ("all", t["verify"])]
    if s["k"] == "std":
        key = lambda t: STD.get(t["id"], 0) * s["d"]
    else:       # size: an empty value counts as -1
        key = lambda t: (-1 if t["v"] is None
                         else t["v"]) * s["d"]
    return [t["id"] for t in sorted(hit, key=key)]

for (label, _), s, js in zip(CASES, q, D["runs"]):
    py = ty_rows(s)
    mark = "match" if py == js else "differ"
    print(f"{label}: {len(py)} rows, {mark} with the original")
    print("   first 3:", " / ".join(NAME[i] for i in py[:3]))
print("by group:", dict(Counter(t["g"] for t in T)))
print("by access:", dict(Counter(t["accKind"] for t in T)))
print("by basis:", dict(Counter(t["verify"] for t in T)))
print("no size:", sum(t["v"] is None for t in T))
print("4 crypto rows:", [NAME[i] for i in ty_rows(q[1])])
print("access values that mean 'Possible':",
      [t["id"] for t in T if t["accKind"] == "open"] or "none")
