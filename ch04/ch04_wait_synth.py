# ch04_wait_synth.py - 화면의 '약 9초'가 실제로는 얼마나 걸리는지, 빈 블록을 건너뛰는 규칙을 넣어 가상으로 되풀이한다
# 규칙(token.js:87, 101): 3초마다 블록을 시도한다. 기다리는 거래가 없으면 열 번에 일곱 번은 건너뛴다
import random

TICK, SKIP, FIN, N = 3.0, 0.7, 2, 100_000


def wait(rng, skip=SKIP, fin=FIN, hold=0, traffic=0.0):
    """보내기를 누른 뒤 최종 확정까지 실시간 초. traffic = 3초 사이 다른 거래가 들어올 확률"""
    t = rng.uniform(0, TICK)  # 다음 블록 시도까지 남은 시간
    t += hold * TICK  # 지연 모드: 대기 거래가 있으니 블록은 만들어지고 포함만 밀린다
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
    print(f"[{name}] 평균 {sum(xs) / len(xs):.1f}초, 중앙 {q[1]:.1f}초")
    print(f"   5% {q[0]:.1f}초, 95% {q[2]:.1f}초 | 9초 넘음 {over9:.1%}, 90초 넘음 {over90:.3%}")


rng = random.Random(4)
show("건너뛰지 않는다면", [wait(rng, skip=0) for _ in range(N)])
show("정상 모드", [wait(rng) for _ in range(N)])
show("지연 모드", [wait(rng, hold=2) for _ in range(N)])
show("허가형 체인(1블록)", [wait(rng, fin=1) for _ in range(N)])
show("다른 거래가 많을 때", [wait(rng, traffic=0.9) for _ in range(N)])

mean = TICK / 2 + FIN * TICK / (1 - SKIP)
print(f"\n손 계산: 첫 블록 {TICK / 2} + 뒤 블록 {FIN} x {TICK} / {1 - SKIP:.1f} = {mean:.1f}초")
# 90초 안에 못 끝날 확률: 첫 블록 뒤 29번 안팎의 시도에서 빈 블록이 1개 이하만 나올 확률
k = 29
p = SKIP ** k + k * (1 - SKIP) * SKIP ** (k - 1)
print(f"빈 블록 시도 {k}번에 성공이 1번 이하일 확률 = {p:.3%}")
for budget in (15, 30, 60, 90):
    rng = random.Random(4)
    ok = sum(wait(rng) <= budget for _ in range(N)) / N
    print(f"  {budget}초 기다리면 끝나 있을 확률 {ok:.1%}")
