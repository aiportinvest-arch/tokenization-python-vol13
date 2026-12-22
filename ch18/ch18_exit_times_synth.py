# 세 그릇(은행 예금·스테이블코인·토큰화 MMF)이 은행 돈이 되는 시각을 토이 시계 규칙으로 계산한다. 테스트 값.
DAY, HOUR, BLOCK = 86400, 3600, 12
NAMES = "월화수목금토일"
FINAL = 3 * BLOCK                      # 포함 블록 + 그 뒤 2블록


def show(t):
    d, s = divmod(t, DAY)
    week = "+" if d >= 7 else ""
    return f"{week}{NAMES[d % 7]} {s // HOUR:02d}:{s % HOUR // 60:02d}:{s % 60:02d}"


def business_open(t):
    return (t // DAY) % 7 < 5 and 9 <= (t % DAY) // HOUR < 17


def next_biz9(t):
    """지금보다 뒤에 오는 첫 영업일 09:00"""
    c = t // DAY * DAY + 9 * HOUR
    if c <= t:
        c += DAY
    while (c // DAY) % 7 >= 5:
        c += DAY
    return c


def bank_paid(t):
    """창구는 열려 있으면 바로, 닫혀 있으면 다음 영업일 09:00 에 처리한다."""
    return t if business_open(t) else next_biz9(t)


def deposit(t):
    return t                            # 화면 표의 '현금화 구간 없음'


def stablecoin(t):
    return bank_paid(t + FINAL)         # 창구로 보낸 토큰이 최종 확정된 뒤 처리


def mmf(t):
    settle = next_biz9(t)               # 정산은 언제나 다음 영업일 09:00
    return bank_paid(settle + FINAL + FINAL)   # 청구 확정 → 창구 이전 확정 → 입금


def mmf_screen(t):
    """환금·상환 화면의 예시 규칙: 기준가 확정 뒤 영업일 하루를 더한다."""
    c = next_biz9(t) + DAY
    while (c // DAY) % 7 >= 5:
        c += DAY
    return c


ASK = [("수 08:00", 2, 8, 0, 0), ("금 10:00", 4, 10, 0, 0), ("금 15:00", 4, 15, 0, 0),
       ("금 16:59:50", 4, 16, 59, 50), ("금 21:00", 4, 21, 0, 0), ("토 12:00", 5, 12, 0, 0)]
print("+ = 다음 주 · 예금은 요청한 시각 그대로")
print("요청 → 스테이블코인 / MMF(원장) / MMF(분석 화면)")
for label, d, h, m, s in ASK:
    t = d * DAY + h * HOUR + m * 60 + s
    print(f"{label} → {show(stablecoin(t))} / {show(mmf(t))} / {show(mmf_screen(t))}")

t = 4 * DAY + 15 * HOUR
print("\n금 15:00 기준 기다린 시간(시간):", " / ".join(
    f"{n} {(f(t) - t) / HOUR:.2f}" for n, f in
    [("예금", deposit), ("스테이블코인", stablecoin), ("MMF 원장", mmf), ("MMF 분석 화면", mmf_screen)]))
same = sum(stablecoin(x) // HOUR == mmf(x) // HOUR for x in range(0, 7 * DAY, HOUR))
print(f"한 주 168개 정각 가운데 스테이블코인과 MMF(원장)가 같은 시각대에 도착: {same}개")
print("한 주 정각별 평균 대기(시간): " + " · ".join(
    f"{n} {sum(f(x) - x for x in range(0, 7 * DAY, HOUR)) / 168 / HOUR:.1f}" for n, f in
    [("스테이블코인", stablecoin), ("MMF 원장", mmf), ("MMF 분석 화면", mmf_screen)]))
