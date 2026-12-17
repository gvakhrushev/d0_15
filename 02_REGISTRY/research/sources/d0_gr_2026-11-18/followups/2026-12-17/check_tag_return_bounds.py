"""Registered forward and return controls at finite resolution.
Direct projections, ensemble propagation and the reverse description of
the same raw records. Seeded real and complex test cases, no selection.
"""
from math import fsum, sqrt

import numpy as np

from check_tag_coverage import adj, close, frame, gram, mat, need, norm2, pro, tr, z


def rot(d, i, j, angle):
    u = np.eye(d)
    c, s = np.cos(angle), np.sin(angle)
    u[i, i] = u[j, j] = c
    u[i, j], u[j, i] = -s, s
    return u


def fee(x, z0):
    return -np.log1p(-z0*x)


def loss(cuts, ops, z0):
    vals = []
    for p, u, q in zip(cuts, ops, cuts[1:]):
        vals.extend(np.linalg.eigvalsh(gram(mat(np.eye(len(q))-q, u, p))))
    return fsum(vals), fsum(fee(np.array(vals), z0))


def go(rho, ops, projectors):
    for u, q in zip(ops, projectors):
        a = mat(u, rho, adj(u))
        h = np.eye(len(q))-q
        rho = mat(q, a, q)+mat(h, a, h)
    return rho


def leg(ops, pp, old, c):
    # Keep the two routes separate.  The squared norms of the paths
    # are summed, never their amplitudes.
    effect = go(c, [adj(u) for u in ops[:0:-1]], pp[::-1])
    measured = mat(adj(old), adj(ops[0]), effect, ops[0], old)
    main = old
    for u, p in zip(ops, pp+[c]):
        main = mat(p, u, main)
    return measured, main


def observe(ops, pp, mm, old, c):
    d, r = old.shape
    full = np.eye(d)
    # These calls follow the actual chronology, with no control from
    # the answers being read.  Start at every address, not just in H.
    backward = [adj(u) for u in ops[::-1]]
    q = pro(old)
    joint = np.zeros((r, d))
    first = np.zeros(d)
    for i in range(d):
        rho = np.diag(full[i])
        at_c = go(rho, ops[:-1], pp)
        eq = mat(c, ops[-1], at_c, adj(ops[-1]), c)
        first[i] = tr(eq)
        at_end = go(eq, backward, mm[::-1]+[q])
        joint[:, i] = np.diag(at_end).real[:r]
    close(first.sum(), tr(c), "all refined addresses are used")
    return first[:r], joint.sum(axis=1), joint[:, :r]


def test(ops, pp, mm, old, c, z0):
    d, r = old.shape
    i = np.eye(d)
    const = d-r+tr(c)
    gates = [i]+ops+[adj(u) for u in ops[::-1]]+[i, i]
    cuts = [i, pro(old)]+pp+[c]+mm[::-1]+[pro(old), i*0, i]
    count, total = loss(cuts, gates, z0)
    x, y, ret = observe(ops, pp, mm, old, c)
    s1, a = leg(ops, pp, old, c)
    s2, b = leg(ops, mm, old, c)
    close(x, np.diag(s1), "forward old report")
    close(y, np.diag(s2), "reverse old report without a second run")
    av = (x+y)*.5
    # Roundoff only for tiny negative diagonal probabilities.
    same = np.sqrt(np.maximum(0, np.diag(ret)))
    wrong = fsum(ret[k, j] for j in range(r) for k in range(r) if k != j)
    delta = count-const-2*r+x.sum()+y.sum()
    gap = 2*(av-same).sum()
    tiny = 3.e-10
    need(min(delta, gap, wrong) >= -tiny, "observable defects")
    u = tr(s1)+tr(s2)-norm2(a)-norm2(b)
    need(-tiny < u <= delta+tiny, "path mass")
    m = mat(adj(b), a)
    v = np.abs(np.diag(m))
    actual = 2*(av-v).sum()
    need(gap-tiny <= actual <= 2*gap+4*u+tiny, "main paths from marginal records")
    need(norm2(x-y) <= 4*gap+tiny, "two first moments")
    factor = (sqrt(max(0., wrong))+sqrt(max(0., 2*gap+4*delta)))**2
    for a0 in (s1, s2):
        need(norm2(a0-np.diag(np.diag(a0))) <= factor+tiny, "joint coherence bound")
    cross = norm2(s1-np.diag(x))+norm2(s2-np.diag(y))
    baseline = const*fee(1., z0)
    one = (total-baseline-fsum(fee(1-x, z0))-fsum(fee(1-y, z0)))/z0
    need((1-z0)*delta+z0*cross/2-tiny <= one <=
         delta/(1-z0)+z0*cross/(2*(1-z0)**2)+tiny, "whole measured price")
    reference = baseline+2*fsum(fee(1-same, z0))
    err = (total-reference)/z0
    low = (1-z0)*delta-gap/(1-z0)
    high = delta/(1-z0)+z0*(factor+gap)/(1-z0)**2-gap
    need(low-tiny <= err <= high+tiny, "whole return price")
    return np.array([total/z0, reference/z0, delta, wrong, gap, low, high])


def arbitrary():
    n = 0
    for complex_data in (False, True):
        for d, r in ((4, 2), (7, 3)):
            old = np.eye(d)[:, :r]
            for length in (2, 6, 30):
                for rank in range(d+1):
                    gates = [frame(d, complex_data) for _ in range(length)]
                    c = pro(frame(d, complex_data)[:, :d-r])
                    p = [pro(frame(d, complex_data)[:, :(rank+3*k) % (d+1)])
                         for k in range(length-1)]
                    q = [pro(frame(d, complex_data)[:, :(d-rank+2*k) % (d+1)])
                         for k in range(length-1)]
                    for z0 in (z, .26, .67):
                        test(gates, p, q, old, c, z0)
                        n += 1
    print(n, "full-price comparisons for real and complex devices up to 30 steps per leg")


def param(t, cut_only=False):
    d = 6
    eye = np.eye(d)
    old = eye[:, :2]
    h = pro(old)
    c = pro(eye[:, (0, 1, 4)])
    u = mat(rot(d, 0, 2, .49), rot(d, 1, 3, .87))
    v = rot(d, 0, 1, -.75*t)
    ops = [eye, eye, mat(u, v) if not cut_only else u]
    p = [h, pro(mat(rot(d, 0, 2, .54*t), old))]
    q = [pro(mat(rot(d, 0, 4, -.32*t), old)),
         pro(mat(rot(d, 1, 3, -.26*t), old))]
    return test(ops, p, q, old, c, z)


def response():
    for cut_only in (False, True):
        at = param(0., cut_only)
        close(at[:1], at[1:2], "selected centre")
        close(at[2:5], np.zeros(3), "three zero defects")
        slopes, errors = [], []
        for h in (.04, .02, .01, .005):
            a = param(h, cut_only)
            b = param(-h, cut_only)
            full, reduced = (a[:2]-b[:2])/(2*h)
            bound = max(a[6]-b[5], b[6]-a[5])/(2*h)
            need(abs(full-reduced) <= bound+1.e-9, "two-sided secant bound")
            errors.append(abs(full-reduced))
            slopes.append(full)
        need(errors[-1] < errors[0]*.02 and abs(slopes[-1]) > .1, "actual first derivative")
        print("only independent cuts" if cut_only else "gates and both cuts",
              "slope /z", f"{slopes[-1]:.8g}", "return secant errors /z",
              *(f"{e:.8g}" for e in errors))


def sharpness():
    # A chain which changes the incoming and returning old directions
    # at opposite equal angles keeps both first moments nearly equal.
    # Here all probability is returned through just one old coordinate.
    d = 4
    i = np.eye(d)
    r = i[:, :1]
    c = pro(i[:, :2])
    for angle in (0., .025, .2, .5):
        a = pro(mat(rot(d, 0, 1, angle), r))
        b = pro(mat(rot(d, 0, 1, -angle), r))
        data = test([i]*2, [a], [b], r, c, z)
        need(abs(data[3]) < 1.e-13, "no foreign name")
        if angle > 0:
            need(data[4] > 0 and data[0] < data[1], "signed shortfall is possible")
    # A channel can fail every request. No division by the success rate.
    test([i]*2, [c], [c], r, i-c, .4)
    print("tested a negative signed gap and zero successful returns")


if __name__ == "__main__":
    arbitrary()
    response()
    sharpness()
    print("PASS two-sided estimates and all endpoint probes")
