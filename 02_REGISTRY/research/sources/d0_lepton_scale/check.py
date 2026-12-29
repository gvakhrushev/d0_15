"""Exact application to 2022 CODATA masses and separately tabulated ratios."""
from __future__ import annotations

import argparse
from fractions import Fraction as F
from hashlib import sha256
import json
from pathlib import Path
import re

from replay import PROJECT, pinned

SOURCE = PROJECT / "D0/Matter/Book04CoefficientOrigin.lean"
SOURCE_PIN = "33b467ec1171f075627be7df19f4a565a3cf327d5921f2748fabcef42a6d6a5c"
NIST_PIN = "77fb90e66c40db3e6eb16630bc9c88e4c7c8beddbe5e71be406f2f26e3f67e67"
# 2022 adjustment, NIST allascii.txt. Values and one standard uncertainty,
# not probability bounds on the true values. SI masses are in kg.
NIST = {
    "electron mass": ("9.1093837139e-31", "0.0000000028e-31", "kg"),
    "muon mass": ("1.883531627e-28", "0.000000042e-28", "kg"),
    "tau mass": ("3.16754e-27", "0.00021e-27", "kg"),
    "muon-electron mass ratio": ("206.7682827", "0.0000046", ""),
    "tau-electron mass ratio": ("3477.23", "0.23", ""),
}


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def original(path):
    raw = path.read_bytes()
    require(sha256(raw).hexdigest() == NIST_PIN, "wrong NIST revision")
    seen = {}
    for line in raw.decode().splitlines():
        name = line[:60].strip()
        if name in NIST:
            require(name not in seen, "duplicate NIST value")
            seen[name] = (line[60:85].replace(" ", ""), line[85:110].replace(" ", ""),
                          line[110:].strip())
    require(seen == NIST, "NIST table mismatch")


def coefficients():
    pinned()
    source = SOURCE.read_bytes()
    require(sha256(source).hexdigest() == SOURCE_PIN, "coefficient owner changed")
    text = source.decode()

    def row(name):
        block = text.split("def chargedLepton"+name+" :", 1)[1].split("\n\n", 1)[0]
        items = re.findall(r"^\s*\| \.operatorOrigin, (.*?) => ([0-9 /]+)$", block, re.M)
        return [(k, F(v.replace(" ", ""))) for k, v in items]

    r, p = row("RatioCoefficient"), row("DepthExponent")
    names = [".electron", ".muon", ".tau"]
    require([k for k, _ in r] == names and [k for k, _ in p] == names, "branch order")
    require([v for _, v in p] == [0, F(1,4), F(1,3)] and r[0][1] == 1, "normalization")
    require(row("BridgeFactor") == [("_", F(1))], "bridge factor")
    return r[1][1], r[2][1]


CM, CT = coefficients()


def interval(name, width=1):
    c, u, unit = NIST[name]
    scale = 10**31 if unit == "kg" else 1
    require(width >= 0, "invalid width")
    lo, hi = ((F(c) + s*width*F(u))*scale for s in (-1, 1))
    require(0 < lo <= hi, "positive lower endpoint required")
    return lo, hi


def ratios(e, m, t):
    require(all(0 < x <= y for x, y in (e, m, t)), "invalid mass interval")
    return (m[0]/e[1], m[1]/e[0]), (t[0]/e[1], t[1]/e[0])


def scales(mu, tau):
    require(mu > 0 and tau > 0, "positive ratios required")
    return (mu/CM)**4, (tau/CT)**3


def compatible(mu, tau, p):
    """Is there A giving both relative errors ≤ p, measured against the targets?"""
    require(0 <= p < 1, "invalid fractional error")
    m, t = scales(mu, tau)
    return max(m*(1-p)**4, t*(1-p)**3) <= min(m*(1+p)**4, t*(1+p)**3)


def error_bracket(mu, tau):
    """Smallest common fractional tolerance, bounded on a rational mesh."""
    unit = 10**10
    lo, hi = 0, unit
    require(not compatible(mu, tau, F(0)), "exact solution exists")
    while hi-lo > 1:
        mid = (hi+lo)//2
        if compatible(mu, tau, F(mid, unit)):
            hi = mid
        else:
            lo = mid
    left, right = F(lo, unit), F(hi, unit)
    require(not compatible(mu, tau, left) and compatible(mu, tau, right), "bad bracket")
    return left, right


def heavy_rescaling(mu, tau):
    """Change the fixed row to (1,C,C) for a negative control."""
    x, y = mu/CM, tau/CT
    root, factor = y/x, x**4/y**3
    require(CM*factor*root**3 == mu and CT*factor*root**4 == tau, "two freedoms")
    return dict(A=root**12, C=factor)


def verify(width=1):
    e, m, t = (interval(k+" mass", width) for k in ("electron", "muon", "tau"))
    if width == 1:
        require((e, m, t) == tuple(tuple(map(F, pair)) for pair in [
            ("9.1093837111", "9.1093837167"), ("1883.531585", "1883.531669"),
            ("31673.3", "31677.5")]), "intervals disagree with external_box")
    u, v = ratios(e, m, t)
    a, b = (interval(k+"-electron mass ratio", width) for k in ("muon", "tau"))
    for um, ut in ((u, v), (a, b)):
        require(um[1] <= 230 and ut[0] >= 3100, "outside conservative rectangle")
    # The sharp common-denominator test minimizes A_tau/A_mu. The ratio is
    # proportional to t³ e / m⁴, so use the SAME low e in both target ratios.
    pair = m[1]/e[0], t[0]/e[0]
    paired_m, paired_t = scales(*pair)
    require(paired_m < paired_t, "scale orientation")
    lower = paired_t/paired_m
    for x in e:
        for y in m:
            for z in t:
                mu_scale, tau_scale = scales(y/x, z/x)
                require(tau_scale/mu_scale == z**3*x*CM**4/(y**4*CT**3) >= lower,
                        "shared denominator")
    return dict(raw_masses_1e_minus_31_kg=[e, m, t], divided=[u, v], tabulated=[a, b],
                common_denominator_error=error_bracket(*pair),
                ratio_box_error=error_bracket(a[1], b[0]))


def evaluate():
    outer_m, outer_t = scales(F(230), F(3100))
    require(outer_m < 60**4 < 300**3 < outer_t, "external bounds")
    mu, tau = [interval(k+"-electron mass ratio", 0)[0] for k in ("muon", "tau")]
    require(compatible(CM*5**3, CT*5**4, F(0)), "A=5^12 must work")
    require(not compatible(mu, tau, F(22,100)), "large error control")
    return dict(artifact_coefficients=[CM, CT], wide_scale_bounds=[outer_m, outer_t],
                wide_error=error_bracket(F(230), F(3100)), measured=verify(),
                ten_width_stress=verify(10), individual_scales=scales(mu, tau),
                center_error=error_bracket(mu, tau), changed_row=heavy_rescaling(mu, tau))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--nist", type=Path, help="also verify the five original NIST fields")
    args = parser.parse_args()
    if args.nist is not None:
        original(args.nist)
    print(json.dumps(evaluate(), default=str, indent=2))


if __name__ == "__main__":
    main()
