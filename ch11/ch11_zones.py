# 11장: 상태 글자를 정하는 식과 그림의 구간 표가 슬라이더의 모든 눈금에서 같은지 본다.
import json, os, re, subprocess, sys
from collections import Counter
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("사이트 소스가 없으면 ch11/out/ 의 출력 파일을 읽으면 된다.")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
tok = (ROOT / "app" / "token.js").read_text(encoding="utf-8")
ana = (ROOT / "app" / "analysis2.js").read_text(encoding="utf-8")

# 화면 코드에서 상태 식과 구간 표를 떼어 node 에 넘긴다
state = re.search(r"\$\{(Math\.abs\(dev\)<0\.3\?.*?큰 이탈</span>')\}", tok).group(1)
zones = re.search(r"const zones=(\[\[.*?\]\]);", ana).group(1)
js = f"""
const zones = {zones}, out = [];
for (let k = -50; k <= 10; k++) {{
  const dev = k / 10, text = ({state}).replace(/<[^>]+>/g, '');
  const hit = zones.filter(z => dev >= z[0] && dev <= z[1]).map(z => z[3]);
  out.push([dev, text, hit]);
}}
console.log(JSON.stringify(out));
"""
r = subprocess.run(["node", "-e", js], capture_output=True, encoding="utf-8", check=True)
rows = json.loads(r.stdout)

print(f"슬라이더 눈금 {len(rows)}개")
print("  상태 글자별:", dict(Counter(t for _, t, _ in rows)))
one = [x for x in rows if len(x[2]) == 1]
edge = [x for x in rows if len(x[2]) > 1]
print(f"  그림 구간이 하나로 정해지는 눈금 {len(one)}개, 이 가운데 글자와 다른 것 "
      f"{sum(t != h[0] for _, t, h in one)}개")
print("  두 구간의 경계에 걸리는 눈금:")
for d, t, h in edge:
    print(f"    {d:+.1f}%  글자 '{t}'  그림 {' | '.join(h)}")

# 같은 화면의 '가격 가정' 칸은 경계가 다르다
rep = (ROOT / "app" / "dyn_rep.js").read_text(encoding="utf-8")
label = re.search(r"\$\{(Math\.abs\(dev\)<0\.5\?.*?이탈</span>'\))\}", rep).group(1)
js2 = f"""
const f = dev => ({state}).replace(/<[^>]+>/g, '');
const g = dev => ({label}).replace(/<[^>]+>/g, '');
const prices = [1, 0.997, 0.996, 0.995, 0.985, 0.982, 0.98, 0.95, 0.9];
console.log(JSON.stringify(prices.map(p => [p, f((p - 1) * 100), g((p - 1) * 100)])));
"""
r = subprocess.run(["node", "-e", js2], capture_output=True, encoding="utf-8", check=True)
print()
print("같은 가격, 두 가지 이름표(이탈 슬라이더 / 가격 가정 칸)")
for p, a, b in json.loads(r.stdout):
    print(f"  {p:.3f}달러 {(p - 1) * 100:+6.1f}%  {a} / {b}")
