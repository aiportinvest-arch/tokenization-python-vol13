# Cap. 10 (reglas inventadas): ¿cuánto cambia la altura del muro al cambiar la regla del horario?
# Se rehace la misma tabla suponiendo un feriado y un cierre más temprano que el sitio no tiene.
from statistics import mean

H, D = 3600, 86400
DAY = ("lun", "mar", "mié", "jue", "vie", "sáb", "dom")


def site_rule(t):
    """La regla de una línea del sitio: días entre semana, de las 9 a antes de las 17."""
    return t // D % 7 < 5 and 9 <= t % D // H < 17


def holiday_rule(t):
    """Inventado: el lunes de la segunda semana es feriado."""
    return site_rule(t) and t // D != 7


def early_cutoff(t):
    """Inventado: el mismo día solo se procesa lo recibido antes de las 15."""
    return t // D % 7 < 5 and 9 <= t % D // H < 15


def always(t):
    """Inventado: el banco abre las 24 horas."""
    return True


def next_open(rule, t):
    while not rule(t):
        t += H
    return t


def label(t):
    week = "" if t < 7 * D else "sem. sig. "
    return f"{week}{DAY[t // D % 7]} {t % D // H:02d}:00"


RULES = {"Regla del sitio": site_rule, "Lunes feriado": holiday_rule, "Cierre a las 15": early_cutoff, "24 horas": always}
asks = {"vie 14:00": 4 * D + 14 * H, "vie 16:00": 4 * D + 16 * H, "vie 21:00": 4 * D + 21 * H}

for name, rule in RULES.items():
    print(name)
    for ask, t0 in asks.items():
        t1 = next_open(rule, t0)
        print(f"  {ask} -> {label(t1)}  ({(t1 - t0) // H} h)")
    waits = [(next_open(rule, t * H) - t * H) // H for t in range(168)]
    print(f"  espera promedio en las 168 horas de la semana 1: {mean(waits):.1f} h, máximo {max(waits)} h")
