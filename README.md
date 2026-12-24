# Strandkeep

Turn a file into DNA letters, damage the DNA, and get the exact file back.

**[Try it in your browser](https://alishadi26.github.io/strandkeep/)**

![A message stored as 24 DNA strands and recovered](docs/screenshot.png)

DNA can store a lot of data in very little space, but writing and reading it causes mistakes. Letters change and whole strands go missing. This project simulates that and shows how a file can survive it. No real DNA is involved.

## How it works

1. **Lock (optional).** The browser encrypts the file with AES-256-GCM. The key comes from your password.
2. **Split.** The file is cut into pieces of 20 bytes. Each piece gets an address and a checksum.
3. **Add spares.** Every 16 pieces get up to 16 spare pieces, made with Reed-Solomon math.
4. **Write.** Bytes become A, C, G and T. The same letter never appears twice in a row, because repeats are hard to read in real DNA.
5. **Damage.** Random letters are changed, added or removed, and some strands are lost.
6. **Recover.** Copies with a wrong checksum are ignored. Any 16 good pieces in a group rebuild the missing ones.

A longer explanation with small examples is in [docs/how-it-works.md](docs/how-it-works.md).

## How much damage can it take?

Share of 1,000 simulated runs where a 200-byte file came back, with 10 copies of each strand and 8 spares for every 16:

| Wrong letters | 5% of strands lost | 20% of strands lost |
|---|---|---|
| 0.5% | 100.0% | 96.7% |
| 1.0% | 99.2% | 76.7% |
| 1.5% | 22.1% | 5.2% |
| 2.0% | 0.0% | 0.0% |

Run it yourself with `PYTHONPATH=. python scripts/measure.py`.

## Use it in Python

```python
from dna_storage import damage, decode, encode

strands = encode(b"hello", "hello.txt")
pool = damage(strands, copies=10, error_rate=0.01, loss_rate=0.05)
reads = [read for copies in pool for read in copies]
print(decode(reads).data)
```

## Run it on your computer

The Python code needs Python 3.10 or newer and no other packages.

```bash
git clone https://github.com/Alishadi26/strandkeep.git
cd strandkeep
python3 -m http.server 8000
```

Open http://localhost:8000. The page downloads Pyodide, which runs Python in the browser.

Run the tests:

```bash
pip install pytest
pytest
```

## Limits

- Files can be up to about 49 KB.
- Recovery stops working at around 2% wrong letters, because a copy with even one mistake is thrown away. Combining several damaged copies by majority vote would help.
- The damage is a simple random model. Real DNA errors follow more complex patterns.
- The password protects the content, not the file size.

## Sources

- Goldman et al., "Towards practical, high-capacity, low-maintenance information storage in synthesized DNA", *Nature*, 2013. The no-repeat letter code is based on this paper.
- Grass et al., "Robust chemical preservation of digital information on DNA in silica with error-correcting codes", *Angewandte Chemie*, 2015. It uses Reed-Solomon codes to repair DNA data.

## License

MIT. The Schibsted Grotesk font has its own license in `web/fonts`.
