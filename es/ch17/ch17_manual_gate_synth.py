# Corre con datos falsos los dos controles de datos manuales (recolección, empaquetado) y mira los códigos de salida.
def collect(manual, auto, prev):
    """Regla de build_data.py: si falla lo automático queda el valor anterior (stale); lo manual exige fecha y fuente."""
    res = {"items": {}, "errors": []}
    for k, got in auto.items():
        if isinstance(got, Exception):
            res["errors"].append(f"{k}: {got}")
            if k in prev:
                res["items"][k] = dict(prev[k], stale=True)
        else:
            res["items"][k] = dict(got, method="auto")
    for k, v in manual.items():
        if not v.get("as_of") or not v.get("source"):
            res["errors"].append(f"manual {k}: sin as_of/source")
            continue
        res["items"][k] = dict(v, method="manual")
    bad = [e for e in res["errors"] if e.startswith("manual")]
    return res, (1 if bad else 0)


def bundle(items):
    """Regla de build.py: revisa otra vez todos los datos que van al paquete."""
    bad = [k for k, v in items.items() if not v.get("as_of") or not v.get("source")]
    return bad, (1 if bad else 0)


GOOD = {"v": 14.0, "as_of": "día D", "source": "fuente falsa A"}
AUTO = {"oferta": {"v": 280.0, "as_of": "día D", "source": "fuente falsa B"}}
PREV = {"oferta": {"v": 279.0, "as_of": "día D-1", "source": "fuente falsa B"}}
DOWN = {"oferta": TimeoutError("timed out")}
CASES = [
    ("todo bien", {"tesoro": GOOD}, AUTO, PREV),
    ("fuente manual vacía", {"tesoro": GOOD, "inmuebles": dict(GOOD, source="")}, AUTO, PREV),
    ("falta fecha manual", {"tesoro": {"v": 14.0, "source": "fuente falsa A"}}, AUTO, PREV),
    ("falla auto, hay valor anterior", {"tesoro": GOOD}, DOWN, PREV),
    ("falla auto, sin valor anterior", {"tesoro": GOOD}, DOWN, {}),
    ("valor manual erróneo (140.0)", {"tesoro": dict(GOOD, v=140.0)}, AUTO, PREV),
]
for name, man, auto, prev in CASES:
    res, code1 = collect(man, auto, prev)
    miss, code2 = bundle(res["items"])
    stale = [k for k, v in res["items"].items() if v.get("stale")]
    print(f"[{name}] datos {len(res['items'])} · salida recolección {code1} · salida paquete {code2}"
          + (f" · queda valor anterior {stale}" if stale else ""))
    for e in res["errors"]:
        print("   -", e)

# Caso en que los dos detectan cosas distintas: sin recolección y el JSON editado a mano
hand = {"oferta": {"v": 281.0, "as_of": "día D", "source": ""}}
print("[JSON editado a mano] datos detectados al empaquetar:", *bundle(hand))
