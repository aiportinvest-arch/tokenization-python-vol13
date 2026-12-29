# Recount the site's own blanks (8) and the source-check status of representative products.
import json, os, re, sys
from collections import Counter
from pathlib import Path

if not os.environ.get("AIPORT_ROOT"):
    print("AIPORT_ROOT is not set. Without the site source, read the output files in ch19/out/.")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
src = (ROOT / "app" / "panels_dyn.js").read_text(encoding="utf-8")
line = next(x for x in src.splitlines() if x.startswith("ANX[7]"))
rows = re.findall(r"\['([^']+)','(\ube48\uce78|\uad6c\ucd95 \uc548 \ud568|\ub300\uccb4\uac12)','([^']+)'\]", line)
# Data strings are shown with the site's own English strings.
TR = json.loads((ROOT / "i18n" / "en_dyn.json").read_text(encoding="utf-8"))
rows = [[TR.get(c, c) for c in r] for r in rows]
print(f"Rows on the gaps and sources screen: {len(rows)}", dict(Counter(r[1] for r in rows)))
for q in ("rwa.xyz", "fee", "individual"):
    hit = [r[0] for r in rows if q in (r[0] + " " + r[2]).lower()]
    print(f"  search '{q}' → {len(hit)} {hit}")

types = json.loads((ROOT / "data" / "products.json").read_text(encoding="utf-8"))["types"]
names = dict(re.findall(r"^\{id:'(\w+)',n:'(.*?)'", (ROOT / "app" / "types_data.js").read_text(encoding="utf-8"), re.M))
tot = Counter()
print("\nSource check by type (verified · corrected · partly unconfirmed / products)")
for k, v in types.items():
    c = Counter((p.get("vf") or {}).get("code") or "unk" for p in v["products"])
    tot += c
    n = len(v["products"])
    print(f"  {TR.get(names.get(k, k), names.get(k, k))}: {c['ok']}·{c['fix']}·{c['unk']} / {n}" + ("  ← left out of the bars" if n == 0 else ""))
n = sum(tot.values())
print(f"Total {n}: verified {tot['ok']}({tot['ok'] / n:.0%}) · corrected {tot['fix']}({tot['fix'] / n:.0%}) · partly unconfirmed {tot['unk']}({tot['unk'] / n:.0%})")
novf = sum("vf" not in p for v in types.values() for p in v["products"])
print("Products with no check field (vf) at all:", novf)
