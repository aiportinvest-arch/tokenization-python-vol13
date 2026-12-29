# Cap. 12: rehacer desde el archivo de datos las tarjetas y tablas de la pantalla de oferta y cadenas y cuadrarlas con el código de pantalla.
import json, os, re, subprocess, sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Sin el código del sitio, lea los resultados guardados en ch12/out/.")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
H = json.loads((ROOT / "data" / "history.json").read_text(encoding="utf-8"))
total = [v for _, v in H["total"]]
days = [d for d, _ in H["total"]]


def pct(a, b):
    return (a / b - 1) * 100 if b else None


def rows(group, i):
    """La misma tabla que hxRows: valor actual, cambios de 1, 7 y 30 días y cambio desde el inicio."""
    out = []
    for name, s in H[group].items():
        v = [x[1] for x in s]
        back = lambda n: pct(v[i], v[i - n]) if i >= n else None
        out.append((name, v[i], back(1), back(7), back(30), pct(v[i], v[0]) if i >= 1 else None))
    return sorted(out, key=lambda r: -r[1])


def f(p):
    return "      -" if p is None else f"{p:+6.2f}%"


def cards(i):
    ch = rows("chains", i)
    now, peak = total[i], max(total[: i + 1])
    et = sum(r[1] for r in ch if r[0] in ("Ethereum", "Tron")) / sum(r[1] for r in ch)
    usdt = H["coins"]["USDT"][i][1] / now
    chg = pct(now, total[i - 30]) if i >= 30 else pct(now, total[0])
    return f"{days[i]}  ${now:.1f}B  30 d {chg:+.2f}%  vs. máximo {pct(now, peak):+.2f}%\n      USDT {usdt:.0%}  Ethereum+Tron {et:.0%}"


last = len(total) - 1
print(f"total de 90 días {total[0]:.1f} -> {total[-1]:.1f} ($B)  {pct(total[-1], total[0]):+.2f}%")
print("Tarjetas (inicio, al abrir por primera vez, final)")
for i in (0, last - 30, last):
    print("  " + cards(i))
for g, title in (("chains", "Cadena"), ("coins", "Moneda")):
    t = rows(g, last)
    s = sum(r[1] for r in t)
    print()
    print(f"{title:<11} $B  parte     1 día  7 días 30 días  vs. día 1")
    for n, v, *c in t:
        print(f"{n[:11]:<11} {v:6.2f} {v / s:6.1%} " + " ".join(f(x) for x in c))

# se recortan hxPct y hxRows del código de pantalla y se ejecutan con los mismos datos
APP = next(p for p in (ROOT / "app" / "es", ROOT.parent / "site" / "app" / "es") if p.exists())  # código de pantalla en este idioma
src = (APP / "analysis2.js").read_text(encoding="utf-8")
pick = "\n".join(re.findall(r"^(?:const hxPct=.*|const HXCN=.*|function hxRows\(\).*(?:\n .*)*)$", src, re.M))
js = f"""{pick.replace('const HXCN', 'var HXCN')}
const HX = {{ d: JSON.parse(require('fs').readFileSync(process.argv[1], 'utf8')), i: {last} }};
console.log(JSON.stringify(hxRows().map(r => [r.k, r.now, r.d1, r.d7, r.d30, r.d90])));"""
r = subprocess.run(["node", "-e", js, str(ROOT / "data" / "history.json")],
                   capture_output=True, encoding="utf-8", check=True)
node = {x[0]: x[1:] for x in json.loads(r.stdout)}
mine = {x[0]: list(x[1:]) for g in ("chains", "coins") for x in rows(g, last)}
worst = max(abs(a - b) for k in mine for a, b in zip(mine[k], node[k]))
print()
print(f"comparado con las fórmulas de pantalla: {len(node)} filas, mayor diferencia {worst:.1e}")
same = all([d for d, _ in s] == days for g in ("chains", "coins") for s in H[g].values())
print("todas las series tienen las mismas fechas que la serie total:", same)
