# ch04_wait_synth.py - cuánto tarda de verdad el «unos 9s» de la pantalla, simulando la regla que salta los bloques vacíos
# Regla (token.js:87, 101): cada 3 segundos se intenta un bloque. Si no hay nada esperando, se salta 7 de cada 10 veces
import random

TICK, SKIP, FIN, N = 3.0, 0.7, 2, 100_000


def wait(rng, skip=SKIP, fin=FIN, hold=0, traffic=0.0):
    """Segundos reales desde presionar enviar hasta la finalidad. traffic = probabilidad de que llegue otra transacción en 3 segundos"""
    t = rng.uniform(0, TICK)  # tiempo que falta para el siguiente intento de bloque
    t += hold * TICK  # modo retraso: hay una transacción esperando, se forman bloques y solo se atrasa la inclusión
    got = 0
    while got < fin:
        t += TICK
        if rng.random() < traffic or rng.random() >= skip:
            got += 1
    return t


def show(name, xs):
    xs.sort()
    q = [xs[int(len(xs) * p)] for p in (0.05, 0.5, 0.95)]
    over9 = sum(x > 9 for x in xs) / len(xs)
    over90 = sum(x > 90 for x in xs) / len(xs)
    print(f"[{name}] media {sum(xs) / len(xs):.1f} s, mediana {q[1]:.1f} s")
    print(f"   5% {q[0]:.1f} s, 95% {q[2]:.1f} s | más de 9 s {over9:.1%}, más de 90 s {over90:.3%}")


rng = random.Random(4)
show("si no se saltara ninguno", [wait(rng, skip=0) for _ in range(N)])
show("modo normal", [wait(rng) for _ in range(N)])
show("modo retraso", [wait(rng, hold=2) for _ in range(N)])
show("cadena con permisos (1 bloque)", [wait(rng, fin=1) for _ in range(N)])
show("muchas otras transacciones", [wait(rng, traffic=0.9) for _ in range(N)])

mean = TICK / 2 + FIN * TICK / (1 - SKIP)
print(f"\nA mano: primer bloque {TICK / 2} + bloques posteriores {FIN} x {TICK} / {1 - SKIP:.1f} = {mean:.1f} s")
# probabilidad de no terminar en 90 s: como mucho 1 éxito de bloque vacío en unos 29 intentos tras el primero
k = 29
p = SKIP ** k + k * (1 - SKIP) * SKIP ** (k - 1)
print(f"Probabilidad de 1 éxito o menos en {k} intentos de bloque vacío = {p:.3%}")
for budget in (15, 30, 60, 90):
    rng = random.Random(4)
    ok = sum(wait(rng) <= budget for _ in range(N)) / N
    print(f"  probabilidad de haber terminado tras esperar {budget} s: {ok:.1%}")
