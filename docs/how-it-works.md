# How it works

Each part is one small file in `dna_storage/`.

## 1. Bytes to letters: `bases.py`

A byte is a number from 0 to 255. We write it with 6 digits in base 3, because 3^6 = 729 is enough for 256 values.

The letter `H` is byte 72:

```
72 = 0 0 2 2 0 0
```

Each digit says how far to move from the last letter in the circle A, C, G, T:

| Digit | Move |
|---|---|
| 0 | 1 step |
| 1 | 2 steps |
| 2 | 3 steps |

We always move at least 1 step, so a letter never repeats. Starting from A, the byte becomes `CGCACG`.

## 2. Strands: `strands.py`

A strand holds 27 bytes, which is 162 letters:

```
address (3) + file data (20) + checksum (4)
```

- The **address** says where the piece belongs, because DNA strands float around in no order.
- The **checksum** (CRC32) tells us if anything changed. If it is wrong, we throw the copy away.

## 3. Spare strands: `repair.py`

Two points are enough to draw a line. If you know any two points on it, you can find all the others.

This uses the same idea with a longer curve. The 16 data pieces are 16 points. The spares are more points on the same curve. **Any 16 points give back the whole curve**, so with 8 spares you can lose any 8 strands in a group.

The math uses a field with 256 values, so every answer still fits in one byte. In that field, adding is XOR:

```python
5 ^ 3
```

This method is called Reed-Solomon. QR codes use it too.

## 4. Damage: `damage.py`

Some strands lose all their copies. In the others, each letter has a small chance to be changed (60% of mistakes), get an extra letter after it (20%) or be removed (20%).

## 5. Getting the file back: `storage.py`

1. Read every copy and ignore the ones with a bad checksum.
2. Sort the good ones by address.
3. Rebuild missing pieces in each group of 16.
4. Join the pieces and compare the SHA-256 hash with the original.

If the hash matches, the file is exactly the same.

## 6. The password: `web/lock.js`

- **PBKDF2** turns the password into a key. It runs 600,000 rounds, so guessing passwords is slow.
- **AES-256-GCM** encrypts the file. It also notices a wrong password or changed data.
- A random salt and IV make the result different every time, even for the same file and password.

The file is encrypted **before** it becomes DNA. Anyone who reads the strands only gets encrypted data, and the repair step works on it like on any other data.

## Why not only make more copies?

Copies help with wrong letters. They don't help when a strand is lost completely, because all of its copies are gone. The spares fix that.
