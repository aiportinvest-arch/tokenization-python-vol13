# Synthetic data: split the same five requests pro rata and first come first served; who waits how long, and does splitting a request help?
REQS = [("A", 10), ("B", 40), ("C", 25), ("D", 60), ("E", 15)]     # arrival order, shares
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
print("Total requested", sum(sizes), "| limit", CAP)
for name, rule in (("Pro rata", prorata), ("First come", fifo)):
    h = run(rule, sizes)
    print(f"[{name}] done in {len(h)} cycles")
    for k, pay in enumerate(h, 1):
        print(f"  cycle {k}: " + " ".join(f"{n} {p / UNIT:6.2f}" for (n, _), p in zip(REQS, pay)) + f" | total {sum(pay) / UNIT:.6f}")
    wait = [sum(k * p[i] for k, p in enumerate(h, 1)) / (q * UNIT) for i, q in enumerate(sizes)]
    print("  average cycles until one share turns into money: " + " ".join(f"{n} {w:.2f}" for (n, _), w in zip(REQS, wait)))

print("[If a request is split] 'D' files 60 as three requests of 20")
split = [10, 40, 25, 20, 20, 20, 15]
print(f"  first-cycle payment: one request {prorata([s * UNIT for s in sizes])[3]} | three requests {sum(prorata([s * UNIT for s in split])[3:6])} (base units)")
print("[If a request is inflated] 'D' writes 120 instead of 60 (assuming holdings are not checked)")
print(f"  first-cycle payment {prorata([s * UNIT for s in [10, 40, 25, 120, 15]])[3] / UNIT:.2f} shares (honest: {prorata([s * UNIT for s in sizes])[3] / UNIT:.2f})")
