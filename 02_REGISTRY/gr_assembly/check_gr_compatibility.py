"""Read all 74 consistency conditions on one stored §7 record, over rationals.

No variation of the record, price, numerical derivative of the field action
or field equation is used to form the comparisons. The inputs to replay()
come from the existing examples. They are not an argument for their necessity.
Run from the repository root with python3 -B.
"""
from fractions import Fraction as Q
from functools import lru_cache
from itertools import combinations, product
from pathlib import Path
import sys

import sympy as sp

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "sources" /
                       "d0_gr_2026-11-18" / "followups" / "2026-12-18"))
import check_gr_execution as execution

axes = range(4)
measures = range(2)
signs = (-1, 1)
zero = (0, 0, 0, 0)
eta = sp.diag(1, -1, -1, -1)
identity = sp.eye(4)
basis = [sp.Matrix(t).applyfunc(int) for t in execution.scene.old.bases]


def require(test, message):
    if not test:
        raise AssertionError(message)


def move(x, r, s):
    return tuple(a + s * (j == r) for j, a in enumerate(x))


def cayley(k):
    return (identity - k / 2).inv() * (identity + k / 2)


def relative(e, v):
    """C_i when e is the i-th column and v is already a frame vector."""
    return (e * v.T - v * e.T) * eta


def compare(n, read, widths=None, *, closed=False):
    """Extract four arrays from one common record. Nodes have even addresses.
    Read only the six coefficients belonging to each actual midpoint.
    """
    h = sp.Rational(1, n)
    m = n**6 if widths is None else widths

    @lru_cache(None)
    def integers(x):
        word = tuple(read(x))
        require(len(word) == 74 and all(int(j) == j for j in word), "old integers")
        return tuple(map(int, word))

    @lru_cache(None)
    def node(x):
        w = integers(x)
        e = sp.Matrix(4, 4, w[:16]) / m
        ell = tuple(sp.Rational(k, m) for k in w[64:66])
        y = tuple(sp.Matrix(w[66+4*a:70+4*a]) / m for a in measures)
        require(e.det() > 0 and min(ell) > 0, "common chart")
        return e, ell, y

    @lru_cache(None)
    def link(x, i, s):
        y = move(x, i, 2*s)
        e, l, v = node(x)
        f, p, u = node(y)
        row = integers(move(x, i, s))
        affine = []
        angle = sp.zeros(4)
        for a in measures:
            j = 16 + 24*a + 6*i
            k = s * sum((r*b for r, b in zip(row[j:j+6], basis)), sp.zeros(4)) / m
            require(k.T * eta + eta * k == sp.zeros(4), "Lorentz generators")
            shift = relative((e[:, i] + f[:, i]) / 2, (v[a] + u[a]) / 8)
            angle += (k - s * h * shift) / 2
            b = (p[a] / l[a]) * cayley(k)
            delta = s * h * (e[:, i] + b * f[:, i]) / 2
            g = sp.eye(5)
            g[:4, :4] = b
            g[:4, 4] = delta
            affine.append(g)
        return y, (*affine, cayley(angle))

    z = zero
    e, ell, v = node(z)
    volume, dual = e.det(), eta * e.inv().T
    w = sp.zeros(4, 2)
    currents, unit = [], []
    for a in measures:
        total = 0
        for i in axes:
            for s in signs:
                f, p, u = node(move(z, i, 2*s))
                w[i, a] += s * (p[a] - ell[a]) / ((p[a] + ell[a]) * h)
                total += s * f.det() * (f.inv() * u[a])[i] / (8*h*volume)
        currents.append(total)
        unit.extend(e.T * eta * v[a] / 4 - w[:, a])

    origin = []
    angular = sp.zeros(4)
    curvature, deliveries = {}, {}
    for i, j in combinations(axes, 2):
        deliveries[i, j], deliveries[j, i] = sp.zeros(4), sp.zeros(4)
        flux = [sp.zeros(5), sp.zeros(5), sp.zeros(4)]
        for s, t in product(signs, repeat=2):
            x = z
            loops = [sp.eye(5), sp.eye(5), sp.eye(4)]
            for r, sign in ((i, s), (j, t), (i, -s), (j, -t)):
                x, edges = link(x, r, sign)
                loops = [a*b for a, b in zip(loops, edges)]
            require(x == z, "closed sequence of receipts")
            deliveries[i, j] += (s*t) * loops[2]
            deliveries[j, i] += (s*t) * loops[2].inv()
            for c, r in enumerate(loops):
                flux[c] += (s*t) * (r - r.inv()) / (8*h*h)
        for a in measures:
            origin.extend(flux[a][:4, 4])
        require(flux[2].T * eta + eta * flux[2] == sp.zeros(4), "skew flux")
        curvature[i, j], curvature[j, i] = flux[2], -flux[2]
        angular[:, j] += flux[2] * dual[:, i]
        angular[:, i] -= flux[2] * dual[:, j]

    require(any(any(b) for b in curvature.values()), "nonzero curvature in replay")
    correction, by_origin = sp.zeros(4), sp.zeros(4)
    for a in measures:
        field = dual * w[:, a]
        c = [relative(e[:, i], field) for i in axes]
        change = sum((c[i] * dual[:, i] for i in axes), sp.zeros(4, 1))
        require(change == -3*field, "relative change from four old issues")
        correction += change * w[:, a].T
        by_origin -= 3*v[a]*w[:, a].T/4
        length = (field.T * eta * field)[0]
        for i, j in curvature:
            source = (3*(w[j, a]*c[i] - w[i, a]*c[j])
                                  - length * bivector(e[:, i], e[:, j])) / 2
            curvature[i, j] -= source
            deliveries[i, j] -= 4*h*h*source
    p_old = cut_accounts(e, deliveries, h)
    tensor = cyclic_response(e, curvature)
    cyclic, mark, mismatch = compare_openings(p_old, e, curvature, tensor)
    print(n, "raw cut", float(mark), "difference in paired answers", float(mismatch))
    if closed:
        realize(e, curvature, cyclic)
    p = e.inv() * (angular - correction)
    require(tensor == p - sp.trace(p)*identity/2, "same 16 answers on this record")
    difference = list(angular - correction)
    blocks = [origin, unit, currents, difference]
    require(list(map(len, blocks)) == [48, 8, 2, 16], "all rows")
    require(all(val.is_Rational for row in blocks for val in row), "exact arithmetic")
    return blocks, angular, correction, tensor, angular-by_origin


def volume(z, x, y, t):
    return sp.Matrix.hstack(z, x, y, t).det(method="domain-ge")


def bivector(u, v):
    return (u*v.T - v*u.T) * eta


def cyclic_response(e, curvature):
    """Sum of the three signed two-order differences on each omitted face.
    Use the order z, F_ij e^r, e_r, e_k in the old four-list determinant.
    """
    dual = eta * e.inv().T
    def pair(i, j, k, z):
        return sum(volume(z, curvature[i, j] * dual[:, r], e[:, r], e[:, k])
                   for r in axes) / 2

    result = sp.zeros(4)
    for m in axes:
        i, j, k = (r for r in axes if r != m)
        for l in axes:
            z = e[:, l]
            result[m, l] = (-1)**m * (pair(i, j, k, z) + pair(j, k, i, z)
                                       + pair(k, i, j, z)) / e.det()
    return result




def left_product(a):
    r, i, j, k = a
    return sp.Matrix([[r, -i, -j, -k], [i, r, -k, j],
                      [j, k, r, -i], [k, -j, i, r]])


def cut_accounts(e, deliveries, h):
    """One ordered match before taking the two differences. The four words
    start at the same old address. No curvature, inverse tensor formula or
    field equation as an input. The choice of which two roles deliver is
    still recorded here.
    """
    dual = eta * e.inv().T
    tables = {(i, i): sp.zeros(4) for i in axes}
    for (i, j), d in deliveries.items():
        trial = sp.zeros(4)
        for r in axes:
            # Row k, column l compares e_k with (d e^r) * star(e_l) * e_r.
            # Right multiplication by q is C L(star q) C with C conjugation.
            trial += e.T * left_product(d*dual[:, r]) * eta * left_product(eta*e[:, r]) * e
        tables[i, j] = trial / (32*h*h)
    return {(i, j, k, l): tables[i, j][k, l] for i, j, k, l in product(axes, repeat=4)}


def shift(s):
    return s[1:] + s[:1]


def unmarked(c):
    """Move the old cut in the signed comparison, with a fixed gain.
    The same rule is used on all inputs, including nonzero discrepancies.
    """
    return {w: sum(c[w[k:]+w[:k]] for k in axes)/12 for w in c}


def compare_openings(p, e, curvature, tensor):
    c = two_pairs(p)
    require(read_angle(e, c) == curvature, "all old angles without inverse fitting")
    require(c == four_readings(e, curvature), "direct match and four-list determinant")
    diff = {s: p[s]-p[shift(s)] for s in p}
    closed = unmarked(c)
    repaired = two_pairs(closed)
    require(all(closed[s] == closed[shift(s)] for s in p), "no preferred opening")
    require(two_pairs(unmarked(repaired)) == repaired, "one projection suffices")
    for i, j, k, l in c:
        defect = sum(diff[a, b, t, l] - diff[b, a, t, l]
                     for a, b, t in ((i, j, k), (j, k, i), (k, i, j)))
        require(defect == cycle3(c, i, j, k, l), "same third test at two cuts")
        require(cycle3(repaired, i, j, k, l) == 0, "the unmarked count is cyclic")
        if i < j < k:
            m = 6-i-j-k
            require(defect == (-1)**m * e.det() * tensor[m, l], "all 16 cut differences")
    require((repaired == c) == (not any(tensor)), "what was lost by unmarking")
    require((not any(cycle3(c, *s) for s in c)) == (repaired == c), "exact equivalence")
    return closed, max(map(abs, diff.values())), max(abs(c[s]-repaired[s]) for s in c)


def from_issues():
    """The two independent computations use (В3) at the signed name and
    the angular moment in (В9). Keep every old polarity before summing."""
    def skew(letter):
        return sum((c*b for c, b in zip(sp.symbols(letter + ":6"), basis)), sp.zeros(4))

    # The observation is made at a general frame vector and arbitrary test.
    f, omega = skew("f"), skew("g")
    u = sp.Matrix(sp.symbols("u:4"))
    z = sp.Matrix(sp.symbols("z:4"))
    total, direct = 0, 0
    for i in axes:
        b = identity[:, i]
        direct += eta[i, i] * volume(z, f*b, b, u) / 2
        for s in signs:
            a = s*b
            x, y = u + omega*a, f*a
            first = left_product(y)*left_product(eta*a)*x
            last = left_product(x)*left_product(eta*a)*y
            require((z.dot(first-last) - 2*volume(a, y, x, z)).expand() == 0, "two orders")
            total += eta[i, i] * z.dot(first-last) / 8
    require((total - direct).expand() == 0, "eight actual starts and both signs")
    print("old question identity checked on the full pair and single-step coefficients")

def all_components():
    """Check the cyclic sign identity on all 36 independent skew coefficients.
    No torsion symmetry, field equation or on-shell sample is used.
    """
    e = identity
    require(len(basis) == 6 and sp.Matrix.hstack(
        *(b.reshape(16, 1) for b in basis)).rank() == 6, "six independent angle tests")
    require(all(b.T*eta + eta*b == sp.zeros(4) for b in basis), "all six skew")
    coeff = sp.symbols("r:36")
    f = {}
    for c, (i, j) in enumerate(combinations(axes, 2)):
        f[i, j] = sum((val*b for val, b in zip(coeff[6*c:6*c+6], basis)), sp.zeros(4))
        f[j, i] = -f[i, j]
    ric = sp.Matrix(4, 4, lambda a, j: sum(f[i, j][i, a] for i in axes if i != j))
    r = eta * ric
    expected = -r + sp.trace(r)*e/2
    require((cyclic_response(e, f)-expected).expand() == sp.zeros(4), "all curvature terms")
    w = sp.Matrix(sp.symbols("w:4"))
    v = eta*w
    q = w.dot(v)
    c = [relative(e[:, i], v) for i in axes]
    matter = {(i, j): (3*(w[j]*c[i]-w[i]*c[j]) - q*bivector(e[:, i], e[:, j])) / 2
              for i in axes for j in axes if i != j}
    expected = -3*v*w.T + 3*q*e/2
    require((cyclic_response(e, matter)-expected).expand() == sp.zeros(4), "all unit terms")
    print("cyclic identity checked in all 16 entries")



def four_readings(e, curvature):
    """For two delivery directions i,j and two old questions k,l, return
    the SAME determinant that occurs in the cyclic response. Work first
    in coordinates of e, with the two indices of the bivector upstairs.
    """
    vol = e.det()
    inv = e.inv()
    planes = {}
    for i, j in curvature:
        plane = inv * curvature[i, j] * eta * inv.T
        require(plane + plane.T == sp.zeros(4), "skew pair")
        planes[i, j] = plane

    def row(i, j, k, l):
        if i == j or k == l:
            return sp.Integer(0)
        a, b = (r for r in axes if r not in (k, l))
        return vol * sp.LeviCivita(l, a, b, k) * planes[i, j][a, b]
    return {word: row(*word) for word in product(axes, repeat=4)}


def read_angle(e, responses):
    recovered = {}
    for i, j in combinations(axes, 2):
        plane = sp.zeros(4)
        for a, b in combinations(axes, 2):
            k, l = (r for r in axes if r not in (a, b))
            plane[a, b] = sp.LeviCivita(l, a, b, k) * responses[i, j, k, l] / e.det()
            plane[b, a] = -plane[a, b]
        recovered[i, j] = e * plane * e.T * eta
        recovered[j, i] = -recovered[i, j]
    return recovered


def cycle3(c, i, j, k, l):
    return c[i, j, k, l] + c[j, k, i, l] + c[k, i, j, l]


def two_pairs(p):
    return {(i, j, k, l): p[i, j, k, l] - p[j, i, k, l]
            - p[i, j, l, k] + p[j, i, l, k] for i, j, k, l in p}


def realize(e, curvature, cyclic):
    """Converse on the curved vacuum record. The tables *depend* on
    its old measured angles. These permutations verify representability,
    not the physical obligation to provide the four-word comparison.
    """
    c = four_readings(e, curvature)
    require(read_angle(e, c) == curvature and any(c.values()), "all old angles returned")
    p = {}
    for i, j, k, l in c:
        require(c[i, j, k, l] == c[k, l, i, j], "exchanging pairs")
        require(cycle3(c, i, j, k, l) == 0, "six words")
        p[i, j, k, l] = (c[i, j, k, l] + c[j, k, l, i]) / 6
    require(two_pairs(p) == c and p == cyclic, "old response before solving for any angle")
    p = cyclic
    den = int(sp.ilcm(*(v.q for v in p.values())))
    shift = max(0, -int(den * min(p.values())))
    # Rational multiplicities are implemented by identical copies of blocks.
    copies = {s: shift + int(den*p[s]) for s in p}
    require(min(copies.values()) >= 0, "no negative number of names")
    states = list(product(axes, range(5)))
    count = {word: 0 for word in c}
    for s, m in copies.items():
        if not m:
            continue
        # Compose on columns: a product acts from the right.
        actions = [{(r, b): ((r+1) % 4, (b + (i != s[3-r])) % 5) for r, b in states}
                   for i in axes]
        require(all(len(set(t.values())) == len(states) for t in actions), "permutations")
        for word in count:
            i, j, k, l = (actions[t] for t in word)
            count[word] += m * sum(i[j[k[l[x]]]] == x for x in states)
    require(all(count[s] == 20*m for s, m in copies.items()), "all beginnings counted")
    projected = {s: sp.Rational(v, 20*den) for s, v in two_pairs(count).items()}
    require(read_angle(e, projected) == curvature, "old angle from four-word returns")
    print("curved vacuum", 20*sum(copies.values()), "states, gain", 20*den,
          "and all six angles on each pair recovered")

    require(all(p[w] == p[w[::-1]] for w in p), "clockwise and counterclockwise")
    # No independent choice for the other orientation. One old polarity
    # changes at a whole turn and is the required opposite assertion.
    states2 = list(product(axes, range(5), (0, 1)))
    for directions in product(signs, repeat=4):
        for r in axes:
            turns, phase = divmod(r + sum(directions), 4)
            require((phase == r and turns % 2 == 1) == (abs(sum(directions)) == 4),
                    "the other fourteen signed words give no opposite-polarity return")
    count2 = {word: 0 for word in c}
    for s, m in copies.items():
        if not m:
            continue
        steps = [{(r, b, a): ((r+1) % 4, (b + (i != s[3-r])) % 5, a ^ (r == 3))
                  for r, b, a in states2} for i in axes]
        inverse = [{y: x for x, y in t.items()} for t in steps]
        turn = {(r, b, a): (r, b, a ^ 1) for r, b, a in states2}
        for t, back in zip(steps, inverse):
            require(all(back[t[x]] == x and turn[t[x]] == t[turn[x]] for x in states2),
                    "old opposition and inverse")
        for word in count2:
            for orientation in (steps, inverse):
                i, j, k, l = (orientation[t] for t in word)
                count2[word] += m * sum(i[j[k[l[x]]]] == turn[x] for x in states2)
    require(all(count2[s] == 80*m for s, m in copies.items()), "both signs on the old polarity")
    projected2 = {s: sp.Rational(v, 80*den) for s, v in two_pairs(count2).items()}
    require(read_angle(e, projected2) == curvature, "all signed angles")
    print("both orientations", 40*sum(copies.values()), "states, gain", 80*den,
          "and all components from the opposite old assertion")


def replay():
    from_issues()
    all_components()
    for n in (16, 32, 64, 128):
        point = (n//16+1, n//16-1, -n//16)
        read = execution.material_wave(n, [Q(1, 5), -Q(1, 7)], point, False)
        blocks, angle, corr, tensor, previous = compare(n, read)
        maxima = tuple(max(map(abs, vec)) for vec in blocks)
        require(max(maxima)*n*n < 1 and max(maxima) > 0, "finite resolution on the two fields")
        require(max(map(abs, angle)) > Q(1, 6) and max(map(abs, corr)) > Q(1, 6),
                "two separately nonzero contributions")
        require(max(map(abs, tensor))*n*n < 1, "cyclic response")
        require(max(map(abs, previous))*n*n < 1, "same limit from the old origin")
        print(n, "matter", *(float(x) for x in maxima), "angles and units",
              float(max(map(abs, angle))), float(max(map(abs, corr))),
              "cyclic", float(max(map(abs, tensor))), "using old origin", float(max(map(abs, previous))))
    vac = execution.mixed_wave(16384, 21, -125, 0, centres=True)
    blocks, angle, corr, tensor, previous = compare(16384, vac, closed=True)
    require(not any(x for block in blocks for x in block) and not any(tensor) and not any(previous), "curved vacuum")
    print("curved vacuum", [max(map(abs, vec)) for vec in blocks])


if __name__ == "__main__":
    replay()
