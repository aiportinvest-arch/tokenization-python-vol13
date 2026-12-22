# 수기 항목 검문소 둘(수집 단계, 묶음 단계)을 가짜 항목으로 돌려 종료 코드를 본다. 값은 모두 연습용 가짜다.
def collect(manual, auto, prev):
    """build_data.py 의 규칙: 자동 실패는 직전 값(stale), 수기는 기준일·출처 필수."""
    res = {"items": {}, "errors": []}
    for k, got in auto.items():
        if isinstance(got, Exception):
            res["errors"].append(f"{k}: {got}")
            if k in prev:
                res["items"][k] = dict(prev[k], stale=True)
        else:
            res["items"][k] = dict(got, method="auto")
    for k, v in manual.items():
        if not v.get("as_of") or not v.get("source"):
            res["errors"].append(f"manual {k}: as_of/source 없음")
            continue
        res["items"][k] = dict(v, method="manual")
    bad = [e for e in res["errors"] if e.startswith("manual")]
    return res, (1 if bad else 0)


def bundle(items):
    """build.py 의 규칙: 묶음에 넣을 모든 항목을 한 번 더 본다."""
    bad = [k for k, v in items.items() if not v.get("as_of") or not v.get("source")]
    return bad, (1 if bad else 0)


GOOD = {"v": 14.0, "as_of": "D일", "source": "가짜 출처 A"}
AUTO = {"공급": {"v": 280.0, "as_of": "D일", "source": "가짜 출처 B"}}
PREV = {"공급": {"v": 279.0, "as_of": "D-1일", "source": "가짜 출처 B"}}
DOWN = {"공급": TimeoutError("timed out")}
CASES = [
    ("모두 정상", {"국채": GOOD}, AUTO, PREV),
    ("수기 출처 빈칸", {"국채": GOOD, "부동산": dict(GOOD, source="")}, AUTO, PREV),
    ("수기 기준일 빠짐", {"국채": {"v": 14.0, "source": "가짜 출처 A"}}, AUTO, PREV),
    ("자동 실패, 직전 값 있음", {"국채": GOOD}, DOWN, PREV),
    ("자동 실패, 직전 값 없음", {"국채": GOOD}, DOWN, {}),
    ("수기 값이 틀림(140.0)", {"국채": dict(GOOD, v=140.0)}, AUTO, PREV),
]
for name, man, auto, prev in CASES:
    res, code1 = collect(man, auto, prev)
    miss, code2 = bundle(res["items"])
    stale = [k for k, v in res["items"].items() if v.get("stale")]
    print(f"[{name}] 항목 {len(res['items'])} · 수집 종료 {code1} · 묶음 종료 {code2}"
          + (f" · 직전 값 유지 {stale}" if stale else ""))
    for e in res["errors"]:
        print("   -", e)

# 검문소 둘이 서로 다른 것을 잡는 경우: 수집을 건너뛰고 JSON 을 손으로 고쳤을 때
hand = {"공급": {"v": 281.0, "as_of": "D일", "source": ""}}
print("[JSON 을 직접 고침] 묶음 단계가 잡은 항목:", *bundle(hand))
