"""Д18, ISSUED §1. Выдача столбцов до свёртки и сравнение с целыми приращениями.

Используются центры из соседних check_gaps.py и check_parity.py.
"""
from functools import lru_cache
from itertools import permutations, product
from math import factorial, gcd, isqrt

import numpy as np
import sympy as sp

import check_parity
import check_gaps

J = 8
N = 4**J
M = N**6
T = N**12*isqrt(N)
O = (0, 0, 0, 0)
ETA = sp.diag(1, -1, -1, -1)
I = sp.eye(4)
R = sp.Rational


def norm(x):
    return max(map(abs, x))


def mixed_data():
    # Нулевая по центру световая координата u=nu^t P x, g=R(u)^2 P^t eta P.
    # Постоянный смешанный репер L P. Обе ненулевые волны имеют разные знаки.
    P = sp.eye(4)
    P[2, 0], P[3, 1] = R(1, 8), R(-1, 4)
    L = sp.eye(4)
    for i in (1, 2, 3):
        boost = sp.eye(4)
        boost[0, 0] = boost[i, i] = R(5, 4)
        boost[0, i] = boost[i, 0] = R(3, 4)
        L = L*boost
    assert L.T*ETA*L == ETA and L.det() == P.det() == 1
    nu = sp.Matrix([1, R(1, 3), R(2, 3), R(2, 3)])
    v = ETA*nu
    slopes = (R(3, 80), -R(1, 20))
    assert nu.dot(v) == 0 and sum(b*b for b in slopes) == R(1, 256)
    G = P.T*ETA*P
    assert G[0, 0] > 0 and G.inv()[0, 0] > 0 and G[0, 2] and G[1, 3]
    assert all((L*P).inv()[:, 0]) and all(P.inv()*v)
    generators = [L*(P[:, i]*nu.T-v*P[:, i].T*ETA)*L.inv() for i in range(4)]
    positions = ((0, 1), (0, 2), (0, 3), (2, 1), (3, 1), (3, 2))
    assert all(K.T*ETA+ETA*K == sp.zeros(4) for K in generators)
    gamma2 = R(3, 512)

    @lru_cache(None)
    def read(x):
        # Все узлы запроса внутри |u|<1/4096. Считаем рациональные отрезки
        # рядов до порядка 10. Остаток каждой экспоненты меньше 2*(1/32768)^11.
        u = nu.dot(P*sp.Matrix(x))/(2*N)
        assert abs(u) < R(1, 4096) and gamma2 < R(1, 64)
        assert 2*M*R(1, 32768)**11 < R(1, 10**18)
        z = gamma2*u*u
        ch = sum(z**i/factorial(2*i) for i in range(6))
        sh = sum(z**i/factorial(2*i+1) for i in range(6))
        q = -gamma2*u*sh/ch
        fields = list(L*P/ch)
        for b in slopes:
            for generator in generators:
                fields.extend((q+b)*generator[i, j]/N for i, j in positions)
        fields.extend(sum((b*u)**i/factorial(i) for i in range(11)) for b in slopes)
        for b in slopes:
            fields.extend(4*b*ch*L*v)
        assert len(fields) == 74 and norm(fields) < 4
        return tuple(int(sp.floor(M*y+R(1, 2))) for y in fields)

    return read


def raw_words(rec, read, mark, inc, markers, pivot=1):
    # Пересчитываем (Ск21–23) до применения маркера. Вся арифметика целая.
    axes = np.eye(4, dtype=object)
    eta = np.diag([1, -1, -1, -1]).astype(object)
    gen = np.asarray(rec.scene.old.bases, dtype=int).astype(object)

    @lru_cache(None)
    def node(x):
        row = list(read(x))
        if x == O:
            row[pivot] += inc  # Одна буква e_0i во всех вхождениях того же начала.
        return np.array(row, dtype=object)

    @lru_cache(None)
    def frame(x):
        return node(x)[:16].reshape((4, 4))

    @lru_cache(None)
    def step(x, axis, sign):
        y = rec.move(x, axis, 2*sign)
        k = 16+24*mark+6*axis
        coeff = node(rec.move(x, axis, sign))[k:k+6]
        K = sum(w*U for w, U in zip(coeff, gen))
        adj, det = rec.adjugate4(tuple((2*M*axes-sign*K).flat))
        A = node(y)[64+mark]*(adj @ (2*M*axes+sign*K))
        den = node(x)[64+mark]*det
        g = np.zeros((5, 5), dtype=object)
        g[:4, :4], g[4, 4] = 2*N*M*A, 2*N*M*den
        g[:4, 4] = sign*(den*frame(x)[:, axis]+A @ frame(y)[:, axis])
        return y, g//gcd(*g.flat)

    @lru_cache(None)
    def inlet(x):
        adj, det = rec.adjugate4(tuple(frame(x).flat))
        y = node(x)[66+4*mark:70+4*mark]
        return adj, det, np.vstack([M*eta @ adj.T, y @ adj.T])

    total, reports = 0, {}
    for i, j in permutations(range(4), 2):
        for s, t, a, b in product((-1, 1), (-1, 1), range(2), range(2)):
            # Все затронутые начала, по четырём углам данного квадрата.
            x = rec.move(rec.move(O, i, -2*s*a), j, -2*t*b)
            p, first = step(x, i, s)
            q, second = step(p, j, t)
            p, third = step(q, i, -s)
            end, fourth = step(p, j, -t)
            assert end == x
            H = (first @ second) @ (third @ fourth)
            adj, det, Z = inlet(x)
            num = H[:4] @ Z
            den = H[4, 4]*det
            counts = (2*T*num+den)//(2*den)
            assert den > 0 and max(map(abs, counts.flat)) < 8*T
            if x == O and i == pivot:
                # Последний положительный и первый отрицательный ответы
                # [k-8T+1/2 <= T*V]. До умножения на полярность.
                last = counts+8*T-1
                assert ((2*(last-8*T)+1)*den <= 2*T*num).all()
                assert ((2*(last-8*T)+3)*den > 2*T*num).all()
                V = sp.Matrix(num.tolist())/den
                issued = sp.Matrix(counts.tolist())/T
                assert norm(issued-V) <= R(1, 2*T)
                reports[j, s, t] = sp.Matrix(H.tolist())/H[4, 4], V, issued
            assert markers[(i, s), (j, t), i] == (j, s*t)
            assert markers[(i, s), (j, t), j] == (i, -s*t)
            total += s*t*((adj[i] @ counts[:, j])-(adj[j] @ counts[:, i]))
    assert len(reports) == 12
    return 2*(2*T//M)**3*total, reports


def experiment(rec, read, negative=False):
    # Подлинная выдача разделяет мерки до сложения. Сверяем знак и величину
    # обоих приращений e_01 на каждой мерке, затем старую границу всех 148.
    markers = rec.late_marker_table()
    rows = rec.issued_differences(N, read, markers,
                                  widths=(M, T), separate=True)
    assert len(rows) == 74 and all(len(row) == 2 for row in rows)
    slots = 16*192*3*(16*T)**3*(N//16)**4
    assert R(slots, 32*(2*T)**4//N**8) == R(9, 8*isqrt(N))
    assert max(abs(sum(side)) for row in rows for side in row) < slots
    source = read(O)
    e = sp.Matrix(4, 4, source[:16])/M
    g = e.T*ETA*e
    r0, r1 = I[:, 0], I[:, 1]
    snapshots = []
    for mark in (0, 1):
        y = sp.Matrix(source[66+4*mark:70+4*mark])/M
        Y = e.inv()*y
        center, baseline = raw_words(rec, read, mark, 0, markers)
        for inc in (-1, 1):
            changed, new = raw_words(rec, read, mark, inc, markers)
            assert changed-center == rows[1][int(inc > 0)][mark]
            if not negative:
                assert center == 0  # Проверенные центральные суммы GAPS и PARITY.
            delta = R(inc, M)
            ep = e+delta*r0*r1.T
            selected_y, cols = [None]*4, [None]*4
            for key, (H, V, C) in baseline.items():
                j, s, t = key
                Hp, Vp, Cp = new[key]
                assert H[:4, :4] == Hp[:4, :4]
                assert Hp[:4, 4]-H[:4, 4] == s*delta*r0/(2*N)
                assert Vp*ep.T-V*e.T == s*delta*r0*y.T/(2*N)
                assert (Vp-V)/delta == s*r0*Y.T/(2*N)-Vp*r1*r0.T*e.inv().T
                assert norm(V-ETA*e.inv().T) < R(2, N*N)
                exact = 2*s*N*((Vp-V)[0, :]/delta+Vp[0, 1]*V[0, :])
                naive = 2*s*N*(Cp-C)[0, :]/delta
                result = naive+2*s*N*Cp[0, 1]*C[0, :]
                assert norm(result-exact) <= R(2*N*(M+8), T)
                assert norm(result-Y.T) <= R(16, N)
                assert norm((C.T*ETA*C).inv()-g) <= R(128, N*N)
                if negative:
                    assert abs(naive[1]-Y[1]) > N
                    assert all(abs(naive[q]-Y[q]) > N//4 for q in range(4))
                if key == (2, 1, 1) and inc == 1:
                    snapshots.append((C[0, :], Cp[0, :], result))
                if s == 1 and t == (-1 if j == 0 else 1):
                    # Если читаются лишь столбцы осей данной петли.
                    for q in ((0,) if j == 0 else (1, 2) if j == 2 else (3,)):
                        selected_y[q] = result[q]
                        cols[q] = C[:, q]
            assert norm(sp.Matrix(selected_y)-Y) <= R(16, N)
            basis = sp.Matrix.hstack(*cols)
            assert norm((basis.T*ETA*basis).inv()-g) <= R(128, N*N)
        # Циклический вариант RAISED: сами два числа участвующего столбца.
        # Временную петлю берём только для отдельного варианта с первым шагом в прошлое.
        for pivot in (0, 1, 2, 3):
            j = 2 if pivot in (1, 3) else 1
            sign = -1 if pivot == 0 else 1
            key = j, sign, 1
            base, mid = raw_words(rec, read, mark, 0, markers, pivot)
            plus, high = raw_words(rec, read, mark, 1, markers, pivot)
            assert plus-base == rows[pivot][1][mark]
            v, vp = mid[key][2][0, pivot], high[key][2][0, pivot]
            value = 2*N*sign*((vp-v)*M+vp*v)
            assert abs(value-Y[pivot]) <= R(16, N)
            assert abs(v) < M
            for level in (-1, -R(1, 20), 0, R(1, 10), 1):
                cut = (v+sign*level*R(1, 2*N*M))/(1+v/M)
                assert (sign*(vp-cut) >= 0) == (value >= level)
    assert len(snapshots) == 2
    return snapshots


def main():
    rec = check_parity.issuer()
    mixed = mixed_data()
    experiment(rec, mixed, negative=True)
    print(f"n={N}, signed e_01 at the origin: both directions and 148 sides pass.")
    print("Mixed frame: without the correction, error in column 1 exceeds n.")
    for name in ("GAPS", "PARITY"):
        outcomes = []
        for height in (0, 1):
            if name == "PARITY":
                read = check_parity.profile(J, height)
            else:
                read = check_gaps.profile(N, height, 82)
            outcomes.append(experiment(rec, read))
        for left, right in zip(*outcomes):
            assert left[0] != right[0] and left[1] != right[1]
            assert norm(left[2]-right[2]) > R(1, 8)
        print(f"{name}: both profiles pass. Both marks distinguish them by more than 1/8.")
    print("Single column: cyclic probes 1,2,3 and past-facing 0, two numbers apiece.")
    print("Each mark: 12 signed loops, center and two changes, both versions of (2).")
    print("Threshold error in Y <= 2*n*(M+8)/T. Total error <= 16/n. Metric error <= 128/n^2.")


if __name__ == "__main__":
    main()
