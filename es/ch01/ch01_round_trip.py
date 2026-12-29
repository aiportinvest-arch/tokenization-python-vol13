# ch01_round_trip.py - una vuelta en el libro de juguete (enviar, suscribir, reembolsar, cobrar), con la espera simulada en cada parada
# Lee: AIPORT_ROOT/toy/toyledger.py (todos los montos son valores de prueba inventados)
import os
import sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT no está definida. Sin el código del sitio, lea las salidas guardadas en ch01/out/.")
    sys.exit(2)
sys.path.insert(0, str(Path(os.environ["AIPORT_ROOT"]) / "toy"))
import toyledger as T  # noqa: E402

S, DAY = T.SCALE, 86400
FRI15 = 4 * DAY + 15 * 3600


def when(t):
    return f"{('lun', 'mar', 'mié', 'jue', 'vie', 'sáb', 'dom')[t // DAY % 7]} {t % DAY // 3600:02d}:{t % 3600 // 60:02d}:{t % 60:02d}"


def next_biz9(t):  # siguiente día hábil 09:00 (misma regla que nextBiz9 en token.js)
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
fund.add_trusted_issuer(A["admin"], "EmisorKYC")
for who in (A["me"], "TREASURY"):
    fund.register_claim("EmisorKYC", who, "KYC")
fund.set_nav(A["admin"], 996_600, now=clock.t)
rows, box = [], {}


def on_chain(name, kind, amt, run):  # firmar, enviar y producir bloques hasta que sea final
    t0 = clock.t
    tx = led.execute(W["me"], kind, "TREASURY", "-", amt, name, run)
    while led.status(tx) not in ("finalized", "failed"):
        led.produce_block()
    rows.append((name, "finalidad", clock.t - t0, led.status(tx)))


on_chain("Enviar 100 tUSD", "transfer", 100 * S, lambda: usd.transfer(A["me"], A["bob"], 100 * S))
on_chain("Suscribir 100 tUSD", "subscribe", 100 * S,
         lambda: box.update(sh=fund.subscribe(A["me"], 100 * S)))
on_chain("Reembolsar 50 partes", "redeem_request", 50 * S,
         lambda: box.update(rid=fund.request_redeem(A["me"], 50 * S)))
t0 = clock.t
clock.t = next_biz9(clock.t)
try:
    fund.settle(A["admin"], box["rid"], now=clock.t)
except T.LedgerError as e:
    print("Primer intento de liquidar el lunes:", e.code, f"(antigüedad del NAV {(clock.t - fund.nav_time) / 3600:.0f} h)")
fund.set_nav(A["admin"], 996_600, now=clock.t)  # publicar un NAV nuevo (se supone el mismo valor)
fund.settle(A["admin"], box["rid"], now=clock.t)
rows.append(("Liquidación del reembolso", "día hábil siguiente 09:00", clock.t - t0, fund.requests[box["rid"]]["state"]))
on_chain("Cobro del reembolso", "redeem_claim", 0, lambda: box.update(cash=fund.claim(A["me"], box["rid"])))
on_chain("Retirar 40 tUSD", "offramp", 40 * S, lambda: off.request(A["me"], 40 * S))
off.process()
rows.append(("Depósito bancario", "horario bancario", 0, off.orders[1]["state"]))
for name, why, sec, st in rows:
    print(f"{name} | {why} | {sec:,} s | {st}")
print("Partes suscritas", box["sh"] / S, "| Cobrado por el reembolso", box["cash"] / S, "tUSD")
print("Hora final", when(clock.t))
print("Dentro del libro", sum(r[2] for r in rows if r[1] == "finalidad"), "s, fuera del libro",
      sum(r[2] for r in rows if r[1] != "finalidad"), "s")

# la misma solicitud de retiro; solo cambia la hora en que se pide
for label, t in (("vie 15:00", FRI15), ("vie 21:00", FRI15 + 6 * 3600), ("sáb 10:00", 5 * DAY + 10 * 3600)):
    c = T.Clock(t)
    tok = T.Token("tUSD", "a")
    tok.mint("a", "me", 100 * S)
    o = T.OffRamp(c, tok)
    o.request("me", 100 * S)
    if not o.process():
        c.t = next_biz9(c.t)
        o.process()
    print(f"Retiro pedido {label} -> depositado {when(o.orders[1]['done_at'])}, {(c.t - t) / 3600:.0f} h después")
