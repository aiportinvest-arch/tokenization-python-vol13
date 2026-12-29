# Two cases where a claim fails midway: an empty vault, and a tiny request whose share rounds to 0. The two implementations side by side. Test values.
import json, os, subprocess, sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Without the site source, read the saved output files in ch08/out/.")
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
        return "OK"
    except LedgerError as e:
        return e.code


print("1) The vault holds only 30 tUSD; claim 50 shares (NAV 1)")
usd, f = fund(30 * S, [("me", 50 * S)])
f.settle("admin", 1)
seen = [(f.supply / S, f.locked[1] / S)]
for _ in range(2):
    r = attempt(f, "me", 1)
    seen.append((f.supply / S, f.locked[1] / S))
    print("   claim ->", r, "| supply", seen[-1][0], "| locked shares", seen[-1][1], "| cash received", usd.balance_of("me") / S)
usd.mint("admin", "TREASURY", 100 * S)
print("   claim after refilling the vault ->", attempt(f, "me", 1), "| cash received", usd.balance_of("me") / S, "| supply", f.supply / S)

JS = r"""const L=require(process.argv[1]),S=1000000n;const u=new L.Token('tUSD','admin'),f=new L.FundToken('tFUND','admin',u,'TREASURY');u.mint('admin','TREASURY',30n*S);
f.addTrustedIssuer('admin','kyc');f.registerClaim('kyc','me','KYC');f.mint('admin','me',50n*S);f.requestRedeem('me',50n*S);f.settle('admin',1);const o=[[Number(f.supply)/1e6,Number(f.locked[1])/1e6]];
for(let i=0;i<2;i++){try{f.claim('me',1)}catch(e){}o.push([Number(f.supply)/1e6,Number(f.locked[1])/1e6])}console.log(JSON.stringify(o))"""
js = json.loads(subprocess.run(["node", "-e", JS, str(ROOT / "app/ledger.js")], capture_output=True, check=True).stdout)
print("   does ledger.js change supply and locked shares the same way:", js == [list(x) for x in seen])


def claim_checked(f, who, rid):
    """Check that the cash can move before changing the books."""
    r = f.requests[rid]
    if f.cash.balance_of(f.treasury) < r["cash"]:
        raise LedgerError("TREASURY_SHORT")
    return f.claim(who, rid)


usd, f = fund(30 * S, [("me", 50 * S)])
f.settle("admin", 1)
try:
    claim_checked(f, "me", 1)
except LedgerError as e:
    print("   with the check placed first ->", e.code, "| supply", f.supply / S, "| locked shares", f.locked[1] / S)

print("2) A request of 1 base unit next to a large request of 1000 shares, limit 60")
usd, f = fund(5000 * S, [("big", 1000 * S), ("dust", 1)])
f.settle_cycle("admin", 60 * S)
print("   small request's share", f.requests[2]["pay_shares"], "| state", f.requests[2]["state"], "| claim ->", attempt(f, "dust", 2), "| state after claim", f.requests[2]["state"])
