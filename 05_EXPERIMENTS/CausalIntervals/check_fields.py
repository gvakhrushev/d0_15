#!/usr/bin/env python3
"""Compare the two field conventions at full integer resolution.

The SHA-256 below is from the sorted counts and signed price produced by
check_gr_execution.py --study --rows at 66386793c6d1aa5543ab3f562102f8082a2c9124.
Use --rows FILE to compare each pair of counts with an independent export.
"""
import argparse
from fractions import Fraction as Q
from functools import lru_cache
from hashlib import sha256
import json
from math import isqrt
from pathlib import Path

from mpmath import mp

from check_delivery import collect
from delivery import read, curve_response
from check_price import ORIGIN, clock, issued_base, need, raw_rows

REFERENCE = "ddd15df424c46366ee7ae9e05691b1c03cf934598cd7a3858467ad4b957d6add"


def control_frame(kind, n):
    """The unrotated pair in the pinned comparison and its empty control."""
    @lru_cache(None)
    def data(point):
        t = 1+mp.mpf(point[0])/(2*n)
        a = mp.root(t, 3)
        c = mp.sqrt(2)/3
        v = mp.log(t)
        if kind == "circle":
            fields = ((c*mp.cos(v), -c*mp.sin(v)), (c*mp.sin(v), c*mp.cos(v)))
        elif kind == "line":
            fields = ((c, 0), (c*v, c))
        elif kind == "no_gradients":
            fields = ((0, 0), (0, 0))
        else:
            raise ValueError(kind)
        row = [0]*74
        row[0] = 1
        row[5] = row[10] = row[15] = a
        for j, (value, velocity) in enumerate(fields):
            row[64+j] = mp.exp(value)
            row[66+4*j] = 4*velocity/t
            for i in (1, 2, 3):
                row[16+24*j+6*i+i-1] = a*(mp.mpf(1)/3+velocity)/(n*t)
        return tuple(int(mp.floor(n**6*x+mp.mpf('0.5'))) for x in row)
    return data


def null_circle(n):
    """Same fields as the plain time circle at t = 1+u, now on a null wave."""
    @lru_cache(None)
    def data(point):
        u, _, x, y = (mp.mpf(i)/(2*n) for i in point)
        t = 1+u
        v, c = mp.log(t), mp.sqrt(2)/3
        p, q = c*mp.cos(v), c*mp.sin(v)
        a = 1/(6*t*t)
        f = a*(x*x+y*y)+2*x*y
        row = [0]*74
        row[0], row[4] = f+mp.mpf('0.5'), f-mp.mpf('0.5')
        row[1] = row[5] = row[10] = row[15] = 1
        gx, gy = 2*(a*x+y)/n, 2*(a*y+x)/n
        for j, (value, velocity) in enumerate(((p, -q/t), (q, p/t))):
            k = 16+24*j
            row[k:k+5] = [-velocity/n, gx, gy, -gx, -gy]
            row[k+13], row[k+15] = velocity/n, -velocity/n
            row[k+20], row[k+22] = velocity/n, -velocity/n
            row[64+j] = mp.exp(value)
            row[66+4*j] = row[67+4*j] = 4*velocity
        return tuple(int(mp.floor(n**6*z+mp.mpf('0.5'))) for z in row)
    return data


def original(marks, kind, n, t, entries):
    base = (issued_base("line", n) if kind == "two_waves" else control_frame(kind, n))
    counts = clock.issued_differences(n, base, marks, widths=(n**6, t), separate=True)
    need(len(counts) == 74, "raw addresses")
    scalar = []
    for j, pair in enumerate(counts):
        need(len(pair) == 2, "both sides")
        for side, (left, right) in zip((-1, 1), pair):
            a, b = int(left), int(right)
            price = -side*Q((a+b)*n**8, 32*(2*t)**4)
            entries.append((kind, n, j, side, a, b, str(price)))
            if j in (64, 65):
                scalar.append(-price)  # the second paper differentiates the action
    return base, (scalar[:2], scalar[2:])


def rotate(u, v):
    return (3*u-4*v)/5, (4*u+3*v)/5


def gap(a, b):
    return max(abs(x-y) for x, y in zip(rotate(*a), b))


def observed_curvature(base, n):
    """Use only two-leg words. Hide the separate field values from this fit."""
    for sector in (0, 1):
        measured = collect(base, n, sector)
        metric = {p: (words, 1, 1) for p, (words, _, _) in measured.items()}
        fit = read(Q(1, n), metric)
        yield (fit["metric"].inv()*fit["Ricci"]).trace()


def triple(base, left, right, null=False):
    # In the null chart v=u/2 along the central timelike geodesic.
    return tuple(base((2*i, i if null else 0, 0, 0))[64:66] for i in (left, 0, right))


def predict(base, n, z, *, control=None):
    null = control is not None
    scalars = list(observed_curvature(base, n))
    exact = Q(0) if null else Q(2, 3)
    need(max(abs(r-exact) for r in scalars)*n*n < 2, "measured Ricci scalar")

    def with_curvature(p, r):
        return curve_response(p, r, (0, 0, 0))

    for left, right in ((-2, 2), (-2, 4)):
        points = triple(base, left, right, null)
        if null:
            need(points == triple(control, left, right), "identical proper-time readings")
        at_one = with_curvature(points, 1)
        need(at_one == with_curvature(reversed(points), 1), "order reversal")
        need(at_one == with_curvature([(3*x, 7*y) for x, y in points], 1), "field units")
        if null:
            need(at_one.dot(at_one) > 4 and not any(x for pair in z for x in pair),
                 "nonzero bending and vanishing raw scalar rows on this sample")
        error = max(abs(x-y) for r in scalars for pair in z
                    for x, y in zip(pair, with_curvature(points, r)))
        limit = Q(4, n*n) if left+right == 0 else Q(2, n)
        need(error < limit, "three observations and independently measured curvature")


def extra(marks, n, t):
    base = issued_base("extra", n)

    def at(i):
        def shifted(p):
            return base((p[0]+2*i, *p[1:]))
        frame = shifted(ORIGIN)
        scale = Q(n**18, frame[5]*frame[10]*frame[15])
        rows = raw_rows(marks, shifted, n, t)
        return frame[64:66], [-scale*x for x in rows[0]], rows[64:66]
    left, mid, right = [at(i) for i in (-2, 0, 2)]
    scales = [v[0] for v in (left, mid, right)]
    for trace in zip(left[1], mid[1], right[1]):
        # Curvature of the field curve is exactly zero, so R drops out.
        z = curve_response(scales, 0, trace)
        need(z == curve_response(reversed(scales), 1, reversed(trace)), "straight path")
        error = max(abs(x*Q(ell, n**6)-y)
                    for row, y, ell in zip(mid[2], z, mid[0]) for x in row)
        need(error*n*n < 13 and all(abs(y+Q(15, 8))*n*n < 13 for y in z),
             "nonconstant trace fixes the longitudinal response")


def log_rows(base, scalar, n):
    return [tuple(x*Q(ell, n**6) for x, ell in zip(pair, base(ORIGIN)[64:66]))
            for pair in zip(*scalar)]


def compare(marks, kind, n, t, data):
    plain, x = data
    moved = issued_base(kind, n)
    y = raw_rows(marks, moved, n, t)[64:66]
    z = log_rows(plain, x, n)
    rotated = log_rows(moved, y, n)
    for side, (u, v) in enumerate(zip(z, rotated)):
        if kind == "circle":
            a, b = ([row[side] for row in pair] for pair in (x, y))
            need(gap(a, b) > Q(1, 10), "raw derivatives transform differently")
        target = 2 if kind == "circle" else 0
        for pair in (u, v):
            need(n*n*abs(sum(w*w for w in pair)-target) < 4, "scalar residual norm")
    error = max(gap(u, v) for u, v in zip(z, rotated))
    need(0 < error*n*n < Q(3, 4), "finite rotation error")
    print(n, kind, "max error in log fields", float(error))
    predict(plain, n, z)
    predict(moved, n, rotated)
    if kind == "circle":
        base = null_circle(n)
        rows = raw_rows(marks, base, n, t)
        need(max(abs(x) for pair in rows[:16] for x in pair)*n*n < 1, "null frame")
        need(max(abs(x) for pair in rows[16:64]+rows[66:] for x in pair)*n < 1,
             "null internal equations")
        predict(base, n, log_rows(base, rows[64:66], n), control=plain)


def controls():
    for wrong in (((1, 1), (2, 1), (1, 1)), ((0, 1), (2, 1), (3, 1)),
                  ((1, 1), (1, 1), (2, 1)), ((1,), (2, 1), (3, 1))):
        try:
            curve_response(wrong, 1, (0, 0, 0))
        except ValueError:
            continue
        raise ArithmeticError("unresolved curve was accepted")


def check_export(path, expected):
    rows = json.loads(path.read_bytes())["rows"]
    values = []
    for r in rows:
        need(all(type(v) is int for v in (r["n"], r["row"], r["side"], *r["site"]))
             and isinstance(r["signed"], str), "integer labels and exact signed fraction")
        j, a, b = r["row"], int(r["count0"]), int(r["count15"])
        kind = "frame" if j < 16 else "link" if j < 64 else "ell" if j < 66 else "y"
        need(tuple(r["site"]) == ORIGIN and r["kind"] == kind, "wrong address")
        need((str(a), str(b), str(a+b)) == (r["count0"], r["count15"], r["count"]),
             "both exact integers and their total")
        values.append((r["case"], r["n"], j, r["side"], a, b, str(Q(r["signed"]))))
    need(sorted(values) == expected, "missing, repeated or different reading")


def run(path):
    controls()
    mp.dps = 100
    marks = clock.literal_retention()
    entries = []
    for n in (256, 1024, 4096):
        t = n**12*isqrt(n)
        for kind in ("line", "circle"):
            compare(marks, kind, n, t, original(marks, kind, n, t, entries))
        extra(marks, n, t)
        if n == 4096:
            for kind in ("two_waves", "no_gradients"):
                original(marks, kind, n, t, entries)
    entries.sort()
    encoded = json.dumps(entries, separators=(",", ":")).encode()
    need(len(entries) == 1184 and sha256(encoded).hexdigest() == REFERENCE,
         "different from the pinned two-sector counts or signed prices")
    if path:
        check_export(path, entries)
    print(len(entries), "signed prices and both sector counts agree with the source.")
    print("Three field readings checked on time and null profiles and a varying trace.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rows", type=Path, help="also check the independent JSON export")
    run(parser.parse_args().rows)
