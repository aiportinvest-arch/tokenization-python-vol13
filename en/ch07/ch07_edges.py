# Four inputs not in the test vectors: negative redemption, zero redemption, eligibility revoked after a request, and the rounding when subscribing and redeeming everything right away. Test values.
import os, sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Without the site source, read the output files in ch07/out/.")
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
        return f"OK({fn()})"
    except LedgerError as e:
        return e.code


usd, f = fresh(1_000_000)
f.subscribe("me", 10 * S)
print("1) a wallet with 10 shares requests redemption of -100 shares (price 1)")
print("   request:", code(lambda: f.request_redeem("me", -100 * S)), "| my shares", f.balance_of("me") / S, "| supply", f.supply / S)
rid = f.request_redeem("me", 100 * S)
f.settle("admin", rid)
print("   redeem and claim the shares that appeared:", code(lambda: f.claim("me", rid)), "| my tUSD", usd.balance_of("me") / S, "| supply", f.supply / S)


def request_checked(fund, who, shares):
    """Redemption request with the same first check as a token transfer in front."""
    if shares <= 0:
        raise LedgerError("BAD_AMOUNT")
    return fund.request_redeem(who, shares)


usd, f = fresh()
print("   with one check line added:", code(lambda: request_checked(f, "me", -100 * S)))

f.subscribe("me", 10 * S)
print("2) 0-share redemption request:", code(lambda: f.request_redeem("me", 0)))
f.settle("admin", 1)
print("   claim after settlement:", code(lambda: f.claim("me", 1)), "| the request stays", f.requests[1]["state"])

usd, f = fresh()
sh = f.subscribe("me", 100 * S)
rid = f.request_redeem("me", 50 * S)
f.revoke_claim("kyc", "me", "KYC")
f.settle("admin", rid)
print("3) claim by someone whose eligibility was revoked after the request:", code(lambda: f.claim("me", rid)), "| new subscription:", code(lambda: f.subscribe("me", 10 * S)))

print("4) subscribe 100 tUSD and redeem everything at the same price")
for nav in (996_551, 1_000_000, 1_040_000, 3_000_000):
    usd, f = fresh(nav)
    sh = f.subscribe("me", 100 * S)
    rid = f.request_redeem("me", sh)
    f.settle("admin", rid)
    f.claim("me", rid)
    print(f"   price {nav / S:.6f} | shares {sh} | money short on return {1000 * S - usd.balance_of('me')} smallest units")
