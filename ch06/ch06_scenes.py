# 막는 장치와 수습하는 장치를 파이썬 토이 원장과 ledger.js 에 똑같이 넣고 결과 코드를 맞춰 본다. 값은 모두 테스트 값이다.
import json, os, subprocess, sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("사이트 소스가 없으면 ch06/out/ 의 출력 파일을 읽으면 된다.")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
sys.path.insert(0, str(ROOT / "toy"))
from toyledger import Clock, Escrow, GuardianRecovery, LedgerError, PermissionedToken, Token, SCALE as S


def code(fn):
    try:
        fn()
        return "성공"
    except LedgerError as e:
        return e.code


clk = Clock(0)
usd, sec = Token("tUSD", "admin"), PermissionedToken("tSEC", "admin")
usd.mint("admin", "me", 100 * S)
sec.add_trusted_issuer("admin", "kyc")
sec.register_claim("kyc", "me", "KYC")
sec.mint("admin", "me", 50 * S)
esc, h = Escrow(clk), Escrow.h
py = [("허용 목록 밖으로 tSEC 10", code(lambda: sec.transfer("me", "dave", 10 * S))),
      ("잔액보다 큰 송금 500", code(lambda: usd.transfer("me", "bob", 500 * S))),
      ("0 tUSD 송금", code(lambda: usd.transfer("me", "bob", 0)))]
e1 = esc.create(usd, "me", 30 * S, h("s3cret"), 3600)
py += [("에스크로 1: 틀린 비밀", code(lambda: esc.claim(e1, "wrong", "carol"))),
       ("에스크로 1: 맞는 비밀", code(lambda: esc.claim(e1, "s3cret", "carol"))),
       ("에스크로 1: 한 번 더 청구", code(lambda: esc.claim(e1, "s3cret", "mallory")))]
e2 = esc.create(usd, "me", 20 * S, h("other"), 3600)
py.append(("에스크로 2: 만료 전 환불", code(lambda: esc.refund(e2))))
clk.advance(3600)
py += [("에스크로 2: 만료 뒤 청구", code(lambda: esc.claim(e2, "other", "carol"))),
       ("에스크로 2: 만료 뒤 환불", code(lambda: esc.refund(e2)))]
bal = [usd.balance_of(x) / S for x in ("me", "carol", "ESCROW")]

JS = r"""
const L=require(process.argv[1]),S=1000000n,clk=new L.Clock(0),o=[];const run=f=>{try{f();o.push('성공')}catch(e){o.push(e.code)}};
const usd=new L.Token('tUSD','admin'),sec=new L.PermissionedToken('tSEC','admin'),esc=new L.Escrow(clk);
usd.mint('admin','me',100n*S);sec.addTrustedIssuer('admin','kyc');sec.registerClaim('kyc','me','KYC');sec.mint('admin','me',50n*S);
run(()=>sec.transfer('me','dave',10n*S));run(()=>usd.transfer('me','bob',500n*S));run(()=>usd.transfer('me','bob',0n));
const a=esc.create(usd,'me',30n*S,'H1',3600);run(()=>esc.claim(a,'x','carol'));run(()=>esc.claim(a,'H1','carol'));run(()=>esc.claim(a,'H1','mallory'));
const b=esc.create(usd,'me',20n*S,'H2',3600);run(()=>esc.refund(b));clk.advance(3600);run(()=>esc.claim(b,'H2','carol'));run(()=>esc.refund(b));
console.log(JSON.stringify([o,['me','carol','ESCROW'].map(x=>Number(usd.balanceOf(x))/1e6)]))"""
js, jbal = json.loads(subprocess.run(["node", "-e", JS, str(ROOT / "app/ledger.js")], capture_output=True, check=True).stdout.decode("utf-8"))
for (name, a), b in zip(py, js):
    print(f"{name:<22} 파이썬 {a:<13} ledger.js {b:<13} {'같다' if a == b else '다르다'}")
print("끝난 뒤 tUSD: me %.2f | carol %.2f | ESCROW %.2f" % tuple(bal), "| 두 구현 같다:", bal == jbal)

print("가디언 복구 (파이썬 토이 원장에만 있다)")
g = GuardianRecovery(clk, ["g1", "g2", "g3"])
g.start("새 공개키")
print("  승인 전 실행       ", code(g.execute))
print("  명단 밖 사람의 승인 ", code(lambda: g.approve("x")))
g.approve("g1"); g.approve("g1")
print("  g1 이 두 번 승인    ", code(g.execute))
g.approve("g2")
print("  g2 승인 직후       ", code(g.execute))
clk.advance(86400)
print("  24시간 뒤          ", code(g.execute))
