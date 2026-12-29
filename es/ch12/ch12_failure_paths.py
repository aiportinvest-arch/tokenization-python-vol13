# Cap. 12: recortar series del código de recolección, ejecutarla con una respuesta inventada con un hueco y contar quién lee la marca de falla.
import datetime, os, re, sys, warnings
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Sin el código del sitio, lea los resultados guardados en ch12/out/.")
    sys.exit(2)
warnings.simplefilter("ignore", DeprecationWarning)
ROOT = Path(os.environ["AIPORT_ROOT"])
hist = (ROOT / "pipeline" / "build_history.py").read_text(encoding="utf-8")
data = (ROOT / "pipeline" / "build_data.py").read_text(encoding="utf-8")

# 1) se recorta y ejecuta solo la función series (las líneas que la llaman no se ejecutan)
ns = {"datetime": datetime, "DAYS": 90}
exec(re.search(r"^def series\(.*?^    return o$", hist, re.S | re.M).group(0), ns)
T0 = 1893456000                       # 2030-01-01, datos sintéticos
full = [{"date": T0 + k * 86400, "totalCirculating": {"peggedUSD": (100 + k) * 1e9}} for k in range(6)]
hole = [dict(x) for x in full]
hole[2] = {"date": hole[2]["date"], "totalCirculating": {}}     # el tercer día no tiene valor
a, b = ns["series"](full), ns["series"](hole)
print("casilla  serie completa      serie con hueco")
for i in range(6):
    right = f"{b[i][0]} {b[i][1]:.0f}" if i < len(b) else "ninguno"
    print(f"   {i}     {a[i][0]} {a[i][1]:.0f}    {right}")

# 2) entradas que conservan el valor anterior al fallar y entradas que no pueden
items = set(re.findall(r'^\s+item\("([\w.]+)"', data, re.M))
keeps = set(re.findall(r'keep\("([\w.]+)"', data))
print()
print("entradas automáticas:", len(items), " con keep:", len(keeps))
print("entradas sin keep:", ", ".join(sorted(items - keeps)) or "ninguna")
print("¿build_history.py lee el history.json anterior?:", "OUT.read_text" in hist)
write, leave = hist.index("OUT.write_text"), hist.index("sys.exit(0 if")
print("¿se guarda antes de decidir el código de salida?:", write < leave)

# 3) ¿hay código de pantalla que lea la marca stale?
users = [p.name for p in sorted((ROOT / "app").glob("*.js"))
         if re.search(r"\bstale\b", p.read_text(encoding="utf-8"))]
print()
print("archivos app/*.js que leen stale:", users or "ninguno")
