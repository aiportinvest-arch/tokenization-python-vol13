# ch04_wait_synth.py - how long "about 9s" on the screen really takes, simulating the rule that skips empty blocks
# Rule (token.js:87, 101): a block is attempted every 3 seconds. With nothing waiting, it is skipped 7 times in 10
import random

TICK, SKIP, FIN, N = 3.0, 0.7, 2, 100_000


def wait(rng, skip=SKIP, fin=FIN, hold=0, traffic=0.0):
    """Real seconds from pressing send to finality. traffic = chance another transaction arrives within 3 seconds"""
    t = rng.uniform(0, TICK)  # time left until the next block attempt
    t += hold * TICK  # delay mode: a transaction is waiting, so blocks are made and only inclusion is pushed back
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
    print(f"[{name}] mean {sum(xs) / len(xs):.1f} s, median {q[1]:.1f} s")
    print(f"   5% {q[0]:.1f} s, 95% {q[2]:.1f} s | over 9 s {over9:.1%}, over 90 s {over90:.3%}")


rng = random.Random(4)
show("if nothing were skipped", [wait(rng, skip=0) for _ in range(N)])
show("normal mode", [wait(rng) for _ in range(N)])
show("delay mode", [wait(rng, hold=2) for _ in range(N)])
show("permissioned chain (1 block)", [wait(rng, fin=1) for _ in range(N)])
show("lots of other transactions", [wait(rng, traffic=0.9) for _ in range(N)])

mean = TICK / 2 + FIN * TICK / (1 - SKIP)
print(f"\nBy hand: first block {TICK / 2} + later blocks {FIN} x {TICK} / {1 - SKIP:.1f} = {mean:.1f} s")
# chance of not finishing within 90 s: at most 1 empty-block success in about 29 attempts after the first block
k = 29
p = SKIP ** k + k * (1 - SKIP) * SKIP ** (k - 1)
print(f"Chance of at most 1 success in {k} empty-block attempts = {p:.3%}")
for budget in (15, 30, 60, 90):
    rng = random.Random(4)
    ok = sum(wait(rng) <= budget for _ in range(N)) / N
    print(f"  chance it is done after waiting {budget} s: {ok:.1%}")
