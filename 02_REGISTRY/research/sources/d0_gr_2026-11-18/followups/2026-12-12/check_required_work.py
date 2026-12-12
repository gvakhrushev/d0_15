#!/usr/bin/env python3
"""Tight oscillation of conditional work under two actual common rotations."""
from fractions import Fraction as F
import json
from check_common_cost import I, ct, check, prior, log, box, entropy, w

check(prior.blob(prior.HERE/'check_common_cost.py') ==
      'd344e5a8a3b2c4c29ac6e11e7d72c400a4fd3a8d', 'changed cost owner')


def rotation(net):
    # All 39 identical slots, including restoration of the port on each slot.
    # The paired SourceI is Z on either Spin, CX swaps are the previous owner.
    a, p = ct.p.sqrt(), ct.p
    word = ['ZZG']*((39+net)//2)+['ZGZ']*((39-net)//2)
    check(len(word) == 39, 'inventory')
    def act(state, seq):
        x, y = state
        for slot in seq:
            for gate in slot:
                x, y = (a*x-p*y, p*x+a*y) if gate == 'G' else (x, -y)
        return x, y
    inverse = [('ZGZ' if slot == 'ZZG' else 'ZZG') for slot in word[::-1]]
    s, c = ct.old.base.sincos(net+1, p)
    for x, y in [(a, p), (-p, a)]:
        z = act((x, y), word)
        target = (c, s) if x.lo > 0 else (-s, c)
        for b in [u-v for u, v in zip(z, target)]+[u-v for u, v in zip(act(z, inverse), (x, y))]:
            check(b.lo <= 0 <= b.hi and b.hi-b.lo < F('1e-60'), 'direct/inverse columns')
    u = s**2
    q = [(1-u)**2, 2*u*(1-u), u**2]
    check(sum(q).lo <= 1 <= sum(q).hi and min(x.lo for x in q)>0, 'full support')
    return q, entropy(w)+2*entropy([u, 1-u])


def dot(a, b):
    return sum(x*y for x, y in zip(a, b))


def zero(x):
    return x.lo <= 0 <= x.hi and x.hi-x.lo < F('1e-56')


def root(p, d, h):
    # Unique b for E_p (d-b)_+ = h.
    order = sorted(range(3), key=lambda i: -d[i].lo)
    for n in range(1, 4):
        active = order[:n]
        b = (sum(p[i]*d[i] for i in active)-h)/sum(p[i] for i in active)
        if min(d[i].lo for i in active) <= b.hi:
            continue
        if any(d[i].hi >= b.lo for i in order[n:]):
            continue
        debit = [v-b if i in active else I(0) for i,v in enumerate(d)]
        check(zero(dot(p, debit)-h), 'GAIN')
        return b, debit
    raise ArithmeticError('no certified active set')


def pair(k, nu):
    p, hp = rotation(1)
    q, hq = rotation(k)
    d = [log(x/y)/nu for x,y in zip(p,q)]
    b, ip = root(p, d, hp)
    neg_a, iq = root(q, [-z for z in d], hq)
    a = -neg_a
    span = b-a
    # The two clipping constructions must be jointly feasible and attain the bound.
    diff = [v+t-s for v,s,t in zip(d,ip,iq)]
    check(zero(diff[0]-a) and zero(diff[-1]-b), 'extrema')
    for val in diff:
        check(zero(val-a) or zero(val-b) or a.hi < val.lo <= val.hi < b.lo, 'clipping')
    for x, y, f in ct.bits:
        j = (x^y)+(f^y)
        cp = 6+ip[j]-log(w[x]*p[j]/(2 if j == 1 else 1))/nu
        cq = 6+iq[j]-log(w[x]*q[j]/(2 if j == 1 else 1))/nu
        check(cp.lo >= 3+x+y+f and cq.lo >= 3+x+y+f and zero(cq-cp-diff[j]),
              'actual code floor and conditional cost')
    gap = dot(p,d)-dot(q,d)-hp-hq
    tv = sum((m-n if m.lo > n.hi else n-m) for m,n in zip(p,q))/2
    check(gap.lo > F('.417') and tv.lo > 0 and (span-gap/tv).lo > 0, 'independent dual bound')
    return dict(bound_at_P=box(b), bound_at_Q=box(a), least_span=box(span),
                compulsory_cross_gap=box(gap), total_variation=box(tv))


def decision(k, q, bias):
    # k=3 is in the SECOND quadrant. Keep signed column products.
    rows = []
    for shift in [0, 1028]:
        s, c = ct.old.base.sincos(k+1+shift, ct.p)
        check((s*c).lo > 0 if k == 1 else (s*c).hi < 0, 'sign')
        rows.append([c**2, c*s, s**2])
        if not shift:
            ds = [-2*s*c, c**2-s**2, 2*s*c]
    r = ct.r
    upper, trial = I(0), I(1)-2*q
    local, event = I(0), I(2*bias)
    for j, n in enumerate((1, 2, 1)):
        x, y = rows[0][j], rows[1][j]
        f, df = x**2, 2*x*ds[j]
        trace = q*f-(1-q)*((1-r)*f+r*y**2)
        upper += n*(trace**2+4*q*(1-q)*r*(1-r)*f*(x-y)**2).sqrt()
        local += n*((2*bias*f+r*df/2)**2+r*(1-r)*df**2/4).sqrt()
        if (k == 1 and j < 2) or (k == 3 and j > 0):
            trial += 2*r*n*(q*f-(1-q)*y**2)
            event += 2*r*n*(-2*bias*f-df/2)
    return upper, trial, local, event


def comparisons():
    answers = {}
    for src, dst, q, bias, gap, slope in [
            (1, 3, F(1, 2), 0, '.00128', '.031'),
            (3, 1, F(12, 25), 1, '.00067', '.040')]:
        a = decision(src, q, bias)
        b = decision(dst, q, bias)
        check((b[1]-a[0]).lo > F(gap), 'future effect')
        check((b[3]-a[2]).lo > F(slope), 'angular limit')
        answers[f'{src}_to_{dst}'] = dict(gap=box(b[1]-a[0]), slope=box(b[3]-a[2]))
    return answers


if __name__ == '__main__':
    print(json.dumps(dict(input='102a868b2819d2cd87a690085e3ab7ab7263279b', n=44,
                          k_P=1, k_Q={str(k):{str(nu):pair(k, nu) for nu in [1,2]}
                                      for k in [3,9,13]}, same_39_slots=True, transport=comparisons(),
                          GR_closed=False, forced_BORN_and_GAIN=False),
                     indent=2, sort_keys=True))
