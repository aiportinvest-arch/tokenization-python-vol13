# 18유형에서 15장의 11유형을 골라 규모·근거·네 질문을 센다.
import json, os, subprocess, sys
from collections import Counter
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("사이트 소스가 없으면 ch15/out/ 의"
          " 출력 파일을 읽으면 된다.")
    sys.exit(2)
APP = Path(os.environ["AIPORT_ROOT"]) / "app"
JS = ("const s=require('fs').readFileSync("
      "process.argv[1],'utf8');console.log(JSON.stringify("
      "new Function(s+';return {T:TYPES,S:STDLV}')()))")
r = subprocess.run(
    ["node", "-e", JS, str(APP / "types_data.js")],
    capture_output=True, text=True, encoding="utf-8",
    check=True)
D = json.loads(r.stdout)
BOOK = {"실물형": ["gold", "re", "art", "carbon",
                 "infra", "ip"],
        "사모형": ["pcred", "pe", "recv"],
        "가상자산": ["cetf", "lst"]}
T = {t["id"]: t for t in D["T"]}
ids = [i for v in BOOK.values() for i in v]
LAB = {"ok": "있음", "warn": "일부",
       "neu": "미확인", "bad": "낮음"}
print("책 묶음과 화면 묶음이 다른 유형:",
      [(T[i]["n"], g, T[i]["g"])
       for g, v in BOOK.items() for i in v
       if T[i]["g"] != g])
print("\n유형 | 규모 | 근거 | ①②③④ | 표준화")
for i in ids:
    t = T[i]
    v = "미확인" if t["v"] is None else f"{t['v']:g}"
    q = "·".join(LAB[t["risk"][k][0]] for k in "ilgc")
    print(f"{t['n']} | {v} | {t['verify']} | {q} |"
          f" {D['S'][i]}")
have = [i for i in ids if T[i]["v"] is not None]
print(f"\n{len(ids)}유형 중 규모 있음 {len(have)},"
      f" 없음 {len(ids) - len(have)}")
for w in ("대조", "미대조"):
    print(" 규모 있고", w, [T[i]["n"] for i in have
                       if T[i]["verify"] == w])
for k, nm in zip("ilgc", ("발행자", "유동성",
                          "법적 지위", "보관")):
    c = Counter(LAB[T[i]["risk"][k][0]] for i in ids)
    print(f" {nm}: {dict(c)}")
print("추이 차트 있는 유형:",
      [(T[i]["n"], len(T[i]["trend"]))
       for i in ids if T[i]["trend"]])
re_ = T["re"]["trend"]
print("부동산 추이($M):", re_,
      f"{(re_[-1][1] / re_[0][1] - 1) * 100:+.1f}%")
