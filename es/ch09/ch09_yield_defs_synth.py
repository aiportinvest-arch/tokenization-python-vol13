# Cap. 9 (valores inventados): el mismo rendimiento escrito con cuatro definiciones; ¿cuánto cambian las cifras?
# Se fija una sola tasa diaria y solo cambia la forma de escribirla. No son valores de ningún producto real.

SOFR = 3.92          # último valor reproducido en pantalla (%, interés simple sobre 360 días)
daily = SOFR / 100 / 360
FEE = 0.15           # comisión anual inventada (%)

DEFS = {
    "Simple 360 d (SOFR)": lambda r: r * 360 * 100,
    "Simple 365 d (APR)": lambda r: r * 365 * 100,
    "Anualizada 7 d": lambda r: ((1 + r) ** 7 - 1) / 7 * 365 * 100,
    "Compuesta 365 d (APY)": lambda r: ((1 + r) ** 365 - 1) * 100,
}


def table(rate, title):
    print(title)
    for name, f in DEFS.items():
        y = f(rate)
        print(f"  {name:<22} {y:6.3f}%   dif. según la pantalla {y - SOFR:+.3f}%p")
    print()


table(daily, "1) Producto inventado que rinde exactamente la tasa de referencia")
net = daily - FEE / 100 / 365
table(net, f"2) El mismo, tras una comisión anual inventada de {FEE:.2f}%")

print("3) Equivalente en simple 360 d de una entrada de 4.30% según su definición")
y = 4.30
simple365 = y / 365 * 360
apy = ((1 + y / 100) ** (1 / 365) - 1) * 360 * 100
for name, v in (("simple 360 d", y), ("simple 365 d", simple365), ("compuesta 365 d", apy)):
    print(f"  si 4.30% es {name}: {v:.3f}%, diferencia con SOFR {v - SOFR:+.3f}%p")

print()
print("4) Interés de 10,000 dólares durante un año (365 días)")
for name, r in (("A la tasa de referencia", daily), ("Tras la comisión", net)):
    s = 10_000 * r * 365
    c = 10_000 * ((1 + r) ** 365 - 1)
    print(f"  {name:<24} simple {s:7.2f} USD  reinversión diaria {c:7.2f} USD")
