import os

import pytest

from dna_storage import RecoveryError, damage, decode, encode, from_fasta, to_fasta
from dna_storage.strands import STRAND_LENGTH, read_strand


def flatten(pool):
    return [read for copies in pool for read in copies]


@pytest.mark.parametrize("size", [0, 1, 273, 274, 275, 320, 5000])
def test_round_trip(size):
    data = os.urandom(size)
    result = decode(encode(data, "file"))
    assert result.data == data
    assert result.name == "file"
    assert result.rebuilt == set()


def test_strands_can_arrive_in_any_order():
    data = os.urandom(1000)
    assert decode(encode(data)[::-1]).data == data


def test_eight_lost_strands_in_a_group_are_rebuilt():
    data = b"hello"
    strands = encode(data, spares=8)
    result = decode(strands[8:])
    assert result.data == data
    assert result.rebuilt == {(0, i) for i in range(8)}


def test_nine_lost_strands_is_too_many():
    with pytest.raises(RecoveryError):
        decode(encode(b"hello", spares=8)[9:])


def test_no_reads_at_all():
    with pytest.raises(RecoveryError):
        decode([])


def test_one_wrong_letter_is_always_noticed():
    strand = encode(b"hello")[0]
    assert len(strand) == STRAND_LENGTH
    for spot in range(len(strand)):
        for letter in "ACGT".replace(strand[spot], ""):
            assert read_strand(strand[:spot] + letter + strand[spot + 1:]) is None


@pytest.mark.parametrize("seed", range(20))
def test_recovers_from_normal_damage(seed):
    data = os.urandom(2000)
    pool = damage(encode(data), copies=10, error_rate=0.01, loss_rate=0.05, seed=seed)
    assert decode(flatten(pool)).data == data


def test_same_seed_gives_same_damage():
    strands = encode(b"hello")
    assert damage(strands, seed=4) == damage(strands, seed=4)


def test_fasta_round_trip():
    strands = encode(b"hello")
    assert from_fasta(to_fasta(strands)) == strands


def test_unicode_name_and_limits():
    assert decode(encode(b"x", "ملف" * 80)).data == b"x"
    with pytest.raises(ValueError):
        encode(bytes(50_001))
    with pytest.raises(ValueError):
        encode(b"x", spares=17)
