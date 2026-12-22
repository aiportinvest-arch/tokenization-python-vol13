# 12장: 수집 코드의 series 를 떼어 이가 빠진 가상 응답에 돌리고, 실패 표시를 누가 읽는지 센다.
import datetime, os, re, sys, warnings
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("사이트 소스가 없으면 ch12/out/ 의 출력 파일을 읽으면 된다.")
    sys.exit(2)
warnings.simplefilter("ignore", DeprecationWarning)
ROOT = Path(os.environ["AIPORT_ROOT"])
hist = (ROOT / "pipeline" / "build_history.py").read_text(encoding="utf-8")
data = (ROOT / "pipeline" / "build_data.py").read_text(encoding="utf-8")

# 1) series 함수만 떼어 실행한다(호출하는 줄은 실행하지 않는다)
ns = {"datetime": datetime, "DAYS": 90}
exec(re.search(r"^def series\(.*?^    return o$", hist, re.S | re.M).group(0), ns)
T0 = 1893456000                       # 2030-01-01, 가상 자료
full = [{"date": T0 + k * 86400, "totalCirculating": {"peggedUSD": (100 + k) * 1e9}} for k in range(6)]
hole = [dict(x) for x in full]
hole[2] = {"date": hole[2]["date"], "totalCirculating": {}}     # 셋째 날 값이 없다
a, b = ns["series"](full), ns["series"](hole)
print("칸 번호  온전한 계열       이 빠진 계열")
for i in range(6):
    right = f"{b[i][0]} {b[i][1]:.0f}" if i < len(b) else "없음"
    print(f"   {i}     {a[i][0]} {a[i][1]:.0f}    {right}")

# 2) 실패했을 때 직전 값을 지키는 항목과 못 지키는 항목
items = set(re.findall(r'^\s+item\("([\w.]+)"', data, re.M))
keeps = set(re.findall(r'keep\("([\w.]+)"', data))
print()
print("자동 항목", len(items), "개, keep 이 있는 항목", len(keeps), "개")
print("keep 이 없는 항목:", ", ".join(sorted(items - keeps)) or "없음")
print("build_history.py 가 직전 history.json 을 읽는가:", "OUT.read_text" in hist)
write, leave = hist.index("OUT.write_text"), hist.index("sys.exit(0 if")
print("저장이 종료 코드 판정보다 먼저인가:", write < leave)

# 3) stale 표시를 읽는 화면 코드가 있는가
users = [p.name for p in sorted((ROOT / "app").glob("*.js"))
         if re.search(r"\bstale\b", p.read_text(encoding="utf-8"))]
print()
print("stale 을 읽는 app/*.js:", users or "없음")
