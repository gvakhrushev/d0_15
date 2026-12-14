#!/usr/bin/env python3
"""RC3 determinant on 64 columns and operational comparison on the same CQ word."""
from fractions import Fraction as F
from itertools import product
import json

import check_three_record as old
from check_paired import I, check, prior

for name, pin in {
    'check_three_record.py': 'a8df801301eb9d6b6e9aa25e48eb5baed0b57cae',
    'three_record_result.json': '3a850e9191aa69be34aa491c0a4059e040850168',
    'check_terminal_gain.py': 'df7d968242ed0d77dd0b4bcffce1a24433df3cce',
}.items():
    check(prior.blob(prior.HERE / name) == pin, 'changed input '+name)

p = (I(5).sqrt()-1)/2
w = (1+p**(3*old.base.N))/2
A = 4*p**3
r = w*A+(1-w)*(1-A)
z = old.base.Z
rank = 2*4  # PORT x Spin. Each leaf has this rank.
bits = list(product((0, 1), repeat=3))


def band(v, lo, hi):
    check(F(lo) < v.lo <= v.hi < F(hi), 'wrong enclosure '+lo+' '+hi)
    return [lo, hi]


def g(k, shift):
    s, c = old.base.sincos(k+1+shift, p)
    check((s*c).lo > 0, 'not on the same oriented arc')
    return (c**2, c*s, s**2)


def det_block(shift, extra):
    # The four dark overlaps are zero, even though all eight masses are positive.
    left, right = g(1, 0), g(1, shift)
    active = A if extra else p**2
    mix = w*active+(1-w)*(1-active)
    cut = []
    for x, y, b in bits:
        j = (x ^ y)+(b ^ y)
        l, u = left[j], right[j]
        mass = (w if not x else 1-w)*((1-mix)*l**2+mix*u**2)
        check(mass.lo > 0, 'excluded leaf')
        amp = w**2*p**13*(p if b == 0 else p*p.sqrt())*(p**3 if y else 1)
        amp = amp*((1-active)*l+active*u)
        cut.append(I(0) if x else amp/mass.sqrt())
    # Order by spectator index, then by leaf. Direct elimination in one repeated block.
    matrix = [[I(1-z if i == j else 0)+z*cut[i]*cut[j] for j in range(8)]
              for i in range(8)]
    out = I(1)
    for i in range(8):
        pivot = matrix[i][i]
        check(pivot.lo > 0, 'positive RC3 pivot')
        out = out*pivot
        for j in range(i+1, 8):
            q = matrix[j][i]/pivot
            for h in range(i+1, 8):
                matrix[j][h] = matrix[j][h]-q*matrix[i][h]
    return out**rank


def full_return(extra):
    a, b = (det_block(s, extra) for s in (0, 1028))
    x = (a-b)/b
    full = I(x.lo/(1+x.lo), x.hi)
    single = old.interval_sign(extra)
    check((full-single).lo > 0 if extra else (full-single).hi < 0, 'lost multiplicity')
    check((full-rank*single).lo <= 0 <= (full-rank*single).hi, 'inconsistent full RC3')
    return full+I('-5.1e-23','5.1e-23')


def finite(k, q):
    # q weights the unshifted word. Both shifts are used also at k=39.
    a, b = g(k, 0), g(k, 1028)
    upper, event, classical = I(0), I(1)-2*q, I(0)
    sums = [I(0), I(0)]
    for x, y, f in bits:
        j = (x ^ y)+(f ^ y)
        m, u = a[j], b[j]
        wx = w if not x else 1-w
        v0, v1 = m**2, (1-r)*m**2+r*u**2
        sums[0] += wx*v0
        sums[1] += wx*v1
        # Signed trace and negative determinant of the actual two-dimensional block.
        t = q*v0-(1-q)*v1
        minus_det = q*(1-q)*r*(1-r)*v0*(m-u)**2
        upper += wx*(t**2+4*minus_det).sqrt()
        check(t.hi < 0 or t.lo > 0, 'classical sign')
        classical += wx*(t if t.lo > 0 else -t)
        if x != f:
            check(j == 1, 'record equality')
            event += 2*wx*r*(q*v0-(1-q)*u**2)
    for mass in sums:
        check(mass.lo <= 1 <= mass.hi, 'CQ mass')
    check(upper.lo > event.hi and upper.lo > classical.hi, 'upper bound')
    return upper, event, classical


def local(k, c):
    s, t = old.base.sincos(k+1, p)
    u, d = s**2, 2*s*t
    upper = I(0)
    for n, f, df in ((1, (1-u)**2, -2*(1-u)*d), (2, u*(1-u), (1-2*u)*d),
                     (1, u**2, 2*u*d)):
        upper += n*((2*c*f+r*df/2)**2+r*(1-r)*df**2/4).sqrt()
    event = 2*c+2*r*((2*u-1)*d-4*c*u*(1-u))
    return upper, event


def main():
    good, bad = full_return(True), full_return(False)
    check(good.lo*F('.39')-10*F('1e-68') > F('1.42e-13'), 'wedge')
    result = dict(input='57322c1cc6b7be3f4d0bcad678543b05d4057f57',
                  full_rank=8*rank, one_column_rejected=True,
                  spectral_F=band(good, '3.66310e-13', '3.66312e-13'),
                  spectral_F_without_turn=band(bad, '-7.63560e-14', '-7.63556e-14'),
                  wedge_gt='1.42e-13', GR_closed=False)
    for src, dest, q, c, gap, slope, cls in [
            (39, 1, F(1, 2), 0, '.00719', '.255', '.0089'),
            (1, 39, F(2, 5), 4, '.00024', '.020', '.00028')]:
        a, b = finite(src, q), finite(dest, q)
        da, db = local(src, c), local(dest, c)
        check((b[1]-a[0]).lo > F(gap), 'fixed-event gap')
        check((db[1]-da[0]).lo > F(slope), 'linear gap')
        check((b[2]-a[2]).lo > F(cls), 'classical comparison')
        result[f'{src}_to_{dest}'] = dict(zero_weight=str(q), event_advantage_gt=gap,
                                          classical_gap_gt=cls, local_bias=c,
                                          local_event_advantage_slope_gt=slope)
    print(json.dumps(result, sort_keys=True, indent=2))


if __name__ == '__main__':
    main()
