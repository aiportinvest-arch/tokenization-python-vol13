# Ch 9 (made-up values): write the same earnings under four yield definitions; how much do the numbers differ?
# Only one daily interest rate is fixed; only the notation changes. Not values of any real product.

SOFR = 3.92          # last replay value on the screen (%, simple interest on a 360-day basis)
daily = SOFR / 100 / 360
FEE = 0.15           # made-up annual fee (%)

DEFS = {
    "360-day simple (SOFR)": lambda r: r * 360 * 100,
    "365-day simple (APR)": lambda r: r * 365 * 100,
    "7-day annualized": lambda r: ((1 + r) ** 7 - 1) / 7 * 365 * 100,
    "365-day comp. (APY)": lambda r: ((1 + r) ** 365 - 1) * 100,
}


def table(rate, title):
    print(title)
    for name, f in DEFS.items():
        y = f(rate)
        print(f"  {name:<22} {y:6.3f}%   gap by screen formula {y - SOFR:+.3f}%p")
    print()


table(daily, "1) Made-up product that earns exactly the benchmark rate")
net = daily - FEE / 100 / 365
table(net, f"2) Made-up product after a {FEE:.2f}% annual fee")

print("3) 360-day simple equivalent of an input of 4.30% under each definition")
y = 4.30
simple365 = y / 365 * 360
apy = ((1 + y / 100) ** (1 / 365) - 1) * 360 * 100
for name, v in (("360-day simple", y), ("365-day simple", simple365), ("365-day compound", apy)):
    print(f"  if 4.30% is {name}: {v:.3f}%, gap vs SOFR {v - SOFR:+.3f}%p")

print()
print("4) Interest on 10,000 dollars held for one year (365 days)")
for name, r in (("At the benchmark rate", daily), ("After the fee", net)):
    s = 10_000 * r * 365
    c = 10_000 * ((1 + r) ** 365 - 1)
    print(f"  {name:<22} simple {s:7.2f} USD  reinvested daily {c:7.2f} USD")
