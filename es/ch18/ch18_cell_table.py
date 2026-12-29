# Toma los tipos de tres casillas de cartera (efectivo, cripto, privada) y compara custodia, liquidez y acceso.
import json, os, subprocess, sys
from pathlib import Path

if not os.environ.get("AIPORT_ROOT"):
    print("Falta AIPORT_ROOT. Sin el código fuente del sitio, lea los archivos de salida en ch18/out/.")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
JS = r"""
const fs=require('fs'),vm=require('vm');
const T=vm.runInNewContext(fs.readFileSync(process.argv[1]+'/app/types_data.js','utf8')+';TYPES');
process.stdout.write(JSON.stringify(T.map(t=>({id:t.id,n:t.n,v:t.v,basis:t.basis,asof:t.asof,acc:t.accKind,risk:t.risk,verify:t.verify}))));
"""
T = {t["id"]: t for t in json.loads(subprocess.run(["node", "-e", JS, ROOT.as_posix()], capture_output=True, check=True).stdout)}
# Los textos de los datos se muestran en el español del propio sitio.
TR = json.loads((ROOT / "i18n" / "es_dyn.json").read_text(encoding="utf-8"))
for t_ in T.values():
    for key in ("n", "basis", "verify"):
        t_[key] = TR.get(t_[key], t_[key])
LAB = {"ok": "Sí", "warn": "Parcial", "neu": "Sin confirmar", "bad": "Bajo"}
ACC = {"some": "parcialmente posible", "limited": "limitado", "unk": "Sin confirmar"}
# Este libro decide las casillas (el sitio no tiene ese campo)
CELLS = {"Efectivo": ["dep", "stb", "tsy"], "Criptoactivos": ["cetf", "lst", "yield"], "Privada": ["pcred", "pe", "infra"]}

for cell, ids in CELLS.items():
    print(f"[Casilla: {cell}]")
    for i in ids:
        t = T[i]
        size = "sin total" if t["v"] is None else f"{t['v']}B({t['basis']}, {t['asof']})"
        print(f"  {t['n']}\n    tamaño {size} · respaldo {t['verify']} · acceso {ACC.get(t['acc'], t['acc'])}"
              f" · liquidez {LAB[t['risk']['l'][0]]} · custodia {LAB[t['risk']['c'][0]]}")
used = [i for ids in CELLS.values() for i in ids]
blank = [T[i]["n"] for i in used if T[i]["risk"]["c"][0] == "neu"]
print(f"\nDe nueve tipos, custodia 'Sin confirmar' en {len(blank)}: " + ", ".join(blank))
print("Liquidez 'Sí':", [T[i]["n"] for i in used if T[i]["risk"]["l"][0] == "ok"] or "ninguno")
bases = {T[i]["basis"] for i in used if T[i]["v"] is not None}
print(f"Hay {len(bases)} métodos de conteo → no se hace un total: " + " / ".join(sorted(bases)))
