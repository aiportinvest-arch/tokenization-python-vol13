# 가상 자료: 같은 요청 다섯 건을 비례 배분과 선착순으로 나눠 누가 얼마나 기다리는지, 요청을 쪼개면 유리한지 본다.
REQS = [("가", 10), ("나", 40), ("다", 25), ("라", 60), ("마", 15)]     # 도착 순서, 지분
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
print("요청 합계", sum(sizes), "| 한도", CAP)
for name, rule in (("비례 배분", prorata), ("선착순", fifo)):
    h = run(rule, sizes)
    print(f"[{name}] {len(h)}주기에 끝")
    for k, pay in enumerate(h, 1):
        print(f"  주기 {k}: " + " ".join(f"{n} {p / UNIT:6.2f}" for (n, _), p in zip(REQS, pay)) + f" | 합 {sum(pay) / UNIT:.6f}")
    wait = [sum(k * p[i] for k, p in enumerate(h, 1)) / (q * UNIT) for i, q in enumerate(sizes)]
    print("  지분 1개가 돈이 되기까지 평균 주기: " + " ".join(f"{n} {w:.2f}" for (n, _), w in zip(REQS, wait)))

print("[요청을 쪼개면] '라' 60 을 20 세 건으로 나눠 낸다")
split = [10, 40, 25, 20, 20, 20, 15]
print(f"  첫 주기 지급: 한 건 {prorata([s * UNIT for s in sizes])[3]} | 세 건 합 {sum(prorata([s * UNIT for s in split])[3:6])} (최소 단위)")
print("[요청을 부풀리면] '라' 가 60 대신 120 을 적어 낸다(보유 확인이 없다고 가정)")
print(f"  첫 주기 지급 {prorata([s * UNIT for s in [10, 40, 25, 120, 15]])[3] / UNIT:.2f} 지분 (정직하면 {prorata([s * UNIT for s in sizes])[3] / UNIT:.2f})")
