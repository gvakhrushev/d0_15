"""Separate the Book 04 table from another pair of factors in the recovered source."""
from __future__ import annotations

import argparse
from fractions import Fraction as F
from hashlib import sha256
import json
from math import isqrt
from pathlib import Path
import subprocess
import sys
import tempfile

from check import CM, CT, NIST, interval, require

ARCHIVE_HASH = "682e35b6a370a2e408c593d0ace5f81338c6f61ce7eab6ac3714bacb01443c96"
DEPTH_LITERAL = F("22049582.625000414")
TAU_LITERAL = F("10.318348325399374")
WEAK = F("0.7767227212877189")
WITNESS = 22048856
ONE = (F(1), F(1))


def parameters():
    """Inclusion intervals, using only positive rational arithmetic after sqrt."""
    size = 10**52
    root = isqrt(5*size**2)
    require(root**2 < 5*size**2 < (root+1)**2, "sqrt envelope")
    lo, hi = F(root, size), F(root+1, size)
    f, g = (1+lo)/2, (1+hi)/2
    d, e = (lo-2)/2, (hi-2)/2
    require(0 < d < e < 1, "positive half-gap")
    depth = f**35*(1+d/g-g**2*e**3), g**35*(1+e/f-f**2*d**3)
    bmu = WEAK*(1+d**3/(2-d)), WEAK*(1+e**3/(2-e))
    btau = 1+d+d/g+d**2-(2-d)*e**3, 1+e+e/f+e**2-(2-e)*d**3
    require(all(0 < a < b for a, b in (depth, bmu, btau)), "bad parameter signs")
    return depth, bmu, btau


def root_box(powered, n):
    """Outward rounding to 10⁻¹², checked by raising to a positive integer power."""
    low, high = powered
    unit = 10**12
    l, r = 0, 10000*unit
    require(0 < low <= high < 10000**n, "invalid powered interval")
    while r-l > 1:
        mid = (l+r)//2
        if F(mid, unit)**n <= low:
            l = mid
        else:
            r = mid
    u, v = F(l, unit), F(r+1, unit)
    require(u**n <= low <= high < v**n, "unresolved interval")
    return u, v


def predict(depth, bmu, btau, tau=CT):
    def output(c, b, n):
        require(c > 0 and 0 < b[0] <= b[1] and 0 < depth[0] <= depth[1], "positive row")
        return root_box(tuple((c*x)**n*a for x, a in zip(b, depth)), n)
    return output(CM, bmu, 4), output(tau, btau, 3)


def contains(outer, inner):
    return outer[0] <= inner[0] <= inner[1] <= outer[1]


def compare():
    depth, bm, bt = parameters()
    main = predict(depth, ONE, ONE)
    book = predict(depth, bm, bt)
    legacy = predict((DEPTH_LITERAL,)*2, bm, bt, TAU_LITERAL)
    m, t = (interval(k+"-electron mass ratio") for k in ("muon", "tau"))
    c, u = map(F, NIST["muon-electron mass ratio"][:2])
    require(main[0][0] > 230 and main[1][1] < 3100, "expected direct mismatch")
    for mu, tau in (book, legacy):
        require(c + 370*u < mu[0] <= mu[1] < c + 371*u, "muon reference units")
        require(contains(t, tau), "tau control")
        require(contains((F("206.76998711172"), F("206.76998711174")), mu),
                "Book 05 benchmark not reproduced")
    # Changing the common depth is a diagnostic only. These two different
    # boundary factors lie outside the Lean row. Their provenance matters.
    changed = predict((F(WITNESS),)*2, bm, bt)
    require(contains(m, changed[0]) and contains(t, changed[1]), "shared scale control")
    return dict(direct=main, book_variant=book, archive_literals=legacy, changed_depth=changed)


def archived(path):
    """Replay only the exact archived source, which writes files relative to itself."""
    raw = path.read_bytes()
    require(sha256(raw).hexdigest() == ARCHIVE_HASH, "unexpected archived bytes")
    with tempfile.TemporaryDirectory() as folder:
        scratch = Path(folder).resolve()
        (scratch/"src").mkdir()
        (scratch/"04_CERTS").mkdir()
        src = scratch/"src"/"original.py"
        src.write_bytes(raw)
        proc = subprocess.run([sys.executable, "-I", "-B", str(src)], cwd=scratch, check=True,
                              capture_output=True, text=True)
        require(proc.stdout.strip() == "PASS_CHARGED_LEPTON_GENERATION_ACTION_CLOSURE", "archive outcome")
        result = json.loads((scratch/"04_CERTS/D0_CHARGED_LEPTON_GENERATION_ACTION_RESULTS.json").read_text())
        old = result["charged_lepton_mass_ratios_D0"]
        for key, bounds in zip(("mu", "tau"), compare()["archive_literals"]):
            x = F(str(old[key]))
            require(bounds[0]-F(1,10**10) < x < bounds[1]+F(1,10**10), "archive mismatch")
        return old


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path)
    args = parser.parse_args()
    results = compare()
    for k, pairs in results.items():
        print(k, [[format(float(x), ".12f") for x in box] for box in pairs])
    if args.archive is not None:
        print("Original in temporary directory", archived(args.archive))


if __name__ == "__main__":
    main()
