"""Neutral arithmetic register, signed counts and stationary reduction.

Two outputs x² and y². Store the correction to the same-name comparison
sparsely. Exact integer or rational operations, no stochastic sampling.
"""
from collections import defaultdict
from fractions import Fraction as F


M, K = 256, 8192
d = 2*M
L = d*d


def check(ok, label):
    if not ok:
        raise AssertionError(label)


def linear(*terms):
    out = defaultdict(int)
    for factor, table in terms:
        for i, a in table.items():
            out[i] += factor*a
    return {i: a for i, a in out.items() if a}


def h(i, j):
    return linear((d//2, {(i, j): 1}), (d//2, {(j, i): 1}))


def sym(f, g):
    return linear((1, {(i, j): a*b for i, a in f.items() for j, b in g.items()}),
                  (1, {(j, i): a*b for i, a in f.items() for j, b in g.items()}))


def marginal(table):
    out = defaultdict(int)
    for (i, _), n in table.items():
        out[i] += n
    return {i: n for i, n in out.items() if n}


def check_counts(table):
    # table is L*(W-I). Add the identity before splitting the signs.
    diag = {((i, j), (i, j)): L for i in range(M) for j in range(M)}
    w = linear((1, diag), (1, table))
    check(all(w.get((j, i)) == n for (i, j), n in w.items()), "symmetric")
    rows = marginal({key: abs(n) for key, n in w.items()})
    total = sum(rows.values())
    for a, _ in diag:
        spare = K*L-rows.get(a, 0)
        check(spare >= 0 and spare % 2 == 0, "integer diagonal pairs")
        total += 2*(spare//2)
    check(total == K*L*M*M, "all names, before common reversal")
    return F(max(rows.values()), L)


# Each non-anchor is shifted by its own anchor. Each constant uses the trace.
unit = {(i, i): d//M for i in range(M)}
b0, b1, ba = h(0, 0), h(2, 2), h(4, 4)
v0, v1 = linear((1, h(0, 1)), (-1, b0)), linear((1, h(2, 3)), (-1, b1))
u = [
    linear((1, h(4, 5)), (-1, h(4, 6)), (-1, h(4, 7)), (1, ba)),
    *(linear((1, b), (-1, unit)) for b in (b0, b1, ba)),
    linear((1, v0), (-1, h(6, 6)), (2, h(4, 6)), (-1, ba)),
    linear((1, v1), (-1, h(7, 7)), (2, h(4, 7)), (-1, ba)),
]
anchors = (4, 0, 2, 4, 0, 2)
ell = [linear((1, h(a, 8+j)), (-1, h(a, a))) for j, a in enumerate(anchors)]
diff = linear((1, v0), (-1, v1))
A = linear(*[(1, sym(f, g)) for f, g in zip(u, ell)],
           (1, sym(v0, b0)), (1, sym(v1, b1)))
R = linear((1, A), (1, sym(diff, linear((1, b1), (-1, b0), (1, u[0])))),
           (1, sym(u[0], ell[1])))
S = linear((1, R), (1, sym(diff, diff)))


def moments(x, y, errors, readings, roots):
    # Right inverse of the arithmetic map. Only the squared reserve occurs.
    a, b, c = roots
    vx, vy = x*x+errors[4], y*y+errors[5]
    t = [a, a+vx/a, b, b+vy/b, c, c+x+y+errors[0]/c, c+x, c+y]
    t.extend(t[k]+readings[j]/t[k] for j, k in enumerate(anchors))
    rest = M-sum(s*s for s in t)
    check(rest > F(3*M, 4), "strict joint reserve")

    def value(key):
        i, j = key
        if i == j == M-1:
            return rest
        if i < len(t) and j < len(t):
            return t[i]*t[j]
        check(i == j, "only inactive diagonal entries are used")
        return 0
    return value


def potential(which, x, y, err, l):
    f, g = x*x+err[4], y*y+err[5]
    val = sum(a*b for a, b in zip(err, l))+f*(1+err[1])+g*(1+err[2])
    if which != 'A':
        val += (f-g)*(err[2]-err[1]+err[0])+err[0]*l[1]
    if which == 'S':
        val += (f-g)**2
    return val


def solve(which, x, y):
    # C = I or I + e0 e1^t. Its inverse is I or I - e0 e1^t.
    a, b = x*x, y*y
    if which == 'A':
        return [0, -a, -b, 0, -1, -1]
    gap = 2*(a-b) if which == 'S' else 0
    return [2*b-a, -b, -a, 0, -1-gap, -1+gap]


def test_margins():
    check(all(sum(f.values()) == 0 for f in [*u, *ell, v0, v1]), "neutral")
    check(all(sum(f.values()) == d for f in (b0, b1, ba, unit)), "unit")
    check(A != R and R != S and A != S, "different incidence maps")
    target = linear((d, v0), (d, v1))
    for table in (A, R, S):
        check(marginal(table) == target, "only one signed marginal")
    old = sym(diff, linear((1, b1), (1, u[0])))
    check(marginal(old) == linear((d, diff)), "old switch now visible")
    check(any(marginal(old).values()), "nonzero witness")
    maxima = [check_counts(w) for w in (A, R, S)]
    check(K >= 8*max(maxima)*25, "joint gap with eta=1/25")
    print("M, d, L, K:", M, d, L, K, "max abs rows:", *maxima)
    print("sum of absolute old-switch margins:", sum(map(abs, marginal(old).values())))


def test_values():
    for xx, yy in ((0, 0), (1, 0), (0, 1), (-1, 1), (F(1, 2), F(-1, 4))):
        x, y = F(xx), F(yy)
        for label, table in zip('ARS', (A, R, S)):
            for off in (False, True):
                roots = (F(1), F(1), F(1)) if not off else (F(3, 4), F(5, 4), F(7, 8))
                errors = [F(1, 8) if off else 0, *(a*a-1 for a in roots),
                          F(1, 4) if off else 0, -F(1, 8) if off else 0]
                readings = [F(i-2, 4) for i in range(6)] if off else solve(label, x, y)
                r = moments(x, y, errors, readings, roots)

                def apply(form):
                    return sum(n*r(i) for i, n in form.items())/d
                check([apply(f) for f in u] == errors, "all independent errors")
                check([apply(f) for f in ell] == readings, "all signed readings")
                raw = sum(n*r(i)*r(j) for (i, j), n in table.items())/(2*L)
                check(raw == potential(label, x, y, errors, readings), "off-shell identity")
                if not off:
                    signed = sum(n*r(i) for i, n in marginal(table).items())/L
                    check(signed == x*x+y*y, "signed one-line response")
                    extra = (x*x-y*y)**2 if label == 'S' else 0
                    check(raw == signed+extra, "reduced action")
    print("neutral slot values, off-shell identities and exact marginal passed")


def test_elimination():
    # The potential has degree <= 2 per internal slot. Centered differences
    # are exact polynomial derivatives, not physical trials outside the chart.
    def shifted(seq, i, step):
        out = list(seq)
        out[i] += step
        return out
    for label in 'ARS':
        x, y = F(1), F(0)
        zero = [0]*6
        l = solve(label, x, y)

        def val(err, readings):
            return potential(label, x, y, err, readings)
        for i in range(6):
            check(val(shifted(zero, i, 1), l) == val(shifted(zero, i, -1), l), "u equation")
            err = shifted(zero, i, 1)
            g = [(val(err, shifted(l, j, 1))-val(err, shifted(l, j, -1)))/2
                 for j in range(6)]
            if label != 'A':
                g[1] -= g[0]
            check(g == err, "recover each error from signed derivatives")

        # A symmetric fourth-order stencil is exact for this quartic.
        def reduced(t):
            return potential(label, x+t, y, zero, solve(label, x+t, y))
        grad = (reduced(-2)-8*reduced(-1)+8*reduced(1)-reduced(2))/12
        check(grad == (6 if label == 'S' else 2), "independent field derivative")
        print(label, "recovered gradient at (1,0):", grad)


def test_alternating():
    # A periodic DIFFERENCE model only, not the geometric affine-loop system.
    # n^3 identical columns, v_i = h^2 + U_(i+1)-U_i at U=0, dU_i=(-1)^i.
    # First variation of h^2 sum_i weight_i * v_i^2 on all n^4 sites.
    for n in (4, 8, 16, 32):
        h = F(1, n)
        du = [(-1)**i for i in range(n)]
        dv = [du[(i+1) % n]-du[i] for i in range(n)]
        def row(weight):
            return 2*h**4*n**3*sum(w*a for w, a in zip(weight, dv))
        check(row([1]*n) == 0, "homogeneous weight")
        check(row(du) == -4, "bounded alternating weight")
    print("periodic difference control, constant / alternating: 0 / -4")


if __name__ == '__main__':
    test_margins()
    test_values()
    test_elimination()
    test_alternating()
