#!/usr/bin/env python3
"""D0-LEPTON-002. Compare the assigned exponents and rational coefficient table."""
from fractions import Fraction as F
from pathlib import Path
import re

from golden_arithmetic import powphi, value
from vp_lepton_green_puiseux_operator import exponent_row
from window_forcing_check import lucas

ROOT = Path(__file__).resolve().parents[1]
TABLE = ROOT / "03_FORMALIZATION/D0/Matter/Book04CoefficientOrigin.lean"
RATIOS = (F(1), F("3.8814328681047283"), F("10.3183483253993735"))
REFERENCE = F("206.7682830")


def operator_row(source, name):
    """Read the three literal entries. This is a source comparison only."""
    block = source.split("def chargedLepton" + name + " :", 1)[1].split("\n\n", 1)[0]
    matches = re.findall(r"^[ \t]*\| \.operatorOrigin, \.(\w+) => ([0-9 /]+)$", block, re.M)
    if len(matches) != 3:
        raise ValueError(f"expected three literal entries in {name}")
    cells = {label: F(number.replace(" ", "")) for label, number in matches}
    return tuple(cells[label] for label in ("electron", "muon", "tau"))


def check_table(source):
    row = operator_row(source, "DepthExponent")
    if row != exponent_row(4, 3) or row in ((1, 2, 3), (F(1, 3),)*3):
        raise ValueError("depth exponents differ from the assigned row")
    if operator_row(source, "RatioCoefficient") != RATIOS:
        raise ValueError("coefficient table differs from Book 04")
    return row


def main():
    a, b = lucas(11), lucas(4)
    if (a, b, a+b) != (199, 7, 206) or a+b in (lucas(12)+b, a+lucas(5)):
        raise AssertionError("Lucas recurrence or shifted-index control")
    source = TABLE.read_text(encoding="utf-8")
    print("Assigned exponents", check_table(source))
    for before, after in (("38814328681047283", "38814328681047284"),
                          (".muon => 1 / 4", ".muon => 1 / 3")):
        try:
            check_table(source.replace(before, after))
        except ValueError:
            continue
        raise AssertionError(f"missed substitution of {before}")
    phi = value(powphi(1))
    if any(abs(float(RATIOS[1])-x) <= 0.01 for x in (phi, 2*phi, phi**2)):
        raise AssertionError("failed three-value comparison")
    candidate = a + b + 2*value(powphi(-2))
    gap = float(REFERENCE) - candidate
    if not 0.00434 < gap < 0.00436:
        raise AssertionError("Lucas proposal outside its stated error interval")
    print("HYP literal coefficients", RATIOS)
    print(f"Lucas proposal {candidate:.10f}, reference minus proposal {gap:.10f}")
    print("PASS_CHARGED_LEPTON_TRANSFER_CERTIFICATE")


if __name__ == "__main__":
    main()
