# 청구가 중간에 실패하는 두 경우: 금고가 비었을 때, 배분이 0이 되는 아주 작은 요청. 두 구현을 나란히 본다. 테스트 값이다.
import json, os, subprocess, sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("사이트 소스가 없으면 ch08/out/ 의 출력 파일을 읽으면 된다.")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
sys.path.insert(0, str(ROOT / "toy"))
from toyledger import FundToken, LedgerError, Token, SCALE as S


def fund(treasury, holders):
    usd = Token("tUSD", "admin")
    f = FundToken("tFUND", "admin", usd, "TREASURY")
    usd.mint("admin", "TREASURY", treasury)
    f.add_trusted_issuer("admin", "kyc")
    for who, sh in holders:
        f.register_claim("kyc", who, "KYC")
        f.mint("admin", who, sh)
        f.request_redeem(who, sh)
    return usd, f


def attempt(f, who, rid):
    try:
        f.claim(who, rid)
        return "성공"
    except LedgerError as e:
        return e.code


print("1) 금고에 30 tUSD 뿐인데 50 지분(기준가 1)을 청구")
usd, f = fund(30 * S, [("me", 50 * S)])
f.settle("admin", 1)
seen = [(f.supply / S, f.locked[1] / S)]
for _ in range(2):
    r = attempt(f, "me", 1)
    seen.append((f.supply / S, f.locked[1] / S))
    print("   청구 ->", r, "| 공급", seen[-1][0], "| 잠긴 지분", seen[-1][1], "| 받은 돈", usd.balance_of("me") / S)
usd.mint("admin", "TREASURY", 100 * S)
print("   금고를 채운 뒤 청구 ->", attempt(f, "me", 1), "| 받은 돈", usd.balance_of("me") / S, "| 공급", f.supply / S)

JS = r"""const L=require(process.argv[1]),S=1000000n;const u=new L.Token('tUSD','admin'),f=new L.FundToken('tFUND','admin',u,'TREASURY');u.mint('admin','TREASURY',30n*S);
f.addTrustedIssuer('admin','kyc');f.registerClaim('kyc','me','KYC');f.mint('admin','me',50n*S);f.requestRedeem('me',50n*S);f.settle('admin',1);const o=[[Number(f.supply)/1e6,Number(f.locked[1])/1e6]];
for(let i=0;i<2;i++){try{f.claim('me',1)}catch(e){}o.push([Number(f.supply)/1e6,Number(f.locked[1])/1e6])}console.log(JSON.stringify(o))"""
js = json.loads(subprocess.run(["node", "-e", JS, str(ROOT / "app/ledger.js")], capture_output=True, check=True).stdout)
print("   ledger.js 도 공급·잠긴 지분이 같게 변하는가:", js == [list(x) for x in seen])


def claim_checked(f, who, rid):
    """현금 이동이 될 수 있는지 먼저 보고 나서 장부를 바꾼다."""
    r = f.requests[rid]
    if f.cash.balance_of(f.treasury) < r["cash"]:
        raise LedgerError("TREASURY_SHORT")
    return f.claim(who, rid)


usd, f = fund(30 * S, [("me", 50 * S)])
f.settle("admin", 1)
try:
    claim_checked(f, "me", 1)
except LedgerError as e:
    print("   검사를 앞에 두면 ->", e.code, "| 공급", f.supply / S, "| 잠긴 지분", f.locked[1] / S)

print("2) 큰 요청 1000 지분 옆의 최소 단위 1 짜리 요청, 한도 60")
usd, f = fund(5000 * S, [("big", 1000 * S), ("dust", 1)])
f.settle_cycle("admin", 60 * S)
print("   작은 요청의 배분", f.requests[2]["pay_shares"], "| 상태", f.requests[2]["state"], "| 청구 ->", attempt(f, "dust", 2), "| 청구 뒤 상태", f.requests[2]["state"])
