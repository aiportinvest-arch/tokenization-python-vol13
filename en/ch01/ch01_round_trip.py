# ch01_round_trip.py - one round trip on the toy ledger (send, subscribe, redeem, cash out), timing the simulated wait at each stop
# Reads: AIPORT_ROOT/toy/toyledger.py (all amounts are made-up test values)
import os
import sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT is not set. Without the site source, read the saved output files in ch01/out/.")
    sys.exit(2)
sys.path.insert(0, str(Path(os.environ["AIPORT_ROOT"]) / "toy"))
import toyledger as T  # noqa: E402

S, DAY = T.SCALE, 86400
FRI15 = 4 * DAY + 15 * 3600


def when(t):
    return f"{('Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun')[t // DAY % 7]} {t % DAY // 3600:02d}:{t % 3600 // 60:02d}:{t % 60:02d}"


def next_biz9(t):  # next business day 09:00 (same rule as nextBiz9 in token.js)
    c = t // DAY * DAY + 9 * 3600
    if c <= t:
        c += DAY
    while c // DAY % 7 >= 5:
        c += DAY
    return c


clock = T.Clock(FRI15)
led = T.Ledger(clock)
W = {n: T.Wallet() for n in ("admin", "me", "bob")}
for w in W.values():
    led.register(w)
A = {n: w.address for n, w in W.items()}
usd = T.Token("tUSD", A["admin"])
fund = T.FundToken("tFUND", A["admin"], usd, "TREASURY")
off = T.OffRamp(clock, usd)
usd.mint(A["admin"], A["me"], 1000 * S)
usd.mint(A["admin"], "TREASURY", 2000 * S)
fund.add_trusted_issuer(A["admin"], "KYCIssuer")
for who in (A["me"], "TREASURY"):
    fund.register_claim("KYCIssuer", who, "KYC")
fund.set_nav(A["admin"], 996_600, now=clock.t)
rows, box = [], {}


def on_chain(name, kind, amt, run):  # sign, submit, and produce blocks until final
    t0 = clock.t
    tx = led.execute(W["me"], kind, "TREASURY", "-", amt, name, run)
    while led.status(tx) not in ("finalized", "failed"):
        led.produce_block()
    rows.append((name, "finality", clock.t - t0, led.status(tx)))


on_chain("Send 100 tUSD", "transfer", 100 * S, lambda: usd.transfer(A["me"], A["bob"], 100 * S))
on_chain("Subscribe 100 tUSD", "subscribe", 100 * S,
         lambda: box.update(sh=fund.subscribe(A["me"], 100 * S)))
on_chain("Redeem 50 shares", "redeem_request", 50 * S,
         lambda: box.update(rid=fund.request_redeem(A["me"], 50 * S)))
t0 = clock.t
clock.t = next_biz9(clock.t)
try:
    fund.settle(A["admin"], box["rid"], now=clock.t)
except T.LedgerError as e:
    print("First Monday settle try:", e.code, f"(NAV age {(clock.t - fund.nav_time) / 3600:.0f} h)")
fund.set_nav(A["admin"], 996_600, now=clock.t)  # post a new NAV (same value assumed)
fund.settle(A["admin"], box["rid"], now=clock.t)
rows.append(("Redemption settlement", "next business day 09:00", clock.t - t0, fund.requests[box["rid"]]["state"]))
on_chain("Redemption claim", "redeem_claim", 0, lambda: box.update(cash=fund.claim(A["me"], box["rid"])))
on_chain("Cash out 40 tUSD", "offramp", 40 * S, lambda: off.request(A["me"], 40 * S))
off.process()
rows.append(("Bank deposit", "bank hours", 0, off.orders[1]["state"]))
for name, why, sec, st in rows:
    print(f"{name} | {why} | {sec:,} s | {st}")
print("Shares subscribed", box["sh"] / S, "| Cash from redemption", box["cash"] / S, "tUSD")
print("Finished at", when(clock.t))
print("Inside the ledger", sum(r[2] for r in rows if r[1] == "finality"), "s, outside the ledger",
      sum(r[2] for r in rows if r[1] != "finality"), "s")

# the same cash-out request; only the request time changes
for label, t in (("Fri 15:00", FRI15), ("Fri 21:00", FRI15 + 6 * 3600), ("Sat 10:00", 5 * DAY + 10 * 3600)):
    c = T.Clock(t)
    tok = T.Token("tUSD", "a")
    tok.mint("a", "me", 100 * S)
    o = T.OffRamp(c, tok)
    o.request("me", 100 * S)
    if not o.process():
        c.t = next_biz9(c.t)
        o.process()
    print(f"Cash out requested {label} -> deposited {when(o.orders[1]['done_at'])}, {(c.t - t) / 3600:.0f} h later")
