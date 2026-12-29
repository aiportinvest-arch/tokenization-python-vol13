# Repite las revisiones del empaquetado (build.py) que no escriben, sobre el código del sitio. Solo lee.
import json, os, re, subprocess, sys
from pathlib import Path

if not os.environ.get("AIPORT_ROOT"):
    print("Falta AIPORT_ROOT. Sin el código fuente del sitio, lea los archivos de salida en ch19/out/.")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
load = lambda p: json.loads((ROOT / p).read_text(encoding="utf-8"))
cat = {l: load(f"i18n/{l}_static.json") for l in ("ko", "en", "es")}
problems, HAN = [], re.compile(r"[\uac00-\ud7a3]")


def check(name, found):
    problems.extend(found)
    print(f"{'pasa' if not found else 'FALLA'}  {name}" + (f": {found[:3]}" if found else ""))


check(f"sin claves de traducción faltantes (de {len(cat['ko'])} base)", [f"{l}:{k}" for l in ("en", "es") for k in cat["ko"] if k not in cat[l]])
check("sin coreano en inglés ni español", [f"{l}:{k}" for l in ("en", "es") for k, v in cat[l].items()
                       if HAN.search(v) and not re.match(r"^[·\s]*\ud55c\uad6d\uc5b4", v)])
check("sin marcadores sin rellenar", [f"{l}:{k}" for l in cat for k, v in cat[l].items() if re.search(r"\{\{|\}\}", v)])
body = (ROOT / "app" / "body.tpl.html").read_text(encoding="utf-8")
used = set(re.findall(r"\{\{(s\.[0-9a-f]+)\}\}", body))
check(f"existen las {len(used)} claves que usa la plantilla", sorted(used - set(cat["ko"])))
print(f"      claves que la plantilla no usa: {len(set(cat['ko']) - used)} (el build no las mira)")

app = sorted(re.findall(r'"(\w+\.js)"', re.search(r"APPJS = \[(.*?)\]", (ROOT / "build.py").read_text(encoding="utf-8")).group(1)))
bad = [f for f in app if subprocess.run(["node", "--check", str(ROOT / "app" / f)], capture_output=True).returncode]
check(f"sintaxis JavaScript, {len(app)} archivos", bad)
r = subprocess.run(["node", str(ROOT / "test" / "test_vectors.js")], capture_output=True, text=True, encoding="utf-8")
check("prueba compartida " + r.stdout.strip().splitlines()[-1], [] if r.returncode == 0 else ["vectors"])
items = load("data/token.json")["items"]
check(f"fecha base y fuente en {len(items)} datos", [k for k, v in items.items() if not v.get("as_of") or not v.get("source")])
print("el código de salida sería", 1 if problems else 0)
