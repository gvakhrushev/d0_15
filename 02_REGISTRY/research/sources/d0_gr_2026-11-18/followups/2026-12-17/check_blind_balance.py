"""LB206–214. Exact checks on actual control inputs and on a multiaffine circuit.
The circuit is a nontrivial substitution test, not the complete field word.
The latter's arithmetic and physical tests have their own owners.
"""
from fractions import Fraction as F
from itertools import product

from check_blind_comparison import K, P, X, ZERO, benchmark, need


def original_detector():
    table, f, g, alpha = benchmark()
    contrast = [(sum(t*s**i*u**j for t, (s, u) in zip(table, X)) / 4)
                for i, j in [(0, 0), (1, 0), (0, 1), (1, 1)]]
    p0, a, b, cross = contrast
    need(contrast == [P**2, 4*P**6*alpha*f, 4*P**6*alpha*g, ZERO], "LB206")
    need(b/a == g/f and a.sign() > 0 and b.sign() < 0, "physical orientation")
    for r in (F(-1, 7), F(2, 7)):
        x, y = F(1, 9), F(-1, 5)
        law = [(1+s*x+t*y+s*t*r)/4 for s, t in X]
        need(min(law) > 0 and sum(law) == 1, "correlated answers")
        need(sum(w*t for w, t in zip(law, table)) == p0+a*x+b*y, "no joint row")
    # A second copy of matter violates a control contrast even after a common gain.
    need(a*(2*b)-a*b != ZERO, "hostile duplicate")
    w = 22*P**30*(7+6*P+P**2)
    need((K(F(499, 1000))-p0-3*w).sign() > 0 and (p0-3*w).sign() > 0,
         "strict working band")
    for active, sign in product((0, 1), (-1, 1)):
        mass = ZERO
        for i, j in product((0, 1), repeat=2):
            out = int(sign > 0) if i != j and active else i
            mass += P**(2+i+j)*out
        need(mass == p0+active*sign*P**3, "common baseline, inactive included")
    print("LB206–207: RAW corners, mixed contrast, duplicate, paid fallback")


# Six independent tables. X has two answer components x,h and X' the duplicate d.
# C=(x-a,d-x,h-x*d), P=h-x/2. The product is nonlinear on the solved section.
# Keep both simplex equations with unequal positive rates in this rational fixture.
ratios = (F(1, 9), F(1, 12), F(1, 10))
gamma, rho = F(1, 400), F(1, 32)
uniform = (F(1, 3),)*3
baseline = F(3, 8)


def equations(point):
    (a,), (x, h), (d,), y, pi, tau = point
    return x-a, d-x, h-x*d


def law(point):
    _, (x, h), _, y, pi, tau = point
    c = equations(point)
    return (baseline+gamma*(h-x/2)
            + sum(p*(d*v*r+rho*(t-baseline)) for p, d, v, r, t in
                  zip(pi, ratios, y, c, tau)))


def section(a, pi=uniform):
    # Solve in reverse through h, duplicate, raw.
    multipliers = (F(1, 2)-2*a, -a, -1)
    y = tuple(gamma*u/(p*d) for u, p, d in zip(multipliers, pi, ratios))
    need(max(map(abs, y)) < 1, "dual interior")
    return (a,), (a, a*a), (a,), y, pi, uniform


def axes(g, dim):
    simplex = g >= 4
    return [tuple(int(i == j)-int(simplex and j == dim-1) for j in range(dim))
            for i in range(dim-int(simplex))]


def move(point, g, d, t):
    moved = tuple(x+t*y for x, y in zip(point[g], d))
    return point[:g]+(moved,)+point[g+1:]


def first_tests():
    for a in [F(1, 4), F(1, 5), F(-2, 7)]:
        v = section(a)
        need(not any(equations(v)), "full section")
        need(law(v) == baseline+rho*(F(1, 3)-baseline)+gamma*(a*a-a/2), "LB209")
        for g in range(6):
            for d in axes(g, len(v[g])):
                for t in (F(-1, 11), F(1, 19)):
                    slope = (law(move(v, g, d, t))-law(v))/t
                    need(slope == (gamma*(2*a-F(1, 2)) if g == 0 else 0),
                         "every independent arithmetic, sampler and physical row")
    v = section(F(1, 4), (F(1, 2), F(1, 6), F(1, 3)))
    d = axes(5, 3)[0]
    need(law(move(v, 5, d, F(1, 17))) != law(v), "biased sampler detected by K")
    # Omit the collision term. Blindness of every controller then allows bias.
    def no_match(point):
        return law(point)-rho*(sum(p*t for p, t in zip(*point[-2:]))-baseline)
    for g in range(6):
        for d in axes(g, len(v[g])):
            need(no_match(move(v, g, d, F(1, 17))) == no_match(v), "weight gauge")
    # The near-section coefficient in (LB214) captures independent Y errors.
    v = section(F(1, 5))
    for i in range(3):
        for t in [F(1, 19), F(-1, 31)]:
            bad = move(v, 3, axes(3, 3)[i], t)
            need(law(bad) == law(v), "y cannot be detected by the value alone")
            need(any(law(move(bad, g, d, t)) != law(bad) for g in (1, 2)
                     for d in axes(g, len(v[g]))), "missing adjoint row")
    print("LB208–209: all six controls and off-shell chain rule")


def hadamard(values):
    out = list(values)
    m = 1
    while m < len(out):
        for row in range(0, len(out), 2*m):
            for i in range(row, row+m):
                x, y = out[i], out[i+m]
                out[i], out[i+m] = x+y, x-y
        m *= 2
    return [x/len(out) for x in out]


def tables(v):
    # d+1 cells, padded to powers of two. Each cell may move independently.
    groups = []
    for g, value in enumerate(v):
        ds = axes(g, len(value))
        ds.append(tuple(-sum(col) for col in zip(*ds)))
        while len(ds) & (len(ds)-1):
            ds.append((0,)*len(value))
        groups.append([move(v, g, d, F(1, 64))[g] for d in ds])
    return groups


def audit(groups, balanced=False):
    q = [law(z) for z in product(*groups)]
    n = len(q)
    need(0 < min(q) <= max(q) < F(499, 1000), "two verdicts on every input")
    marks = hadamard(q)
    v = tuple(tuple(sum(col)/len(group) for col in zip(*group)) for group in groups)
    need(marks[0] == law(v), "exact centre including independent cell edits")
    step, indices, energy = n, set(), F(0)
    for g, rows in enumerate(groups):
        k = len(rows)
        step //= k
        conditional = [sum(z for i, z in enumerate(q) if i//step % k == l)*k/n
                       for l in range(k)]
        need(conditional == [law(v[:g]+(row,)+v[g+1:]) for row in rows], "LB210")
        variance = sum((z-marks[0])**2 for z in conditional)/k
        defect = sum((u/k-w/k)**2 for z in conditional
                     for u, w in [(z, marks[0]), (1-z, 1-marks[0])])
        need(defect == 2*variance/k, "Book00 coincidence defect")
        local = [j*step for j in range(1, k)]
        indices.update(local)
        need(sum(marks[j]**2 for j in local) == variance, "one-group Parseval")
        # Reconstruct each contrast by a late superposition on a single group.
        for i in range(k):
            recon = sum((-1)**((i & j).bit_count())*marks[j*step] for j in range(1, k))
            need(recon == conditional[i]-marks[0], "late physical contrast")
        energy += variance
    need((energy == 0) == balanced, "blind witness iff all six first rows vanish")
    need(sum(z*z for z in marks[1:]) > energy, "mixed directions are live")
    if balanced:
        # Independent nonzero joint displacement yields both signs at the saddle.
        need(min(q) < marks[0] < max(q), "not a joint minimum")
    m = len(indices)
    error = sum(marks[j]**2 for j in indices) * F(2, 3)/m * (
        F(2, 5)/marks[0]+F(3, 5)/(1-marks[0]))
    need(energy <= 2*m*error/(F(2, 5)*F(2, 3)/m), "LB212")
    return len(q), m, error


if __name__ == "__main__":
    original_detector()
    first_tests()
    v = section(F(1, 4))
    groups = tables(v)
    n, m, _ = audit(groups, True)
    audit(tables(section(F(1, 5))))
    for g in range(6):
        t = tables(v)
        t[g][0] = move(v, g, axes(g, len(v[g]))[0], F(1, 32))[g]
        audit(t)
    print("LB210–214: product addresses", n, "one-group alternatives", m,
          "and every independent table perturbed; GR_closed=false")
