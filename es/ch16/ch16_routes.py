# Traslada a Python el veredicto de las vías (paEval) y comprueba
# que coincide con el original (node) en todas las combinaciones de datos.
import json, os, re, subprocess, sys
from collections import Counter
from itertools import product
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Sin el código fuente del sitio, lea los"
          " archivos de salida en ch16/out/.")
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
# Muestra etiquetas y nombres en español (textos del propio sitio).
TR = json.loads((APP.parent / "i18n" / "es_dyn.json").read_text(encoding="utf-8"))
LABEL = {"가능": "Posible", "조건부": "Condicional",
         "제한": "Restringido", "미확인": "Sin confirmar"}
D["O"] = [[LABEL[x] for x in row] for row in D["O"]]
for route in R:
    route["n"] = TR[route["n"]]

def pa_eval(r, p):
    note = r.get("note", "")
    if r["need"] < 0:
        return "Sin confirmar", "datos"
    if (r["res"] == "us" and p["res"] != "us") or \
       (r["res"] == "non" and p["res"] == "us"):
        return "Restringido", "residencia"
    if p["q"] < r["need"]:
        return "Restringido", "requisitos"
    if p["amt"] < r["min"]:
        return "Restringido", "monto"
    if r["cyc"] > p["hz"]:
        return "Condicional", "ciclo de cobro"
    if r["tag"] == "neu" or re.search("미확인|막은", note):
        return "Condicional", "nota"
    return "Posible", "-"

same = sum(pa_eval(r, p)[0] == o
           for p, row in zip(GRID, D["O"])
           for r, o in zip(R, row))
print(f"{len(GRID)} entradas x {len(R)} vías ="
      f" {len(GRID) * len(R)} casillas, igual que el original {same}")

def show(title, p, ref=None):   # con ref, solo filas que cambian
    rows = [(r["n"], *pa_eval(r, p)) for r in R]
    print(f"\n{title}", dict(Counter(t for _, t, _ in rows)))
    for i, (n, t, w) in enumerate(rows):
        if ref is None or ref[i] != rows[i]:
            print(f"  {t} ({w}) {n}")
    return rows
base = dict(res="us", q=0, amt=25_000, hz=6)
b0 = show("Datos base", base)
print("\nLas dos siguientes muestran solo filas distintas de la base")
show("Solo el plazo a 0 meses", dict(base, hz=0), b0)
show("Fuera de EE. UU., comprador calificado, $6M",
     dict(res="non", q=2, amt=6_000_000, hz=6), b0)
best = max(GRID, key=lambda p: sum(
    pa_eval(r, p)[0] == "Posible" for r in R))
print("\nDatos con más 'Posible':", best)
tm = [r["n"] for r in R if r["tag"] == "warn"
      and pa_eval(r, base)[0] == "Posible"]
print("'Posible' aunque sin contrastar:", tm)

# La pantalla en español corre el mismo código sobre las notas traducidas.
shown = [dict(r, note=TR.get(r.get("note", ""), r.get("note", "")))
         for r in R]
rows = [(r["n"], pa_eval(r, base)[0]) for r in shown]
print("\nDatos base con las notas traducidas",
      dict(Counter(t for _, t in rows)))
for (n, t), old in zip(rows, b0):
    if t != old[1]:
        print(f"  {old[1]} -> {t}: {n}")
