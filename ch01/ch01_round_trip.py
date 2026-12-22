# ch01_round_trip.py - 토이 원장으로 송금, 청약, 상환, 현금화 한 바퀴를 돌며 정거장마다 기다린 모의 시간을 잰다
# 읽는 자료: AIPORT_ROOT/toy/toyledger.py (모든 금액은 가상의 테스트 값)
import os
import sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT 가 없다. 사이트 소스가 없으면 ch01/out/ 의 출력 파일을 읽으면 된다.")
    sys.exit(2)
sys.path.insert(0, str(Path(os.environ["AIPORT_ROOT"]) / "toy"))
import toyledger as T  # noqa: E402

S, DAY = T.SCALE, 86400
FRI15 = 4 * DAY + 15 * 3600


def when(t):
    return f"{'월화수목금토일'[t // DAY % 7]} {t % DAY // 3600:02d}:{t % 3600 // 60:02d}:{t % 60:02d}"


def next_biz9(t):  # 다음 영업일 09:00 (token.js 의 nextBiz9 와 같은 규칙)
    c = t // DAY * DAY + 9 * 3600
    if c <= t:
        c += DAY
    while c // DAY % 7 >= 5:
        c += DAY
    return c


clock = T.Clock(FRI15)
led = T.Ledger(clock)
W = {n: T.Wallet() for n in ("admin", "me", "bob")}
for w in W.values():
    led.register(w)
A = {n: w.address for n, w in W.items()}
usd = T.Token("tUSD", A["admin"])
fund = T.FundToken("tFUND", A["admin"], usd, "TREASURY")
off = T.OffRamp(clock, usd)
usd.mint(A["admin"], A["me"], 1000 * S)
usd.mint(A["admin"], "TREASURY", 2000 * S)
fund.add_trusted_issuer(A["admin"], "KYC발급자")
for who in (A["me"], "TREASURY"):
    fund.register_claim("KYC발급자", who, "KYC")
fund.set_nav(A["admin"], 996_600, now=clock.t)
rows, box = [], {}


def on_chain(name, kind, amt, run):  # 서명해 넣고 최종 확정까지 블록을 만든다
    t0 = clock.t
    tx = led.execute(W["me"], kind, "TREASURY", "-", amt, name, run)
    while led.status(tx) not in ("finalized", "failed"):
        led.produce_block()
    rows.append((name, "최종 확정", clock.t - t0, led.status(tx)))


on_chain("송금 100 tUSD", "transfer", 100 * S, lambda: usd.transfer(A["me"], A["bob"], 100 * S))
on_chain("청약 100 tUSD", "subscribe", 100 * S,
         lambda: box.update(sh=fund.subscribe(A["me"], 100 * S)))
on_chain("상환 요청 50 지분", "redeem_request", 50 * S,
         lambda: box.update(rid=fund.request_redeem(A["me"], 50 * S)))
t0 = clock.t
clock.t = next_biz9(clock.t)
try:
    fund.settle(A["admin"], box["rid"], now=clock.t)
except T.LedgerError as e:
    print("월요일 첫 정산 시도:", e.code, f"(기준가 나이 {(clock.t - fund.nav_time) / 3600:.0f}시간)")
fund.set_nav(A["admin"], 996_600, now=clock.t)  # 새 기준가 게시(값은 같다고 가정)
fund.settle(A["admin"], box["rid"], now=clock.t)
rows.append(("상환 정산", "다음 영업일 09:00", clock.t - t0, fund.requests[box["rid"]]["state"]))
on_chain("상환 청구", "redeem_claim", 0, lambda: box.update(cash=fund.claim(A["me"], box["rid"])))
on_chain("현금화 요청 40 tUSD", "offramp", 40 * S, lambda: off.request(A["me"], 40 * S))
off.process()
rows.append(("은행 입금", "은행 영업시간", 0, off.orders[1]["state"]))
for name, why, sec, st in rows:
    print(f"{name} | {why} | {sec:,}초 | {st}")
print("청약 지분", box["sh"] / S, "| 상환으로 받은 돈", box["cash"] / S, "tUSD")
print("끝난 시각", when(clock.t))
print("장부 안 합계", sum(r[2] for r in rows if r[1] == "최종 확정"), "초, 장부 밖 합계",
      sum(r[2] for r in rows if r[1] != "최종 확정"), "초")

# 같은 현금화를 요청하는 시각만 바꾼다
for label, t in (("금 15:00", FRI15), ("금 21:00", FRI15 + 6 * 3600), ("토 10:00", 5 * DAY + 10 * 3600)):
    c = T.Clock(t)
    tok = T.Token("tUSD", "a")
    tok.mint("a", "me", 100 * S)
    o = T.OffRamp(c, tok)
    o.request("me", 100 * S)
    if not o.process():
        c.t = next_biz9(c.t)
        o.process()
    print(f"현금화 요청 {label} -> 입금 {when(o.orders[1]['done_at'])}, {(c.t - t) / 3600:.0f}시간 뒤")
