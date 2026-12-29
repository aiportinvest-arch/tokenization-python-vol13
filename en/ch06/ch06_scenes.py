# Puts the guarding and the cleanup devices into the Python toy ledger and ledger.js alike and matches the result codes. All values are test values.
import json, os, subprocess, sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Without the site source, read the output files in ch06/out/.")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
sys.path.insert(0, str(ROOT / "toy"))
from toyledger import Clock, Escrow, GuardianRecovery, LedgerError, PermissionedToken, Token, SCALE as S


def code(fn):
    try:
        fn()
        return "OK"
    except LedgerError as e:
        return e.code


clk = Clock(0)
usd, sec = Token("tUSD", "admin"), PermissionedToken("tSEC", "admin")
usd.mint("admin", "me", 100 * S)
sec.add_trusted_issuer("admin", "kyc")
sec.register_claim("kyc", "me", "KYC")
sec.mint("admin", "me", 50 * S)
esc, h = Escrow(clk), Escrow.h
py = [("tSEC 10 to outside allowlist", code(lambda: sec.transfer("me", "dave", 10 * S))),
      ("send 500, over balance", code(lambda: usd.transfer("me", "bob", 500 * S))),
      ("send 0 tUSD", code(lambda: usd.transfer("me", "bob", 0)))]
e1 = esc.create(usd, "me", 30 * S, h("s3cret"), 3600)
py += [("escrow 1: wrong secret", code(lambda: esc.claim(e1, "wrong", "carol"))),
       ("escrow 1: right secret", code(lambda: esc.claim(e1, "s3cret", "carol"))),
       ("escrow 1: claim again", code(lambda: esc.claim(e1, "s3cret", "mallory")))]
e2 = esc.create(usd, "me", 20 * S, h("other"), 3600)
py.append(("escrow 2: refund too early", code(lambda: esc.refund(e2))))
clk.advance(3600)
py += [("escrow 2: claim after expiry", code(lambda: esc.claim(e2, "other", "carol"))),
       ("escrow 2: refund after expiry", code(lambda: esc.refund(e2)))]
bal = [usd.balance_of(x) / S for x in ("me", "carol", "ESCROW")]

JS = r"""
const L=require(process.argv[1]),S=1000000n,clk=new L.Clock(0),o=[];const run=f=>{try{f();o.push('OK')}catch(e){o.push(e.code)}};
const usd=new L.Token('tUSD','admin'),sec=new L.PermissionedToken('tSEC','admin'),esc=new L.Escrow(clk);
usd.mint('admin','me',100n*S);sec.addTrustedIssuer('admin','kyc');sec.registerClaim('kyc','me','KYC');sec.mint('admin','me',50n*S);
run(()=>sec.transfer('me','dave',10n*S));run(()=>usd.transfer('me','bob',500n*S));run(()=>usd.transfer('me','bob',0n));
const a=esc.create(usd,'me',30n*S,'H1',3600);run(()=>esc.claim(a,'x','carol'));run(()=>esc.claim(a,'H1','carol'));run(()=>esc.claim(a,'H1','mallory'));
const b=esc.create(usd,'me',20n*S,'H2',3600);run(()=>esc.refund(b));clk.advance(3600);run(()=>esc.claim(b,'H2','carol'));run(()=>esc.refund(b));
console.log(JSON.stringify([o,['me','carol','ESCROW'].map(x=>Number(usd.balanceOf(x))/1e6)]))"""
js, jbal = json.loads(subprocess.run(["node", "-e", JS, str(ROOT / "app/ledger.js")], capture_output=True, check=True).stdout.decode("utf-8"))
for (name, a), b in zip(py, js):
    print(f"{name:<30} Python {a:<13} ledger.js {b:<13} {'same' if a == b else 'different'}")
print("tUSD at the end: me %.2f | carol %.2f | ESCROW %.2f" % tuple(bal), "| both implementations same:", bal == jbal)

print("Guardian recovery (only in the Python toy ledger)")
g = GuardianRecovery(clk, ["g1", "g2", "g3"])
g.start("new public key")
print("  execute before approval    ", code(g.execute))
print("  approval from outsider     ", code(lambda: g.approve("x")))
g.approve("g1"); g.approve("g1")
print("  g1 approved twice          ", code(g.execute))
g.approve("g2")
print("  right after g2 approves    ", code(g.execute))
clk.advance(86400)
print("  24 hours later             ", code(g.execute))
