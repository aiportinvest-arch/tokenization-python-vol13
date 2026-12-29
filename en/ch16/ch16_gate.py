# Port the redemption-limit formula and quarter replay (pvqSim) and match the original.
import json, os, re, subprocess, sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Without the site source, read the saved"
          " output files in ch16/out/.")
    sys.exit(2)
APP = Path(os.environ["AIPORT_ROOT"]) / "app"
src = (APP / "dyn_more.js").read_text(encoding="utf-8")
FN = re.search(r"^function pvqSim\(\).*$", src, re.M).group(0)

def pvq(req, cap, n=8):
    q, out = 0.0, []
    for _ in range(n):
        dem = q + req
        pay = min(cap, dem)
        q = dem - pay
        out.append((pay, q))
    return out

def original(req, cap):
    js = (f"const anChips={{cap:'{cap}',req:'{req}'}};" + FN +
          "console.log(JSON.stringify("
          "pvqSim().out.map(o=>[o.pay,o.q])))")
    r = subprocess.run(["node", "-e", js], text=True,
                       capture_output=True, check=True)
    return [tuple(x) for x in json.loads(r.stdout)]

print("req cap | 1st quarter paid, carried | queue Q8 | original")
for req, cap in ((7, 5), (3, 5), (10, 7), (12, 5), (5, 5)):
    ratio = 100 if req <= 0 else min(req, cap) / req * 100
    out = pvq(req, cap)
    ok = out == original(req, cap)
    print(f"{req:3d}% {cap}% | {ratio:4.0f}%"
          f" {max(0, req - cap):4.1f}%p |"
          f" {out[-1][1]:5.1f}% | {'same' if ok else 'differs'}")

print("\nRequest 7%, cap 5%: share received out of the whole queue")
q = 0
for i, (pay, left) in enumerate(pvq(7, 5), 1):
    dem = q + 7
    print(f" Q{i} queue+new request {dem:4.0f}%"
          f" → {pay / dem * 100:3.0f}%")
    q = left

# Do the three numbers of the 2026 Q1 case agree with each other?
ask, wait = 13.0, 4.6
print(f"\nCase: requested {ask}, queued {wait}"
      f" → paid {(ask - wait) / ask * 100:.0f}%"
      f" (screen text: about 2/3)")
