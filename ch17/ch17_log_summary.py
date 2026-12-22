# 변경 알림에 기록을 하나 더했을 때의 요약 줄을 실제 유형 이름으로 다시 계산한다.
import json, os, re, sys
from collections import Counter
from pathlib import Path

if not os.environ.get("AIPORT_ROOT"):
    print("AIPORT_ROOT 가 없습니다. 사이트 소스가 없으면 ch17/out/ 의 출력 파일을 읽으면 됩니다.")
    sys.exit(2)
APP = Path(os.environ["AIPORT_ROOT"]) / "app"
src = (APP / "panels_dyn.js").read_text(encoding="utf-8")
block = src[src.index("log:["):src.index("],logF:")]
log = [dict(d=d, t=t, c=c, s=s, mine=False)
       for d, t, c, s in re.findall(r"\{d:'(.*?)',t:'(.*?)',c:'(.*?)',s:'(.*?)',mine:false\}", block)]
types = re.findall(r"^\{id:'\w+',n:'(.*?)'", (APP / "types_data.js").read_text(encoding="utf-8"), re.M)


def summary(rows):
    """drawLog 의 요약 줄: 대상 이름이 글자까지 같은 것끼리만 묶인다."""
    cnt, mine = Counter(x["t"] for x in rows), sum(x["mine"] for x in rows)
    return f"전체 {len(rows)}건 · 내가 추가 {mine}건 | " + " | ".join(f"{k} {n}" for k, n in cnt.items())


def add(rows, typ, text, status="미대조", clock="금요일 15:00"):
    """#dlAdd 처리: 내용이 비면 넣지 않고, 있으면 맨 앞에 넣는다."""
    if not text.strip():
        return rows
    return [dict(d=clock, t=typ, c=text.strip(), s=status, mine=True)] + rows


def tone(s):
    """출처 상태 꼬리표의 색: 대조면 ok, 아니면 warn."""
    return "ok" if s.startswith("대조") or "(대조)" in s else "warn"


print("처음   ", summary(log))
print("빈 내용", summary(add(log, types[0], "   ")))
after = add(log, types[0], "최소 금액 $5,000 → $1,000 (연습용 가짜 기록)")
print("추가 뒤", summary(after))
print("고르기 목록의 첫 유형:", types[0], "/ 초기 기록의 이름:", log[1]["t"])
print("꼬리표 색:", [(x["s"], tone(x["s"])) for x in after])
print("선택지 '대조(원문)':", tone("대조(원문)"), "/ '미대조':", tone("미대조"))

alias = {log[1]["t"]: types[0]}          # 두 이름을 하나로 묶는 별칭 표
print("별칭 뒤", summary([dict(x, t=alias.get(x["t"], x["t"])) for x in after]))
known = [x["t"] for x in log if x["t"] in types]
print(f"초기 기록 {len(log)}건 가운데 유형 이름과 글자까지 같은 것 {len(known)}건: {known}")
