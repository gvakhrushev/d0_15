#!/usr/bin/env python3
"""Independent arithmetic review for D0 #474. Python >= 3.9, standard library.

Compute the signed responses from (Ск21-23,35), with both directions and
all four bases of each *unoriented cell*. No assembly status or supplied
source values enter the calculation. Compare the capacity at two threshold
resolutions. An optional --compare switch checks the 148 integers against
the PR only after the independent calculation. The full clock is not built.
"""
from argparse import ArgumentParser
from csv import writer
from fractions import Fraction as Q
from functools import lru_cache
from itertools import combinations, product
from math import gcd, isqrt
from pathlib import Path
import subprocess
import sys

SHA = 'e2d2f3ed6a44541d5c70debd2e624999b973cd02'
SRC = '02_REGISTRY/research/sources/d0_gr_2026-11-18/followups/2026-12-18'
AX = range(4)
GEN = list(combinations(AX, 2))
ETA = (1, -1, -1, -1)
ORIGIN = (0, 0, 0, 0)


def check(flag, message):
    if not flag:
        raise ArithmeticError(message)


def dot(x, y):
    return sum(a*b for a, b in zip(x, y))


def mul(a, b):
    cols = list(zip(*b))
    return tuple(tuple(dot(row, col) for col in cols) for row in a)


def minor3(a, i, j):
    (p, q, r), (s, t, u), (v, w, z) = (
        row[:j]+row[j+1:] for k, row in enumerate(a) if k != i)
    return p*(t*z-u*w) - q*(s*z-u*v) + r*(s*w-t*v)


@lru_cache(4096)
def adj(a):
    return tuple(tuple((-1)**(i+j)*minor3(a, j, i) for j in AX) for i in AX)


def det(a):
    return sum(a[0][j]*adj(a)[j][0] for j in AX)


def reduce_homogeneous(mat):
    g = gcd(*(v for row in mat for v in row))
    check(mat[4][4] > 0, 'nonpositive denominator')
    return tuple(tuple(e//g for e in row) for row in mat)


@lru_cache(8192)
def cayley(k, m):
    # R = 4 M (2 M I - K_num)^(-1) - I. Check metric preservation.
    a = [[2*m*(i == j) for j in AX] for i in AX]
    for v, (i, j) in zip(k, GEN):
        a[i][j] -= ETA[i]*v
        a[j][i] += ETA[j]*v
    a = tuple(map(tuple, a))
    d = det(a)
    r = tuple(tuple(4*m*t-d*(i == j) for j, t in enumerate(row))
              for i, row in enumerate(adj(a)))
    check(all(sum(ETA[k]*r[k][i]*r[k][j] for k in AX) == (i == j)*d*d*ETA[i]
              for i in AX for j in AX), 'Lorentz test failed')
    return r, d


@lru_cache(8192)
def edge(n, k, p, q, ell, ell2):
    m = n**6
    r, den = cayley(k, m)
    b = tuple(tuple(ell2*z for z in row) for row in r)
    den *= ell
    mat = tuple(tuple(2*n*m*x for x in row) + (den*p[i]+dot(row, q),)
                for i, row in enumerate(b)) + ((0, 0, 0, 0, 2*n*m*den),)
    return reduce_homogeneous(mat)


@lru_cache(8192)
def inverse_affine(a):
    # Use the inverse of the full homogeneous affine matrix.
    b = tuple(row[:4] for row in a[:4])
    v = tuple(row[4] for row in a[:4])
    mat = tuple(tuple(x*a[4][4] for x in row)+(-dot(row, v),)
                for row in adj(b)) + ((0, 0, 0, 0, det(b)),)
    inverse = reduce_homogeneous(mat)
    check(reduce_homogeneous(mul(inverse, a)) ==
          tuple(tuple(int(i == j) for i in range(5)) for j in range(5)), 'inverse')
    return inverse


@lru_cache(24000)
def compose(a, b):
    return reduce_homogeneous(mul(a, b))


@lru_cache(48000)
def corner(loop, frame, y, r, t, n, scales):
    # One orientation at one corner. No differentiation of rounded data.
    m = n**6
    co = adj(frame)
    denom = det(frame)*loop[4][4]
    check(denom > 0, 'bad frame')
    sums = [0]*len(scales)
    for i, j, sign in ((r, t, 1), (t, r, -1)):
        z = tuple(ETA[k]*co[j][k]*m for k in AX) + (dot(co[j], y),)
        for k in AX:
            numerator = dot(loop[k], z)
            check(abs(numerator) < 8*denom, 'threshold window')
            if co[i][k]:
                for u, T in enumerate(scales):
                    # Floor(T*x+1/2), including negative x.
                    value = (2*T*numerator+denom)//(2*denom)
                    sums[u] += sign*co[i][k]*value
    return tuple(sums)


def step(x, r, s):
    return tuple(z+s*(k == r) for k, z in enumerate(x))


def squares():
    # Each of the 24 unit squares incident to the tested node, traversed
    # from its lower corner along the two positive coordinate directions.
    for r, t in GEN:
        for i, j in product((0, -1), repeat=2):
            a = step(step(ORIGIN, r, i), t, j)
            b, d = step(a, r, 1), step(a, t, 1)
            yield r, t, (a, b, step(b, t, 1), d)


CELLS = list(squares())


def background(n, X, Y, defect):
    """X,Y are odd transverse half-grid indices. f=4xy+defect*x^2/4."""
    m = n**6
    check(n % 4 == 0 and X % 2 and Y % 2, 'mesh')
    @lru_cache(None)
    def raw(w):
        i, j = X+w[2], Y+w[3]
        z = [0]*74
        fM = n**4*(16*i*j+defect*i*i)//16
        z[0], z[4] = m//2+fM, -m//2+fM
        for a in (1, 5, 10, 15, 64, 65):
            z[a] = m
        dx = n**4*(8*j+defect*i)//4
        dy = 2*n**4*i
        for a in (16, 40):
            z[a+1:a+5] = dx, dy, -dx, -dy
        return tuple(z)
    return raw


def independent(n, raw, scales):
    m = n**6
    @lru_cache(None)
    def site(x, k, s):
        a = list(raw(tuple(2*i for i in x)))
        if x == ORIGIN and k >= 0:
            a[k] += s
        return (tuple(tuple(a[4*j:4*j+4]) for j in AX), a[64:66],
                (tuple(a[66:70]), tuple(a[70:74])))
    @lru_cache(None)
    def arrow(x, j, sector, k, s):
        dest = step(x, j, 1)
        e, ell, _ = site(x, k, s)
        d, ell2, _ = site(dest, k, s)
        i = 16 + 24*sector + 6*j
        v = list(raw(step(tuple(2*z for z in x), j, 1))[i:i+6])
        if x == ORIGIN and i <= k < i+6:
            v[k-i] += s
        return edge(n, tuple(v), tuple(row[j] for row in e),
                    tuple(row[j] for row in d), ell[sector], ell2[sector])
    def action(k, s):
        vals = [0]*len(scales)
        for r, t, corners in CELLS:
            a, b, _, d = corners
            if 16 <= k < 64:
                j = ((k-16)//6) % 4
                if (ORIGIN, j) not in ((a, r), (b, t), (d, r), (a, t)):
                    continue
            for sec in range(2):
                if k >= 16 and (k in range(16, 64) and (k-16)//24 != sec or
                                k in (64, 65) and k-64 != sec or
                                k >= 66 and (k-66)//4 != sec):
                    continue
                path = (arrow(a, r, sec, k, s), arrow(b, t, sec, k, s),
                        inverse_affine(arrow(d, r, sec, k, s)),
                        inverse_affine(arrow(a, t, sec, k, s)))
                for x in corners:
                    left = compose(path[0], path[1])
                    right = compose(path[2], path[3])
                    loop = compose(left, right)
                    e, _, y = site(x, k, s)
                    # In positive cyclic order the oriented bivector is +r^t
                    # at each corner. The reverse has minus that bivector.
                    for orient, mat in ((1, loop), (-1, inverse_affine(loop))):
                        values = corner(mat, e, y[sec], r, t, n, scales)
                        for p, val in enumerate(values):
                            vals[p] += orient*val
                    path = path[1:] + path[:1]
        return vals
    signed = [[] for _ in scales]
    for k in range(74):
        mids, lo, hi = (action(k, side) for side in (0, -1, 1))
        for i, T in enumerate(scales):
            # W=h^2/(32 M^3 T) * integer. Densities are W-differences
            # divided by h^4 and by the signed step. Price has opposite sign.
            factor = Q(n*n, 32*m*m*T)
            signed[i].append(((mids[i]-lo[i])*factor, (hi[i]-mids[i])*factor))
    return signed


def verify_against_pr(pr, n, raw, T, rows):
    changes = pr.issued_differences(n, raw, pr.literal_markers, widths=(n**6, T))
    for k in range(74):
        for pos, sign in enumerate((-1, 1)):
            w = Q(sign*int(changes[k][pos])*n**8, 32*(2*T)**4)
            check(w == rows[k][pos], ('PR mismatch', n, T, k, sign, w, rows[k][pos]))


def summarize(n, T, rows, defect, node):
    # Common factors (two passes, spatial factor, q and D_2) cancel.
    # Recompute the absolute capacity by its original two counts.
    N = (n//16)**4
    G = 192*3*(16*T)**3*N
    unit = Q(32*(2*T)**4, n**8)
    cap = 16*G/unit
    check(cap == Q(73728*N*n**8, T), 'capacity identity')
    bad, peak, error = [], Q(0), Q(0)
    for k, values in enumerate(rows):
        target = {1: Q(-defect, 2), 5: Q(defect, 2)}.get(k, Q(0))
        for s, v in zip((-1, 1), values):
            delta = abs(v)*unit
            check(delta.denominator == 1, 'noninteger count')
            if delta > 16*G:
                bad.append((k, s))
            peak = max(peak, abs(v))
            error = max(error, abs(v-target))
    expected = [(k, s) for k in (1, 5) for s in (-1, 1)] if defect and T > n**12 else []
    check(bad == expected, ('verdict', n, T, node, bad, expected))
    return cap, bad, peak, error


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--compare', type=Path, help='clean checkout at the head of PR 474')
    parser.add_argument('--csv', type=Path)
    parser.add_argument('--window', type=int, help='all transverse positions at this n')
    args = parser.parse_args()
    pr = None
    if args.compare:
        path = args.compare.resolve()
        check(subprocess.check_output(['git', '-C', str(path), 'rev-parse', 'HEAD'],
                                      text=True).strip() == SHA, 'wrong SHA')
        subprocess.run(['git', '-C', str(path), 'diff', '--quiet', 'HEAD', '--', SRC], check=True)
        sys.path.insert(0, str(path/SRC))
        import check_gr_execution as pr
        pr.literal_markers = pr.literal_retention()
    out = args.csv.open('w', newline='') if args.csv else None
    if out:
        table = writer(out)
        table.writerow(('n', '2nx', '2ny', 'defect', 'T/M^2', 'coordinate', 'step_sign',
                        'W_density', 'price_density', 'capacity', 'passes'))
    if args.window:
        n = args.window
        check(n >= 64 and isqrt(n)**2 == n and n % 32 == 0, 'invalid grid')
        odd = range(1-n//16, n//16, 2)
        cases = [(n, i, j, 1) for i in odd for j in odd]
    else:
        cases = [(n, 1, -3, 1) for n in (64, 256, 1024, 4096)]
        cases += [(1024, -1, 1, 0), (4096, -65, 119, 0)]
    summary = {}
    for n, X, Y, defect in cases:
        scales = (n**12, n**12*isqrt(n))
        pair = independent(n, background(n, X, Y, defect), scales)
        for T, rows in zip(scales, pair):
            if pr:
                verify_against_pr(pr, n, background(n, X, Y, defect), T, rows)
            cap, bad, peak, error = summarize(n, T, rows, defect, (X, Y))
            if out:
                for k, row in enumerate(rows):
                    for sign, v in zip((-1, 1), row):
                        table.writerow((n, X, Y, defect, T//n**12, k, sign, v, -v, cap, int(abs(v)<=cap)))
            key = n, defect, T//n**12
            r = summary.setdefault(key, [0, 0, Q(0), Q(0), cap, bad])
            r[0] += 1
            r[1] += sum(int(v != 0) for row in rows for v in row)
            r[2] = max(r[2], peak)
            r[3] = max(r[3], error)
    if out:
        out.close()
    for (n, d, fac), (count, active, peak, error, cap, bad) in summary.items():
        print(f'n={n} trace_defect={d}/2 T/M^2={fac} positions={count} cap={cap} '
              f'peak={peak} maxerr={float(error):.5g} nonzero={active}/{148*count} '
              f'failed_per_position={bad}')
    print('Compared to PR integers' if pr else 'Independent calculation only',
          len(cases)*2*148, 'signed densities')


if __name__ == '__main__':
    main()
