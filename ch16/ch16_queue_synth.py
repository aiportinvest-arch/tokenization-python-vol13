# 합성 자료: 화면의 분기 재생이 단순하게 둔 두 가지를 푼다.
# (1) 환매가 나가면 순자산이 줄어 한도 금액도 준다.
# (2) 새 요청이 줄면 대기는 언제 풀리는가.
NAV0 = 1000.0      # 가상 펀드 순자산(백만 달러)
CAP = 0.05

def run(reqs, growth=0.0):
    nav, q, rows = NAV0, 0.0, []
    for i, r in enumerate(reqs, 1):
        dem = q + nav * r          # 대기 + 새 요청(금액)
        pay = min(nav * CAP, dem)  # 한도는 지금 순자산 기준
        q = dem - pay
        nav = (nav - pay) * (1 + growth)
        rows.append((i, dem, pay, q, nav, q / nav * 100))
    return rows

def show(title, rows, every=1):
    print(title)
    print(" 분기  줄 선 금액  지급  남은 대기  순자산  대기/순자산")
    for i, d, p, q, n, s in rows:
        if i % every == 0 or i == 1:
            print(f" {i:3d} {d:9.1f} {p:7.1f} {q:8.1f}"
                  f" {n:8.1f} {s:7.1f}%")

a = run([0.07] * 8)
show("가: 매 분기 순자산의 7% 요청", a)
print(f" 화면 식의 8분기 대기 16.0% / 이 계산 {a[-1][5]:.1f}%")

b = run([0.07] * 4 + [0.02] * 8)
show("\n나: 4분기 뒤 새 요청이 2%로 줄 때", b, 2)
clear = next((i for i, *_, q, n, s in b if q < 1e-9), None)
print(" 대기가 사라진 분기:", clear)

# (3) 한도를 알고 부풀려 신청하면 비율만 내려간다
print("\n다: 실제로 원하는 금액은 70인데 부풀려 신청")
for k in (1.0, 1.5, 2.0):
    ask = 70 * k
    pay = min(NAV0 * CAP, ask)
    print(f"  신청 {ask:5.0f} → 지급 {pay:4.0f},"
          f" 지급 비율 {pay / ask * 100:3.0f}%")
