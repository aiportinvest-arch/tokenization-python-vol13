# ch03_token_rules.py - put public (tUSD) and permissioned (tSEC) transfers in the same block and watch the results split by token
# Reads: AIPORT_ROOT/toy/toyledger.py (names and amounts are made up)
import os
import sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT is not set. Without the site source, read the saved output files in ch03/out/.")
    sys.exit(2)
sys.path.insert(0, str(Path(os.environ["AIPORT_ROOT"]) / "toy"))
import toyledger as T  # noqa: E402

S = T.SCALE
led = T.Ledger(T.Clock(4 * 86400 + 15 * 3600))
W = {n: T.Wallet() for n in ("alice", "bob", "carol")}
for w in W.values():
    led.register(w)
A = {n: w.address for n, w in W.items()}
usd, sec = T.Token("tUSD", "admin"), T.PermissionedToken("tSEC", "admin")
sec.add_trusted_issuer("admin", "issuer1")
sec.register_claim("issuer1", A["alice"], "KYC")
sec.register_claim("issuer1", A["bob"], "KYC")
usd.mint("admin", A["alice"], 100 * S)
sec.mint("admin", A["alice"], 50 * S)


def block(title, jobs):
    ids = [(name, led.submit(W[frm], tok, A[to], amt * S, name)) for name, frm, tok, to, amt in jobs]
    led.produce_block()
    print(title)
    for name, i in ids:
        print(f"  {name}: {led.txs[i]['status']} {led.txs[i]['error'] or ''}".rstrip())


def balances():
    for tok in (usd, sec):
        print("  balance", tok.symbol, {n: tok.balance_of(a) / S for n, a in A.items()})


block("[Block 1] send both tokens to the same person", [
    ("tUSD 10 -> carol", "alice", usd, "carol", 10),
    ("tSEC 10 -> carol", "alice", sec, "carol", 10),
    ("tSEC 10 -> bob", "alice", sec, "bob", 10)])
balances()
try:
    sec.register_claim("issuer2", A["carol"], "KYC")
except T.LedgerError as e:
    print("An issuer not on the list attaches a claim:", e.code)

sec.trusted.discard("issuer1")  # remove just one issuer from the list
print("\nEligible after removing issuer1:", [n for n, a in A.items() if sec.is_verified(a)] or "no one",
      "| claim records left", sum(len(c) for c in sec.claims.values()))
block("[Block 2] after removing the issuer", [
    ("tSEC 5 -> alice", "bob", sec, "alice", 5),
    ("tUSD 5 -> alice", "carol", usd, "alice", 5)])
balances()

print("\nCheck order (which is caught first when several things are wrong)")
for label, frm, to, amt in (("amount 0, not eligible", "bob", "carol", 0), ("short balance, not eligible", "bob", "carol", 999),
                            ("sender not eligible", "bob", "carol", 1)):
    try:
        sec.transfer(A[frm], A[to], amt * S)
    except T.LedgerError as e:
        print(f"  {label} -> {e.code}")
