# Trasladar a Python los filtros y el orden de la tabla de 18 tipos
# y ver que coincidan con el tyRows original (ejecutado en node) hasta en el orden.
import json, os, subprocess, sys
from collections import Counter
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Sin el código del sitio, lea los archivos"
          " de salida en ch13/out/.")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
APP = next(p for p in (ROOT / "app" / "es", ROOT.parent / "site" / "app" / "es") if p.exists())  # código de pantalla en este idioma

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
CASES = [("todos", {}), ("grupo=Criptoactivos", {"g": "Criptoactivos"}),
         ("base=Sin confirmar", {"v": "Sin confirmar"}),
         ("base=Verificado", {"v": "Verificado"}),
         ("acceso=Limitado", {"a": "limited"}),
         ("acceso=Parcialmente posible", {"a": "some"}),
         ("tamaño ascendente", {"d": 1}),
         ("estandarización descendente", {"k": "std"})]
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
    else:       # tamaño: un valor vacío cuenta como -1
        key = lambda t: (-1 if t["v"] is None
                         else t["v"]) * s["d"]
    return [t["id"] for t in sorted(hit, key=key)]

for (label, _), s, js in zip(CASES, q, D["runs"]):
    py = ty_rows(s)
    mark = "coincide" if py == js else "difiere"
    print(f"{label}: {len(py)} filas, {mark} con el original")
    print("   primeras 3:", " / ".join(NAME[i] for i in py[:3]))
print("por grupo:", dict(Counter(t["g"] for t in T)))
print("por acceso:", dict(Counter(t["accKind"] for t in T)))
print("por base:", dict(Counter(t["verify"] for t in T)))
print("sin tamaño:", sum(t["v"] is None for t in T))
print("4 filas cripto:", [NAME[i] for i in ty_rows(q[1])])
print("valores de acceso que significan 'Posible':",
      [t["id"] for t in T if t["accKind"] == "open"] or "ninguno")
