#!/usr/bin/env python3
"""Read-only application of the A90/A91 source criterion. Supply the pinned main checkout."""
import argparse
from collections import Counter
from fractions import Fraction as F
from itertools import product
import json
from pathlib import Path
import runpy

from check_paired import I, check, bounds, prior

MAIN = "e9cb61f5be6c67919282c2392d57d5ca57f393dc"
OWNER = "ff0c9804c409138b7769f81166c7487238460545"
DIRECT = "02_REGISTRY/research/sources/d0_two_agent_pilot_2026-11-13/direct"
FILES = {
    "round89/material/NULL_WAVE_ENERGY_RU.md": "e18b6b41f7b982fec8a4def731b43af18881d94e",
    "round89/material/null_wave_energy_result.json": "768bff939bdf266ff6b2fc69472e4dde530c1366",
    "round90/preparation/check_common_julia_preparation.py": "6bc9c1dd973b3127379f488290c716a3fa06db8b",
    "round91/preparation/check_preparation_tape.py": "3ac0b77f352cfa03ae0120763413cf5f9c33a668",
    "round90/geometry/name_free_geometry_result.json": "40103b6d509ee5d7cfc1637f10e001acbb81d0b9",
    "round91/preparation/preparation_tape_result.json": "b58a47e1e393783a53eb85abab8b3f4d5bb341f4",
}


def source(root):
    base = root / DIRECT
    for path, want in FILES.items():
        check(prior.blob(base / path) == want, "unexpected pilot blob " + path)
    for path, want in [("check_paired.py", "4cdbbaa0eb18e736b07e9a8d7d2e7020c7250f32"),
                       ("check_minimum.py", "7b78a76a007a95cc7ded6f2c3b9e64283b011cd8")]:
        check(prior.blob(prior.HERE / path) == want, "unexpected arithmetic source")
    a91 = runpy.run_path(str(base / "round91/preparation/check_preparation_tape.py"))
    geom = json.loads((base / "round90/geometry/name_free_geometry_result.json").read_text())
    prep = json.loads((base / "round91/preparation/preparation_tape_result.json").read_text())
    check(prep["new_full_WORK_conditional_on_key"]["prob0"] == "625/32768", "A91 success")
    check(json.loads(json.dumps(a91["native_key_network"]())) == prep["actual_22_bit_native_key_permutation"],
          "same 22-bit transitive permutation")
    return a91, geom["exact_slot_certificate"]


def materialize(a91, dens):
    # Reuse the published exact protected coordinates and digit blocks. Only
    # the choice of denominator per time strip changes in the mixed input.
    a = a91["A90"]
    grid, scale, dim = (a[k] for k in ("INT_GRID", "SCALE", "ADDRESS_DIM"))
    ticket = 1 << (grid-1).bit_length()
    check(ticket == 1 << 21 and dim == 1 << 21, "same WORK and address format")

    def site(t, x, y):
        return a["profile"](t, x, y, dens[t-1] if t in (1, 2) else 100)

    slopes = []
    for t in (1, 2):
        terms = {16*(site(t, x, y)[0]-site(t, x+1, y)[0]+
                     site(t, x, y)[1]-site(t, x, y+1)[1])
                 for _, x, y in product((1, 2), repeat=3)}
        check(terms == {F((64, -48)[t-1], dens[t-1])}, "all eight shared stencils")
        slopes.append(terms.pop())
    roles = Counter()
    for t, _, x, y in product(range(4), repeat=4):
        roles.update([("c", i) for i in range(4)])
        roles.update([("l", F(0), F(0))]*3 + [("l", *site(t, x, y))])
    counts = Counter()
    for role, count in roles.items():
        digits = a91["digits"](role)
        if role[0] == "l":
            block = a["link"](*role[1:])
            table = a["julia_digits"](block, grid)
            for i, j in ((0, 0), (4, 1), (8, 1)):
                check(F(int(table[i, j]), grid) == block[i, j]/a["ROOT_D"],
                      "protected link coefficient")
        for value, n in digits.items():
            counts[value] += count*n
    check(sum(counts.values()) == dim and scale == 256, "complete address")
    dark = 0
    for axis in (2, 3):
        block = a["creator"](axis)
        table = a["julia_digits"](block, grid)
        for i, j in product(range(16), repeat=2):
            check(i == j or (table[i, j+16] == 0 and table[i+16, j] == 0),
                  "off-diagonal spatial defect dark slots")
            if i != j:
                dark += 2*roles["c", axis]
            if block[i, j] == 0:
                check(table[i, j] == 0 and table[j+16, i+16] == 0, "dark coframe entries")
                dark += 2*roles["c", axis]
    check(dark >= 4*scale**2, "real spare slots")
    deficit = grid**2-sum(n*v*v for v, n in counts.items())
    check(deficit > 0, "positive remainder")
    squares = a["four_squares"](deficit)
    check(sum(v*v for v in squares) == deficit, "service squares")
    out = Counter({scale*v: n for v, n in counts.items()})
    out[0] -= 4*scale**2
    for value in squares:
        out[value] += scale**2
    check(max(map(abs, out)) <= ticket and min(out.values()) >= 0, "finite thresholds")
    check(sum(out.values()) == dim and
          sum(n*v*v for v, n in out.items()) == (scale*grid)**2, "full norm")
    if dens[0] == dens[1]:
        check(out == a91["thresholds"](dens[0]), "published A91 threshold table")
    ok = F((scale*grid)**2, dim*ticket**2)
    check(ok == F(625, 32768), "same pre-service mass")
    return slopes, {"R": list(map(str, slopes)), "work_zero": str(ok),
                    "dark_slots": dark, "padding_squares": squares}


def angle(n, p):
    a, b = p.sqrt(), p
    c, s = I(1), I(0)
    while n:
        if n & 1:
            c, s = a*c-b*s, b*c+a*s
        a, b = a*a-b*b, 2*a*b
        n >>= 1
    return s


def odds(x):
    return x/(1-x)


def solve(rows, slots):
    p = (I(5).sqrt()-1)/2
    b = 2*p**3*F(11, 16)
    eta = p**3*F(5, 256)
    lam = -(1099527356400+824647876594*p)/68720525311
    c = (-2*lam)/eta
    e = 2*(4*p*angle(448, p))**2
    mu = [b+eta*e*k for k in (1, 2)]
    g = p**3*slots["clearing_denominator"]/65536/(1 << slots["coherent_address_bits"])
    d = angle(158 << 20, p)/32
    check(g.lo > 0 and d.lo > 0 and mu[0].hi < mu[1].lo, "actual A91 step and masses")
    aa, bb, ab = rows
    check(ab == [aa[0], bb[1]], "mixed table join")
    raw = [[aa[j], bb[j]] for j in (0, 1)]
    s = [[x+c*(mu[j]-b) for x in raw[j]] for j in (0, 1)]
    check(min(x.lo for r in s for x in r) > 0, "four nonzero rows")
    l = [[[x+c*(m-b) for m in (0, 1)] for x in r] for r in raw]
    # The registered 0/10 minus CQ contrast. Entropy is even under q -> 1-q.
    for j, k in product(range(2), repeat=2):
        test = (1-mu[j])*l[j][k][0]+mu[j]*l[j][k][1]-s[j][k]
        check(test.lo <= 0 <= test.hi and test.hi-test.lo < F("1e-50"), "registered row")
    # Two positive arrays with different gains on AA and BB. Construct the
    # second by interpolating these two gains, then require positivity on all m.
    for j in (0, 1):
        ya, yb = s[j][0], s[j][1]*F(101, 100)
        sign = 1 if j == 0 else -1
        total = (ya-yb)*sign/(sign*(aa[j]-bb[j]))
        mass1 = (ya-l[j][0][0]*total)/c
        check(mass1.lo > 0 and (total-mass1).lo > 0, "positive two-input ambiguity")
        for k, target in enumerate((ya, yb)):
            gap = (total-mass1)*l[j][k][0]+mass1*l[j][k][1]-target
            check(gap.lo <= 0 <= gap.hi and gap.hi-gap.lo < F("1e-50"), "two-input fit")

    ratio = odds(mu[0])/odds(mu[1])
    # Retain the two Golden readings and four fair bits of A89. P and D
    # are coherent wires here. NC1 records M. No root after merging B.
    u = e/32
    click = [b*u+eta*e*k for k in (1, 2)]
    check(0 < click[0].lo < click[1].lo < click[1].hi < u.lo, "disjoint sector")
    law = [I(0), I(0)]
    roots = [I(0), I(0)]
    for x, y, fair in product(range(2), range(2), range(16)):
        key = int(x != y and fair < 11)
        prob = p**(2+x+y)/16
        law[key] += prob
        roots[key] += prob.sqrt()
    check((law[1]-b).lo <= 0 <= (law[1]-b).hi, "actual background probability")
    for j in range(2):
        test = law[0]*click[j]+law[1]*(1-u+click[j])-mu[j]
        check(test.lo <= 0 <= test.hi and test.hi-test.lo < F("1e-50"), "full material")
    # K_j1 proportional to l[j]*t+m[j], K_j0 to n[j]*t+o[j].
    # t is the ratio of the two positive sums of background weights.
    one = [((1-u+v).sqrt(), v.sqrt()) for v in click]
    zero = [((u-v).sqrt(), (1-v).sqrt()) for v in click]

    def poly(a, b):
        return a[0]*b[0], a[0]*b[1]+a[1]*b[0], a[1]*b[1]

    num, den = poly(one[0], zero[1]), poly(one[1], zero[0])
    aa2, bb2, cc2 = [F(997, 1000)*y-x for x, y in zip(num, den)]
    discr = bb2**2-4*aa2*cc2
    check(aa2.lo > 0 and cc2.lo > 0 and discr.hi < 0, "all independent key weights")
    check(ratio.lo/F("0.997") > F("1.00286"), "necessary joint odds change")
    key_ratio = roots[1]/roots[0]

    def at(coeff):
        return coeff[0]*key_ratio**2+coeff[1]*key_ratio+coeff[2]

    target = at(num)/at(den)
    check(0 < target.lo < target.hi < F(997, 1000) < ratio.lo < ratio.hi < 1,
          "actual retained archive mismatch")
    # For a symmetric terminal law q^nu + (1-q)^nu both finite differences vanish.
    for j, k, m in product(range(2), repeat=3):
        q = I(F(1, 2))+g*d*l[j][k][m]
        qm = I(F(1, 2))-g*d*l[j][k][m]
        sym = q.sqrt()+(1-q).sqrt()-qm.sqrt()-(1-qm).sqrt()
        check(sym.lo <= 0 <= sym.hi and sym.hi-sym.lo < F("1e-50"), "terminal exchange")
    # With unequal endpoints retain the exact square-root gap before taking logs.
    f = []
    for band in l:
        table = []
        for pair in band:
            row = []
            for v in pair:
                u = 2*g*d*v
                check(max(abs(u.lo), abs(u.hi)) < F("1e-7"), "uniform finite pulse radius")
                row.append(2*v/((1+u).sqrt()+(1-u).sqrt()))
            table.append(row)
        f.append(table)

    def min_odds(eps, table, log_bound=F(0)):
        r = (1+eps)/(1-eps)*(1+log_bound)/(1-log_bound)
        # t_j=(Y_jB/s_jB)/(Y_jA/s_jA) in [r^-2,r^2].
        t = 1/(r*r)
        masses = []
        for j in range(2):
            sa, sb = s[j]
            (a0, a1), (b0, b1) = table[j]
            sign = 1 if j == 0 else -1
            check((sign*(a0*b1-b0*a1)).lo > 0, "fractional-linear monotonicity")
            # t_actual >= t. Cross-multiply this one inequality on
            # positive fitted rows, without evaluating past any pole.
            top = t*sb*a0-sa*b0
            bottom = sa*(b1-b0)-t*sb*(a1-a0)
            check((sign*bottom).lo > 0, "direction of the one-sided restriction")
            m = (sign*top)/(sign*bottom)
            check(0 < m.lo < m.hi < 1, "positive boundary weights")
            check((a0+(a1-a0)*m).lo > 0 and (b0+(b1-b0)*m).lo > 0, "positive edge values")
            masses.append(m)
        return odds(masses[0])/odds(masses[1])

    limit = ["0.1122801224", "0.1122801225"]
    lo, hi = map(F, limit)
    check(min_odds(lo, l).lo > target.hi and min_odds(hi, l).hi < target.lo,
          "sharp first-order error with the actual background weights")
    finite = min_odds(F("0.11"), f, F("1e-7"))
    check(finite.lo > F(997, 1000), "finite secants, every independent key price")
    return {"mu": [bounds("m0", mu[0], ".32462582583", ".32462582584"),
                   bounds("m1", mu[1], ".32465818260", ".32465818261")],
            "A90_A91_step": bounds("step", d, ".00081089", ".00081090"),
            "required_odds_ratio": bounds("odds", ratio, ".99985243125", ".99985243126"),
            "fine_sqrt_odds_unmodified": bounds("root", target, ".99631368070", ".99631368071"),
            "independent_background_reweighting_odds_strict_upper": ".997",
            "required_joint_correction_factor_lower": "1.00286",
            "quadratic_discriminant": bounds("discriminant", discr, "-6.14e-7", "-6.13e-7"),
            "sharp_first_order_min_relative_error": limit,
            "finite_min_odds_at_error_0.11": bounds("finite", finite, ".99763", ".99765"),
            "finite_relative_error_strictly_greater_than": "0.11",
            "two_original_profiles_suffice_with_free_gains": False,
            "symmetric_terminal_sqrt_contrast": 0, "registered_CQ_odd_contrast_matches": True}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("main_root", type=Path, help="checkout of main at " + MAIN)
    args = parser.parse_args()
    pilot, slots = source(args.main_root.resolve())
    data = [materialize(pilot, pair) for pair in ((100, 100), (128, 128), (100, 128))]
    result = {"pilot": MAIN, "owner": OWNER, "tables_AA_BB_AB": [d[1] for d in data],
              "calibration": solve([d[0] for d in data], slots),
              "physical_valuation_selected": False, "GR_closed": False}
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
