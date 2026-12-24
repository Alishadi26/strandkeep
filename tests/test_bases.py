import itertools

from dna_storage.bases import bytes_to_dna, dna_to_bytes


def test_every_byte_survives_the_round_trip():
    data = bytes(range(256))
    assert dna_to_bytes(bytes_to_dna(data)) == data


def test_no_letter_repeats():
    dna = bytes_to_dna(bytes(range(256)) + bytes(100))
    assert all(a != b for a, b in itertools.pairwise(dna))


def test_bad_dna_is_rejected():
    assert dna_to_bytes("AAAAAA") is None
    assert dna_to_bytes("ACG") is None
    assert dna_to_bytes("CGTACX") is None
