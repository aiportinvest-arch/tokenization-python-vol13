# Compare how many planted faults a "did it change" test and a "matches the formula" test catch. Fake numbers.
import re

RATE = 1300.0                                   # fake exchange rate
good = lambda px: (px / RATE - 1) * 100
MODELS = {
    "correct": good,
    "numerator/denominator swapped": lambda px: (RATE / px - 1) * 100,
    "×100 missing": lambda px: px / RATE - 1,
    "rate one day stale (1303)": lambda px: (px / 1303.0 - 1) * 100,
    "rate slightly off (1300.5)": lambda px: (px / 1300.5 - 1) * 100,
    "ignores input (fixed 2.0)": lambda px: 2.0,
    "sign flipped": lambda px: -good(px),
}


def screen(model, px):
    """Screen text: the shown value has one decimal; the formula shows raw values."""
    return f"Local price gap approx. {model(px):+.1f}% = {px:,.0f} ÷ {RATE:,.0f} − 1"


def changed(model):
    """test_matrix style: pass if the text differs before and after."""
    return screen(model, 1310).split("=")[0] != screen(model, 1326).split("=")[0]


def matches(model, tol=0.06):
    """test_proto style: take value and formula from the screen, recompute, compare."""
    m = re.search(r"approx\. ([+-]?\d+\.\d)% = ([\d,.]+) ÷ ([\d,.]+) − 1", screen(model, 1326))
    shown, a, b = (float(x.replace(",", "")) for x in m.groups())
    gap = abs((a / b - 1) * 100 - shown)
    return gap < tol, gap


print("changed? | matches? | gap to formula | screen")
for name, f in MODELS.items():
    ok, gap = matches(f)
    print(f"{'pass' if changed(f) else 'FAIL'} | {'pass' if ok else 'FAIL'} | {gap:.3f} pp | {name}")
wrong = [f for n, f in MODELS.items() if n != "correct"]
print(f"Faults caught out of {len(wrong)}: changed? {sum(not changed(f) for f in wrong)}, matches? {sum(not matches(f)[0] for f in wrong)}")
print("One-decimal rounding differs by at most 0.05 pp, so a 0.06 tolerance does not block a correct screen.")
