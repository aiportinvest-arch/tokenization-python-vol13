# De 18 tipos toma los 11 del capítulo 15; cuenta tamaño, respaldo y cuatro preguntas.
import json, os, subprocess, sys
from collections import Counter
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Sin el código fuente del sitio, lea los"
          " archivos de salida en ch15/out/.")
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
# Se cuenta sobre los originales en coreano. TR = textos en español del propio sitio.
TR = json.loads((APP.parent / "i18n" / "es_dyn.json").read_text(encoding="utf-8"))
GLOSS = {"1:1로": "1:1", "1달러": "$1", "24시간": "24 h", "2차": "2º (secund.)",
         "금액($10,000,": "($10,000,", "$2M)은": "$2M)"}
TR = json.loads((APP.parent / "i18n" / "es_dyn.json").read_text(encoding="utf-8"))
def tr(x):
    """Pasa los textos de los datos a los textos en español del sitio."""
    if isinstance(x, str):
        return TR.get(x, x)
    if isinstance(x, list):
        return [tr(y) for y in x]
    if isinstance(x, dict):
        return {k: tr(v) for k, v in x.items()}
    return x
D = tr(D)
BOOK = {"Respaldado por activo físico": ["gold", "re", "art", "carbon",
                                         "infra", "ip"],
        "Tipo privado": ["pcred", "pe", "recv"],
        "Criptoactivos": ["cetf", "lst"]}
T = {t["id"]: t for t in D["T"]}
ids = [i for v in BOOK.values() for i in v]
LAB = {"ok": "Sí", "warn": "Parcial",
       "neu": "Sin confirmar", "bad": "Bajo"}
print("Tipos agrupados distinto en el libro y en pantalla:",
      [(T[i]["n"], g, T[i]["g"])
       for g, v in BOOK.items() for i in v
       if T[i]["g"] != g])
print("\nTipo | tamaño | respaldo | 1 2 3 4 | estandar.")
for i in ids:
    t = T[i]
    v = "Sin confirmar" if t["v"] is None else f"{t['v']:g}"
    q = "·".join(LAB[t["risk"][k][0]] for k in "ilgc")
    print(f"{t['n']} | {v} | {t['verify']} | {q} |"
          f" {D['S'][i]}")
have = [i for i in ids if T[i]["v"] is not None]
print(f"\nDe {len(ids)} tipos, con tamaño {len(have)},"
      f" sin tamaño {len(ids) - len(have)}")
for w in ("Verificado", "Sin contrastar"):
    print(" Con tamaño,", w, [T[i]["n"] for i in have
                       if T[i]["verify"] == w])
for k, nm in zip("ilgc", ("Emisor", "Liquidez",
                          "Situación legal", "Custodia")):
    c = Counter(LAB[T[i]["risk"][k][0]] for i in ids)
    print(f" {nm}: {dict(c)}")
print("Tipos con gráfica de tendencia:",
      [(T[i]["n"], len(T[i]["trend"]))
       for i in ids if T[i]["trend"]])
re_ = T["re"]["trend"]
print("Tendencia de bienes raíces ($M):", re_,
      f"{(re_[-1][1] / re_[0][1] - 1) * 100:+.1f}%")
