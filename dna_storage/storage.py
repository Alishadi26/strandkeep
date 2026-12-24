import hashlib
from dataclasses import dataclass, field

from .repair import make_spares, rebuild
from .strands import PAYLOAD_SIZE, read_strand, write_strand

MAGIC = b"DNA1"
GROUP_SIZE = 16
GROUP_BYTES = GROUP_SIZE * PAYLOAD_SIZE
MAX_SPARES = 16
MAX_FILE_BYTES = 50_000


class RecoveryError(Exception):
    pass


@dataclass
class Recovered:
    name: str
    data: bytes
    locked: bool
    read: set = field(default_factory=set)
    rebuilt: set = field(default_factory=set)
    bad_reads: int = 0


def make_header(name, data, locked):
    short_name = name.encode("utf-8")[:200].decode("utf-8", "ignore").encode("utf-8")
    return (
        MAGIC
        + bytes([int(locked)])
        + len(data).to_bytes(4, "big")
        + hashlib.sha256(data).digest()
        + bytes([len(short_name)])
        + short_name
    )


def encode(data, name="file", spares=8, locked=False):
    if len(data) > MAX_FILE_BYTES:
        raise ValueError(f"file is larger than {MAX_FILE_BYTES} bytes")
    if not 0 <= spares <= MAX_SPARES:
        raise ValueError(f"spares must be between 0 and {MAX_SPARES}")
    content = make_header(name, data, locked) + data
    strands = []
    for group, start in enumerate(range(0, len(content), GROUP_BYTES)):
        chunk = content[start:start + GROUP_BYTES].ljust(GROUP_BYTES, b"\0")
        blocks = [
            chunk[i:i + PAYLOAD_SIZE] for i in range(0, GROUP_BYTES, PAYLOAD_SIZE)
        ]
        blocks += make_spares(blocks, spares)
        for position, block in enumerate(blocks):
            strands.append(write_strand(group, position, block))
    return strands


def sort_reads(reads):
    groups = {}
    bad_reads = 0
    for dna in reads:
        strand = read_strand(dna)
        if strand is None:
            bad_reads += 1
            continue
        group, position, payload = strand
        groups.setdefault(group, {})[position] = payload
    return groups, bad_reads


def recover_group(blocks, group):
    missing = [i for i in range(GROUP_SIZE) if i not in blocks]
    if missing and len(blocks) < GROUP_SIZE:
        raise RecoveryError(
            f"Group {group + 1} has only {len(blocks)} good strands. "
            f"It needs {GROUP_SIZE}."
        )
    known = dict(list(blocks.items())[:GROUP_SIZE])
    fixed = {i: rebuild(known, i) for i in missing}
    whole = {**blocks, **fixed}
    return b"".join(whole[i] for i in range(GROUP_SIZE)), missing


def decode(reads):
    groups, bad_reads = sort_reads(reads)
    content, missing = recover_group(groups.get(0, {}), 0)
    if content[:4] != MAGIC:
        raise RecoveryError("These strands were not made by this tool.")
    locked = bool(content[4])
    size = int.from_bytes(content[5:9], "big")
    digest = content[9:41]
    name_end = 42 + content[41]
    name = content[42:name_end].decode("utf-8", "replace")
    if size > MAX_FILE_BYTES:
        raise RecoveryError("The file size stored in the strands is not valid.")

    group_count = -(-(name_end + size) // GROUP_BYTES)
    rebuilt = {(0, position) for position in missing}
    parts = [content]
    for group in range(1, group_count):
        part, missing = recover_group(groups.get(group, {}), group)
        parts.append(part)
        rebuilt.update((group, position) for position in missing)

    data = b"".join(parts)[name_end:name_end + size]
    if hashlib.sha256(data).digest() != digest:
        raise RecoveryError("The recovered file does not match the original.")
    read = {(group, position) for group in groups for position in groups[group]}
    return Recovered(name, data, locked, read, rebuilt, bad_reads)
