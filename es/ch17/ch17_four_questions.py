# Cuenta los estados de las cuatro preguntas en los 18 tipos y busca dónde están los primeros registros de cambios.
import json, os, subprocess, sys
from collections import Counter
from pathlib import Path

if not os.environ.get("AIPORT_ROOT"):
    print("Falta AIPORT_ROOT. Sin el código fuente del sitio, lea los archivos de salida en ch17/out/.")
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
# Los nombres se muestran con los textos en español del propio sitio.
TR = json.loads((ROOT / "i18n" / "es_dyn.json").read_text(encoding="utf-8"))
Q = {"i": "Emisor", "l": "Liquidez", "g": "Estatus legal", "c": "Custodia"}
LAB = {"ok": "Sí", "warn": "Parcial", "neu": "Sin confirmar", "bad": "Bajo"}
types = D["types"]

print(f"{len(types)} tipos x cuatro preguntas = {len(types) * 4} casillas")
tot = Counter()
for k, q in Q.items():
    c = Counter(LAB[t["risk"][k][0]] for t in types)
    tot += c
    print(f"  {q:<13} " + " · ".join(f"{s} {c[s]}" for s in LAB.values()))
print("  Total         " + " · ".join(f"{s} {tot[s]}" for s in LAB.values()))

print("\nTipos con acceso individual parcialmente posible (some)")
for t in types:
    if t["acc"] == "some":
        print(f"  {TR[t['n']]}: " + " · ".join(f"{q} {LAB[t['risk'][k][0]]}" for k, q in Q.items()))
full = [TR[t["n"]] for t in types if all(t["risk"][k][0] == "ok" for k in Q)]
none = [TR[t["n"]] for t in types if all(t["risk"][k][0] == "neu" for k in Q)]
print("Las cuatro casillas en 'Sí':", full or "ninguno")
print("Las cuatro casillas 'Sin confirmar':", ", ".join(none))

print("\nPrimeros registros de los avisos de cambios")
names = {t["n"] for t in types}
man = (ROOT / "data" / "manual.json").read_text(encoding="utf-8")
tok = (ROOT / "data" / "token.json").read_text(encoding="utf-8")
for x in D["log"]:
    print(f"  {x['d']} | {TR[x['t']]} | estado {TR[x['s']]} | igual a un nombre de tipo {x['t'] in names}"
          f" | en manual.json {x['c'] in man} | en token.json {x['c'] in tok}")
