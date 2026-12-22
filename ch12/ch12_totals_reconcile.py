# 12장: 화면에 나오는 여러 '합계'를 나란히 놓고, 90일 감소가 어디서 났는지 나눈다.
import json, os, sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("사이트 소스가 없으면 ch12/out/ 의 출력 파일을 읽으면 된다.")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
load = lambda n: json.loads((ROOT / "data" / n).read_text(encoding="utf-8"))
H, T = load("history.json"), load("token.json")["items"]
total = [v for _, v in H["total"]]
end = lambda g: {k: s[-1][1] for k, s in H[g].items()}
beg = lambda g: {k: s[0][1] for k, s in H[g].items()}

print("같은 날의 합계들($B). H = history.json, T = token.json")
sums = {
    "코인 목록의 합(T)": T["stable.total_usd_b"]["v"],
    "총합 계열의 끝값(H)": total[-1],
    "상위 12개 체인 합(T)": sum(v for _, v in T["stable.chains"]["v"]),
    "상위 8개 체인 합(H)": sum(end("chains").values()),
    "상위 5개 코인 합(H)": sum(end("coins").values()),
}
for k, v in sums.items():
    print(f"  {v:7.2f}  H 총합의 {v / total[-1]:6.1%}  {k}")

print()
print("이더리움+트론의 비중은 분모에 따라")
et = end("chains")["Ethereum"] + end("chains")["Tron"]
for name, d in (("8개 체인 합", sums["상위 8개 체인 합(H)"]), ("총합 계열", total[-1])):
    print(f"  {name:<8} {et / d:.1%}")
c12 = dict(T["stable.chains"]["v"])
print(f"  12개 체인 합(token.json) {(c12['Ethereum'] + c12['Tron']) / sum(c12.values()):.1%}")

print()
print("두 파일의 같은 체인")
for k, v in end("chains").items():
    print(f"  {k:<14} {c12[k]:7.2f}  {v:7.2f}  {(v / c12[k] - 1):+.1%}")

print()
drop = total[-1] - total[0]
print(f"90일 변화 {drop:+.2f}B를 나누면")
for g, title in (("coins", "코인"), ("chains", "체인")):
    a, b = beg(g), end(g)
    parts = sorted(((b[k] - a[k], k) for k in b))
    for d, k in parts:
        print(f"  {title} {k:<14} {d:+7.2f}  전체의 {d / drop:6.1%}")
    rest = drop - sum(d for d, _ in parts)
    print(f"  {title} 나머지          {rest:+7.2f}  전체의 {rest / drop:6.1%}")

peak = max(total)
print()
print(f"최고점 {H['total'][total.index(peak)][0]} {peak:.1f}B, 끝값은 거기서 {total[-1] / peak - 1:+.2%}")
