# Vuelve a contar los vacíos del sitio (8) y el contraste de fuentes de los productos representativos.
import json, os, re, sys
from collections import Counter
from pathlib import Path

if not os.environ.get("AIPORT_ROOT"):
    print("Falta AIPORT_ROOT. Sin el código fuente del sitio, lea los archivos de salida en ch19/out/.")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
src = (ROOT / "app" / "panels_dyn.js").read_text(encoding="utf-8")
line = next(x for x in src.splitlines() if x.startswith("ANX[7]"))
rows = re.findall(r"\['([^']+)','(\ube48\uce78|\uad6c\ucd95 \uc548 \ud568|\ub300\uccb4\uac12)','([^']+)'\]", line)
# Los textos de los datos se muestran en el español del propio sitio.
TR = json.loads((ROOT / "i18n" / "es_dyn.json").read_text(encoding="utf-8"))
rows = [[TR.get(c, c) for c in r] for r in rows]
print(f"Filas de la pantalla de vacíos y fuentes: {len(rows)}", dict(Counter(r[1] for r in rows)))
for q in ("rwa.xyz", "comisión", "individual"):
    hit = [r[0] for r in rows if q in (r[0] + " " + r[2]).lower()]
    print(f"  buscar '{q}' → {len(hit)} {hit}")

types = json.loads((ROOT / "data" / "products.json").read_text(encoding="utf-8"))["types"]
names = dict(re.findall(r"^\{id:'(\w+)',n:'(.*?)'", (ROOT / "app" / "types_data.js").read_text(encoding="utf-8"), re.M))
tot = Counter()
print("\nContraste por tipo (verificado · corregido · parte sin confirmar / productos)")
for k, v in types.items():
    c = Counter((p.get("vf") or {}).get("code") or "unk" for p in v["products"])
    tot += c
    n = len(v["products"])
    print(f"  {TR.get(names.get(k, k), names.get(k, k))}: {c['ok']}·{c['fix']}·{c['unk']} / {n}" + ("  ← fuera de las barras" if n == 0 else ""))
n = sum(tot.values())
print(f"Total {n}: verificados {tot['ok']}({tot['ok'] / n:.0%}) · corregidos {tot['fix']}({tot['fix'] / n:.0%}) · parte sin confirmar {tot['unk']}({tot['unk'] / n:.0%})")
novf = sum("vf" not in p for v in types.values() for p in v["products"])
print("Productos sin el campo de contraste (vf):", novf)
