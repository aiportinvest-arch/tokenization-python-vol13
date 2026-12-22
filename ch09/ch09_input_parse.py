# 9장: 입력 칸이 쓰는 parseFloat 가 무엇을 숫자로 읽는지 node 로 확인한다.
import json, os, re, subprocess, sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("사이트 소스가 없으면 ch09/out/ 의 출력 파일을 읽으면 된다.")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
src = (ROOT / "app" / "analysis2.js").read_text(encoding="utf-8")

# 화면 코드에서 식 두 조각을 그대로 떼어 쓴다.
parse = re.search(r"y=(parseFloat\(fundYield\[k\]\))", src).group(1)
calc = re.search(r"const dd=(isNaN\(y\)\?null:y-sofr);", src).group(1)
print("떼어 낸 식:", parse, "/", calc)

inputs = ["4.3", " 4.3 ", "4.3%", "4,3", "약 4.3", "", "-1", "430"]
js = f"""
const fundYield = {json.dumps(inputs)}, sofr = 3.92;
const out = fundYield.map((t, k) => {{ const y = {parse}; const dd = {calc};
  return dd === null ? '미확인' : (dd >= 0 ? '+' : '') + dd.toFixed(2) + '%p'; }});
console.log(JSON.stringify(out));
"""
r = subprocess.run(["node", "-e", js], capture_output=True, encoding="utf-8", check=True)
shown = json.loads(r.stdout)
print()
print("입력 글자     화면에 나오는 차이")
for t, s in zip(inputs, shown):
    print(f"  {t!r:<11} {s}")


def strict(text):
    """더 엄격한 대안: 전체가 숫자이고 0~100 사이일 때만 받는다."""
    t = text.strip().rstrip("%").strip()
    if not re.fullmatch(r"\d+(\.\d+)?", t) or not 0 <= float(t) <= 100:
        return None
    return float(t)


print()
print("엄격한 읽기로 바꾸면")
for t in inputs:
    v = strict(t)
    print(f"  {t!r:<11} {'미확인' if v is None else f'{v - 3.92:+.2f}%p'}")
