from dna_storage import RecoveryError, damage, decode, encode

RUNS = 1000


def success_percent(error_rate, loss_rate):
    strands = encode(b"x" * 200)
    wins = 0
    for seed in range(RUNS):
        pool = damage(strands, 10, error_rate, loss_rate, seed)
        try:
            decode([read for copies in pool for read in copies])
            wins += 1
        except RecoveryError:
            pass
    return 100 * wins / RUNS


for error_rate in (0.005, 0.01, 0.015, 0.02):
    for loss_rate in (0.05, 0.2):
        percent = success_percent(error_rate, loss_rate)
        print(f"wrong letters {error_rate:.1%}, strands lost {loss_rate:.0%}: {percent:.1f}%")
