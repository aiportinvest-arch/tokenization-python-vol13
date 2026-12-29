# When three vessels (deposit, stablecoin, tokenized MMF) turn into bank money, by toy-clock rules. Test values.
DAY, HOUR, BLOCK = 86400, 3600, 12
NAMES = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
FINAL = 3 * BLOCK                      # including block + 2 more


def show(t):
    d, s = divmod(t, DAY)
    week = "+" if d >= 7 else ""
    return f"{week}{NAMES[d % 7]} {s // HOUR:02d}:{s % HOUR // 60:02d}:{s % 60:02d}"


def business_open(t):
    return (t // DAY) % 7 < 5 and 9 <= (t % DAY) // HOUR < 17


def next_biz9(t):
    """First business-day 09:00 later than now."""
    c = t // DAY * DAY + 9 * HOUR
    if c <= t:
        c += DAY
    while (c // DAY) % 7 >= 5:
        c += DAY
    return c


def bank_paid(t):
    """The off-ramp processes at once if open, else next business day 09:00."""
    return t if business_open(t) else next_biz9(t)


def deposit(t):
    return t                            # screen table: 'Cash-out stage: None'


def stablecoin(t):
    return bank_paid(t + FINAL)         # after the token sent is final


def mmf(t):
    settle = next_biz9(t)               # settles next business day 09:00
    return bank_paid(settle + FINAL + FINAL)   # claim final → transfer final → paid


def mmf_screen(t):
    """Example rule of the redemption screen: one business day after NAV."""
    c = next_biz9(t) + DAY
    while (c // DAY) % 7 >= 5:
        c += DAY
    return c


ASK = [("Wed 08:00", 2, 8, 0, 0), ("Fri 10:00", 4, 10, 0, 0), ("Fri 15:00", 4, 15, 0, 0),
       ("Fri 16:59:50", 4, 16, 59, 50), ("Fri 21:00", 4, 21, 0, 0), ("Sat 12:00", 5, 12, 0, 0)]
print("+ = next week · deposit: the time of the request")
print("request → stablecoin / MMF(ledger) / MMF(analysis screen)")
for label, d, h, m, s in ASK:
    t = d * DAY + h * HOUR + m * 60 + s
    print(f"{label} → {show(stablecoin(t))} / {show(mmf(t))} / {show(mmf_screen(t))}")

t = 4 * DAY + 15 * HOUR
print("\nHours waited from Fri 15:00:", " / ".join(
    f"{n} {(f(t) - t) / HOUR:.2f}" for n, f in
    [("deposit", deposit), ("stablecoin", stablecoin), ("MMF ledger", mmf), ("MMF analysis screen", mmf_screen)]))
same = sum(stablecoin(x) // HOUR == mmf(x) // HOUR for x in range(0, 7 * DAY, HOUR))
print(f"Of 168 whole hours, stablecoin and MMF(ledger) arrive in the same hour: {same}")
print("Average wait over the week's hours (h): " + " · ".join(
    f"{n} {sum(f(x) - x for x in range(0, 7 * DAY, HOUR)) / 168 / HOUR:.1f}" for n, f in
    [("stablecoin", stablecoin), ("MMF ledger", mmf), ("MMF analysis screen", mmf_screen)]))
