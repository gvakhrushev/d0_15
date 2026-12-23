"""A single change notification on signed names, with no order comparator.

Check every local equivalence for the old code; the only inputs of the
final row are the two signs. Compute the signed and unsigned moments with
actual Q8 permutations and verify a common coordinate gauge symbolically.
"""
from collections import Counter
from itertools import product, combinations_with_replacement
from functools import lru_cache
import sympy as sy
from check_q8_exchange import (
    AXES, OCTET, Q, I, comp, mul, matrix, need, exchange,
)


@lru_cache(None)
def receipts(kind, w):
    # p/m = number of complete states on which the *actual* new name
    # is the predicted oriented name or its central opposite.
    U = matrix(kind)
    out = []
    for i, j in product(AXES, repeat=2):
        end = comp(w, U[j, 1])
        y = tuple(sum(x == z for x, z in zip(end, U[i, s])) for s in (1, -1))
        need(sum(y) <= 16, "one result of the orientation check")
        if kind != "III" and i != j:
            need(y[1]-y[0] == exchange(U, w, i, j), "single vs exchange on each word")
        out.append(y)
    return tuple(out)


def moments(kind):
    U = matrix(kind)
    seen = set()
    count = Counter({I: 1})
    for n in range(1, 17):
        nxt = Counter()
        for w, m in count.items():
            for u in U.values():
                nxt[comp(w, u)] += m
        count = nxt
        seen.update(count)
        need(sum(count.values()) == 8**n, "all signed words")
        for i, j in product(AXES, repeat=2):
            plus, minus = [sum(m*receipts(kind, w)[4*i+j][b] for w, m in count.items())
                           for b in (0, 1)]
            mixed = int((i == 0) != (j == 0))
            if kind == "XXX":
                total = 0 if n % 2 else 8**n//4
            else:
                # Fourier transform on F2^3, including the diagonal.
                total = (8**n+(-1)**mixed*(4**n+(3 if i == j else -1)*(-4)**n))//8
            need(plus == minus == 8*total, (kind, n, i, j, plus, minus, total))
            if n == 2:
                need(total >= 4, "every pair has both signs")
    need(all(comp(w, u) in seen for w in seen for u in U.values()), "closure")
    print(kind, "closed permutations", len(seen), "verified levels", n)


def partitions(prefix=(0,)):
    if len(prefix) == 8:
        yield prefix
    else:
        for c in range(2+max(prefix)):
            yield from partitions(prefix+(c,))


def canonical(labels):
    image = {}
    return tuple(image.setdefault(i, len(image)) for i in labels)


def coding():
    # Compare the leading ten entries, up to their own nonzero scale.
    cycle = {s*q: s*Q[0 if i == 0 else 1+i % 3]
             for i, q in enumerate(Q) for s in (1, -1)}
    actions = [[OCTET.index(mul(g, k)) for g in OCTET] for k in Q[1:]]
    actions.append([OCTET.index(cycle[g]) for g in OCTET])
    kept, stable, tested = [], [], 0
    total = 0
    for part in partitions():
        total += 1
        if all(canonical([part[i] for i in act]) == part for act in actions):
            stable.append(len(set(part)))
        if len(set(part[::2])) != 4:
            continue
        tested += 1
        # i and j contribute both directions to the same symmetric entry.
        eqs = [(2*int(i != j), int(part[2*i+1] != part[2*j])+int(part[2*j+1] != part[2*i]))
               for i, j in combinations_with_replacement(AXES, 2)]
        if all(a*d == b*c for (a, b), (c, d) in product(eqs, repeat=2)):
            need(set(eqs) == {(0, 0), (2, 2)}, "only opposite gain survives")
            kept.append(part)
    need(total == 4140 and sorted(stable) == [1, 4, 8], "old transformations")
    need(kept == [(0, 0, 1, 1, 2, 2, 3, 3)], "only the old role is compared")
    print("partitions", total, "separate four roles", tested, "surviving", kept)


def spatial_chart(shear):
    r = sy.Rational
    if not shear:
        return sy.eye(3), sy.Matrix([1, -1, 0])
    M = sy.Matrix([[1, 0, 0], [r(1, 4), 1, 0], [-r(1, 5), 0, 1]])
    v = sy.Matrix([r(101, 80), -r(21, 20), 0])
    return M, v


def theta_limit(shear):
    # Proper time t=l^3. Work in the unrotated tetrad; the contraction
    # with the covariant square is invariant under the moving frame.
    r = sy.Rational
    U, l = sy.symbols("U l", real=True, positive=True)
    M, v = spatial_chart(shear)
    t = l**3
    v = sy.Matrix([0, *v])
    J = sy.diag(1, M.inv())
    J[0, :] -= (r(31, 100)+r(23, 100)*U+r(7, 20)*U**2)*v.T
    E = t
    eta = sy.diag(1, -1, -1, -1)
    e = sy.diag(1, l, l, l)*J
    b = J.inv()*sy.diag(1, 1/l, 1/l, 1/l)
    C = sy.ones(4)-sy.eye(4)
    total = 0
    for slope in (r(1, 15), r(7, 15)):
        z = (eta*b.T).col_join((4*slope/t*b[:, 0]).T)
        for k in AXES:
            A = sy.zeros(5)
            A[:4, 4] = e[:, k]
            for i in range(1, 4):
                A[0, i] = A[i, 0] = (r(1, 3)+slope)*l/t*J[i, k]
            A += sy.diag(1, 1, 1, 1, -1)*slope*J[0, k]/(2*t)
            def deriv(q):
                return q.diff(l)*J[0, k]/(3*l**2)+q.diff(U)*v[k]+A*q
            jet = deriv(deriv(z)).subs(U, 0)
            total += E*(C*b.subs(U, 0)*jet[:4, :]).trace()
    value = sy.factor(total)
    goal = -sy.Rational(527, 18000)/l**3 if shear else 0
    need(sy.simplify(value-goal) == 0, "uncorrected angle limit")
    print("shear", shear, "raw extra equation times 8 alpha", value)


def gauge(shear):
    # An exact moving chart on a nonconstant metric. The first coordinate
    # is proper time plus f(u). Use t,u as independent variables.
    b, d, k, A, B, u = sy.symbols("b d k A B u", real=True)
    t = sy.Symbol("t", positive=True)
    M, v = spatial_chart(shear)
    speed = (v.T*M*M.T*v)[0]
    need(speed == (sy.Rational(841, 400) if shear else 2), "transverse speed")
    J = sy.diag(1, M.inv())
    du = sy.Matrix([0, *v])
    J[0, :] -= (b+d*u+k*u**2/2)*du.T
    def partial(f, i):
        return f.diff(t)*J[0, i]+f.diff(u)*du[i]
    inv = J.inv()
    G = inv*sy.diag(1, *([-t**sy.Rational(-2, 3)]*3))*inv.T
    C = sy.Matrix([[0, A, A, A], [A, 0, B, B], [A, B, 0, B], [A, B, B, 0]])
    need(sy.factor(C.det()) == -3*A**2*B**2 and sy.expand((G*C).trace()) == 0, "gauge")
    # E = t. Divergence of its weighted inverse on the t>0 patch.
    H = t*G
    div = sy.Matrix([sy.factor(sum(partial(H[i, j], i) for i in AXES)) for j in AXES])
    for j in range(1, 4):
        need(sy.simplify(div[j]) == 0, "spatial harmonic")
    need(sy.simplify(div[0]-1+speed*t**sy.Rational(1, 3)*(d+k*u)) == 0, "time divergence")
    form = -div[0]/t
    curl = partial(form, 1)-partial(form*J[0, 1], 0)
    need(sy.simplify(curl-v[0]*speed*k*t**sy.Rational(-2, 3)) == 0, "nonintegrable multiplier")
    need(sy.simplify(curl.subs(k, 0)) == 0, "integrable control")
    print("det C = -3 A^2 B^2; curl(u,T) coefficient", speed)


if __name__ == "__main__":
    coding()
    for profile in ("XXX", "ZZZ", "III"):
        moments(profile)
    for change in (False, True):
        gauge(change)
        theta_limit(change)
