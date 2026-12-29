# Datos sintéticos: se reparten las mismas cinco solicitudes a prorrata y por orden de llegada; quién espera cuánto y si conviene dividir la solicitud.
REQS = [("A", 10), ("B", 40), ("C", 25), ("D", 60), ("E", 15)]     # orden de llegada, participaciones
CAP, UNIT = 60, 1_000_000


def prorata(rem):
    total = sum(rem)
    cap = CAP * UNIT
    return list(rem) if total <= cap else [r * cap // total for r in rem]


def fifo(rem):
    left, out = CAP * UNIT, []
    for r in rem:
        out.append(min(r, left))
        left -= out[-1]
    return out


def run(rule, sizes):
    rem, hist = [s * UNIT for s in sizes], []
    while sum(rem):
        pay = rule(rem)
        rem = [r - p for r, p in zip(rem, pay)]
        hist.append(pay)
    return hist


sizes = [q for _, q in REQS]
print("Total solicitado", sum(sizes), "| límite", CAP)
for name, rule in (("A prorrata", prorata), ("Orden de llegada", fifo)):
    h = run(rule, sizes)
    print(f"[{name}] termina en {len(h)} ciclos")
    for k, pay in enumerate(h, 1):
        print(f"  ciclo {k}: " + " ".join(f"{n} {p / UNIT:6.2f}" for (n, _), p in zip(REQS, pay)) + f" | suma {sum(pay) / UNIT:.6f}")
    wait = [sum(k * p[i] for k, p in enumerate(h, 1)) / (q * UNIT) for i, q in enumerate(sizes)]
    print("  ciclos promedio hasta que una participación se vuelve dinero: " + " ".join(f"{n} {w:.2f}" for (n, _), w in zip(REQS, wait)))

print("[Si se divide la solicitud] 'D' presenta 60 como tres solicitudes de 20")
split = [10, 40, 25, 20, 20, 20, 15]
print(f"  pago del primer ciclo: una solicitud {prorata([s * UNIT for s in sizes])[3]} | suma de tres {sum(prorata([s * UNIT for s in split])[3:6])} (unidades mínimas)")
print("[Si se infla la solicitud] 'D' escribe 120 en vez de 60 (suponiendo que no se comprueban las tenencias)")
print(f"  pago del primer ciclo {prorata([s * UNIT for s in [10, 40, 25, 120, 15]])[3] / UNIT:.2f} part. (con honradez, {prorata([s * UNIT for s in sizes])[3] / UNIT:.2f})")
