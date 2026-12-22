# 가상 계산: 슬롯 12초, 에폭 32슬롯, 두 에폭 뒤 확정이라는 단순 규칙에서 '최신 블록과 최종 확정 블록의 시각 차'를 센다.
SLOT, EPOCH = 12, 32


def finalized_slot(now):
    """지금 에폭 N 의 어디에 있든, 확정된 체크포인트는 에폭 N-2 의 첫 슬롯이라고 둔다(참여가 정상일 때의 단순 모형)."""
    return (now // EPOCH - 2) * EPOCH


def wait_after_inclusion(tx):
    """거래가 든 슬롯이 확정 범위에 들어올 때까지 기다리는 초."""
    now = tx
    while finalized_slot(now) < tx:
        now += 1
    return (now - tx) * SLOT


def mmss(sec):
    return f"{sec:.0f}초({sec / 60:.1f}분)"


base = 100 * EPOCH
lags = [(base + s - finalized_slot(base + s)) * SLOT for s in range(EPOCH)]
print("1) 최신 블록 - 최종 확정 블록 시각 차 (에폭 안의 32개 위치)")
print("   최소", mmss(min(lags)), "| 평균", mmss(sum(lags) / len(lags)), "| 최대", mmss(max(lags)))
print("   화면의 '실측 약 15분'(900초)이 이 범위 안인가:", min(lags) <= 900 <= max(lags))
print("   900초가 되는 위치: 에폭의", lags.index(900) + 1, "번째 슬롯")

waits = [wait_after_inclusion(base + s) for s in range(EPOCH)]
print("2) 거래가 블록에 든 뒤 확정까지 기다리는 시간")
print("   최소", mmss(min(waits)), "| 평균", mmss(sum(waits) / len(waits)), "| 최대", mmss(max(waits)))

print("3) 화면 식 (확인 블록 수 x 12초) 과 비교")
for conf in (1, 2, 12, 32, 64):
    sec = conf * SLOT
    done = sum(w <= sec for w in waits)
    print(f"   {conf:>3}블록 = {sec:>4}초 | 이 시간 안에 확정되는 위치 {done:>2}/32")

print("4) L2: 배치 게시 120초 뒤 L1 확정을 기다린다고 두면")
print("   최소", mmss(120 + min(waits)), "| 최대", mmss(120 + max(waits)), "| 화면 값 1200초(20.0분)")
