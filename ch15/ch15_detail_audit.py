# 모델 초안(types_detail.js)이 생성 규칙을 지켰는지 센다.
# 규칙: 금액·날짜를 새로 만들지 않기, 권유 말투 금지, 개수.
import json, os, re, subprocess, sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("사이트 소스가 없으면 ch15/out/ 의"
          " 출력 파일을 읽으면 된다.")
    sys.exit(2)
APP = Path(os.environ["AIPORT_ROOT"]) / "app"
JS = ("const s=require('fs').readFileSync("
      "process.argv[1],'utf8');console.log(JSON.stringify("
      "new Function(s+';return TYPES_DETAIL')()))")
r = subprocess.run(
    ["node", "-e", JS, str(APP / "types_detail.js")],
    capture_output=True, text=True, encoding="utf-8",
    check=True)
D = json.loads(r.stdout)

def texts(x):
    if isinstance(x, str):
        yield x
    else:
        for y in (x.values() if isinstance(x, dict) else x):
            yield from texts(y)

SPEC = {"steps": (4, 5), "tech": (3, 4), "exit": (3, 4),
        "risks": (4, 5), "vs": (3, 3), "ask": (4, 5)}
print("유형", len(D))
for k, (lo, hi) in SPEC.items():
    n = [len(v[k]) for v in D.values()]
    out = [i for i, v in D.items()
           if not lo <= len(v[k]) <= hi]
    print(f"  {k:5s} 요구 {lo}~{hi}, 실제 {min(n)}~{max(n)},"
          f" 벗어남 {out or '없음'}")

STD = re.compile(r"ERC-?\d+")          # 표준 이름은 뺀다
num, url, ask = [], 0, 0
unk = {}
for i, v in D.items():
    for s in texts(v):
        t = STD.sub("", s)
        num += [(i, m) for m in re.findall(
            r"\S*\d[\d.,]*\S*", t)]
        url += "http" in s
        ask += bool(re.search(r"하세요|추천합니다", s))
        unk[i] = unk.get(i, 0) + s.count("미확인")
print("표준 이름을 뺀 숫자:", num or "없음")
print("권유 말투:", ask, "| 출처 주소:", url)
print("'미확인'을 적은 횟수:",
      dict(sorted(unk.items(), key=lambda x: -x[1])))
print("문장 수:", sum(1 for _ in texts(D)))
print("\n부동산 환금 단계")
for a, who, what in D["re"]["exit"]:
    print(f"  [{who}] {a}")
print("인프라 요약:", D["infra"]["one"])
