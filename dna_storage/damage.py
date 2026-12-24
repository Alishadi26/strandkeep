import math
import random

from .bases import BASES


def damage_strand(dna, error_rate, rng):
    if error_rate <= 0:
        return dna
    parts = []
    start = 0
    while True:
        gap = int(math.log(1 - rng.random()) / math.log(1 - error_rate))
        spot = start + gap
        if spot >= len(dna):
            parts.append(dna[start:])
            return "".join(parts)
        parts.append(dna[start:spot])
        kind = rng.random()
        if kind < 0.6:
            parts.append(rng.choice(BASES.replace(dna[spot], "")))
        elif kind < 0.8:
            parts.append(dna[spot] + rng.choice(BASES))
        start = spot + 1


def damage(strands, copies=10, error_rate=0.01, loss_rate=0.1, seed=None):
    if copies < 1:
        raise ValueError("copies must be at least 1")
    if not 0 <= error_rate < 1 or not 0 <= loss_rate <= 1:
        raise ValueError("rates must be between 0 and 1")
    rng = random.Random(seed)
    pool = []
    for dna in strands:
        if rng.random() < loss_rate:
            pool.append([])
        else:
            pool.append([damage_strand(dna, error_rate, rng) for _ in range(copies)])
    return pool
