#!/usr/bin/env python3
"""Minimal common nonnegative charges at the single, joint three-bit router."""
from fractions import Fraction as F
from math import ceil, floor
import json

import check_controller_transport as ct
from check_paired import I, check, prior

check(prior.blob(prior.HERE/'check_controller_transport.py') ==
      '28c8374dc48179b63417be7d545bcd0c419b6d77', 'changed CQ input')
bits = ct.bits
base = [3+sum(w) for w in bits]
heavy = [i for i, (x, y, b) in enumerate(bits) if x != y and y != b]
check(heavy == [2, 5], 'heavy paths')
w = [ct.w, 1-ct.w]


def reduced_ln(x):
    t = (x-1)/(x+1)
    check(t.lo >= 0 and t.hi <= F(1, 3)+F('1e-70'), 'ln reduction')
    term = t
    ans = I(0)
    for i in range(64):
        ans += 2*term/(2*i+1)
        term *= t*t
    return ans+I(0, 2*term.hi/(129*(1-t.hi*t.hi)))


ln2 = reduced_ln(I(2))


def ln_point(x):
    check(x > 0, 'positive log')
    k = 0
    while x < 1:
        x *= 2
        k -= 1
    while x >= 2:
        x /= 2
        k += 1
    return reduced_ln(I(x))+k*ln2


def ln(x):
    return I(ln_point(x.lo).lo, ln_point(x.hi).hi)


ell = ln(1+ct.p)


def log(x):
    return ln(x if isinstance(x, I) else I(x))/ell


def entropy(p):
    return -sum(u*log(u) for u in p)


def inputs(k, offset):
    left, right = ct.g(k, 0), ct.g(k, offset)
    m = []
    for x, y, b in bits:
        j = (x ^ y)+(y ^ b)
        m.append(w[x]*((1-ct.r)*left[j]**2+ct.r*right[j]**2))
    check(sum(m).lo <= 1 <= sum(m).hi and min(z.lo for z in m) > 0, 'support')
    logs = [log(z) for z in m]
    return m, logs, -sum(z*l for z, l in zip(m, logs))


def pressure(c, row, alpha):
    m, _, h = row
    return sum(z*t for z, t in zip(m, c))-(1+alpha)*h


def certify(c, rows, alpha, real):
    for h, row in enumerate(rows):
        m, logs, ent = row
        t = pressure(c, row, alpha)
        info = [ci+alpha*l-t for ci, l in zip(c, logs)]
        for i, g in enumerate(info):
            check(c[i].lo >= base[i], 'below code')
            if real and h == len(rows)-1 and i not in heavy:
                # Zero exactly by algebra; enclosure must include it.
                check(g.lo <= 0 <= g.hi, 'active charge')
            else:
                check(g.lo > 0, 'negative individual Info')
        mean = sum(z*g for z, g in zip(m, info))-ent
        check(mean.lo <= 0 <= mean.hi, 'GAIN')
        check(min((base[i]+alpha*logs[i]-pressure(list(map(I, base)), row, alpha)).hi
                  for i in range(8)) < 0, 'base-only negative control')


def least_real(rows, alpha):
    m, logs, h = rows[-1]
    t = (sum(m[i]*(base[i]+alpha*logs[i]) for i in heavy)-h)/sum(m[i] for i in heavy)
    c = [I(b) if i in heavy else t-alpha*logs[i] for i, b in enumerate(base)]
    check(all(c[i].lo > base[i] for i in range(8) if i not in heavy), 'wrong active set')
    certify(c, rows, alpha, True)
    return c


def least_integer(rows, alpha):
    c = base[:]
    for _ in range(100):
        next_c = base[:]
        for row in rows:
            t = pressure(c, row, alpha)
            for i, l in enumerate(row[1]):
                gap = t-alpha*l
                check(ceil(gap.lo) == ceil(gap.hi), 'undecided rounding')
                next_c[i] = max(next_c[i], ceil(gap.hi))
        if c == next_c:
            ans = list(map(I, c))
            certify(ans, rows, alpha, False)
            return ans
        check(all(a <= b for a, b in zip(c, next_c)), 'decreasing lower bound')
        c = next_c
    raise ArithmeticError('no fixed point')


def box(x, digits=7):
    k = 10**digits
    lo, hi = floor(k*x.lo), ceil(k*x.hi)
    check(hi-lo <= 2, 'wide interval')
    def fmt(a):
        return ('-' if a < 0 else '')+str(abs(a)//k)+'.'+str(abs(a)%k).zfill(digits)
    return [fmt(lo), fmt(hi)]


def limits():
    umin, vmax = F('.9625'), F('.0375')
    b = umin**2
    hw = entropy([I('.47'), I('.53')])
    hmax = entropy([I('.5')]*2)+2*entropy([I(vmax), I(umin)])
    check(hw.lo > F('1.43') and log(2).hi < F('1.441') and hmax.hi < F('2.106'),
          'entropy bounds')
    for j, ceiling in [(0, 6), (1, 5)]:
        cmin = F('4.47')-F('2.106')/b+(log(b/(F('.53')*vmax**(2-j))).lo-F('1.441'))/2
        check(cmin > ceiling, 'inactive code floor')
    check(-F('.53')+F('1.43')+min(0, log('.47').lo+F('1.43')) > F('.75'),
          'heavy Info')
    width = log(F(5, 3)/umin)
    check(width.hi < F('1.15') and log(umin/vmax).lo > F('6.7'), 'odds')
    check(umin*F('1.43')-width.hi > F('.22') and 1/(b*ell.lo) < F('2.25'), 'sign')
    check((1-b)/b < F('.08') and 1/b < F('1.08'), 'integer slack')
    check(umin*F('1.43')-F('1.08') > F('.29'), 'integer central margin')
    check(1/(F('.75')*umin*ell.lo) < 3, 'log derivative')
    check(F('2.106')/b < F('2.28'), 'normalized entropy')


def six_names():
    # X=0: 000 (j=0) and 010 (j=2). Eliminate a common action.
    step = 1160
    u = ct.g(1, 0)[2]
    v = 1-u
    t, factor, value = [], [], []
    for i in range(6):
        U = ct.g(1, step*i)[2]
        q = I(1) if i == 0 else (1-U)/v
        check(q.lo > F('.75') and q.hi <= 1, 'outside signal window')
        a = (1-ct.r)+ct.r*q**2
        b = (1-ct.r)*u**2+ct.r*U**2
        t.append(q)
        factor.append(a*b)
        value.append(a*b*log(a/b))
    coeff = []
    for i in range(6):
        y = I(1)
        for j in range(6):
            if i < j:
                y /= t[i]-t[j]
            elif i > j:
                y = -y/(t[j]-t[i])
        coeff.append(y)
    for d in range(5):
        z = sum(c*q**d for c, q in zip(coeff, t))
        check(z.lo <= 0 <= z.hi, 'quartic annihilator')
    z = sum(c*b for c, b in zip(coeff, value))
    den = sum((c if c.lo > 0 else -c)*ab for c, ab in zip(coeff, factor))
    return dict(integer_step=step, divided_difference=box(z, 9),
                action_difference_error_per_alpha=box(-z/den, 15))


def main():
    limits()
    data = [inputs(1, 0), inputs(1, 1028), inputs(39, 0), inputs(39, 1028)]
    results = {}
    for nu in (1, 2):
        a = F(1, nu)
        for n in (2, 3, 4):
            rows = data[:n]
            for kind, solve in [('real', least_real), ('integer', least_integer)]:
                c = solve(rows, a)
                ts = [pressure(c, row, a) for row in rows]
                ss = [t+a*row[2] for t, row in zip(ts, rows)]
                df = ss[1]-ss[0]
                check(df.hi < 0 if nu == 1 and n >= 3 else df.lo > 0, 'mean orientation')
                dt = ts[1]-ts[0]
                check(dt.hi < 0 if (nu, n, kind) == (1, 4, 'integer') else dt.lo > 0,
                      'pressure orientation')
                result = dict(delta_F_mean=box(df), delta_F_pressure=box(dt),
                              cost=[int(ci.lo) for ci in c] if kind == 'integer'
                              else [box(ci) for ci in c])
                if n >= 3:
                    result.update(delta_K_mean=box(ss[2]-ss[0]), delta_K_pressure=box(ts[2]-ts[0]))
                results[f'nu{nu}_{n}_{kind}'] = result
    print(json.dumps(dict(input='84ae7a98122b41b2945ed9cd00005d95e608600a',
                          names=['1/00','1/11','39/00','39/11'], rows='prefix of names',
                          leaves=[''.join(map(str, w)) for w in bits], results=results,
                          terminal_test=six_names(), mandatory_pricing=False, GR_closed=False), indent=2, sort_keys=True))


if __name__ == '__main__':
    main()
