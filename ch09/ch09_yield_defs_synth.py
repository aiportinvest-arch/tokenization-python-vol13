# 9장(가상 값): 같은 돈벌이를 네 가지 수익률 정의로 적으면 숫자가 얼마나 달라지나.
# 하루 이자율 하나만 정해 두고 표기법만 바꾼다. 실제 상품의 값이 아니다.

SOFR = 3.92          # 화면의 마지막 재생 시점 값(%, 360일 기준 단리)
daily = SOFR / 100 / 360
FEE = 0.15           # 가상의 연 보수(%)

DEFS = {
    "360일 단리(SOFR 표기)": lambda r: r * 360 * 100,
    "365일 단리(APR)": lambda r: r * 365 * 100,
    "7일 연환산(단리)": lambda r: ((1 + r) ** 7 - 1) / 7 * 365 * 100,
    "365일 복리(APY)": lambda r: ((1 + r) ** 365 - 1) * 100,
}


def table(rate, title):
    print(title)
    for name, f in DEFS.items():
        y = f(rate)
        print(f"  {name:<18} {y:6.3f}%   화면식 차이 {y - SOFR:+.3f}%p")
    print()


table(daily, "1) 기준 금리를 그대로 버는 가상 상품")
net = daily - FEE / 100 / 365
table(net, f"2) 거기서 연 {FEE:.2f}% 보수를 뗀 가상 상품")

print("3) 입력 4.30%가 어떤 정의냐에 따라 달라지는 360일 단리 환산")
y = 4.30
simple365 = y / 365 * 360
apy = ((1 + y / 100) ** (1 / 365) - 1) * 360 * 100
for name, v in (("360일 단리", y), ("365일 단리", simple365), ("365일 복리", apy)):
    print(f"  4.30%가 {name}라면 {v:.3f}%, SOFR과 차이 {v - SOFR:+.3f}%p")

print()
print("4) 원금 10,000달러를 1년(365일) 두었을 때 이자")
for name, r in (("기준 금리 그대로", daily), ("보수 뗀 뒤", net)):
    s = 10_000 * r * 365
    c = 10_000 * ((1 + r) ** 365 - 1)
    print(f"  {name:<10} 단리 {s:7.2f}달러  매일 재투자 {c:7.2f}달러")
