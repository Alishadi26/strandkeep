import zlib

from .bases import bytes_to_dna, dna_to_bytes

PAYLOAD_SIZE = 20
INDEX_SIZE = 3
CHECKSUM_SIZE = 4
STRAND_BYTES = INDEX_SIZE + PAYLOAD_SIZE + CHECKSUM_SIZE
STRAND_LENGTH = STRAND_BYTES * 6


def write_strand(group, position, payload):
    body = group.to_bytes(2, "big") + bytes([position]) + payload
    checksum = zlib.crc32(body).to_bytes(CHECKSUM_SIZE, "big")
    return bytes_to_dna(body + checksum)


def read_strand(dna):
    if len(dna) != STRAND_LENGTH:
        return None
    raw = dna_to_bytes(dna)
    if raw is None:
        return None
    body = raw[:-CHECKSUM_SIZE]
    checksum = int.from_bytes(raw[-CHECKSUM_SIZE:], "big")
    if zlib.crc32(body) != checksum:
        return None
    group = int.from_bytes(body[:2], "big")
    return group, body[2], body[INDEX_SIZE:]
