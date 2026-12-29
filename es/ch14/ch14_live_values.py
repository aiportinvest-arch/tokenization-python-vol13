# Contar las celdas numéricas que de verdad están llenas en los datos de productos representativos.
import json, os, sys
from collections import Counter
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Sin el código del sitio, lea los archivos"
          " de salida en ch14/out/.")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
D = json.loads((ROOT / "data" / "products.json")
               .read_text(encoding="utf-8"))
P = {k: v["products"] for k, v in D["types"].items()}
KEYS = ("price", "mcap", "tvl", "apy")
allp = [p for ps in P.values() for p in ps]
print("recolectado:", D["built"], "errores:", D["errors"])
print(f"tipos {len(P)}, productos {len(allp)},"
      f" cifras {sum(len(p['live']) for p in allp)}")
print("por celda:", {k: sum(k in p["live"] for p in allp)
               for k in KEYS})
print("productos sin ninguna cifra:",
      sum(not p["live"] for p in allp))
LAB = {"ok": "Verificado", "fix": "Corrección aplicada", "unk": "Parcialmente sin confirmar"}
print("estado del contraste:", dict(Counter(
    LAB[p["vf"]["code"]] for p in allp if p.get("vf"))))

# los siete tipos del capítulo 14
SEVEN = ["tsy", "dep", "stb", "yield", "eq", "bond", "wal"]
print("\ntipo   prod prec. cap. TVL  APY")
for t in SEVEN:
    n = [sum(k in p["live"] for p in P[t]) for k in KEYS]
    print(f"{t:6s} {len(P[t]):3d}",
          " ".join(f"{x:4d}" for x in n))

# ¿cada valor lleva fuente y fecha de referencia?
bad = [p["name"] for p in allp for x in p["live"].values()
       if not (x.get("source") and x.get("as_of"))]
print("\ncifras sin fuente o fecha de referencia:", len(bad))
print("fechas de referencia:", sorted({x["as_of"] for p in allp
                       for x in p["live"].values()}))

# productos que figuran en dos tipos
print("\nProductos de bonos del Tesoro y MMF")
for p in P["tsy"]:
    m = p["live"].get("mcap", {}).get("v")
    s = f"${m:,.1f}M" if m is not None else "Sin valor en vivo"
    print("  ", p["name"].split(" (")[0], s,
          LAB[p["vf"]["code"]])
got = sum(p["live"]["mcap"]["v"] for p in P["tsy"]
          if "mcap" in p["live"])
print(f"suma de capitalizaciones ${got/1000:.2f}B / tamaño del tipo $14.09B")
first = lambda n: n.split(" ")[0]
a = {first(p["name"]) for p in P["tsy"]}
b = {first(p["name"]) for p in P["yield"]}
print("productos en Tesoro/MMF y también en rendimiento:", a & b)
