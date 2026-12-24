EXP = [0] * 510
LOG = [0] * 256


def build_tables():
    value = 1
    for power in range(255):
        EXP[power] = value
        EXP[power + 255] = value
        LOG[value] = power
        value <<= 1
        if value > 255:
            value ^= 0x11D


build_tables()


def multiply(a, b):
    if a == 0 or b == 0:
        return 0
    return EXP[LOG[a] + LOG[b]]


def divide(a, b):
    if b == 0:
        raise ZeroDivisionError("cannot divide by zero")
    if a == 0:
        return 0
    return EXP[LOG[a] - LOG[b] + 255]


def weights(known_positions, target):
    result = []
    for i in known_positions:
        top = 1
        bottom = 1
        for j in known_positions:
            if i != j:
                top = multiply(top, target ^ j)
                bottom = multiply(bottom, i ^ j)
        result.append(divide(top, bottom))
    return result


def rebuild(known_blocks, target):
    positions = list(known_blocks)
    size = len(known_blocks[positions[0]])
    result = bytearray(size)
    for position, weight in zip(positions, weights(positions, target)):
        block = known_blocks[position]
        for i in range(size):
            result[i] ^= multiply(block[i], weight)
    return bytes(result)


def make_spares(data_blocks, spare_count):
    known = dict(enumerate(data_blocks))
    first = len(data_blocks)
    return [rebuild(known, first + i) for i in range(spare_count)]
