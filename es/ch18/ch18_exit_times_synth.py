# Cuándo tres envases (depósito, stablecoin, MMF tokenizado) se vuelven dinero en el banco, con reloj de juguete.
DAY, HOUR, BLOCK = 86400, 3600, 12
NAMES = ["lun", "mar", "mié", "jue", "vie", "sáb", "dom"]
FINAL = 3 * BLOCK                      # bloque que la incluye + 2


def show(t):
    d, s = divmod(t, DAY)
    week = "+" if d >= 7 else ""
    return f"{week}{NAMES[d % 7]} {s // HOUR:02d}:{s % HOUR // 60:02d}:{s % 60:02d}"


def business_open(t):
    return (t // DAY) % 7 < 5 and 9 <= (t % DAY) // HOUR < 17


def next_biz9(t):
    """Primer día hábil a las 09:00 posterior a ahora."""
    c = t // DAY * DAY + 9 * HOUR
    if c <= t:
        c += DAY
    while (c // DAY) % 7 >= 5:
        c += DAY
    return c


def bank_paid(t):
    """La ventanilla procesa al momento si abre; si no, el siguiente hábil."""
    return t if business_open(t) else next_biz9(t)


def deposit(t):
    return t                            # tabla: 'Tramo de conversión: Ninguno'


def stablecoin(t):
    return bank_paid(t + FINAL)         # tras confirmarse el token enviado


def mmf(t):
    settle = next_biz9(t)               # liquida el siguiente hábil 09:00
    return bank_paid(settle + FINAL + FINAL)   # cobro → transferencia → abono


def mmf_screen(t):
    """Regla de ejemplo de la pantalla: un día hábil después del NAV."""
    c = next_biz9(t) + DAY
    while (c // DAY) % 7 >= 5:
        c += DAY
    return c


ASK = [("mié 08:00", 2, 8, 0, 0), ("vie 10:00", 4, 10, 0, 0), ("vie 15:00", 4, 15, 0, 0),
       ("vie 16:59:50", 4, 16, 59, 50), ("vie 21:00", 4, 21, 0, 0), ("sáb 12:00", 5, 12, 0, 0)]
print("+ = semana siguiente · depósito: la hora de la solicitud")
print("solicitud → stablecoin / MMF(libro) / MMF(pantalla análisis)")
for label, d, h, m, s in ASK:
    t = d * DAY + h * HOUR + m * 60 + s
    print(f"{label} → {show(stablecoin(t))} / {show(mmf(t))} / {show(mmf_screen(t))}")

t = 4 * DAY + 15 * HOUR
print("\nHoras de espera desde vie 15:00:", " / ".join(
    f"{n} {(f(t) - t) / HOUR:.2f}" for n, f in
    [("depósito", deposit), ("stablecoin", stablecoin), ("MMF libro", mmf), ("MMF pantalla análisis", mmf_screen)]))
same = sum(stablecoin(x) // HOUR == mmf(x) // HOUR for x in range(0, 7 * DAY, HOUR))
print(f"De 168 horas en punto, stablecoin y MMF(libro) llegan en la misma hora: {same}")
print("Espera media en las horas de la semana (h): " + " · ".join(
    f"{n} {sum(f(x) - x for x in range(0, 7 * DAY, HOUR)) / 168 / HOUR:.1f}" for n, f in
    [("stablecoin", stablecoin), ("MMF libro", mmf), ("MMF pantalla análisis", mmf_screen)]))
