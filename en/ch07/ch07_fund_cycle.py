# One full cycle from subscription to claim: runs the FundToken of the Python toy ledger and ledger.js in the same order and compares. Test values.
import json, os, subprocess, sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Without the site source, read the output files in ch07/out/.")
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
        log.append((name, "OK" if r is None else str(r)))
    except LedgerError as e:
        log.append((name, e.code))


step("subscribe 100 before check", lambda: f.subscribe("me", 100 * S))
f.register_claim("kyc", "me", "KYC")
step("subscribe 100 after check", lambda: f.subscribe("me", 100 * S))
step("request redemption of 50", lambda: f.request_redeem("me", 50 * S))
step("claim before settlement", lambda: f.claim("me", 1))
step("Mon 09:00 settle, old price", lambda: f.settle("admin", 1, MON9))
step("post a new Monday price", lambda: f.set_nav("admin", NAV, MON9))
step("settle again", lambda: f.settle("admin", 1, MON9))
step("cancel after settlement", lambda: f.cancel("me", 1))
step("someone else claims", lambda: f.claim("bob", 1))
step("owner claims", lambda: f.claim("me", 1))
step("claim once more", lambda: f.claim("me", 1))
end = [usd.balance_of("me"), usd.balance_of("TREASURY"), f.balance_of("me"), f.supply]

JS = r"""
const L=require(process.argv[1]),S=1000000n,N=996551n,F=399600,M=637200,o=[];const u=new L.Token('tUSD','admin'),f=new L.FundToken('tFUND','admin',u,'TREASURY');
u.mint('admin','me',1000n*S);u.mint('admin','TREASURY',2000n*S);f.addTrustedIssuer('admin','kyc');f.setNav('admin',N,F);
const st=g=>{try{const r=g();o.push(r===undefined?'OK':String(r))}catch(e){if(!e.code)throw e;o.push(e.code)}};
st(()=>f.subscribe('me',100n*S));f.registerClaim('kyc','me','KYC');st(()=>f.subscribe('me',100n*S));st(()=>f.requestRedeem('me',50n*S));st(()=>f.claim('me',1));
st(()=>f.settle('admin',1,M));st(()=>f.setNav('admin',N,M));st(()=>f.settle('admin',1,M));st(()=>f.cancel('me',1));st(()=>f.claim('bob',1));st(()=>f.claim('me',1));st(()=>f.claim('me',1));
console.log(JSON.stringify([o,[u.balanceOf('me'),u.balanceOf('TREASURY'),f.balanceOf('me'),f.supply].map(Number)]))"""
js, jend = json.loads(subprocess.run(["node", "-e", JS, str(ROOT / "app/ledger.js")], capture_output=True, check=True).stdout.decode("utf-8"))
for i, ((name, a), b) in enumerate(zip(log, js), 1):
    print(f"{i:>2}. {name:<28} -> {a:<17} {'same' if a == b else 'ledger.js: ' + b}")
print("end: my tUSD %.6f | vault tUSD %.6f | my shares %.6f | supply %.6f" % tuple(x / S for x in end))
print("same as the end balances of ledger.js:", end == jend)
print("Friday 15:00 -> Monday 09:00 =", (MON9 - FRI15) // 3600, "hours, limit", f.max_nav_age // 3600, "hours")
