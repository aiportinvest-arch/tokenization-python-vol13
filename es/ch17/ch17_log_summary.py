# Recalcula la línea de resumen al agregar un registro, con los nombres reales de los tipos.
import json, os, re, sys
from collections import Counter
from pathlib import Path

if not os.environ.get("AIPORT_ROOT"):
    print("Falta AIPORT_ROOT. Sin el código fuente del sitio, lea los archivos de salida en ch17/out/.")
    sys.exit(2)
APP = Path(os.environ["AIPORT_ROOT"]) / "app"
src = (APP / "panels_dyn.js").read_text(encoding="utf-8")
block = src[src.index("log:["):src.index("],logF:")]
log = [dict(d=d, t=t, c=c, s=s, mine=False)
       for d, t, c, s in re.findall(r"\{d:'(.*?)',t:'(.*?)',c:'(.*?)',s:'(.*?)',mine:false\}", block)]
types = re.findall(r"^\{id:'\w+',n:'(.*?)'", (APP / "types_data.js").read_text(encoding="utf-8"), re.M)
# Pasa nombres y estados a los textos de la pantalla en español.
TR = json.loads((APP.parent / "i18n" / "es_dyn.json").read_text(encoding="utf-8"))
log = [{k: TR.get(v, v) if isinstance(v, str) else v for k, v in x.items()} for x in log]
types = [TR[n] for n in types]


def summary(rows):
    """Resumen de drawLog: solo agrupa nombres idénticos letra por letra."""
    cnt, mine = Counter(x["t"] for x in rows), sum(x["mine"] for x in rows)
    return f"Total {len(rows)} · añadidos por mí {mine} | " + " | ".join(f"{k} {n}" for k, n in cnt.items())


def add(rows, typ, text, status="Sin contrastar", clock="vie 15:00"):
    """#dlAdd: si el texto está vacío no se agrega; si no, va al principio."""
    if not text.strip():
        return rows
    return [dict(d=clock, t=typ, c=text.strip(), s=status, mine=True)] + rows


def tone(s):
    """Color de la etiqueta de la fuente: ok si está verificada; si no, warn."""
    return "ok" if s.startswith("Verificado") or "(Verificado)" in s else "warn"


print("Inicio    ", summary(log))
print("Vacío     ", summary(add(log, types[0], "   ")))
after = add(log, types[0], "Monto mínimo $5,000 → $1,000 (registro falso de práctica)")
print("Agregado  ", summary(after))
print("Primer tipo de la lista:", types[0], "/ nombre en los primeros registros:", log[1]["t"])
print("Color de etiquetas:", [(x["s"], tone(x["s"])) for x in after])
print("Opción 'Verificado (fuente)':", tone("Verificado (fuente)"), "/ 'Sin contrastar':", tone("Sin contrastar"))

alias = {log[1]["t"]: types[0]}          # tabla de alias que une dos nombres
print("Con alias ", summary([dict(x, t=alias.get(x["t"], x["t"])) for x in after]))
known = [x["t"] for x in log if x["t"] in types]
print(f"De {len(log)} primeros registros, {len(known)} coinciden letra por letra con un tipo: {known}")
