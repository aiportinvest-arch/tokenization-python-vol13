# 12장: 공급·체인 화면의 카드와 표를 자료 파일에서 다시 만들고, 화면 코드의 식과 맞춰 본다.
import json, os, re, subprocess, sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("사이트 소스가 없으면 ch12/out/ 의 출력 파일을 읽으면 된다.")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
H = json.loads((ROOT / "data" / "history.json").read_text(encoding="utf-8"))
total = [v for _, v in H["total"]]
days = [d for d, _ in H["total"]]


def pct(a, b):
    return (a / b - 1) * 100 if b else None


def rows(group, i):
    """hxRows 와 같은 표: 지금 값과 1·7·30일 변화, 시작 대비 변화."""
    out = []
    for name, s in H[group].items():
        v = [x[1] for x in s]
        back = lambda n: pct(v[i], v[i - n]) if i >= n else None
        out.append((name, v[i], back(1), back(7), back(30), pct(v[i], v[0]) if i >= 1 else None))
    return sorted(out, key=lambda r: -r[1])


def f(p):
    return "      -" if p is None else f"{p:+6.2f}%"


def cards(i):
    ch = rows("chains", i)
    now, peak = total[i], max(total[: i + 1])
    et = sum(r[1] for r in ch if r[0] in ("Ethereum", "Tron")) / sum(r[1] for r in ch)
    usdt = H["coins"]["USDT"][i][1] / now
    chg = pct(now, total[i - 30]) if i >= 30 else pct(now, total[0])
    return f"{days[i]}  ${now:.1f}B  30일 {chg:+.2f}%  최고 대비 {pct(now, peak):+.2f}%\n      USDT {usdt:.0%}  이더리움·트론 {et:.0%}"


last = len(total) - 1
print(f"90일 합계 {total[0]:.1f} -> {total[-1]:.1f} ($B)  {pct(total[-1], total[0]):+.2f}%")
print("카드(시작, 처음 열릴 때, 마지막)")
for i in (0, last - 30, last):
    print("  " + cards(i))
for g, title in (("chains", "체인"), ("coins", "코인")):
    t = rows(g, last)
    s = sum(r[1] for r in t)
    print()
    print(f"{title:<11} $B   비중     1일     7일    30일  첫날대비")
    for n, v, *c in t:
        print(f"{n[:11]:<11} {v:6.2f} {v / s:6.1%} " + " ".join(f(x) for x in c))

# 화면 코드의 hxPct, hxRows 를 떼어 같은 자료로 돌린다
src = (ROOT / "app" / "analysis2.js").read_text(encoding="utf-8")
pick = "\n".join(re.findall(r"^(?:const hxPct=.*|const HXCN=.*|function hxRows\(\).*(?:\n .*)*)$", src, re.M))
js = f"""{pick.replace('const HXCN', 'var HXCN')}
const HX = {{ d: JSON.parse(require('fs').readFileSync(process.argv[1], 'utf8')), i: {last} }};
console.log(JSON.stringify(hxRows().map(r => [r.k, r.now, r.d1, r.d7, r.d30, r.d90])));"""
r = subprocess.run(["node", "-e", js, str(ROOT / "data" / "history.json")],
                   capture_output=True, encoding="utf-8", check=True)
node = {x[0]: x[1:] for x in json.loads(r.stdout)}
mine = {x[0]: list(x[1:]) for g in ("chains", "coins") for x in rows(g, last)}
worst = max(abs(a - b) for k in mine for a, b in zip(mine[k], node[k]))
print()
print(f"화면 식과 비교: {len(node)}행, 가장 큰 차이 {worst:.1e}")
same = all([d for d, _ in s] == days for g in ("chains", "coins") for s in H[g].values())
print("모든 계열의 날짜가 총합 계열과 같은가:", same)
