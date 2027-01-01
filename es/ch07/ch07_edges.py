# Cuatro entradas que no están en los vectores de prueba: reembolso negativo, reembolso cero, elegibilidad revocada tras la solicitud y el redondeo al suscribir y reembolsar todo enseguida. Valores de prueba.
import os, sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Sin el código del sitio, lea los archivos de salida en ch07/out/.")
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
        return f"correcto({fn()})"
    except LedgerError as e:
        return e.code


usd, f = fresh(1_000_000)
f.subscribe("me", 10 * S)
print("1) una billetera con 10 participaciones pide reembolsar -100 (precio 1)")
print("   solicitud:", code(lambda: f.request_redeem("me", -100 * S)), "| mis participaciones", f.balance_of("me") / S, "| emisión", f.supply / S)
rid = f.request_redeem("me", 100 * S)
f.settle("admin", rid)
print("   reembolsar y reclamar las que aparecieron:", code(lambda: f.claim("me", rid)), "| mis tUSD", usd.balance_of("me") / S, "| emisión", f.supply / S)


def request_checked(fund, who, shares):
    """Solicitud de reembolso con la misma primera revisión que una transferencia de token por delante."""
    if shares <= 0:
        raise LedgerError("BAD_AMOUNT")
    return fund.request_redeem(who, shares)


usd, f = fresh()
print("   con una línea de revisión:", code(lambda: request_checked(f, "me", -100 * S)))

f.subscribe("me", 10 * S)
print("2) solicitud de reembolso de 0 participaciones:", code(lambda: f.request_redeem("me", 0)))
f.settle("admin", 1)
print("   reclamo tras la liquidación:", code(lambda: f.claim("me", 1)), "| la solicitud sigue", f.requests[1]["state"])

usd, f = fresh()
sh = f.subscribe("me", 100 * S)
rid = f.request_redeem("me", 50 * S)
f.revoke_claim("kyc", "me", "KYC")
f.settle("admin", rid)
print("3) reclamo de alguien a quien se le revocó la elegibilidad tras la solicitud:", code(lambda: f.claim("me", rid)), "| nueva suscripción:", code(lambda: f.subscribe("me", 10 * S)))

print("4) suscribir 100 tUSD y reembolsar todo al mismo precio")
for nav in (996_551, 1_000_000, 1_040_000, 3_000_000):
    usd, f = fresh(nav)
    sh = f.subscribe("me", 100 * S)
    rid = f.request_redeem("me", sh)
    f.settle("admin", rid)
    f.claim("me", rid)
    print(f"   precio {nav / S:.6f} | participaciones {sh} | faltante al volver {1000 * S - usd.balance_of('me')} unidades mínimas")
