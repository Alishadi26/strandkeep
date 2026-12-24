import json

from dna_storage import (
    RecoveryError,
    damage,
    decode,
    encode,
    from_fasta,
    gc_percent,
    to_fasta,
)

PREVIEW_ROWS = 72

state = {"strands": [], "reads": [], "spares": 8}


def store(data, name, locked, spares):
    strands = encode(data.to_py().tobytes(), name, spares, locked)
    state.update(strands=strands, reads=strands, spares=spares)
    return json.dumps({
        "count": len(strands),
        "letters": sum(map(len, strands)),
        "gc": gc_percent(strands),
        "rows": strands[:PREVIEW_ROWS],
    })


def fasta():
    return to_fasta(state["strands"])


def harm(copies, error_rate, loss_rate):
    pool = damage(state["strands"], copies, error_rate, loss_rate)
    state["reads"] = [read for group in pool for read in group]
    return json.dumps({
        "reads": len(state["reads"]),
        "lost": sum(1 for group in pool if not group),
        "rows": [group[0] if group else None for group in pool[:PREVIEW_ROWS]],
    })


def summary(result):
    per_group = 16 + state["spares"]
    marks = []
    for i in range(min(len(state["strands"]), PREVIEW_ROWS)):
        spot = divmod(i, per_group)
        if spot in result.read:
            marks.append("read")
        elif spot in result.rebuilt:
            marks.append("rebuilt")
        else:
            marks.append("unused")
    return {
        "ok": True,
        "name": result.name,
        "locked": result.locked,
        "rebuilt": len(result.rebuilt),
        "bad": result.bad_reads,
        "marks": marks,
        "rows": [
            None if mark == "unused" else dna
            for mark, dna in zip(marks, state["strands"])
        ],
    }


def recover():
    try:
        result = decode(state["reads"])
    except RecoveryError as error:
        return json.dumps({"ok": False, "message": str(error)}), b""
    return json.dumps(summary(result)), result.data


def open_fasta(text):
    reads = from_fasta(text)
    try:
        result = decode(reads)
    except RecoveryError as error:
        return json.dumps({"ok": False, "message": str(error)}), b""
    return json.dumps({
        "ok": True,
        "name": result.name,
        "locked": result.locked,
        "rebuilt": len(result.rebuilt),
        "bad": result.bad_reads,
        "count": len(reads),
        "rows": reads[:PREVIEW_ROWS],
    }), result.data
