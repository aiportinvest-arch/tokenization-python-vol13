# 파이썬 원장 원본(toy/toyledger.py)으로 스테이블코인 경로, MMF 경로, 금고 부족, 지분을 창구에 바로 넣기를 돌린다.
import json, os, subprocess, sys
from pathlib import Path

if not os.environ.get("AIPORT_ROOT"):
    print("AIPORT_ROOT 가 없습니다. 사이트 소스가 없으면 ch18/out/ 의 출력 파일을 읽으면 됩니다.")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
sys.path.insert(0, str(ROOT / "toy"))
import toyledger as T

S, DAY, HOUR = T.SCALE, 86400, 3600
FRI15 = 4 * DAY + 15 * HOUR
NAMES = "월화수목금토일"
show = lambda t: f"{NAMES[t // DAY % 7]} {t % DAY // HOUR:02d}:{t % HOUR // 60:02d}:{t % 60:02d}"


def world(t0, reserve=0):
    clock = T.Clock(t0)
    usd = T.Token("tUSD", "admin")
    fund = T.FundToken("tFUND", "admin", usd, "TREASURY")
    fund.add_trusted_issuer("admin", "issuer")
    for who in ("me", "TREASURY"):
        fund.register_claim("issuer", who, "KYC")
    usd.mint("admin", "me", 1000 * S)
    usd.mint("admin", "TREASURY", reserve * S)
    fund.set_nav("admin", S, t0)
    fund.subscribe("me", 100 * S)
    return clock, usd, fund


def code(f):
    try:
        return f()
    except T.LedgerError as e:
        return e.code


print("1) 스테이블코인: 창구 요청 → 36초 확정 → 처리")
clock, usd, fund = world(FRI15)
off = T.OffRamp(clock, usd)
off.request("me", 100 * S); clock.advance(36)
print("   처리된 주문", off.process(), "· 입금", show(off.orders[1]["done_at"]))

print("2) 토큰화 MMF: 상환 요청 → 정산 → 청구 → 창구")
clock, usd, fund = world(FRI15, reserve=2000)
off = T.OffRamp(clock, usd)
rid = fund.request_redeem("me", 100 * S)
print("   요청 직후 청구:", code(lambda: fund.claim("me", rid)))
clock.t = 7 * DAY + 9 * HOUR
age = (clock.t - fund.nav_time) // HOUR
print(f"   월 09:00, 금요일 기준가({age}시간 전)로 정산:", code(lambda: fund.settle("admin", rid, clock.t)))
fund.set_nav("admin", 1_000_400, clock.t)
fund.settle("admin", rid, clock.t)
clock.advance(36); cash = fund.claim("me", rid)
off.request("me", cash); clock.advance(36); off.process()
print(f"   새 기준가 1.0004 로 정산 → {cash / S:.2f} tUSD · 입금", show(off.orders[1]["done_at"]))

print("3) 금고에 청약금 100 만 있고 기준가가 오른 경우")
clock, usd, fund = world(FRI15)
rid = fund.request_redeem("me", 100 * S)
fund.set_nav("admin", 1_000_400, clock.t); fund.settle("admin", rid, clock.t)
state = lambda: f"발행량 {fund.supply / S:.0f} · 잠긴 지분 {fund.locked[rid] / S:.0f} · 요청 {fund.requests[rid]['state']}"
print("   청구 전:", state())
print("   청구:", code(lambda: fund.claim("me", rid)), "→", state())

print("4) 지분을 창구에 바로 넣기")
clock, usd, fund = world(FRI15)
off = T.OffRamp(clock, fund)
print("   창구 주소가 허용 목록에 없을 때:", code(lambda: off.request("me", 10 * S)))
fund.register_claim("issuer", "OFFRAMP", "KYC")
off.request("me", 10 * S)
print("   등록한 뒤:", off.process(), off.orders[1]["state"], "· 정산 없이 처리됨")

print("5) nextBiz9 를 원래 자바스크립트로 불러 맞춰 보기")
line = next(x for x in (ROOT / "app" / "token.js").read_text(encoding="utf-8").splitlines() if x.startswith("function nextBiz9"))
got = json.loads(subprocess.run(["node", "-e", line + ";console.log(JSON.stringify([...Array(168)].map((_,h)=>nextBiz9(h*3600))))"],
                                capture_output=True, check=True).stdout)


def next_biz9(t):
    c = t // DAY * DAY + 9 * HOUR
    c += DAY if c <= t else 0
    while c // DAY % 7 >= 5:
        c += DAY
    return c


print("   한 주 168개 정각 일치:", sum(a == next_biz9(h * HOUR) for h, a in enumerate(got)), "/ 168 · 금 15:00 →", show(got[4 * 24 + 15]))
