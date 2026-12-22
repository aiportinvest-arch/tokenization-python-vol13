# 시험 벡터에 없는 입력 넷: 음수 상환, 0 상환, 상환 요청 뒤 자격 철회, 청약 뒤 곧바로 전량 상환할 때의 끝수. 테스트 값이다.
import os, sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("사이트 소스가 없으면 ch07/out/ 의 출력 파일을 읽으면 된다.")
    sys.exit(2)
sys.path.insert(0, str(Path(os.environ["AIPORT_ROOT"]) / "toy"))
from toyledger import FundToken, LedgerError, Token, SCALE as S


def fresh(nav=996_551):
    usd = Token("tUSD", "admin")
    f = FundToken("tFUND", "admin", usd, "TREASURY")
    usd.mint("admin", "me", 1000 * S)
    usd.mint("admin", "TREASURY", 2000 * S)
    f.add_trusted_issuer("admin", "kyc")
    f.register_claim("kyc", "me", "KYC")
    f.set_nav("admin", nav)
    return usd, f


def code(fn):
    try:
        return f"성공({fn()})"
    except LedgerError as e:
        return e.code


usd, f = fresh(1_000_000)
f.subscribe("me", 10 * S)
print("1) 10 지분을 가진 지갑이 -100 지분 상환을 요청 (기준가 1)")
print("   요청:", code(lambda: f.request_redeem("me", -100 * S)), "| 내 지분", f.balance_of("me") / S, "| 공급", f.supply / S)
rid = f.request_redeem("me", 100 * S)
f.settle("admin", rid)
print("   생긴 지분을 다시 상환해 청구:", code(lambda: f.claim("me", rid)), "| 내 tUSD", usd.balance_of("me") / S, "| 공급", f.supply / S)


def request_checked(fund, who, shares):
    """토큰 전송과 같은 첫 검사를 앞에 붙인 상환 요청."""
    if shares <= 0:
        raise LedgerError("BAD_AMOUNT")
    return fund.request_redeem(who, shares)


usd, f = fresh()
print("   검사 한 줄을 붙이면:", code(lambda: request_checked(f, "me", -100 * S)))

f.subscribe("me", 10 * S)
print("2) 0 지분 상환 요청:", code(lambda: f.request_redeem("me", 0)))
f.settle("admin", 1)
print("   정산 뒤 청구:", code(lambda: f.claim("me", 1)), "| 요청은 계속", f.requests[1]["state"])

usd, f = fresh()
sh = f.subscribe("me", 100 * S)
rid = f.request_redeem("me", 50 * S)
f.revoke_claim("kyc", "me", "KYC")
f.settle("admin", rid)
print("3) 요청 뒤 자격이 철회된 사람의 청구:", code(lambda: f.claim("me", rid)), "| 새 청약:", code(lambda: f.subscribe("me", 10 * S)))

print("4) 100 tUSD 를 청약하고 같은 기준가로 전량 상환")
for nav in (996_551, 1_000_000, 1_040_000, 3_000_000):
    usd, f = fresh(nav)
    sh = f.subscribe("me", 100 * S)
    rid = f.request_redeem("me", sh)
    f.settle("admin", rid)
    f.claim("me", rid)
    print(f"   기준가 {nav / S:.6f} | 지분 {sh} | 돌아온 돈의 모자람 {1000 * S - usd.balance_of('me')} 최소 단위")
