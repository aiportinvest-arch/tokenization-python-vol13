# Con el libro original en Python: ruta stablecoin, ruta MMF, tesorería corta y participaciones a la ventanilla.
import json, os, subprocess, sys
from pathlib import Path

if not os.environ.get("AIPORT_ROOT"):
    print("Falta AIPORT_ROOT. Sin el código fuente del sitio, lea los archivos de salida en ch18/out/.")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
sys.path.insert(0, str(ROOT / "toy"))
import toyledger as T

S, DAY, HOUR = T.SCALE, 86400, 3600
FRI15 = 4 * DAY + 15 * HOUR
NAMES = ["lun", "mar", "mié", "jue", "vie", "sáb", "dom"]
show = lambda t: f"{NAMES[t // DAY % 7]} {t % DAY // HOUR:02d}:{t % HOUR // 60:02d}:{t % 60:02d}"


def world(t0, reserve=0):
    clock = T.Clock(t0)
    usd = T.Token("tUSD", "admin")
    fund = T.FundToken("tFUND", "admin", usd, "TREASURY")
    fund.add_trusted_issuer("admin", "issuer")
    for who in ("me", "TREASURY"):
        fund.register_claim("issuer", who, "KYC")
    usd.mint("admin", "me", 1000 * S)
    usd.mint("admin", "TREASURY", reserve * S)
    fund.set_nav("admin", S, t0)
    fund.subscribe("me", 100 * S)
    return clock, usd, fund


def code(f):
    try:
        return f()
    except T.LedgerError as e:
        return e.code


print("1) Stablecoin: solicitud en ventanilla → 36 s → procesada")
clock, usd, fund = world(FRI15)
off = T.OffRamp(clock, usd)
off.request("me", 100 * S); clock.advance(36)
print("   órdenes procesadas", off.process(), "· abono", show(off.orders[1]["done_at"]))

print("2) MMF tokenizado: solicitud → liquidar → cobrar → ventanilla")
clock, usd, fund = world(FRI15, reserve=2000)
off = T.OffRamp(clock, usd)
rid = fund.request_redeem("me", 100 * S)
print("   cobrar justo tras pedir:", code(lambda: fund.claim("me", rid)))
clock.t = 7 * DAY + 9 * HOUR
age = (clock.t - fund.nav_time) // HOUR
print(f"   lun 09:00, liquidar con NAV del viernes ({age} h):", code(lambda: fund.settle("admin", rid, clock.t)))
fund.set_nav("admin", 1_000_400, clock.t)
fund.settle("admin", rid, clock.t)
clock.advance(36); cash = fund.claim("me", rid)
off.request("me", cash); clock.advance(36); off.process()
print(f"   liquidar con NAV nuevo 1.0004 → {cash / S:.2f} tUSD · abono", show(off.orders[1]["done_at"]))

print("3) Tesorería solo con los 100 suscritos y el NAV subió")
clock, usd, fund = world(FRI15)
rid = fund.request_redeem("me", 100 * S)
fund.set_nav("admin", 1_000_400, clock.t); fund.settle("admin", rid, clock.t)
state = lambda: f"emitido {fund.supply / S:.0f} · bloqueadas {fund.locked[rid] / S:.0f} · solicitud {fund.requests[rid]['state']}"
print("   antes de cobrar:", state())
print("   cobrar:", code(lambda: fund.claim("me", rid)), "→", state())

print("4) Enviar participaciones directo a la ventanilla")
clock, usd, fund = world(FRI15)
off = T.OffRamp(clock, fund)
print("   ventanilla fuera de la lista permitida:", code(lambda: off.request("me", 10 * S)))
fund.register_claim("issuer", "OFFRAMP", "KYC")
off.request("me", 10 * S)
print("   tras registrarla:", off.process(), off.orders[1]["state"], "· procesada sin liquidar")

print("5) Comparar nextBiz9 con el JavaScript original")
line = next(x for x in (ROOT / "app" / "token.js").read_text(encoding="utf-8").splitlines() if x.startswith("function nextBiz9"))
got = json.loads(subprocess.run(["node", "-e", line + ";console.log(JSON.stringify([...Array(168)].map((_,h)=>nextBiz9(h*3600))))"],
                                capture_output=True, check=True).stdout)


def next_biz9(t):
    c = t // DAY * DAY + 9 * HOUR
    c += DAY if c <= t else 0
    while c // DAY % 7 >= 5:
        c += DAY
    return c


print("   horas en punto que coinciden:", sum(a == next_biz9(h * HOUR) for h, a in enumerate(got)), "/ 168 · vie 15:00 →", show(got[4 * 24 + 15]))
