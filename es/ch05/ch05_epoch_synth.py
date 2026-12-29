# Cálculo sintético: ranuras de 12 s, 32 ranuras por época y la regla simple «final dos épocas atrás»; cuenta la diferencia de hora entre el último bloque y el finalizado.
SLOT, EPOCH = 12, 32


def finalized_slot(now):
    """Esté donde esté en la época N, se supone que el checkpoint finalizado es la primera ranura de la época N-2 (modelo simple con participación normal)."""
    return (now // EPOCH - 2) * EPOCH


def wait_after_inclusion(tx):
    """Segundos de espera hasta que la ranura con la transacción quede dentro del rango finalizado."""
    now = tx
    while finalized_slot(now) < tx:
        now += 1
    return (now - tx) * SLOT


def mmss(sec):
    return f"{sec:.0f} s ({sec / 60:.1f} min)"


base = 100 * EPOCH
lags = [(base + s - finalized_slot(base + s)) * SLOT for s in range(EPOCH)]
print("1) Diferencia de hora entre el último bloque y el finalizado (32 posiciones dentro de la época)")
print("   mínimo", mmss(min(lags)), "| media", mmss(sum(lags) / len(lags)), "| máximo", mmss(max(lags)))
print("   ¿El «medido: aprox. 15 min» de la pantalla (900 s) está dentro del rango?:", min(lags) <= 900 <= max(lags))
print("   posición en que son 900 s: la ranura número", lags.index(900) + 1, "de la época")

waits = [wait_after_inclusion(base + s) for s in range(EPOCH)]
print("2) Espera desde que la transacción entra al bloque hasta la finalidad")
print("   mínimo", mmss(min(waits)), "| media", mmss(sum(waits) / len(waits)), "| máximo", mmss(max(waits)))

print("3) Comparación con la fórmula de la pantalla (bloques de confirmación x 12 s)")
for conf in (1, 2, 12, 32, 64):
    sec = conf * SLOT
    done = sum(w <= sec for w in waits)
    print(f"   {conf:>3} bloques = {sec:>4} s | posiciones finales dentro de este tiempo {done:>2}/32")

print("4) L2: suponiendo que el lote se publica a los 120 s y luego espera la finalidad en L1")
print("   mínimo", mmss(120 + min(waits)), "| máximo", mmss(120 + max(waits)), "| valor de la pantalla 1200 s (20.0 min)")
