# Ch 10 (made-up rules): how much does the height of the wall change when the business-hours rule changes?
# Rebuild the same table assuming a holiday and an earlier cutoff that the site does not have.
from statistics import mean

H, D = 3600, 86400
DAY = ("Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun")


def site_rule(t):
    """The site's one-line rule: weekdays from 9 up to before 17."""
    return t // D % 7 < 5 and 9 <= t % D // H < 17


def holiday_rule(t):
    """Made up: Monday of the second week is a holiday."""
    return site_rule(t) and t // D != 7


def early_cutoff(t):
    """Made up: same-day processing only for requests before 15:00."""
    return t // D % 7 < 5 and 9 <= t % D // H < 15


def always(t):
    """Made up: the bank is open 24 hours."""
    return True


def next_open(rule, t):
    while not rule(t):
        t += H
    return t


def label(t):
    week = "" if t < 7 * D else "next week "
    return f"{week}{DAY[t // D % 7]} {t % D // H:02d}:00"


RULES = {"Site rule": site_rule, "Monday holiday": holiday_rule, "15:00 cutoff": early_cutoff, "24 hours": always}
asks = {"Fri 14:00": 4 * D + 14 * H, "Fri 16:00": 4 * D + 16 * H, "Fri 21:00": 4 * D + 21 * H}

for name, rule in RULES.items():
    print(name)
    for ask, t0 in asks.items():
        t1 = next_open(rule, t0)
        print(f"  {ask} -> {label(t1)}  ({(t1 - t0) // H} h)")
    waits = [(next_open(rule, t * H) - t * H) // H for t in range(168)]
    print(f"  average wait over the 168 hours of week 1: {mean(waits):.1f} h, max {max(waits)} h")
