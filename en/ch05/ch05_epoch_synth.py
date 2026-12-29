# Synthetic calculation: 12 s slots, 32 slots per epoch, and the simple rule "final two epochs back"; counts the time gap between the latest and the finalized block.
SLOT, EPOCH = 12, 32


def finalized_slot(now):
    """Wherever we are in epoch N, assume the finalized checkpoint is the first slot of epoch N-2 (a simple model for normal participation)."""
    return (now // EPOCH - 2) * EPOCH


def wait_after_inclusion(tx):
    """Seconds to wait until the slot holding the transaction falls inside the finalized range."""
    now = tx
    while finalized_slot(now) < tx:
        now += 1
    return (now - tx) * SLOT


def mmss(sec):
    return f"{sec:.0f} s ({sec / 60:.1f} min)"


base = 100 * EPOCH
lags = [(base + s - finalized_slot(base + s)) * SLOT for s in range(EPOCH)]
print("1) Latest block minus finalized block, time gap (32 positions in an epoch)")
print("   min", mmss(min(lags)), "| mean", mmss(sum(lags) / len(lags)), "| max", mmss(max(lags)))
print("   Is the screen's 'measured about 15 min' (900 s) inside this range:", min(lags) <= 900 <= max(lags))
print("   position where it is 900 s: slot number", lags.index(900) + 1, "of the epoch")

waits = [wait_after_inclusion(base + s) for s in range(EPOCH)]
print("2) Wait from inclusion in a block to finality")
print("   min", mmss(min(waits)), "| mean", mmss(sum(waits) / len(waits)), "| max", mmss(max(waits)))

print("3) Compared with the screen formula (confirmation blocks x 12 s)")
for conf in (1, 2, 12, 32, 64):
    sec = conf * SLOT
    done = sum(w <= sec for w in waits)
    print(f"   {conf:>3} blocks = {sec:>4} s | positions final within this time {done:>2}/32")

print("4) L2: assume the batch is posted after 120 s and then waits for L1 finality")
print("   min", mmss(120 + min(waits)), "| max", mmss(120 + max(waits)), "| screen value 1200 s (20.0 min)")
