# Compara cuántas fallas puestas atrapan la prueba «¿cambió?» y la prueba «¿cuadra con la fórmula?». Cifras falsas.
import re

RATE = 1300.0                                   # tipo de cambio falso
good = lambda px: (px / RATE - 1) * 100
MODELS = {
    "correcto": good,
    "numerador/denominador al revés": lambda px: (RATE / px - 1) * 100,
    "falta ×100": lambda px: px / RATE - 1,
    "tipo de un día atrás (1303)": lambda px: (px / 1303.0 - 1) * 100,
    "tipo algo distinto (1300.5)": lambda px: (px / 1300.5 - 1) * 100,
    "ignora la entrada (2.0 fijo)": lambda px: 2.0,
    "signo invertido": lambda px: -good(px),
}


def screen(model, px):
    """Texto en pantalla: el valor lleva un decimal; la fórmula, los originales."""
    return f"Diferencia local aprox. {model(px):+.1f}% = {px:,.0f} ÷ {RATE:,.0f} − 1"


def changed(model):
    """Estilo test_matrix: pasa si el texto cambia."""
    return screen(model, 1310).split("=")[0] != screen(model, 1326).split("=")[0]


def matches(model, tol=0.06):
    """Estilo test_proto: saca valor y fórmula, recalcula y compara."""
    m = re.search(r"aprox\. ([+-]?\d+\.\d)% = ([\d,.]+) ÷ ([\d,.]+) − 1", screen(model, 1326))
    shown, a, b = (float(x.replace(",", "")) for x in m.groups())
    gap = abs((a / b - 1) * 100 - shown)
    return gap < tol, gap


print("¿cambió? | ¿cuadra? | distancia a la fórmula | pantalla")
for name, f in MODELS.items():
    ok, gap = matches(f)
    print(f"{'pasa' if changed(f) else 'FALLA'} | {'pasa' if ok else 'FALLA'} | {gap:.3f} pp | {name}")
wrong = [f for n, f in MODELS.items() if n != "correcto"]
print(f"Fallas atrapadas de {len(wrong)}: ¿cambió? {sum(not changed(f) for f in wrong)}, ¿cuadra? {sum(not matches(f)[0] for f in wrong)}")
print("El redondeo a un decimal difiere a lo más 0.05 pp; la tolerancia 0.06 no bloquea una pantalla correcta.")
