# Cuenta si el borrador del modelo (types_detail.js) cumplió las reglas de generación.
# Reglas: no inventar montos ni fechas, sin tono de recomendación, cantidad de elementos.
import json, os, re, subprocess, sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Sin el código fuente del sitio, lea los"
          " archivos de salida en ch15/out/.")
    sys.exit(2)
APP = Path(os.environ["AIPORT_ROOT"]) / "app"
JS = ("const s=require('fs').readFileSync("
      "process.argv[1],'utf8');console.log(JSON.stringify("
      "new Function(s+';return TYPES_DETAIL')()))")
r = subprocess.run(
    ["node", "-e", JS, str(APP / "types_detail.js")],
    capture_output=True, text=True, encoding="utf-8",
    check=True)
D = json.loads(r.stdout)
# Se cuenta sobre los originales en coreano. TR = textos en español del propio sitio.
TR = json.loads((APP.parent / "i18n" / "es_dyn.json").read_text(encoding="utf-8"))
GLOSS = {"1:1로": "1:1", "1달러": "$1", "24시간": "24 h", "2차": "2º (secund.)",
         "금액($10,000,": "($10,000,", "$2M)은": "$2M)"}

def texts(x):
    if isinstance(x, str):
        yield x
    else:
        for y in (x.values() if isinstance(x, dict) else x):
            yield from texts(y)

SPEC = {"steps": (4, 5), "tech": (3, 4), "exit": (3, 4),
        "risks": (4, 5), "vs": (3, 3), "ask": (4, 5)}
print("tipos", len(D))
for k, (lo, hi) in SPEC.items():
    n = [len(v[k]) for v in D.values()]
    out = [i for i, v in D.items()
           if not lo <= len(v[k]) <= hi]
    print(f"  {k:5s} pide {lo}-{hi}, hay {min(n)}-{max(n)},"
          f" fuera {out or 'ninguno'}")

STD = re.compile(r"ERC-?\d+")          # se quitan nombres de estándares
num, url, ask = [], 0, 0
unk = {}
for i, v in D.items():
    for s in texts(v):
        t = STD.sub("", s)
        num += [(i, m) for m in re.findall(
            r"\S*\d[\d.,]*\S*", t)]
        url += "http" in s
        ask += bool(re.search(r"하세요|추천합니다", s))
        unk[i] = unk.get(i, 0) + s.count("미확인")
num = [(i, GLOSS.get(m, m)) for i, m in num]
print("Cifras, sin nombres de estándares:", num or "ninguna")
print("Tono de recomendación:", ask, "| direcciones de fuentes:", url)
print("Veces que escribió 'sin confirmar':",
      dict(sorted(unk.items(), key=lambda x: -x[1])))
print("Fragmentos de texto:", sum(1 for _ in texts(D)))
print("\nPasos para convertir en efectivo: bienes raíces")
for a, who, what in D["re"]["exit"]:
    print(f"  [{TR[who]}] {TR[a]}")
print("Resumen de infraestructura:", TR[D["infra"]["one"]])
