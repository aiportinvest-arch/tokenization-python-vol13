# Pick Chapter 15's 11 types out of 18; count size, basis and four questions.
import json, os, subprocess, sys
from collections import Counter
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Without the site source, read the saved"
          " output files in ch15/out/.")
    sys.exit(2)
APP = Path(os.environ["AIPORT_ROOT"]) / "app"
JS = ("const s=require('fs').readFileSync("
      "process.argv[1],'utf8');console.log(JSON.stringify("
      "new Function(s+';return {T:TYPES,S:STDLV}')()))")
r = subprocess.run(
    ["node", "-e", JS, str(APP / "types_data.js")],
    capture_output=True, text=True, encoding="utf-8",
    check=True)
D = json.loads(r.stdout)
# The counts run on the Korean originals. TR = the site's own English strings.
TR = json.loads((APP.parent / "i18n" / "en_dyn.json").read_text(encoding="utf-8"))
GLOSS = {"1:1로": "1:1", "1달러": "$1", "24시간": "24 h", "2차": "2nd(ary)",
         "금액($10,000,": "($10,000,", "$2M)은": "$2M)"}
TR = json.loads((APP.parent / "i18n" / "en_dyn.json").read_text(encoding="utf-8"))
def tr(x):
    """Turn the data's strings into the site's English strings."""
    if isinstance(x, str):
        return TR.get(x, x)
    if isinstance(x, list):
        return [tr(y) for y in x]
    if isinstance(x, dict):
        return {k: tr(v) for k, v in x.items()}
    return x
D = tr(D)
BOOK = {"Physical-backed": ["gold", "re", "art", "carbon",
                            "infra", "ip"],
        "Private type": ["pcred", "pe", "recv"],
        "Crypto assets": ["cetf", "lst"]}
T = {t["id"]: t for t in D["T"]}
ids = [i for v in BOOK.values() for i in v]
LAB = {"ok": "Yes", "warn": "Partial",
       "neu": "Unconfirmed", "bad": "Low"}
print("Types grouped differently in book and screen:",
      [(T[i]["n"], g, T[i]["g"])
       for g, v in BOOK.items() for i in v
       if T[i]["g"] != g])
print("\nType | size | basis | 1 2 3 4 | standard.")
for i in ids:
    t = T[i]
    v = "Unconfirmed" if t["v"] is None else f"{t['v']:g}"
    q = "·".join(LAB[t["risk"][k][0]] for k in "ilgc")
    print(f"{t['n']} | {v} | {t['verify']} | {q} |"
          f" {D['S'][i]}")
have = [i for i in ids if T[i]["v"] is not None]
print(f"\nOf {len(ids)} types, size given {len(have)},"
      f" none {len(ids) - len(have)}")
for w in ("Verified", "Not cross-checked"):
    print(" Size given,", w, [T[i]["n"] for i in have
                       if T[i]["verify"] == w])
for k, nm in zip("ilgc", ("Issuer", "Liquidity",
                          "Legal status", "Custody")):
    c = Counter(LAB[T[i]["risk"][k][0]] for i in ids)
    print(f" {nm}: {dict(c)}")
print("Types with a trend chart:",
      [(T[i]["n"], len(T[i]["trend"]))
       for i in ids if T[i]["trend"]])
re_ = T["re"]["trend"]
print("Real estate trend ($M):", re_,
      f"{(re_[-1][1] / re_[0][1] - 1) * 100:+.1f}%")
