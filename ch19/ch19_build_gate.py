# 묶음 만들기(build.py)의 점검 가운데 쓰기가 필요 없는 것을 사이트 소스에 그대로 다시 돌린다. 읽기만 한다.
import json, os, re, subprocess, sys
from pathlib import Path

if not os.environ.get("AIPORT_ROOT"):
    print("AIPORT_ROOT 가 없습니다. 사이트 소스가 없으면 ch19/out/ 의 출력 파일을 읽으면 됩니다.")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
load = lambda p: json.loads((ROOT / p).read_text(encoding="utf-8"))
cat = {l: load(f"i18n/{l}_static.json") for l in ("ko", "en", "es")}
problems, HAN = [], re.compile(r"[가-힣]")


def check(name, found):
    problems.extend(found)
    print(f"{'통과' if not found else '걸림'}  {name}" + (f": {found[:3]}" if found else ""))


check(f"번역 열쇠 빠짐(한국어 {len(cat['ko'])}개 기준)", [f"{l}:{k}" for l in ("en", "es") for k in cat["ko"] if k not in cat[l]])
check("영어·스페인어에 남은 한글", [f"{l}:{k}" for l in ("en", "es") for k, v in cat[l].items()
                       if HAN.search(v) and not re.match(r"^[·\s]*한국어", v)])
check("채우지 않은 자리표시", [f"{l}:{k}" for l in cat for k, v in cat[l].items() if re.search(r"\{\{|\}\}", v)])
body = (ROOT / "app" / "body.tpl.html").read_text(encoding="utf-8")
used = set(re.findall(r"\{\{(s\.[0-9a-f]+)\}\}", body))
check(f"본문 틀이 쓰는 열쇠 {len(used)}개가 모두 있음", sorted(used - set(cat["ko"])))
print(f"      틀이 쓰지 않는 열쇠: {len(set(cat['ko']) - used)}개(빌드는 보지 않음)")

app = sorted(re.findall(r'"(\w+\.js)"', re.search(r"APPJS = \[(.*?)\]", (ROOT / "build.py").read_text(encoding="utf-8")).group(1)))
bad = [f for f in app if subprocess.run(["node", "--check", str(ROOT / "app" / f)], capture_output=True).returncode]
check(f"자바스크립트 문법 {len(app)}개 파일", bad)
r = subprocess.run(["node", str(ROOT / "test" / "test_vectors.js")], capture_output=True, text=True, encoding="utf-8")
check("공유 시험 " + r.stdout.strip().splitlines()[-1], [] if r.returncode == 0 else ["vectors"])
items = load("data/token.json")["items"]
check(f"자료 항목 {len(items)}개의 기준일·출처", [k for k, v in items.items() if not v.get("as_of") or not v.get("source")])
print("종료 코드라면", 1 if problems else 0)
