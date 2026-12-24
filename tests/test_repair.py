import itertools

import pytest

from dna_storage.repair import divide, make_spares, multiply, rebuild


def test_divide_undoes_multiply():
    for a in range(256):
        for b in range(1, 256):
            assert divide(multiply(a, b), b) == a


def test_divide_by_zero_fails():
    with pytest.raises(ZeroDivisionError):
        divide(5, 0)


def test_any_four_blocks_rebuild_all_the_others():
    data = [b"DNA ", b"can ", b"hold", b"data"]
    blocks = data + make_spares(data, 3)
    for kept in itertools.combinations(range(7), 4):
        known = {i: blocks[i] for i in kept}
        for target in range(7):
            assert rebuild(known, target) == blocks[target]
