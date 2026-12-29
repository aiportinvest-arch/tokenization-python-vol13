# Cuadrar la promesa del comentario inicial con el código real.
# 'Una llamada fallida conserva el valor del archivo anterior' -> ¿se usa prev?
import ast, json, os, re, sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Sin el código del sitio, lea los archivos"
          " de salida en ch14/out/.")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])

def uses(rel, name):
    tree = ast.parse((ROOT / rel).read_text(encoding="utf-8"))
    out = {"escritura": [], "lectura": []}
    for n in ast.walk(tree):
        if isinstance(n, ast.Name) and n.id == name:
            k = "escritura" if isinstance(n.ctx, ast.Store) \
                else "lectura"
            out[k].append(n.lineno)
    return out

for f in ("pipeline/build_products.py",
          "pipeline/build_data.py"):
    src = (ROOT / f).read_text(encoding="utf-8")
    print(f, "prev", uses(f, "prev"),
          "| palabra 'stale':", len(re.findall("stale", src)))

# imitar una llamada fallida (valor anterior inventado)
prev = {"BUIDL": {"price": {"v": 1.0, "as_of": "día anterior"}}}
def now_rule(name, resp):            # el código actual
    return {"price": resp[name]} if name in resp else {}
def keep_rule(name, resp, failed):   # la promesa del comentario
    if name in resp:
        return {"price": resp[name]}
    if failed and name in prev:
        return {k: dict(v, stale=True)
                for k, v in prev[name].items()}
    return {}
print("\nCuando falla la llamada")
print("  código actual:", now_rule("BUIDL", {}))
print("  según lo prometido:", keep_rule("BUIDL", {}, True))
print("Cuando la llamada funcionó pero no viene en la respuesta")
print("  según lo prometido:", keep_rule("BUIDL", {}, False))

# fecha de referencia y barras del botón 'volver a cargar' del navegador
APP = next(p for p in (ROOT / "app" / "es", ROOT.parent / "site" / "app" / "es") if p.exists())  # código de pantalla en este idioma
ui = (APP / "types_ui.js").read_text(encoding="utf-8")
L = ui.split("\n")
has = lambda no, s: s in L[no - 1]
print("\nla fecha al volver a cargar es la del navegador:",
      has(85, "new Date().toISOString()"))
print("se lee la hora de actualización (last_updated_at):",
      "c.last_updated_at" in ui)
print("las barras leen los valores nuevos (PROD.live):",
      has(91, "PROD.live"))
