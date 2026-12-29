# Run the two checkpoints for manual items (collection, bundling) on fake items and read exit codes. All values are fake.
def collect(manual, auto, prev):
    """build_data.py's rule: failed automatic items keep the last value (stale); manual ones need as-of date and source."""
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
            res["errors"].append(f"manual {k}: no as_of/source")
            continue
        res["items"][k] = dict(v, method="manual")
    bad = [e for e in res["errors"] if e.startswith("manual")]
    return res, (1 if bad else 0)


def bundle(items):
    """build.py's rule: look once more at every item going into the bundle."""
    bad = [k for k, v in items.items() if not v.get("as_of") or not v.get("source")]
    return bad, (1 if bad else 0)


GOOD = {"v": 14.0, "as_of": "day D", "source": "fake source A"}
AUTO = {"supply": {"v": 280.0, "as_of": "day D", "source": "fake source B"}}
PREV = {"supply": {"v": 279.0, "as_of": "day D-1", "source": "fake source B"}}
DOWN = {"supply": TimeoutError("timed out")}
CASES = [
    ("all fine", {"treasury": GOOD}, AUTO, PREV),
    ("manual source blank", {"treasury": GOOD, "realestate": dict(GOOD, source="")}, AUTO, PREV),
    ("manual date missing", {"treasury": {"v": 14.0, "source": "fake source A"}}, AUTO, PREV),
    ("auto failed, old value exists", {"treasury": GOOD}, DOWN, PREV),
    ("auto failed, no old value", {"treasury": GOOD}, DOWN, {}),
    ("manual value wrong (140.0)", {"treasury": dict(GOOD, v=140.0)}, AUTO, PREV),
]
for name, man, auto, prev in CASES:
    res, code1 = collect(man, auto, prev)
    miss, code2 = bundle(res["items"])
    stale = [k for k, v in res["items"].items() if v.get("stale")]
    print(f"[{name}] items {len(res['items'])} · collect exit {code1} · bundle exit {code2}"
          + (f" · old value kept {stale}" if stale else ""))
    for e in res["errors"]:
        print("   -", e)

# A case where the two catch different things: collection skipped and the JSON edited by hand
hand = {"supply": {"v": 281.0, "as_of": "day D", "source": ""}}
print("[JSON edited by hand] items caught when bundling:", *bundle(hand))
