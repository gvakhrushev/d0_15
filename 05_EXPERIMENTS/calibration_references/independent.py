"""Second calculation using Arb balls and the uncollapsed formula for G.

Install python-flint for this optional check. Supply both original NIST tables
to validate the CSV extraction and edition hashes byte for byte.
"""
from __future__ import annotations

import argparse
import hashlib
from pathlib import Path

from check import codata, evaluate, require, table

NIST = {
    "2018": "8c47c05db62c4d314a5244db51a47b4831616e55a8d357ced373a8620ff43be1",
    "2022": "77fb90e66c40db3e6eb16630bc9c88e4c7c8beddbe5e71be406f2f26e3f67e67",
}
LABELS = {"electron mass": "me", "fine-structure constant": "alpha",
          "inverse fine-structure constant": "inverse_alpha",
          "Newtonian constant of gravitation": "G", "Planck constant": "h",
          "speed of light in vacuum": "c"}


def check_original(path, ed, rows):
    raw = path.read_bytes()
    require(hashlib.sha256(raw).hexdigest() == NIST[ed], "NIST file has changed or wrong edition")
    text = raw.decode("utf-8")
    require(ed + " CODATA adjustment" in text, "wrong edition label")
    expected = {r["quantity"]: (r["value"], r["standard_uncertainty"], r["unit"])
                for r in rows if r["edition"] == ed}
    for line in text.splitlines():
        label = line[:60].strip()
        if label not in LABELS:
            continue
        v, u = (x.replace(" ", "") for x in (line[60:85], line[85:110]))
        item = (v, "exact" if u == "(exact)" else u, line[110:].strip() or "1")
        require(item == expected.pop(LABELS[label], None), "NIST field " + label)
    require(not expected, "missing NIST fields")


def compare(report, data):
    from flint import arb, ctx
    ctx.dps = 90
    phi = (1+arb(5).sqrt())/2
    delta = (arb(5).sqrt()-2)/2
    a = 359/phi**2 - 1/phi**5 + (1+phi.log()*(arb(12)/5).sin())/phi**17

    def match(value, result):
        require(abs(value/arb(str(result))-1) < arb("1e-64"), "relative discrepancy with Arb")

    for ed, values in data.items():
        m, c, h = (arb(str(values[k][0])) for k in ("me", "c", "h"))
        length = h/(38*m*c)
        g = c**3 * (length/(8*phi**99*(1+delta/13)))**2 / (h/(2*arb.pi()))
        for value, name in ((g, "G"), (a, "inverse_alpha"), (1/a, "alpha")):
            match(value, report["CODATA"][ed][name]["value"])
    for name, value in zip(("s12", "s13", "s23"), (arb(1)/3-2*delta**2, 1/phi**5/4, (1+delta)/2)):
        match(value, report["predicted"][name])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--nist", nargs=2, type=Path, metavar=("FILE2018", "FILE2022"))
    args = parser.parse_args()
    rows = table("codata.csv")
    if args.nist:
        for ed, path in zip(NIST, args.nist):
            check_original(path, ed, rows)
        print("12 NIST rows and both edition hashes verified")
    compare(evaluate(), codata(rows))
    print("Arb: relative errors below 1e-64 for G, inverse alpha, alpha and all three PMNS entries")


if __name__ == "__main__":
    main()
