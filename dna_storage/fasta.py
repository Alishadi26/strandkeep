def to_fasta(strands):
    return "".join(f">strand_{i}\n{dna}\n" for i, dna in enumerate(strands, 1))


def from_fasta(text):
    strands = []
    for block in text.split(">")[1:]:
        lines = block.splitlines()
        strands.append("".join(line.strip() for line in lines[1:]).upper())
    return strands
