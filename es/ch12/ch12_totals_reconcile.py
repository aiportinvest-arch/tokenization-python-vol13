# Cap. 12: poner lado a lado los distintos 'totales' de la pantalla y repartir de dónde salió la caída de 90 días.
import json, os, sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Sin el código del sitio, lea los resultados guardados en ch12/out/.")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
load = lambda n: json.loads((ROOT / "data" / n).read_text(encoding="utf-8"))
H, T = load("history.json"), load("token.json")["items"]
total = [v for _, v in H["total"]]
end = lambda g: {k: s[-1][1] for k, s in H[g].items()}
beg = lambda g: {k: s[0][1] for k, s in H[g].items()}

print("Totales del mismo día ($B). H = history.json, T = token.json")
sums = {
    "suma de la lista de monedas (T)": T["stable.total_usd_b"]["v"],
    "final de la serie total (H)": total[-1],
    "suma de 12 cadenas mayores (T)": sum(v for _, v in T["stable.chains"]["v"]),
    "suma de 8 cadenas mayores (H)": sum(end("chains").values()),
    "suma de 5 monedas mayores (H)": sum(end("coins").values()),
}
for k, v in sums.items():
    print(f"  {v:7.2f}  {v / total[-1]:6.1%} del total H  {k}")

print()
print("Parte de Ethereum+Tron según el denominador")
et = end("chains")["Ethereum"] + end("chains")["Tron"]
for name, d in (("suma de 8 cadenas", sums["suma de 8 cadenas mayores (H)"]), ("serie total", total[-1])):
    print(f"  {name:<8} {et / d:.1%}")
c12 = dict(T["stable.chains"]["v"])
print(f"  suma de 12 cadenas (token.json) {(c12['Ethereum'] + c12['Tron']) / sum(c12.values()):.1%}")

print()
print("La misma cadena en los dos archivos")
for k, v in end("chains").items():
    print(f"  {k:<14} {c12[k]:7.2f}  {v:7.2f}  {(v / c12[k] - 1):+.1%}")

print()
drop = total[-1] - total[0]
print(f"Reparto del cambio de 90 días, {drop:+.2f}B")
for g, title in (("coins", "moneda"), ("chains", "cadena")):
    a, b = beg(g), end(g)
    parts = sorted(((b[k] - a[k], k) for k in b))
    for d, k in parts:
        print(f"  {title} {k:<14} {d:+7.2f}  {d / drop:6.1%} del total")
    rest = drop - sum(d for d, _ in parts)
    print(f"  {title} resto{'':<9} {rest:+7.2f}  {rest / drop:6.1%} del total")

peak = max(total)
print()
print(f"máximo {H['total'][total.index(peak)][0]} {peak:.1f}B, el valor final está a {total[-1] / peak - 1:+.2%}")
