# '달라졌는가' 시험과 '식과 맞는가' 시험이 일부러 넣은 고장을 얼마나 잡는지 비교한다. 숫자는 연습용 가짜다.
import re

RATE = 1300.0                                   # 가짜 환율
good = lambda px: (px / RATE - 1) * 100
MODELS = {
    "정상": good,
    "분모·분자 뒤바뀜": lambda px: (RATE / px - 1) * 100,
    "×100 빠짐": lambda px: px / RATE - 1,
    "환율이 하루 낡음(1303)": lambda px: (px / 1303.0 - 1) * 100,
    "환율이 조금 다름(1300.5)": lambda px: (px / 1300.5 - 1) * 100,
    "입력을 무시(고정 2.0)": lambda px: 2.0,
    "부호만 틀림": lambda px: -good(px),
}


def screen(model, px):
    """화면 글자: 보이는 값은 소수 한 자리, 식에는 원래 값이 적힌다."""
    return f"국내가 차이 약 {model(px):+.1f}% = {px:,.0f} ÷ {RATE:,.0f} − 1"


def changed(model):
    """test_matrix 방식: 조작 전후 글자가 다르면 통과."""
    return screen(model, 1310).split("=")[0] != screen(model, 1326).split("=")[0]


def matches(model, tol=0.06):
    """test_proto 방식: 화면에서 값과 식을 뽑아 다시 계산한 뒤 허용 오차와 비교."""
    m = re.search(r"약 ([+-]?\d+\.\d)% = ([\d,.]+) ÷ ([\d,.]+) − 1", screen(model, 1326))
    shown, a, b = (float(x.replace(",", "")) for x in m.groups())
    gap = abs((a / b - 1) * 100 - shown)
    return gap < tol, gap


print("달라졌는가 | 식과 맞는가 | 식과의 차이 | 화면")
for name, f in MODELS.items():
    ok, gap = matches(f)
    print(f"{'통과' if changed(f) else '걸림'} | {'통과' if ok else '걸림'} | {gap:.3f}%p | {name}")
wrong = [f for n, f in MODELS.items() if n != "정상"]
print(f"고장 {len(wrong)}개 가운데 잡은 수: 달라졌는가 {sum(not changed(f) for f in wrong)}개, 식과 맞는가 {sum(not matches(f)[0] for f in wrong)}개")
print("소수 한 자리 반올림이 만드는 최대 차이는 0.05%p 라서 허용 오차 0.06 은 정상 화면을 막지 않는다.")
