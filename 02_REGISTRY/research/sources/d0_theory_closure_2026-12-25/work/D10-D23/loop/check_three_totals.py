"""Д18. Три приращения и снятие целочисленной неопределённости по Ск35."""
from functools import lru_cache
from itertools import product
from math import comb, gcd, isqrt

import mpmath as mp
import numpy as np
import sympy as sp

from check_parity import issuer

Q = sp.Rational
unit = np.eye(4, dtype=object)
eta = np.diag([1, -1, -1, -1]).astype(object)
O = (0, 0, 0, 0)
layers = range(-1, 3)
axes = range(4)
offsets = ((0, 0, 2), (2, 0, 1), (2, 1, 1))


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
    """Проверка нулевого и первого моментов для 24+4 свободных компонент."""
    bas = [sp.Matrix(a.astype(int).tolist()) for a in rec.scene.old.bases]
    z = sp.Symbol("z")
    ng = sp.symbols("p0:24")
    y = sp.Matrix(sp.symbols("y0:4"))
    omega = [sum((g*x for g, x in zip(bas, ng[6*i:6*i+6])), sp.zeros(4)) for i in axes]
    zero, first = [], []
    for f in (0, 2):
        mat = bas[int(f == 2)]
        lead = {k: 0 for k in layers}
        row = {k: 0 for k in layers}
        for a, sign, pivot, path in words(f):
            x = sum(pivot[:2])
            left, right = sp.zeros(4), sp.zeros(4)
            seen = False
            for start, end, i, eps, at in path:
                k = min(sum(start[:2]), sum(end[:2]))
                p = z**k*omega[i]
                if at:
                    assert not seen
                    seen, local, s = True, p, eps
                elif seen:
                    right += eps*p
                else:
                    left += eps*p
            assert seen
            mid = sp.eye(4)[:, f]/2
            angular = (s*(left*mat+mat*right)+(local*mat+mat*local)/2)*sp.Matrix(eta)
            shift = s*mat*(sp.Matrix(pivot)-mid)*y.T*z**x
            start = s*mat*sp.Matrix(eta)
            lead[x] += sign*(start[f, a]-start[a, f])
            row[x] += sign*(angular[f, a]-angular[a, f]+shift[f, a]-shift[a, f])
        zero.append(lead)
        first.append(row)
    assert [list(v.values()) for v in zero] == [[4, 4, -4, -4], [-8, 0, 8, 0]]
    total = {}
    for l in layers:
        assert 2*zero[0][l]+zero[1][l]+zero[1].get(l-1, 0) == 0
        total[l] = sp.expand(2*first[0][l]+first[1][l]+z*first[1].get(l-1, 0))
    weighted = sum((k-Q(1, 2))*total[k] for k in layers)
    assert sp.expand(weighted.subs(z, 1)) == 0
    P, T, b = sp.symbols("P T b")
    U = [0]*24
    for i in (0, 6):
        U[i] = P
    for i in (13, 15, 20, 22):
        U[i] = T
    sub = dict(zip(ng+tuple(y), U+[4*b, -4*b, 0, 0]))
    rows = [sp.expand(total[k].subs(sub)) for k in layers]
    assert all(
        sp.expand(x-v) == 0 for x, v in zip(rows, (
            -8*(P+b)/z, -8*P+32*T*z-16*T+8*b, -8*P-16*T*z+32*T+8*b*z, -8*P*z-8*b*z*z)))
    assert sp.expand(weighted.diff(z).subs(z, 1).subs(sub)+24*P+24*T+32*b) == 0
    print("3 old probes: four layer constants cancel, all 28 columns vanish at z=1")
    print("derivative on longitudinal inputs: -24 P -24 T -32 b")


def sample(j, spin):
    """Два наклона, совпадающие в центре, с добавками в независимых буквах."""
    n = 4**j
    m = n**6
    h = mp.mpf(1)/n
    c, speed = mp.mpf(1)/16, 3
    gamma = mp.sqrt(mp.mpf(3)/2)*c
    u0 = mp.mpf(1)/32
    def round_m(v):
        return int(mp.nint(v*m))

    @lru_cache(None)
    def read(k):
        u = u0+k*h/2
        R = mp.sech(gamma*u)
        q = -gamma*mp.tanh(gamma*u)
        t = speed*(u-u0)
        b = (c*mp.cos(t), spin*c*mp.sin(t))
        phi = (c*mp.sin(t)/speed, spin*c*(1-mp.cos(t))/speed)
        a = [0]*74
        a[0:16:5] = [round_m(R)]*4
        for k, v in enumerate(b):
            first = 16+24*k
            for p in (0, 6, 13, 15, 20, 22):
                a[first+p] = round_m(h*(q+v))
            a[64+k] = round_m(mp.exp(phi[k]))
            a[66+4*k:68+4*k] = round_m(4*v/R), -round_m(4*v/R)
        a[40+4] += round_m(h**mp.mpf('2.5')/512)
        a[72] += round_m(h**mp.mpf('1.5')/512)
        assert a[44] and a[72]
        return tuple(a)
    normal = lambda k: Q(round_m(mp.sech(gamma*(u0+k*h/2))**3), m)
    return read, normal, -480*c*speed*(-gamma*mp.tanh(gamma*u0))/mp.sech(gamma*u0)


def layers_from_price(rec, n, read):
    m, scale = n**6, n**12*isqrt(n)
    basis = [a.astype(int).astype(object) for a in rec.scene.old.bases]

    @lru_cache(None)
    def link(k, l, i, s, trial):
        p = 40+6*i
        a = list(read(k+l)[p:p+6])
        if trial:
            a[int(i == 2)] += 1
        K = sum((u*v for u, v in zip(a, basis)), np.zeros((4, 4), dtype=object))
        adj, d = rec.adjugate4(tuple((2*m*unit-s*K).flat))
        rot = read(2*l)[65]*(adj @ (2*m*unit+s*K))
        den = read(2*k)[65]*d
        g = np.zeros((5, 5), dtype=object)
        g[:4, :4], g[4, 4] = 2*n*m*rot, 2*n*m*den
        g[:4, 4] = s*(read(2*k)[0]*den*unit+read(2*l)[0]*rot)[:, i]
        return g//gcd(*g.flat)

    @lru_cache(None)
    def trial(i, f):
        digits = {k: 0 for k in layers}
        for l, sign, pivot, edges in words(f):
            t = sum(pivot[:2])
            start = read(2*(i+t))
            inlet = np.vstack((m*eta, np.array(start[70:74], dtype=object)))
            for jump in (0, 1):
                H = np.eye(5, dtype=object)
                for x, y, axis, s, changed in edges:
                    k, k1 = i+sum(x[:2]), i+sum(y[:2])
                    H = H @ link(k, k1, axis, s, jump*changed)
                A = H[:4, :] @ inlet
                D = start[0]*H[4, 4]
                col = (2*scale*A+D)//(2*D)
                assert max(map(abs, col.flat)) < 8*scale
                digits[t] += (2*jump-1)*sign*(col[f, l]-col[l, f])
        value = 16*(scale//m)**3*sum(read(2*(i+k))[0]**3*v for k, v in digits.items())
        return value, digits

    return trial


def d4(v):
    return [sum((-1)**k*comb(4, k)*v[i+k] for k in range(5)) for i in range(len(v)-4)]


def lift(data):
    x = [0]*4
    for r in d4(data):
        x.append(r-sp.floor(r+Q(1, 2))-x[-4]+4*x[-3]-6*x[-2]+4*x[-1])
    return x


def arithmetic(rec):
    j = 19
    n = 4**j
    m, scale = n**6, n**12*isqrt(n)
    mp.mp.dps = 115
    signals = []
    for spin in (-1, 1):
        read, normal, expected = sample(j, spin)
        trial = layers_from_price(rec, n, read)
        rows = rec.issued_differences(n, lambda x: read(x[0]+x[1]), rec.late_marker_table(),
                                      widths=(m, scale))
        bound = 16*192*3*(16*scale)**3*(n//16)**4
        assert len(rows) == 74 and max(abs(v) for row in rows for v in row) < bound
        for f, slot in ((0, 40), (2, 53)):
            assert trial(0, f)[0] == rows[slot][1]
        observed, true = [], []
        for i in range(-4, 5):
            value, integer = 0, 0
            for f, offset, weight in offsets:
                raw, digits = trial(i+offset, f)
                value += weight*raw
                integer += weight*sum(digits.values())
            number = Q(value, 16*scale**3)/normal(2*i+1)
            observed.append(number)
            true.append(number-integer)
        x = lift(observed)
        assert max(abs(v) for v in d4(true)) < Q(1, 4)
        assert d4(x) == d4(true)
        assert max(abs(v) for v in d4(observed)) > 1
        assert d4(lift([v+(-1)**k*(k+3)**5 for k, v in enumerate(observed)])) == d4(true)
        bad = list(observed)
        bad[4] += Q(1, 4)
        assert d4(lift(bad)) != d4([z+(Q(1, 4) if k == 4 else 0)
                                     for k, z in enumerate(true)])
        signals.append(true[4]/(n**3*isqrt(n)))
    a = signals[1]-signals[0]
    assert abs(mp.mpf(int(a.p))/int(a.q)-expected) < mp.mpf('1e-7')
    print("2 profiles: 148 sides pass, both full integer sums agree with old issuer")
    print("9 values each: exact fourth differences, excess error detected")
    print("opposite slopes: coefficient -240 q/R verified")


def obstruction(rec):
    """Критическая точность h^(9/2). При прежних допусках четвёртая разность ошибается."""
    j = 19
    n = 4**j
    m, scale = n**6, n**12*isqrt(n)
    c = mp.mpf(1)/16
    gamma = mp.sqrt(mp.mpf(3)/2)*c
    step = mp.mpf(1)/n
    yunit = 2*isqrt(n)
    theta = (2, 1, 0)
    u0 = mp.mpf(1)/32

    def odd(v):
        return 2*int(mp.floor(m*v/2))+1

    @lru_cache(None)
    def read(k):
        u = u0+k*step/2
        R = mp.sech(gamma*u)
        q = -gamma*mp.tanh(gamma*u)
        a = [0]*74
        a[:16:5] = [odd(R)]*4
        for mark, slope in enumerate((c, mp.mpf(0))):
            for t in (0, 6, 13, 15, 20, 22):
                a[16+24*mark+t] = odd(step*(q+slope))
            a[64+mark] = odd(mp.exp(u*slope))
            bump = mark*step**mp.mpf('4.5')*theta[(k//2) % 3]*R/(324*q)
            y = yunit*int(mp.nint(4*(slope+bump)*m/(R*yunit)))
            a[66+4*mark:68+4*mark] = y, -y
        return tuple(a)

    trial = layers_from_price(rec, n, read)
    signal = []
    for i in range(10):
        full = extra = 0
        for f, shift, weight in offsets:
            raw, digits = trial(i+shift, f)
            full += weight*raw
            extra += weight*sum(digits.values())
        u = u0+(2*i+1)*step/2
        norm = Q(int(mp.nint(m*mp.sech(gamma*u)**3)), m)
        signal.append(Q(full, 16*scale**3)/norm-extra)
    marks = d4(signal)
    for i, x in enumerate(marks):
        assert abs(x-Q((2, -1, -1)[i % 3], 3)) < Q(1, 100)
    assert [int(sp.floor(x+Q(1, 2))) for x in marks] == [1, 0, 0]*2
    for k in range(3):
        rows = rec.issued_differences(n, lambda x: read(x[0]+x[1]+2*k),
                                      rec.late_marker_table(), widths=(m, scale))
        assert max(abs(v) for row in rows for v in row) < 16*192*3*(16*scale)**3*(n//16)**4
    print("critical perturbation: 3 x 148 pass, errors in integer recovery [1,0,0] twice")


if __name__ == "__main__":
    recorder = issuer()
    moments(recorder)
    arithmetic(recorder)
    obstruction(recorder)
