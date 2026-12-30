"""Verify a sharp enclosure on one archived binary64 least squares sample.

Pure Python. No solver, floating point norm, numerical package or source
checkout required. The input matrix is the last sampled H of axis.py as
evaluated in this audit, in row-major little-endian complex128 format.
The scaling divisor is the exact binary64 field q**4 of the same run.
The supplied vectors only need to satisfy the inequalities tested below.
"""

import csv
from fractions import Fraction as Q
import hashlib
import lzma
from pathlib import Path
import struct

ROOT = Path(__file__).resolve().parent
H_SHA = "5111da91e39a6e889381484706d072618b0173e14da814c0d3f63a4958e0beec"
CAP = 10**6
DIV = Q(*float.fromhex("0x1.a36e2eb1c432ep-14").as_integer_ratio())
LOW = Q("4.5855036098131e-16")
HIGH = Q("4.5855036098133e-16")


def check(ok, info):
    if not ok:
        raise ValueError(info)


def matrix():
    payload = (ROOT / "axis-h.xz").read_bytes()
    check(
        hashlib.sha256(payload).hexdigest()
        == "2c1ea20fce53c78e9542caa869b279b0b317a9f888fa42b34f0338c339283567",
        "archive bytes",
    )
    data = lzma.decompress(payload)
    check(hashlib.sha256(data).hexdigest() == H_SHA, "H")
    entries = [(Q(u), Q(v)) for u, v in struct.iter_unpack("<dd", data)]
    check(len(entries) == 45 * 45, "matrix size")
    rows = [entries[i : i + 45] for i in range(0, len(entries), 45)]
    a = [row[:16] + row[17:] for row in rows]
    b = [(-row[16][0], -row[16][1]) for row in rows]
    return a, b


def vectors():
    table = ROOT / "axis-xw.tsv"
    check(
        hashlib.sha256(table.read_bytes()).hexdigest()
        == "416448bad6e0b0a24251cd594ac1e9732c1a6784a25c2e7c8602c0b854b608a8",
        "vector bytes",
    )
    with table.open(encoding="ascii", newline="") as stream:
        r = csv.DictReader(stream, delimiter="\t")
        rows = list(r)
    order = [(key, str(i)) for key, size in [("x", 44), ("w", 45)] for i in range(size)]
    check([(r["vector"], r["i"]) for r in rows] == order, "vector labels")

    def dyadic(r, component):
        exp = int(r[component + "_exponent"])
        check(-2048 <= exp <= 2048, "exponent")
        return int(r[component + "_mantissa"]) * Q(2) ** exp

    z = [(dyadic(row, "real"), dyadic(row, "imag")) for row in rows]
    return z[:44], z[44:]


def norm2(v):
    return sum(a * a + b * b for a, b in v)


def dot(v, w, adj=False):
    check(len(v) == len(w), "dimensions")
    re = im = 0
    for (a, b), (c, d) in zip(v, w):
        if adj:
            b = -b
        re += a * c - b * d
        im += a * d + b * c
    return re, im


def certify(a, b, x, w):
    check(len(x) == 44 and len(w) == len(a) == len(b) == 45, "matrix and witness dimensions")
    check(all(len(row) == len(x) for row in a), "ragged matrix")
    # Upper bound from a single feasible x.
    check(norm2(x) <= CAP**2, "primal feasibility")
    res = [(u - s, v - t) for (u, v), (s, t) in zip([dot(row, x) for row in a], b)]
    check(norm2(res) < (DIV * HIGH) ** 2, "upper bound")
    # Lower bound for every feasible z, by Cauchy-Schwarz.
    # Re(w* b) <= ||w|| ||Az-b|| + CAP ||w* A||.
    c = dot(w, b, True)[0]
    d = (LOW * DIV) ** 2 * norm2(w)
    e = CAP**2 * norm2([dot(w, col, True) for col in zip(*a)])
    # Test c > sqrt(d)+sqrt(e), using integers and fractions throughout.
    check(c > 0 and d > 0 and c * c > d + e and (c * c - d - e) ** 2 > 4 * d * e, "lower bound")


if __name__ == "__main__":
    certify(*matrix(), *vectors())
    print(f"{float(LOW)} < min ||Ax-b|| / q^4 < {float(HIGH)}")
    print("One frozen matrix only. The two historical log values still differ.")
