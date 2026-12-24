BASES = "ACGT"
TRITS_PER_BYTE = 6


def byte_to_trits(value):
    trits = []
    for _ in range(TRITS_PER_BYTE):
        trits.append(value % 3)
        value //= 3
    return trits[::-1]


BYTE_TRITS = [byte_to_trits(value) for value in range(256)]


def bytes_to_dna(data):
    previous = 0
    letters = []
    for value in data:
        for trit in BYTE_TRITS[value]:
            previous = (previous + 1 + trit) % 4
            letters.append(BASES[previous])
    return "".join(letters)


def dna_to_bytes(dna):
    if len(dna) % TRITS_PER_BYTE != 0:
        return None
    previous = 0
    result = bytearray()
    for start in range(0, len(dna), TRITS_PER_BYTE):
        value = 0
        for letter in dna[start:start + TRITS_PER_BYTE]:
            current = BASES.find(letter)
            trit = (current - previous - 1) % 4
            if current == -1 or trit == 3:
                return None
            value = value * 3 + trit
            previous = current
        if value > 255:
            return None
        result.append(value)
    return bytes(result)


def gc_percent(strands):
    total = sum(len(strand) for strand in strands)
    if total == 0:
        return 0.0
    gc = sum(strand.count("G") + strand.count("C") for strand in strands)
    return 100 * gc / total
