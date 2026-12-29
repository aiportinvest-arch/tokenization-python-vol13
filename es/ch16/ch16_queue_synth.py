# Datos sintéticos: se relajan dos simplificaciones de la reproducción trimestral.
# (1) Los reembolsos pagados reducen el patrimonio y también el monto del tope.
# (2) Si bajan las solicitudes nuevas, ¿cuándo se vacía la cola?
NAV0 = 1000.0      # patrimonio de un fondo inventado (millones de $)
CAP = 0.05

def run(reqs, growth=0.0):
    nav, q, rows = NAV0, 0.0, []
    for i, r in enumerate(reqs, 1):
        dem = q + nav * r          # cola + solicitud nueva (monto)
        pay = min(nav * CAP, dem)  # el tope es sobre el patrimonio actual
        q = dem - pay
        nav = (nav - pay) * (1 + growth)
        rows.append((i, dem, pay, q, nav, q / nav * 100))
    return rows

def show(title, rows, every=1):
    print(title)
    print("   T    en fila  pagado  en cola  patrim.  cola/patrim.")
    for i, d, p, q, n, s in rows:
        if i % every == 0 or i == 1:
            print(f" {i:3d} {d:9.1f} {p:7.1f} {q:8.1f}"
                  f" {n:8.1f} {s:7.1f}%")

a = run([0.07] * 8)
show("A: cada trimestre piden 7% del patrimonio", a)
print(f" Cola en T8: fórmula de pantalla 16.0% / esta {a[-1][5]:.1f}%")

b = run([0.07] * 4 + [0.02] * 8)
show("\nB: tras 4 trimestres las solicitudes bajan a 2%", b, 2)
clear = next((i for i, *_, q, n, s in b if q < 1e-9), None)
print(" Trimestre en que se vació la cola:", clear)

# (3) Pedir de más, sabiendo el tope, solo baja la proporción
print("\nC: quieren 70, pero piden de más")
for k in (1.0, 1.5, 2.0):
    ask = 70 * k
    pay = min(NAV0 * CAP, ask)
    print(f"  pedido {ask:5.0f} → pagado {pay:4.0f},"
          f" proporción pagada {pay / ask * 100:3.0f}%")
