"""Д18. Целые цены при группировке только по началу. См. ONE_ORIGIN_RU.md."""
from functools import lru_cache
from itertools import permutations, product
from math import gcd

import numpy as np
import sympy as sp

from check_origin_row import I, ETA, J, M, N, O, R, T, mixed_data, norm
from check_parity import issuer, profile


axes = range(4)
signs = (-1, 1)
pairs = ((0, 1), (0, 2), (1, 2), (0, 3))
directions = [(i, s, j, t) for i, j in permutations(axes, 2)
              for s, t in product(signs, repeat=2)]


def sample(a, c):
    """(1), включая варианты с отрицательным направлением."""
    offset = [(a[i, 1] - a[i, -1]) / 2 for i in axes]
    avg = [sum(a[i, s] for s in signs) / 2 for i in axes]
    p = {(i, j): N * (avg[i] + avg[j] + sum(
        c[i, s, j, t] for s, t in product(signs, repeat=2)) / 4)
         for i, j in pairs}
    c0 = (p[0, 1] + p[0, 2] - p[1, 2]) / 2
    coeff = [c0] + [p[0, i] - c0 for i in range(1, 4)]
    return sp.Matrix(offset), sp.Matrix([sum(coeff) / 4 - 3*z/2 for z in coeff])


def moments():
    """Первый порядок на всех словах, не связывая Y с W до свёртки."""
    g = sp.Matrix([[7, 1, -2, 1], [1, -3, 0, 1],
                   [-2, 0, -4, 1], [1, 1, 1, -5]])
    b = sp.Matrix(sp.symbols("b0:4"))
    w = g*b
    y = sp.Matrix(sp.symbols("y0:4"))
    gamma = [sp.Matrix(4, 4, lambda k, j: (k+1)*(i+2)*(j+2) + k-i-j)
             for i in axes]
    p = [gamma[i] + I[:, i]*w.T - b*g[i, :] for i in axes]
    # На всех направлениях, кроме одного, частота pi.
    field = lambda x: (-1)**sum(x[1:]) * (1 + sp.sin(sp.pi*x[0]/2))
    a = {(i, s): sp.S.Zero for i in axes for s in signs}
    c = {(i, s, j, t): sp.S.Zero for i, j in pairs for s, t in product(signs, repeat=2)}
    bare = dict(c)
    for i, s, j, t in directions:
        steps = [s*I[:, i], t*I[:, j], -s*I[:, i], -t*I[:, j]]
        pos = sp.zeros(4, 1)
        for m in range(3):
            pos += steps[m]
            delta = field(list(pos))-field(list(sp.zeros(4, 1)))
            edge = steps[m]+steps[m+1]
            shift = (sum((x*q for x, q in zip(pos, p)), sp.zeros(4))+delta*I)*edge
            value = s*t*(shift[i]*y[j]-shift[j]*y[i])/N
            if m in (0, 2):
                a[(i, s) if m == 0 else (j, t)] -= value/12
            else:
                key = (i, s, j, t) if i < j else (j, t, i, s)
                if key in c:
                    c[key] -= value/2
                    bare[key] -= s*t*delta*(edge[i]*y[j]-edge[j]*y[i])/(2*N)
    _, v = sample(a, c)
    H = sp.Matrix([gamma[i].trace()*y[i]-(gamma[i]*y)[i] for i in axes])
    expected = -H/2 + 3*w.multiply_elementwise(y)/2 - b.multiply_elementwise(g*y)/2
    assert (v-expected).applyfunc(sp.expand).is_zero_matrix
    assert sum(H).expand() == 0
    assert (v+H/2).xreplace(dict(zip(y, b))).applyfunc(sp.expand) == (
        b.multiply_elementwise(w)).applyfunc(sp.expand)
    assert not sample({k: sp.S.Zero for k in a}, bare)[1].applyfunc(sp.expand).is_zero_matrix
    for root in product((0, 1), repeat=4):
        u = sp.Matrix(root)
        assert u.multiply_elementwise(ETA*u) == ETA*u
    print("48 words, frozen first moment and 4 quadratics OK; diagonals alone fail")


def actual(rec, read, name):
    """Сверка с исходной суммой без разбиения по меркам."""
    markers = rec.late_marker_table()
    rows = rec.issued_differences(N, read, markers, widths=(M, T))
    assert len(rows) == 74 and max(abs(z) for pair in rows for z in pair) < (
        16*192*3*(16*T)**3*(N//16)**4)
    unit = np.eye(4, dtype=object)
    eta = np.diag([1, -1, -1, -1]).astype(object)
    gen = np.asarray(rec.scene.old.bases, dtype=int).astype(object)

    @lru_cache(None)
    def frame(x):
        raw = read(x)[:16]
        adj, det = rec.adjugate4(raw)
        assert det > 0
        return np.array(raw, dtype=object).reshape(4, 4), adj, det

    @lru_cache(None)
    def edge(x, i, s, mark, du, dv):
        point = rec.move(x, i, 2*s)
        k = 16+24*mark+6*i
        u = read(rec.move(x, i, s))[k:k+6]
        K = sum((val*m for val, m in zip(u, gen)), start=np.zeros((4, 4), dtype=object))
        adj, det = rec.adjugate4(tuple((2*M*unit-s*K).flat))
        a = (read(point)[64+mark]+dv)*(adj @ (2*M*unit+s*K))
        den = (read(x)[64+mark]+du)*det
        step = np.zeros((5, 5), dtype=object)
        step[:4, :4], step[4, 4] = 2*N*M*a, 2*N*M*den
        step[:4, 4] = s*(den*frame(x)[0][:, i]+a @ frame(point)[0][:, i])
        return step//gcd(*step.flat)

    @lru_cache(None)
    def price(x, mark, i, s, j, t, q=None, shift=0):
        adj, det = frame(x)[1:]
        y = np.array(read(x)[66+4*mark:70+4*mark], dtype=object)
        inlet = np.vstack([M*eta @ adj.T, y @ adj.T])
        z, path = x, []
        for a, sign in ((i, s), (j, t), (i, -s), (j, -t)):
            w = rec.move(z, a, 2*sign)
            path.append(edge(z, a, sign, mark, shift*int(z == q), shift*int(w == q)))
            z = w
        assert z == x
        h = (path[0] @ path[1]) @ (path[2] @ path[3])
        num, den = h[:4] @ inlet, h[4, 4]*det
        counts = (2*T*num+den)//(2*den)
        assert max(abs(x) for x in counts.flat) < 8*T
        val = exact = 0
        for m in (i, j):
            l, sign = markers[(i, s), (j, t), m]
            val += sign*(adj[m] @ counts[:, l])
            exact += sign*(adj[m] @ num[:, l])
        return 2*(2*T//M)**3 * val, R(exact, den*M**3)

    def corners(i, s, j, t):
        yield O
        yield rec.move(O, i, 2*s)
        yield rec.move(O, j, 2*t)
        yield rec.move(rec.move(O, i, 2*s), j, 2*t)

    complete = sum(price(O, mark, *w)[0] for mark in range(2) for w in directions)
    global_delta = []
    channel = []
    for mark in range(2):
        a, c = {}, {}
        delta = [0, 0]
        group = {}
        for w in directions:
            for q in corners(*w):
                # Если изменяемая буква в 0, то начало x = -q.
                x = tuple(-v for v in q)
                base = price(x, mark, *w)[0]
                for side, sign in enumerate(signs):
                    delta[side] += price(x, mark, *w, O, sign)[0]-base
                if q != O:
                    # То же при x=0 и смещённой букве. Все прочие слова сокращаются.
                    n0, v0 = price(O, mark, *w)
                    n1, v1 = price(O, mark, *w, q, 1)
                    oldn, oldv = group.get(q, (0, sp.S.Zero))
                    group[q] = oldn + n1-n0, oldv + v1-v0
        assert len(group) == 32
        assert delta == list(rows[64+mark])
        global_delta.extend(delta)
        for q, (count, exact) in group.items():
            frame0 = [k for k in axes if q[k]]
            d = R(2*N*M*count, (2*T)**4)
            assert abs(d - 2*N*M*exact) < R(1024*N*M, T)
            i = frame0[0]
            if len(frame0) == 1:
                a[i, q[i]//2] = -d/12
            elif tuple(frame0) in pairs:
                j = frame0[1]
                c[i, q[i]//2, j, q[j]//2] = -d/2
        assert len(a) == 8 and len(c) == 16
        channel.append(sample(a, c))
    if name == "mixed":
        # Начало u=0, производная фона равна 0, d=ell=1.
        P = sp.eye(4)
        P[2, 0], P[3, 1] = R(1, 8), R(-1, 4)
        g = P.T*ETA*P
        for (a, v), slope in zip(channel, (R(3, 80), -R(1, 20))):
            w = slope*P.T*sp.Matrix([1, R(1, 3), R(2, 3), R(2, 3)])
            b = g.inv()*w
            assert b.dot(w) == 0 and norm(b.multiply_elementwise(w)) > R(1, 1000)
            assert norm(a-4*b) < R(1, N)
            assert norm(v-4*b.multiply_elementwise(w)) < R(1, N)
    else:
        assert complete == 0
        if name.startswith("blind"):
            assert not any(global_delta) and not any(z for row in rows for z in row)
            assert all(v == sp.zeros(4, 1) and a == read(O)[67]*I[:, 1]/M
                       for a, v in channel)
    print(name, "148/148, 2 marks, 33 origins, both signs agree with old global totals")
    return channel


def sublattice():
    """Подсчёт выделенных начал в клетках и точная факторизация фильтра."""
    x, y, z = sp.symbols("x y z")
    base = (3+x+x**2+3*x**3)*(1+y)*(1+z)/32
    extra = (9+6*x-5*x**2+6*x**3+9*x**4)/25
    extra *= sp.prod(1-t+t**2 for t in (x, y, z))
    target = (27+73*x**3+73*x**6+27*x**9)*(1+y**3)*(1+z**3)/800
    assert sp.expand(base*extra-target) == 0 and extra.subs({x: 1, y: 1, z: 1}) == 1
    offsets = sp.Poly(target, x, y, z).monoms()
    assert len(offsets) == 16
    def vec(i, s, j=None, t=0):
        return tuple(s*int(i == l) + t*int(j == l) for l in axes)
    direct = {vec(i, s) for i in axes for s in signs}
    support = {O} | direct | {vec(*w) for w in directions}
    trials = direct | {vec(i, s, j, t) for i, j in pairs for s, t in product(signs, repeat=2)}
    assert len(support) == 33 and len(trials) == 24
    def count(q, mod=3):
        return sum(all((q[i]-v[i]+int(i == 0)) % mod == 0 for i in axes) for v in support)
    residues = {q: count(q) for q in product(range(3), repeat=4)}
    assert max(residues.values()) == 1 and sum(residues.values()) == 33
    assert count(O, 2) == 2
    for corner in product(range(3), repeat=3):
        starts = {(-1,) + tuple(u+(-u)%3+i for i, u in zip(b, corner)) for b in offsets}
        assert all(all(0 <= x-u < 16 for x, u in zip(s[1:], corner)) for s in starts)
        queries = {tuple(s[i]+v[i] for i in axes) for s in starts for v in trials}
        assert len(queries) == 384 and max(q[0] for q in queries) == 0
        assert all(residues[tuple(u % 3 for u in q)] == 1 for q in queries)
    print("period 3: 384 offsets, one subtotal and exact filter; period 2 overlaps")


def main():
    sublattice()
    moments()
    rec = issuer()
    actual(rec, mixed_data(), "mixed")
    a = actual(rec, profile(J, 0), "parity0")
    b = actual(rec, profile(J, 1), "parity1")
    assert a[0][0] != b[0][0]
    def blind(x, sign):
        u = sign*M*(-1)**(sum(x)//2)
        return tuple([int(c*M) for c in I] + [0]*48 + [M]*2 + [0, u, 0, 0]*2)
    for sign in (0, -1, 1):
        actual(rec, lambda x: blind(x, sign), "blind%+d" % sign)
    print("all 148 increments zero at either parity; single-origin responses 0, -1, +1")


if __name__ == "__main__":
    main()
