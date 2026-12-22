#!/usr/bin/env python3
"""Read two legs before the return. Compare with the original signed prices."""
from fractions import Fraction
from functools import lru_cache
from math import isqrt

import numpy as np
from mpmath import mp
from sympy import Matrix as M, Rational as Q, diag

from check_interval import check
from check_price import ORIGIN, clock, issued_base
from delivery import STARTS, WORDS, read, recover_metric, wave_height

ETA = diag(1, -1, -1, -1)


def collect(base, n, sector, stride=1, observed=None):
    """Integer affine composition in (Ск21). Only the last scalar is rounded."""
    m = n**6
    eye = np.eye(4, dtype=object)
    generators = np.array(clock.scene.old.bases, dtype=int).astype(object)
    move = clock.move

    @lru_cache(None)
    def edge(x, i, d):
        y = move(x, i, 2*d)
        z = move(x, i, d)
        k = 16+24*sector+6*i
        omega = sum(v*b for v, b in zip(base(z)[k:k+6], generators))
        adj, det = clock.adjugate4(tuple((2*m*eye-d*omega).flat))
        linear = base(y)[64+sector]*(adj @ (2*m*eye+d*omega))
        den = base(x)[64+sector]*det
        a, b = [np.array(base(t)[i:16:4], dtype=object) for t in (x, y)]
        # h^{-1} times the shift has denominator 2*m*den.
        return y, linear, d*(den*a+linear @ b), den

    def word(x, i, j, s, d):
        y, b, u, c = edge(x, i, d)
        _, _, v, f = edge(y, j, d*s)
        z, den = f*u+b @ v, 2*m*c*f
        if observed is not None and x == ORIGIN and {i, j} == {0, 1}:
            actual = observed[sector, i, d, j, d*s]
            check(all(actual[k, 4]*den*n == actual[4, 4]*z[k] for k in range(4)),
                  "independent decoding against the actual product")
        a = int(z[0]**2-sum(q*q for q in z[1:]))
        return Q(round(Fraction(a*m, int(den)**2)), m)

    if observed is not None:
        check(len(observed) == 16, "two marks, two orders, four sign pairs")
        for s in (-1, 1):
            for d in (-1, 1):
                word(ORIGIN, 1, 0, s, d)
    samples = {}
    for pos in STARTS:
        x = tuple(2*stride*k for k in pos)
        values = {w: word(x, *w) for w in WORDS}
        samples[pos] = values, Q(base(x)[64], m), Q(base(x)[65], m)
    return samples


def price(base, marks, n):
    t = n**12*isqrt(n)
    observed = {}
    diffs = clock.issued_differences(n, base, marks, widths=(n**6, t), delivery=observed)
    scale = Q(n**8, 32*(2*t)**4)
    rows = [tuple(s*int(x)*scale for s, x in zip((-1, 1), row)) for row in diffs]
    check(len(rows) == 74 and all(len(r) == 2 for r in rows), "all signs")
    return rows, observed


def discrepancy(base, n, result, rows):
    centre = base(ORIGIN)
    e = M(4, 4, centre[:16])/n**6
    inv = e.inv()
    frame = inv.T*result["E"]*inv
    coframe = -e.det()*frame*ETA*inv.T
    waves = [3*e.det()*b*n**6/l for b, l in zip(result["wave"], centre[64:66])]
    # Raw order, before reorienting link coordinates. Their target here is zero.
    pred = [*coframe, *([0]*48), *waves, *([0]*8)]
    gaps = [max(abs(x-y) for x in row) for row, y in zip(rows, pred)]
    return max(gaps[:16]+gaps[64:66]), max(gaps[16:64]+gaps[66:])


def flat_record(n, *, spike=False, internal=False):
    def base(x):
        v = [0]*74
        for j in (0, 5, 10, 15, 64, 65):
            v[j] = n**6
        if spike and x == ORIGIN:
            v[64] += n**4
        if internal:
            v[66] = n**6
        return tuple(v)
    return base


def controls(marks):
    check(len(set(STARTS)) == 33 and len(set(WORDS)) == 20, "stencil")
    for n in (64, 256, 1024, 4096):
        spike = flat_record(n, spike=True)
        for stride in (1, isqrt(n)):
            got = read(Q(stride, n), collect(spike, n, 0, stride))
            # The first differences of ell at the centre vanish.
            check(abs(stride**2*got["wave"][0]-4) < Q(5, n*n), "unresolved point")
        a, b = flat_record(n), flat_record(n, internal=True)
        for sector in (0, 1):
            same = collect(a, n, sector)
            check(same == collect(b, n, sector), "both two-leg records unchanged")
            check(recover_metric(same[ORIGIN][0]) == ETA, "flat signs")
        before, after = [price(base, marks, n)[0] for base in (a, b)]
        check(not any(x for pair in before for x in pair), "flat bill")
        check([i for i, pair in enumerate(after) if any(pair)] == [22, 29, 36]
              and after[22] == (Q(n, 4),)*2, "three independent internal rows")
    print("One unresolved scale and one invisible internal vector rejected.")


def quadratic(samples, result, n, defect):
    def at(i, j):
        return wave_height(samples[0, 0, i, j][0])

    # First use heights only. The mixed difference needs one more corner.
    f, w = at(0, 0)
    x, y = at(1, 0), at(0, 1)
    xx = x[0]-2*f+at(-1, 0)[0]
    yy = y[0]-2*f+at(0, -1)[0]
    xy = at(1, 1)[0]-x[0]-y[0]+f
    hessian = n*n*M([[xx, xy], [xy, yy]])
    check(hessian == M([[2*defect, 4], [4, 0]]), "curvature from 18 signed numbers")
    check(2*w == M([x[0]-at(-1, 0)[0], y[0]-at(0, -1)[0]]), "local connection")
    check(hessian == n*n*M.hstack(x[1]-w, y[1]-w), "separate link check")
    bias = Q(8+defect**2, n*n)
    check(result["E"][0, 0] == 2*defect+bias, "exact uncorrected energy")
    check(result["curvature"][1, 2] == -4-Q(defect*2, n*n), "mixed curvature")


def profiles(n):
    for name in ("extra", "line", "circle", "radiation", "transverse"):
        yield name, issued_base(name, n)
    for defect, name in enumerate(("vacuum", "defect")):
        yield name, clock.mixed_wave(n, n//256-1, -n//256, defect, centres=True)
    slopes = (Fraction(1, 5), -Fraction(1, 7))
    for name in ("two", "removed"):
        yield name, clock.material_wave(n, slopes, (0, 0, 0), name == "removed")


def compare():
    mp.dps = 100
    marks = clock.literal_retention()
    controls(marks)
    total = 0
    for n in (1024, 4096, 16384, 65536):
        outside, inside = 0, 0
        for name, base in profiles(n):
            rows, seen = price(base, marks, n)
            total += 148
            results = []
            for sector in (0, 1):
                data = collect(base, n, sector, observed=seen)
                got = read(Q(1, n), data)
                results.append(got)
                a, b = discrepancy(base, n, got, rows)
                outside, inside = max(outside, a), max(inside, b)
                if name in ("vacuum", "defect"):
                    quadratic(data, got, n, int(name == "defect"))
                if name == "circle":
                    check(b*n > Q(3, 10), "measurable internal error")
                if name == "extra":
                    check(abs(got["E"][0, 0]-Q(15, 16))*n*n < 2, "extra branch")
            x, y = results
            if n == 65536:
                print(name, "E_00 by both marks and first wave:",
                      *[f"{float(z):.12g}" for z in
                        (x["E"][0, 0], y["E"][0, 0], x["wave"][0])])
        check(outside*n*n < 10 and inside*n < Q(1, 3), "errors on the tested meshes")
        print(n, "max gaps on 18 and 56 coordinates:", float(outside), float(inside))
    print(total, "signed responses compared with both separate readings.")


if __name__ == "__main__":
    compare()
