# 머리 주석의 약속과 실제 코드를 맞춰 본다.
# '실패한 호출은 직전 파일의 값을 유지' → prev 가 쓰이는가?
import ast, json, os, re, sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("사이트 소스가 없으면 ch14/out/ 의"
          " 출력 파일을 읽으면 된다.")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])

def uses(rel, name):
    tree = ast.parse((ROOT / rel).read_text(encoding="utf-8"))
    out = {"쓰기": [], "읽기": []}
    for n in ast.walk(tree):
        if isinstance(n, ast.Name) and n.id == name:
            k = "쓰기" if isinstance(n.ctx, ast.Store) \
                else "읽기"
            out[k].append(n.lineno)
    return out

for f in ("pipeline/build_products.py",
          "pipeline/build_data.py"):
    src = (ROOT / f).read_text(encoding="utf-8")
    print(f, "prev", uses(f, "prev"),
          "| 'stale' 글자", len(re.findall("stale", src)), "번")

# 호출이 실패했을 때를 흉내 낸다(가짜 이전 값)
prev = {"BUIDL": {"price": {"v": 1.0, "as_of": "이전 날"}}}
def now_rule(name, resp):            # 지금 코드
    return {"price": resp[name]} if name in resp else {}
def keep_rule(name, resp, failed):   # 주석의 약속
    if name in resp:
        return {"price": resp[name]}
    if failed and name in prev:
        return {k: dict(v, stale=True)
                for k, v in prev[name].items()}
    return {}
print("\n호출 실패 때")
print("  지금 코드:", now_rule("BUIDL", {}))
print("  약속대로:", keep_rule("BUIDL", {}, True))
print("호출은 됐는데 응답에 없을 때")
print("  약속대로:", keep_rule("BUIDL", {}, False))

# 브라우저 '다시 불러오기'의 기준일과 막대
ui = (ROOT / "app" / "types_ui.js").read_text(encoding="utf-8")
L = ui.split("\n")
has = lambda no, s: s in L[no - 1]
print("\n다시 불러오기 기준일이 브라우저 날짜:",
      has(85, "new Date().toISOString()"))
print("응답의 갱신 시각(last_updated_at)을 읽음:",
      "c.last_updated_at" in ui)
print("막대가 새로 받은 값(PROD.live)을 읽음:",
      has(91, "PROD.live"))
