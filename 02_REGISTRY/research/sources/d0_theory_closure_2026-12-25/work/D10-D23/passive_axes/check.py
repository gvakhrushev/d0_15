"""Д19. Прямой расчёт 48 петель и отдельная проверка поперечного блока."""
from functools import lru_cache
from itertools import combinations, permutations, product

from sympy import I, Matrix, Rational as R, diag, eye, expand, factor, symbols, zeros

Id = eye(4)
r = Id.columnspace()
eta = diag(1, -1, -1, -1)
origin = (0,) * 4
pairs = list(combinations(range(4), 2))


def wedge(v, w):
    return v * w.T - w * v.T


def loops():
    for i, j in permutations(range(4), 2):
        for a, b in product([-1, 1], repeat=2):
            x = origin
            edges = []
            for d, side in ((i, a), (j, b), (i, -a), (j, -b)):
                y = tuple(t + side * (k == d) for k, t in enumerate(x))
                edges.append((x, y, d, side, x if side == 1 else y))
                x = y
            assert x == origin
            yield i, j, a*b, edges


@lru_cache(None)
def node(x, mode):
    a, b, c, _ = x
    L = (Id + (a+1)*r[0]*r[1].T)*(Id + (c+2)*r[2]*r[3].T)
    L = L*(Id + (b-1)*r[1]*r[2].T)
    t = 3 + a - b + mode*(2+c)
    return t*L, R(5+b+c, t), t*t, L.T*eta*L


@lru_cache(None)
def rot(x, d):
    a, b, c, _ = x
    p, q = pairs[(d+2) % 6]
    K = R(2+a+2*b-c+d, 19)*wedge(r[p], r[q])*eta
    return (Id - K/2).inv()*(Id + K/2)


def affine():
    gradient = Matrix(symbols("d:4"))
    Z = Matrix(symbols("Z:4"))
    flux = 0
    count = 0
    for i, j, sign, path in loops():
        ds = zeros(4, 1)
        for x, y, d, s, _ in path:
            ds += s*r[d]*gradient.dot(Matrix(x)+Matrix(y))/2
        flux += sign*(ds[i]*Z[j]-ds[j]*Z[i])/32
        count += 1
        for mode in (0, 1):
            e, ell, f, H = node(origin, mode)
            u = Matrix([3, -1, 5+mode, 7])
            y0 = e*u/e.det()
            Q, P, tau, t = Id, Id, zeros(4, 1), zeros(4, 1)
            for x, y, d, s, base in path:
                ex, lx, _, _ = node(x, mode)
                ey, ly, _, _ = node(y, mode)
                rot_xy = rot(base, d)**s
                Q1 = Q*rot_xy
                P1 = P*ex.inv()*rot_xy*ey*(ly/lx)
                tau += s*(lx*Q*ex[:, d]+ly*Q1*ey[:, d])/(2*ell)
                t += s*(P+P1)*r[d]/2
                P, Q = P1, Q1
            raw = e.det()*e.inv()*((Q-Id)*eta + tau*y0.T)*e.inv().T
            assert raw == f*(P-Id)*H.inv() + t*u.T
            if mode == 0:
                prev = (P, t)
            else:
                assert prev == (P, t)
    assert count == 48 and expand(flux+3*gradient.dot(Z)/4) == 0
    print("signed loops 48 x 2, exact split, scalar flux -3/4")


def angular():
    # Проба угла в начале положительного ребра, фаза обратная фазе f и hZ.
    H = node(origin, 0)[3]
    Z = Matrix([3, 2, -1, 5])
    B = sum((n*wedge(r[p], r[q]) for n, (p, q) in enumerate(pairs, 1)), zeros(4))
    J = B*H
    for ts in ((I, -1, (3+4*I)/5, 1), (1, 1, 1, 1)):
        t = Matrix(ts)
        sn = Matrix([(u-1/u)/(2*I) for u in t])
        cs = [(u+1/u)/2 for u in t]
        for a in range(4):
            cf, cz = 0, 0
            for i, j, sign, path in loops():
                dQ, shift = 0, zeros(4, 1)
                for _, _, d, s, x in path:
                    v = dQ
                    if d == a:
                        phase = 1
                        for k in range(4):
                            phase *= t[k]**(-x[k])
                        dQ += s*phase
                    shift += s*(v+dQ)*J[:, d]/2
                cf += sign*dQ*(B[i, j]-B[j, i])/8
                cz += sign*(shift[i]*Z[j]-shift[j]*Z[i])/8
            w = (1+t[a])/2
            expected_f = 2*I*w*(B*sn)[a]
            expected_z = sum(
                w*cs[l]*(J[a, l]*Z[l]-J[l, l]*Z[a])
                - (t[a]-1)/(4*I)*sn[l]*(J[a, a]*Z[l]-J[l, a]*Z[a])
                for l in range(4))
            assert expand(cf-expected_f) == 0
            assert expand(cz-expected_z) == 0
    print("angular scale and shift rows 4 x 2, including a pi edge")


def transverse():
    a, b, c, d, e, f = symbols("a b c d e f")
    G = Matrix([[a, b, c], [b, d, e], [c, e, f]])
    w = Matrix(symbols("w:9"))
    u = eye(3).columnspace()
    slots = list(combinations(range(3), 2))
    W = [sum((w[3*i+j]*wedge(u[p], u[q]) for j, (p, q) in enumerate(slots)), zeros(3))
         for i in range(3)]
    T = Matrix.hstack(*[(W[q]*G)[:, p]-(W[p]*G)[:, q] for p, q in slots])
    det = factor(T.reshape(9, 1).jacobian(w).det(method="domain-ge"))
    ratio = factor(det/G.det()**3)
    assert abs(ratio) == 2
    print("transverse map, abs(det) = 2 abs(det G)^3")


if __name__ == "__main__":
    affine()
    angular()
    transverse()
