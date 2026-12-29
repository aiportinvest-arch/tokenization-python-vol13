# Cap. 10: correr la escena de cobro de los vectores de prueba en los libros de Python y JavaScript y compararlos.
import json, os, subprocess, sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Sin el código del sitio, lea los resultados guardados en ch10/out/.")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
sys.path.insert(0, str(ROOT / "toy"))
from toyledger import SCALE, Clock, OffRamp, Token

V = json.loads((ROOT / "vectors.json").read_text(encoding="utf-8"))
DAY = ("lun", "mar", "mié", "jue", "vie", "sáb", "dom")
label = lambda t: f"día {t // 86400} {DAY[t // 86400 % 7]} {t % 86400 // 3600:02d}:{t % 3600 // 60:02d}"

# 1) sacar solo la parte de cobro de los vectores
ops = V["ops"]
start = next(i for i, o in enumerate(ops) if o.get("call", {}).get("fn") == "offramp_request")
scene = [o for o in ops[start:] if o["op"] in ("setclock", "offproc")]
print("Escena de cobro en los vectores")
for o in scene:
    print("  ", o["op"], label(o["t"]) if o["op"] == "setclock" else f"esperado {o['expect']}")

# 2) libro de juguete en Python
clock = Clock(V["clock0"])
usd = Token("tUSD", "admin")
usd.mint("admin", "bob", 100 * SCALE)
off = OffRamp(clock, usd)
off.request("bob", 40 * SCALE)
py = []
for o in scene:
    if o["op"] == "setclock":
        clock.t = o["t"]
    else:
        py.append(off.process())
print("Python    ", py, "saldo de ventanilla", usd.balance_of("OFFRAMP") // SCALE, "estado", off.orders[1]["state"])

# 3) libro en JavaScript
js = """
const T = require(process.argv[1]), scene = JSON.parse(process.argv[2]);
const c = new T.Clock(0), u = new T.Token('tUSD', 'admin');
u.mint('admin', 'bob', 100n * T.SCALE);
const off = new T.OffRamp(c, u); off.request('bob', 40n * T.SCALE);
const got = [];
for (const o of scene) { if (o.op === 'setclock') c.t = o.t; else got.push(off.process()); }
console.log(JSON.stringify(got));
"""
r = subprocess.run(["node", "-e", js, str(ROOT / "app" / "ledger.js"), json.dumps(scene)],
                   capture_output=True, encoding="utf-8", check=True)
nd = json.loads(r.stdout)
want = [o["expect"] for o in scene if o["op"] == "offproc"]
print("JavaScript", nd)
print("¿los tres valores son iguales?:", py == nd == want)

# 4) saltos en la hora de los bloques
print()
B = V["expect"]["blocks"]
print("Hora de los tres últimos bloques")
for a, b in zip(B[-4:], B[-3:]):
    print(f"  #{b['n']} {b['t']:,} ({label(b['t'])}) {b['t'] - a['t']:,} s después del anterior")
