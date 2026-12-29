"""Д18. Редкие пары, знаки, точность прямых и исходные односторонние пробы."""
from fractions import Fraction as Q
from functools import lru_cache
from itertools import combinations, permutations, product
from math import prod

import sympy as sp

from check_parity import issuer


I = sp.eye(4)
ETA = sp.diag(1, -1, -1, -1)
PAIRS = list(combinations(range(4), 2))
BASIS = [I[:, i]*I[:, j].T for i, j in product(range(4), repeat=2)]
O = (0, 0, 0, 0)


def wedge(i, j):
    return I[:, i]*I[:, j].T-I[:, j]*I[:, i].T


def image(g, i, d):
    out = list((g*d+d.T*g)[:, i])
    for j in range(4):
        if i != j:
            e = wedge(i, j)
            change = d.trace()*e-d.T*e-e*d
            out.extend(change[a, b] for a, b in PAIRS)
    return sp.Matrix(out)


def columns():
    e = sp.Matrix([[1, 1, 1, 1], [1, -1, 0, 0], [0, 0, 1, 0], [0, 0, 0, -1]])
    null = e.T*ETA*e
    assert all(null[i, i] == 0 for i in range(4))
    for g in (ETA, null, null.inv()):
        for i in range(4):
            r = I[:, i]
            op = sp.Matrix.hstack(*(image(g, i, d) for d in BASIS))
            kernel = sp.Matrix.hstack(*[(I[:, j]*r.T).reshape(16, 1) for j in range(4)])
            assert op[4:, :].to_DM().rank() == 12
            assert op[4:, :]*kernel == sp.zeros(18, 4)
            assert op[:4, :]*kernel == (I+r*r.T)*g
            assert op.to_DM().rank() == 16
            for j in range(4):
                short = op.copy()
                short.row_del(j)
                assert short.to_DM().rank() == 15
            # Конечный стабилизатор всех трёх площадей.
            w = sp.Matrix([1, 2, -1, 3])/5
            for sign in (-1, 1):
                n = sign*(I+w*r.T)
                for j in range(4):
                    f = wedge(i, j)
                    assert n.det()*n.inv().T*f*n.inv() == f
                assert (n.T*g*n-g)*r == g*w+r*((r+w).dot(g*w))
                assert (n.T*g*n-g)*r != sp.zeros(4, 1)
    # В системе с неизвестной добавкой v одного столбца уже недостаточно.
    g = sp.Matrix([[0, 1, 0, 0], [1, 0, 0, 0], [0, 0, -1, 0], [0, 0, 0, -1]])
    r, c = I[:, 0], g[:, 0]
    v, p = 2*I[:, 2], I[:, 2]*I[:, 1].T
    first = g*p+p.T*g
    assert p.trace() == 0 and -2*p+v*c.T == sp.zeros(4)
    assert first*r == sp.zeros(4, 1) and first != sp.zeros(4)
    print("12 systems: ranks 12, 16, 15 (one scalar dropped)")
    print("unknown shift: one column misses a nonzero P on a null axis")


def two_pairs():
    # Каждая соседняя пара сокращается только в своём порядке.
    ang = [wedge(0, 2)*ETA/8, wedge(1, 2)*ETA/5]
    def rot(k):
        return 2*(I-k/2).inv()-I
    a, b = map(rot, ang)
    assert a*b != b*a and a.T*ETA*a == b.T*ETA*b == ETA
    turns = [a, a.inv(), b, b.inv()]
    assert prod(turns, start=I) == I
    assert prod((a, b, a.inv(), b.inv()), start=I) != I
    # Вершины 1 и 3 отвечают за два сокращения независимо от вершины 2.
    old = I+I[:, 3]*I[:, 1].T/5
    end = I+I[:, 1]*I[:, 0].T/7
    for s, t in product((-1, 1), repeat=2):
        frame = [s*a*old, t*b, a*b, s*t*I, t*a*end]
        edges = [frame[m].inv()*turns[m]*frame[m+1] for m in range(4)]
        nav = prod(edges, start=I)
        assert nav == s*t*old.inv()*end
        assert old*nav*end.inv() == s*t*I
        assert prod((z.inv() for z in reversed(edges)), start=I) == nav.inv()
    # Один знак не сравнивает A_+ и A_-. С разными K это видно в (4).
    plus, minus = (I-k/2 for k in ang)
    areas = [old.inv().T*wedge(0, j)*old.inv() for j in (1, 2, 3)]
    assert any(plus.T*z*plus != minus.T*z*minus for z in areas)
    print("old edge: two noncommuting turns, both endpoint signs, reversed order")


def pair_signs():
    frame = sp.Matrix([[2, -1, 1, 0], [0, 1, 1, 0], [0, 0, 1, 1], [0, 0, 0, 1]])
    b = frame.inv()
    det = frame.det()
    blocks = ((0, 1), (2, 3))
    op = sp.Matrix.vstack(*(det*b.T*wedge(i, j)*b for i, j in blocks))
    assert op.rank() == 4
    both = sp.Matrix.vstack(*(s*I[:, j].T-I[:, i].T
                             for i, j in blocks for s in (1, -1)))
    one = sp.Matrix.vstack(*(I[:, j].T-I[:, i].T for i, j in PAIRS))
    assert both.rank() == 4 and one.rank() == 3
    for rho in (sp.ones(4, 1), sp.Matrix([-1, 0, 2, 3]), sp.zeros(4, 1)):
        ell = sp.Rational(5, 4)
        y = frame*rho
        y_hat = (op.T*op).inv()*op.T*(op*y)
        obs = both.inv()*(both*rho/ell)
        for sign in (1, -1):
            a = sign*frame
            if (a.inv()*y_hat).dot(obs) < 0:
                a = -a
            for i in range(4):
                assert a[:, i]*y_hat.T == frame[:, i]*y.T
    print("pairs 01 and 23: both signs recover the product, including y=0")


def go(x, i, s):
    return tuple(v+(s if b == i else 0) for b, v in enumerate(x))


def sign(t):
    return -1 if t % 2 else 1


def label(level, x):
    if level == 0:
        return sign(x[0])
    a, b, c, d = (u//(4**(level-1)) for u in x)
    return sign(a//4+b+c+d)


def edge(level, x, i, s):
    return label(level, x)*label(level, go(x, i, s))


def y_from_words(x, value, transport):
    # Строка (3) UNITS со всеми 48 словами и последним префиксом в начале.
    ans = sp.zeros(4, 1)
    for i, j in permutations(range(4), 2):
        for s, t in product((1, -1), repeat=2):
            z, a, total = x, I, sp.zeros(4, 1)
            for b, m in ((i, s), (j, t), (i, -s), (j, -t)):
                u = go(z, b, m)
                c = a*transport(z, b, m)
                total += (value(z)*a+value(u)*c)*I[:, b]*m
                z, a = u, c
            assert z == x
            ans += s*t*wedge(i, j)*total
    return ans/16


def label_test():
    for level, x, i, s in product(range(9), (O, (1, -2, 3, -4)), range(4), (-1, 1)):
        q = tuple(4*b for b in x)
        old = edge(level, x, i, s)
        assert label(level, x) == label(level+1, q)
        assert old == prod(edge(level+1, go(q, i, b*s), i, s) for b in range(4))
        assert old == edge(level, go(x, i, s), i, -s)
        for j in range(4):
            assert old*edge(level, go(x, i, s), j, 1) == (
                edge(level, x, j, 1)*edge(level, go(x, j, 1), i, s))
    # На первых двух слоях Y не видит знаки, на третьем уже видит.
    for level in range(3):
        labelled = lambda x: label(level, x)
        nav = lambda x, i, s: edge(level, x, i, s)*I
        for origin in (O, (1, 0, 0, 0)):
            a = y_from_words(origin, labelled, lambda *_: I)
            b = y_from_words(origin, lambda _: 1, nav)
            assert a == labelled(origin)*b
            if level < 2:
                assert a == sp.zeros(4, 1)
            elif origin == O:
                assert a != sp.zeros(4, 1)
    # Для неодинаковых префиксов сравниваем два выражения, сохраняя порядок.
    x = (0, 1, 2, 0)
    ell = lambda z: sp.Rational(7+z[1], 8)
    eps = lambda z: label(1, z)
    h = lambda z, i, s: I+s*I[:, i]*I[:, (i+1) % 4].T/16
    signed = lambda z, i, s: edge(1, z, i, s)*h(z, i, s)
    a = y_from_words(x, lambda z: eps(z)*ell(z), h)
    b = y_from_words(x, ell, signed)
    assert a == eps(x)*b and a != sp.zeros(4, 1)
    print("labels: 9 refinements, both directions, 48-word Y, two-level trap detected")


def limits():
    # Разделение ошибок в (12) на двух независимых касательных.
    a, b = I[:, 0]*I[:, 1].T, I[:, 0]*I[:, 2].T
    assert all(x*y == sp.zeros(4) for x in (a, b) for y in (a, b))
    for j, k in ((3, 4), (7, 16), (12, 64), (13, 256)):
        u, h = sp.Rational(1, 4**j), sp.Rational(1, 4**k)
        true = I+h*a/2**k
        measured = true+h*b/(k+1)
        length = 4**(k-j)
        folded = measured**length
        assert true**length == I+u*a/2**k
        assert folded-true**length == u*b/(k+1)
        assert (I+u*a/2**j)-true**length == u*(sp.Rational(1, 2**j)-sp.Rational(1, 2**k))*a
    print("products: independent storage and reading errors, gaps 1, 9, 52, 243")


@lru_cache(None)
def field(level, x):
    # Точный ряд (14) в узле x на сетке level.
    f = Q(1)
    b = 8
    while b <= level:
        t = Q(x, 4**(level-b)) % 2
        f += t*t*(2-t)**2 / 4**(5*b//4)
        b *= 4
    assert (f*4**(6*level)).denominator == 1
    return f


def ratio(level, x):
    f = field(level, x)
    return 8**level*(field(level, x-1)+field(level, x+1)-2*f)/f


def missing_levels():
    t = sp.Symbol("t")
    psi = (t*(2-t))**2
    for r in range(3):
        p = psi.diff(t, r)
        assert p.subs(t, 0) == p.subs(t, 2)
    assert sp.expand(psi.diff(t, 2)-12*(t-1)**2+4) == 0
    for l, gap in ((4, 4), (8, 2), (16, 3), (30, 2)):
        k, q = l+gap, 4**gap
        for x in (0, 1, -7):
            folded = [prod(field(k, q*x+s*(a+1))/field(k, q*x+s*a)
                           for a in range(q)) for s in (-1, 1)]
            assert 8**l*(sum(folded)-2) == ratio(l, x)
    for j in (4, 16, 64, 256):
        for level in (j, j+1):
            for x in (-17, -4, 0, 1, 22):
                assert abs(ratio(level, x)) < 8
                assert field(level, x) == field(level+1, 4*x)
                assert prod(field(level+1, y+1)/field(level+1, y)
                            for y in range(4*x, 4*x+4)) == field(level, x+1)/field(level, x)
        assert ratio(2*j, 0) >= 2*2**j
    print("sampled levels pass. Missing levels 8, 32, 128, 512: ratio >= 2^(1+level/2)")


def actual():
    rec = issuer()
    level = 8
    n = 4**level
    m, t = n**6, n**12*2**level

    @lru_cache(None)
    def read(x):
        # Нечётный x[0] нужен только для середины ребра, где считывают K=0.
        frame = [int(b) for b in m*I]
        frame[0] = int(field(level, x[0]//2)*m)
        return tuple(frame+48*[0]+[m, m]+8*[0])

    probes = rec.issued_differences(n, read, rec.late_marker_table(),
                                    widths=(m, t), separate=True)
    assert len(probes) == 74 and all(len(r) == 2 for r in probes)
    assert all(sum(v) == 0 for r in probes for v in r)
    assert ratio(level, 0) == 32
    print("n=65536 at the origin: 148 exact zero changes, S/h^(3/2) = 32")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("These checks require assertions. Run without -O or -OO.")
    columns()
    two_pairs()
    pair_signs()
    label_test()
    limits()
    missing_levels()
    actual()
