"""Д18. Два чтения одной копии. Точные целые после полной суммы (Ск35)."""
from functools import lru_cache
from itertools import permutations, product
from math import isqrt

import mpmath as mp
import numpy as np
import sympy as sp

from check_parity import candidates, issuer, profile, v2

Q = sp.Rational
eta = np.diag([1, -1, -1, -1]).astype(object)
O = (0, 0, 0, 0)
axes = range(4)


def words(f):
    """Четыре циклических начала каждой ориентации, слои от нижнего конца ребра."""
    for a, side in product(axes, (-1, 1)):
        if a == f:
            continue
        path = ((f, 1), (a, side), (f, -1), (a, -side))
        vertices = [O]
        for i, sign in path:
            vertices.append(tuple(x+sign*int(k == i) for k, x in enumerate(vertices[-1])))
        for start, direction in product(axes, (-1, 1)):
            j = start
            edges = []
            for _ in axes:
                m = (j - int(direction < 0)) % 4
                i, sign = path[m]
                x = vertices[j]
                j = (j+direction) % 4
                edges.append((x, vertices[j], i, sign*direction, m == 0))
            yield a, side*direction, vertices[start], edges


def moments(rec):
    """Искомые суммы до ограничения углов на световое семейство."""
    bas = [sp.Matrix(a.astype(int).tolist()) for a in rec.scene.old.bases]
    ng = sp.symbols("p0:24")
    y = sp.Matrix(sp.symbols("y0:4"))
    omega = [sum((g*x for g, x in zip(bas, ng[6*i:6*i+6])), sp.zeros(4)) for i in axes]
    mat = bas[1]
    f = 2
    assert mat[0, f] == mat[f, 0] == 1 and bas[2][0, 3] == bas[2][3, 0] == 1
    lead, row = [0]*3, [0]*3
    count = 0
    for a, sign, pivot, path in words(f):
        count += 1
        x = sum(pivot[:2])
        left, right = sp.zeros(4), sp.zeros(4)
        seen = False
        for start, end, i, eps, at in path:
            if at:
                assert not seen
                seen, local, s = True, omega[i], eps
            elif seen:
                right += eps*omega[i]
            else:
                left += eps*omega[i]
        assert seen
        mid = sp.eye(4)[:, f]/2
        angular = (s*(left*mat+mat*right)+(local*mat+mat*local)/2)*sp.Matrix(eta)
        shift = s*mat*(sp.Matrix(pivot)-mid)*y.T
        start = s*mat*sp.Matrix(eta)
        if x in (0, 1):
            pos = (f, a) if x else (a, f)
            lead[x] += sign*start[pos]
            row[x] += sign*(angular[pos]+shift[pos])
            if x == 0:
                lead[2] += sign*start[f, a]
                row[2] += sign*(angular[f, a]+shift[f, a])
    assert count == 48 and lead == [0, 4, 0]
    assert row == [8*omega[3][0, 3], 4*y[0]-4*omega[1][0, 1], -8*omega[3][0, 3]]
    print("48 words, 24+4 free entries. Moments B0 = -A0 = (0, 8*p20) and A+ = 4, 4*y0-4*p6.")


def calibrated(read, n, mode):
    """Чётный кандидат в E22, слой в полушагах, последний режим на стыке."""
    m = n**6

    @lru_cache(None)
    def data(x):
        old = list(read(x))
        t = x[0]+x[1]
        if t % 2:
            return tuple(old)
        layer = t//2
        touch = ((mode == "stripe" and layer % 3 == 1)
                 or (mode == "even" and layer % 2 == 0)
                 or (mode == "border" and layer % 2 == 0 and x[3] >= 0))
        if mode == "scalar":
            # Ближайшее нечётное в классе 0 либо 1 по модулю n²+1.
            L = n*n+1
            v = L if layer % 2 else 1
            r = v+2*L*((old[0]-v+L)//(2*L))
            assert abs(old[0]-r) <= L and r % 2
            old[:16:5] = [r]*4
            for a in (0, 1):
                step = 2*isqrt(n)
                y = step*((old[66+4*a]+step//2)//step)
                old[66+4*a:68+4*a] = [y, -y]
        if touch:
            u = mp.iv.mpf(1)/32 + mp.iv.mpf(layer)/n
            d = mp.iv.exp(mp.iv.sqrt(mp.iv.mpf(3)/2)/16*u)
            odd, even = candidates(2*m*d/(1+d*d))
            assert odd == old[10] and abs(even-odd) == 1
            old[10] = even
        return tuple(old)

    return data


def center(rec, n, read, a):
    """Прямое произведение четырёх переносов при непостоянном E22."""
    m = n**6
    scale = m*m*isqrt(n)
    bas = [sp.Matrix(t.astype(int).tolist()) for t in rec.scene.old.bases]
    eye = sp.eye(4)

    def advance(x, i, delta):
        return tuple(y+delta*int(k == i) for k, y in enumerate(x))

    @lru_cache(None)
    def frame(x):
        return sp.Matrix(4, 4, read(x)[:16])

    @lru_cache(None)
    def edge(x, i, s):
        end = advance(x, i, 2*s)
        k = 16+24*a+6*i
        raw = read(advance(x, i, s))[k:k+6]
        w = sum((v*g for v, g in zip(raw, bas)), sp.zeros(4))
        rot = (2*m*eye-s*w).inv()*(2*m*eye+s*w)
        B = rot*Q(read(end)[64+a], read(x)[64+a])
        shift = s*(frame(x)+B*frame(end))[:, i]/(2*n*m)
        return end, B, shift

    refs = sp.Matrix(read(O)[66+4*a:70+4*a])
    weights = frame(O).adjugate()
    words_sum = []
    for i, j in permutations(axes, 2):
        for s, t in product((-1, 1), repeat=2):
            x, P, y = O, eye, sp.zeros(4, 1)
            for r, step in ((i, s), (j, t), (i, -s), (j, -t)):
                x, B, v = edge(x, r, step)
                P, y = P*B, y+P*v
            assert x == O
            V = scale*(m*P*sp.Matrix(eta)+y*refs.T)*frame(O).inv().T
            assert v2(int(V[i, j].q)) != 1 and v2(int(V[j, i].q)) != 1
            w = s*t*(weights[i, i]*sp.floor(V[i, j]+sp.S.Half)
                     - weights[j, j]*sp.floor(V[j, i]+sp.S.Half))
            if (i < 2) == (j < 2):
                assert w == 0
            words_sum.append(w)
    assert len(words_sum) == 48 and sum(words_sum) == 0 and any(words_sum)


def signed(x):
    return x-sp.floor(x+sp.S.Half)


def bezout(x, y):
    a, b, c, d = 1, 0, 0, 1
    while y:
        k = x//y
        x, y = y, x-k*y
        a, b, c, d = c, d, a-k*c, b-k*d
    return x, a, b


def nearest(value):
    return sp.floor(value+sp.S.Half)


def recover(weights, q, ideal, box):
    """Решётка всех трёх целых сумм по слоям, евклидово приведение в размерности 2."""
    x, y, z = (v**3 for v in weights)
    g, u, v = bezout(x, y)
    d, a, b = bezout(g, z)
    assert q % d == 0
    out = (q//d)*sp.Matrix([a*u, a*v, b])
    one = sp.Matrix([y//g, -x//g, 0])
    two = sp.Matrix([-u*(z//d), -v*(z//d), g//d])
    while True:
        if one.dot(one) > two.dot(two):
            one, two = two, one
        if 2*abs(one.dot(two)) <= one.dot(one):
            break
        two -= nearest(one.dot(two)/one.dot(one))*one
    assert one.dot(one) > (4*box)**2
    oth = two-(one.dot(two)/one.dot(one))*one
    out += nearest(oth.dot(ideal-out)/oth.dot(oth))*two
    out += nearest(one.dot(ideal-out)/one.dot(one))*one
    assert max(abs(v) for v in ideal-out) <= box
    assert sp.Matrix([x, y, z]).dot(out) == q
    return out


def main():
    rec = issuer()
    moments(rec)
    j = 8
    n, m, scale = 4**j, 4**(6*j), 2**(25*j)
    bound = 16*192*3*(16*scale)**3*(n//16)**4
    markers = rec.late_marker_table()
    for height in (0, 1):
        read = profile(j, height)
        sources = {k: calibrated(read, n, k) for k in ("base", "stripe", "even", "border", "scalar")}
        rows = {}
        for k, data in sources.items():
            for a in (0, 1):
                center(rec, n, data, a)
            rows[k] = rec.issued_differences(n, data, markers, widths=(m, scale))
            assert len(rows[k]) == 74 and all(len(row) == 2 for row in rows[k])
            assert max(abs(v) for row in rows[k] for v in row) < bound
        x1 = (2, 0, 0, 0)
        r0, r1 = Q(read(O)[0], m), Q(read(x1)[0], m)
        s0 = sources["even"](O)[10]-read(O)[10]
        s1 = sources["stripe"](x1)[10]-read(x1)[10]
        maximum = [0]*4
        for a, step in product((0, 1), (-1, 1)):
            idx = 29+24*a
            side = int(step > 0)
            y1 = r1*read(x1)[66+4*a]/m
            p1 = n*Q(read((1, 0, 0, 0))[16+24*a], m)
            t0 = n*Q(read(O)[36+24*a], m)
            stripe = rows["stripe"]
            yr = step*(stripe[idx][side]-stripe[idx+7][side])/(16*scale**3*r1**3)
            zr = step*(rows["even"][idx][side]-rows["base"][idx][side])/(16*scale**3*r0**3)
            H = -signed(yr+4*s1*isqrt(n)/r1**2)*isqrt(n)*r1**2/s1
            U = -signed(zr)*isqrt(n)*r0**2/s0
            maximum[0] = max(maximum[0], abs(H-(4*y1-4*p1)))
            maximum[1] = max(maximum[1], abs(U-8*t0))
            L = n*n+1
            rho = sources["scalar"](O)[0]
            scale_int = 16*(scale//m)**3
            val, remainder = divmod(step*rows["scalar"][idx][side], scale_int)
            assert remainder == 0
            mod = L**3
            factor = pow(rho, -3, mod)
            z0 = (val*factor+mod//2) % mod-mod//2
            signal = -Q(rho*n*z0, scale)
            maximum[2] = max(maximum[2], abs(signal-16*t0))
            raw = [read((k, 0, 0, 0))[0] for k in (-2, 0, 2)]
            val, remainder = divmod(step*rows["base"][idx][side], scale_int)
            assert remainder == 0
            ideal = sp.Matrix([-Q(8*scale, raw[0]), 0, Q(8*scale, raw[2])])
            base = recover(raw, val, ideal, j*scale//(n*m))
            maximum[3] = max(maximum[3], abs(-Q(raw[1]*n*base[1], scale)-16*t0))
            assert rows["base"][idx][side] == rows["base"][idx+7][side]
            if a == 0 and step == 1:
                assert abs(U) > Q(1, 10)
        assert max(maximum) < Q(4, n)
        print(f"n={n}, height={height}. Five stencils, 2 x 48 center words per stencil, zero totals, no ties.")
        print("All 148 sides per stencil pass. Both signs and markers, maximum errors (stripe, even, scalar, unchanged) x 10^9 rounded up:",
              *(int(sp.ceiling(v*10**9)) for v in maximum))
    print("Control: with the unchanged scalar frame the reflected totals coincide exactly.")


if __name__ == "__main__":
    main()
