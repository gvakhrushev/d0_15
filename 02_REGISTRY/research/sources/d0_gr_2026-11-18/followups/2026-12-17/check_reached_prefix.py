"""Exact PE1--4, PE13 tests. Z[a] in Q(a), a^4+a^2=1, a>0.
No physical selection of the individual prefix endpoints is assumed.
"""
from itertools import product


def need(ok, note):
    if not ok:
        raise ArithmeticError(note)


class Z:
    def __init__(self, c0=0, c1=0, c2=0, c3=0):
        self.c = (c0, c1, c2, c3)

    def __eq__(self, other):
        return self.c == other.c

    def __add__(self, b):
        return Z(*(x+y for x, y in zip(self.c, b.c)))

    def __neg__(self):
        return Z(*(-x for x in self.c))

    def __sub__(self, b):
        return self + (-b)

    def __mul__(self, b):
        if isinstance(b, int):
            return Z(*(x*b for x in self.c))
        z = [0]*7
        for i, x in enumerate(self.c):
            for j, y in enumerate(b.c):
                z[i+j] += x*y
        for k in (6, 5, 4):
            z[k-4] += z[k]
            z[k-2] -= z[k]
        return Z(*z[:4])


zero, one, a = Z(), Z(1), Z(0, 1)
p = a*a
power = {0: one}
for i in range(1, 64):
    power[i] = a*power[i-1]
    power[-i] = (a+a*p)*power[1-i]


def dot(v, w):
    need(len(v) == len(w), "dot dimensions")
    return sum((x*y for x, y in zip(v, w)), zero)


def trans(m):
    return list(map(list, zip(*m)))


def apply(m, x):
    return [dot(row, x) for row in m]


def mm(m, n):
    return trans([apply(m, col) for col in trans(n)])


def eye(n):
    return [[one if i == j else zero for j in range(n)] for i in range(n)]


def lift(n, x):
    return [[v*s for v in row] for row in eye(n) for s in x]


def scale(d, m):
    need(len(m) == len(d), "diagonal size")
    return [[di*x for x in row] for di, row in zip(d, m)]


def gram(m):
    return mm(trans(m), m)


words = ("AA", "AB", "BA", "BB")
b = [a, p]
omega = [x*y for x in b for y in b]


def endpoint(prefix):
    return [power[len(tail)+tail.count("B")] if w.startswith(prefix) else zero
            for w in words for tail in [w[len(prefix):]]]


def partition(names):
    # A diagonal multiplier scalar on |c> is constant over the entire support
    # of c. Take the transitive closure, including unused input columns.
    sets = [{i} for i in range(4)]
    for name in sorted(names):
        cells = {i for i, value in enumerate(endpoint(name)) if value != zero}
        part = set.union(*(s for s in sets if s & cells))
        sets = [s for s in sets if not s & cells] + [part]
    return sorted(tuple(sorted(s)) for s in sets)


def build(kind):
    mono = kind == "mono"
    n, m = (2 if kind in ("G", "inverse") else 1), (1 if mono else 2)
    M = [[zero]*(2*n) for _ in range(4*m)]
    names = [set() for _ in range(m)]
    for i, x in product(range(n), "AB"):
        if mono:
            leaves = [("A", i, 1, x), ("B", i, -1, x)]
        else:
            cross = (-1 if i == 1 else 1)*(-1 if kind == "inverse" else 1)
            leaves = [("AA", i, -1, "A"+x), ("AB", i, 1, "A"+x),
                      ("BA", i, 1, "" if x == "A" else "A"),
                      ("BB", 1-i, cross, x)]
        total = zero
        for path, v, sign, name in leaves:
            names[v].add(name)
            w = power[2*(len(path)+path.count("B"))]
            total = total+w
            for y, t in enumerate(endpoint(name)):
                col = 2*i+int(x == "B")
                M[4*v+y][col] = M[4*v+y][col]+power[-6]*w*t*sign
        need(total == one, "unnormalized path tree")
    U = {"mono": [[one]], "birth": [[a], [p]],
         "G": [[a, -p], [p, a]], "inverse": [[a, p], [-p, a]]}[kind]
    Ei, Eo = lift(n, b), lift(m, omega)
    need(gram(M) == eye(2*n), "PE4 isometry")
    need(mm(M, Ei) == mm(Eo, U), "PE13 forward")
    need(mm(trans(M), Eo) == mm(Ei, trans(U)), "PE13 adjoint")
    return M, U, Ei, Eo, [partition(row) for row in names]


def rooted():
    # In normalized cylinder coordinates the extra forward coefficient
    # equals sqrt(m_in f/m_out); all square roots are positive. Check
    # squared coefficients without adjoining a root of m_out to Q(a).
    m = [one, zero]
    for h in (6, 6, 12):
        nxt = m
        for _ in range(h):
            nxt = [nxt[0]*p+nxt[1], nxt[0]*p*p]
        sums = [zero, zero]
        for w in product((0, 1), repeat=h+1):
            if any(x and y for x, y in zip(w, w[1:])):
                continue
            alpha, beta = w[0], w[-1]
            f = one
            for x, y in zip(w, w[1:]):
                f = f*(one if x else p if not y else p*p)
            weight = power[2*(h//2)]*power[2*(beta-alpha)]*power[h]
            need(weight == f, "rooted PE13 normalized square")
            sums[beta] = sums[beta]+m[alpha]*f
        need(sums == nxt, "conditional unit vector at each boundary")
        m = nxt


def restricted():
    whole, halves = [(0, 1, 2, 3)], [(0, 1), (2, 3)]
    for kind in ("G", "inverse"):
        M, U, Ei, Eo, groups = build(kind)
        need(groups == [whole, whole], "each output has an empty endpoint")
        # Unknowns are t_v=(f_v-1)(Uz)_v. A left inverse for M*Eo proves
        # t=0 for arbitrary z, leaving f unconstrained on dark rows.
        need(mm(mm(U, trans(Ei)), mm(trans(M), Eo)) == eye(2), "bright rows")
    M, _, _, _, groups = build("mono")
    need(groups == [halves], "monomial endpoints")
    A = [[v if j//2 == i else zero for i in range(2)]
         for j, v in enumerate(omega)]
    need(mm(trans(M), A) == [[a, zero], [zero, p]], "two independent tests")
    M, _, _, _, groups = build("birth")
    need(groups == [whole, halves], "birth asymmetry")
    # Columns for f_0-1, f_1A-1, f_1B-1. A pure (a,p) marginal requires
    # p*y0=a*y1 at each address, hence all three positive factors agree.
    columns = [[t*a for t in omega]+[zero]*4] + [
        [zero]*4+[p*t if j//2 == i else zero for j, t in enumerate(omega)]
        for i in range(2)]
    tests = mm(trans(M), trans(columns))
    need(tests == [[a*p, a*p*p, zero], [p*p, zero, p*p*p]], "birth response")
    need(apply(tests, [one]*3) == b, "strong response fixes common factor")


def controls():
    M, U, Ei, Eo, _ = build("G")
    low, high = one-power[6]*2, one+power[6]*2
    # low=(p^2-p^3)+p^2 is positive since 0<p<1.
    need(low == p*p-p*p*p+p*p, "positive distortion")
    need(low*low+p*high*high == one+p, "compensated pair")
    need(M[3] == [a*x for x in M[2]], "proportional BA and BB rows")
    d = [one, one, low, high]+[one]*4
    N = scale(d, M)
    need(gram(N) == eye(4), "even full contraction cannot exclude this pair")
    x = apply(Ei, [one, zero])
    y, changed = apply(M, x), apply(N, x)
    need(apply(trans(M), [(r*r-one)*v for r, v in zip(d, y)]) == [zero]*4,
         "strong response on X=(1,0)")
    need(changed != y and changed[2]*changed[2] != y[2]*y[2], "fresh-label bias")
    need(dot(changed[:4], changed[:4]) == p and dot(changed[4:], changed[4:]) == p*p,
         "logical branch masses")
    need(apply(trans(Eo), changed) == [a*(one-power[16]*2), p], "coherent overlap")
    # Fixed query on the displayed state; this does not silently add an
    # inverse frame on the next edge of a glued implementation.
    def leak(v):
        tail = [a*t-p*s for s, t in zip(v[:4], v[4:])]
        return dot(tail, tail)

    need(leak(y) == zero and leak(changed) == power[22]*4, "inverse G probe")
    B = build("birth")[0]
    biased = scale([low]*4+[high]*4, B)
    need(gram(biased) == eye(2), "birth norm alone")
    z = apply(biased, b)
    need(any(p*s != a*t for s, t in zip(z[:4], z[4:])), "birth purity needed")
    common = scale([one, one, low, high]*2, B)
    z = apply(common, b)
    need(gram(common) == eye(2) and all(p*s == a*t for s, t in zip(z[:4], z[4:])),
         "without named prefixes even a pure birth can change the fresh input")
    need(z != apply(B, b), "hidden cylinder distortion")


if __name__ == "__main__":
    rooted()
    restricted()
    controls()
    print("PE13 rooted packets 6,6,12; G, inverse G, monomial and pure birth")
    print("Unrestricted fresh factors preserve the full Gram but give inverse-G loss 4p^11")
