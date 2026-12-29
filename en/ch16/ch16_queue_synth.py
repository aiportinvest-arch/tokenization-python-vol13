# Synthetic data: relax two simplifications of the screen's quarter replay.
# (1) Redemptions paid out shrink net assets, so the capped amount shrinks too.
# (2) When new requests fall, when does the queue clear?
NAV0 = 1000.0      # made-up fund net assets ($ million)
CAP = 0.05

def run(reqs, growth=0.0):
    nav, q, rows = NAV0, 0.0, []
    for i, r in enumerate(reqs, 1):
        dem = q + nav * r          # queue + new request (amount)
        pay = min(nav * CAP, dem)  # cap is on current net assets
        q = dem - pay
        nav = (nav - pay) * (1 + growth)
        rows.append((i, dem, pay, q, nav, q / nav * 100))
    return rows

def show(title, rows, every=1):
    print(title)
    print("   Q    in line    paid   queued  assets  queue/assets")
    for i, d, p, q, n, s in rows:
        if i % every == 0 or i == 1:
            print(f" {i:3d} {d:9.1f} {p:7.1f} {q:8.1f}"
                  f" {n:8.1f} {s:7.1f}%")

a = run([0.07] * 8)
show("A: 7% of net assets requested every quarter", a)
print(f" Queue at Q8: screen formula 16.0% / this {a[-1][5]:.1f}%")

b = run([0.07] * 4 + [0.02] * 8)
show("\nB: new requests fall to 2% after 4 quarters", b, 2)
clear = next((i for i, *_, q, n, s in b if q < 1e-9), None)
print(" Quarter in which the queue cleared:", clear)

# (3) Asking for more, knowing the cap, only lowers the ratio
print("\nC: holders want 70 but ask for more")
for k in (1.0, 1.5, 2.0):
    ask = 70 * k
    pay = min(NAV0 * CAP, ask)
    print(f"  asked {ask:5.0f} → paid {pay:4.0f},"
          f" payout ratio {pay / ask * 100:3.0f}%")
