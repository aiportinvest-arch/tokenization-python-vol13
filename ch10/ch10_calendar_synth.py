# 10장(가상 규칙): 영업시간 규칙을 바꾸면 벽의 높이가 얼마나 달라지나.
# 사이트에 없는 공휴일과 더 이른 마감을 가정해 같은 표를 다시 만든다.
from statistics import mean

H, D = 3600, 86400
DAY = "월화수목금토일"


def site_rule(t):
    """사이트의 한 줄 규칙: 평일 9시 이상 17시 미만."""
    return t // D % 7 < 5 and 9 <= t % D // H < 17


def holiday_rule(t):
    """가상: 둘째 주 월요일이 공휴일."""
    return site_rule(t) and t // D != 7


def early_cutoff(t):
    """가상: 그날 처리는 15시 전 접수까지만."""
    return t // D % 7 < 5 and 9 <= t % D // H < 15


def always(t):
    """가상: 은행이 24시간 연다."""
    return True


def next_open(rule, t):
    while not rule(t):
        t += H
    return t


def label(t):
    week = "" if t < 7 * D else "다음 주 "
    return f"{week}{DAY[t // D % 7]}요일 {t % D // H:02d}:00"


RULES = {"사이트 규칙": site_rule, "월요일 휴일": holiday_rule, "15시 마감": early_cutoff, "24시간": always}
asks = {"금요일 14:00": 4 * D + 14 * H, "금요일 16:00": 4 * D + 16 * H, "금요일 21:00": 4 * D + 21 * H}

for name, rule in RULES.items():
    print(name)
    for ask, t0 in asks.items():
        t1 = next_open(rule, t0)
        print(f"  {ask} -> {label(t1)}  ({(t1 - t0) // H}시간)")
    waits = [(next_open(rule, t * H) - t * H) // H for t in range(168)]
    print(f"  첫 주 168개 시각의 평균 대기 {mean(waits):.1f}시간, 최대 {max(waits)}시간")
