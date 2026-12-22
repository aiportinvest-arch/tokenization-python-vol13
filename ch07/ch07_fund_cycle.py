# 청약에서 청구까지 한 바퀴: 파이썬 토이 원장과 ledger.js 의 FundToken 을 같은 순서로 돌려 맞춰 본다. 테스트 값이다.
import json, os, subprocess, sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("사이트 소스가 없으면 ch07/out/ 의 출력 파일을 읽으면 된다.")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
sys.path.insert(0, str(ROOT / "toy"))
from toyledger import FundToken, LedgerError, Token, SCALE as S

NAV, FRI15, MON9 = 996_551, 4 * 86400 + 15 * 3600, 7 * 86400 + 9 * 3600
usd = Token("tUSD", "admin")
f = FundToken("tFUND", "admin", usd, "TREASURY")
usd.mint("admin", "me", 1000 * S)
usd.mint("admin", "TREASURY", 2000 * S)
f.add_trusted_issuer("admin", "kyc")
f.set_nav("admin", NAV, FRI15)
log = []


def step(name, fn):
    try:
        r = fn()
        log.append((name, "성공" if r is None else str(r)))
    except LedgerError as e:
        log.append((name, e.code))


step("자격 확인 전 청약 100", lambda: f.subscribe("me", 100 * S))
f.register_claim("kyc", "me", "KYC")
step("자격 확인 뒤 청약 100", lambda: f.subscribe("me", 100 * S))
step("상환 요청 50 지분", lambda: f.request_redeem("me", 50 * S))
step("정산 전에 청구", lambda: f.claim("me", 1))
step("월요일 09:00 정산, 기준가 그대로", lambda: f.settle("admin", 1, MON9))
step("월요일 기준가를 새로 게시", lambda: f.set_nav("admin", NAV, MON9))
step("다시 정산", lambda: f.settle("admin", 1, MON9))
step("정산 뒤 취소", lambda: f.cancel("me", 1))
step("남이 청구", lambda: f.claim("bob", 1))
step("본인이 청구", lambda: f.claim("me", 1))
step("한 번 더 청구", lambda: f.claim("me", 1))
end = [usd.balance_of("me"), usd.balance_of("TREASURY"), f.balance_of("me"), f.supply]

JS = r"""
const L=require(process.argv[1]),S=1000000n,N=996551n,F=399600,M=637200,o=[];const u=new L.Token('tUSD','admin'),f=new L.FundToken('tFUND','admin',u,'TREASURY');
u.mint('admin','me',1000n*S);u.mint('admin','TREASURY',2000n*S);f.addTrustedIssuer('admin','kyc');f.setNav('admin',N,F);
const st=g=>{try{const r=g();o.push(r===undefined?'성공':String(r))}catch(e){if(!e.code)throw e;o.push(e.code)}};
st(()=>f.subscribe('me',100n*S));f.registerClaim('kyc','me','KYC');st(()=>f.subscribe('me',100n*S));st(()=>f.requestRedeem('me',50n*S));st(()=>f.claim('me',1));
st(()=>f.settle('admin',1,M));st(()=>f.setNav('admin',N,M));st(()=>f.settle('admin',1,M));st(()=>f.cancel('me',1));st(()=>f.claim('bob',1));st(()=>f.claim('me',1));st(()=>f.claim('me',1));
console.log(JSON.stringify([o,[u.balanceOf('me'),u.balanceOf('TREASURY'),f.balanceOf('me'),f.supply].map(Number)]))"""
js, jend = json.loads(subprocess.run(["node", "-e", JS, str(ROOT / "app/ledger.js")], capture_output=True, check=True).stdout.decode("utf-8"))
for i, ((name, a), b) in enumerate(zip(log, js), 1):
    print(f"{i:>2}. {name:<20} -> {a:<17} {'같다' if a == b else 'ledger.js: ' + b}")
print("끝: 내 tUSD %.6f | 금고 tUSD %.6f | 내 지분 %.6f | 공급 %.6f" % tuple(x / S for x in end))
print("ledger.js 의 끝 잔액과 같은가:", end == jend)
print("금요일 15:00 -> 월요일 09:00 =", (MON9 - FRI15) // 3600, "시간, 한도", f.max_nav_age // 3600, "시간")
