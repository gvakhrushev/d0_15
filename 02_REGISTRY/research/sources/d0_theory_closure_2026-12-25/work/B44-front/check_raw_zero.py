"""Identical integer changes at all 148 tests. Exactly one history passes full S."""
from fractions import Fraction as Q
from functools import lru_cache
from itertools import product
from math import factorial, isqrt

import sympy as sp

from check_anti import GEN, I, MARKERS, R, old, verdict


SPACE = (1, 2, 3)
ETA = sp.diag(1, -1, -1, -1)
O = (0,)*4


def prev(i):
    return (i+1) % 3+1


def nxt(i):
    return i % 3+1


def move(x, i, step=1):
    return tuple(z+step*(j == i) for j, z in enumerate(x))


def quarter(i):
    # Quarter turn in (i,nxt(i)), fixing prev(i) and time.
    j = nxt(i)
    A = I.copy()
    A[i, i] = A[j, j] = 0
    A[i, j], A[j, i] = -1, 1
    return A


T = {i: quarter(i) for i in SPACE}
L = {i: T[i]**2 for i in SPACE}


@lru_cache(None)
def mark(n, x, i):
    if n == 1 or i == 0 or x[0] % 4 or x[prev(i)] % 4 or x[i] % 4 != 2:
        return False
    return not mark(n//4, tuple(v//4 for v in x), i)


def D(n, x, i):
    return I if i == 0 or mark(n, x, i) else L[i]


@lru_cache(None)
def U(n, x):
    labels = [i for i in SPACE if mark(n, x, i)]
    assert len(labels) <= 1
    A = T[labels[0]] if labels else I
    for i in SPACE:
        if x[i] % 2:
            A = A*L[i]
    return A


@lru_cache(None)
def coeffs(v):
    A = sp.Matrix(4, 4, v)
    assert A == I or any(A in (u, u.T) for u in T.values())
    K = A-A.T
    assert (2*I-K)*A == 2*I+K and (I-K/2).det() in (1, 2)
    row = tuple(int((B.T*K).trace()/2) for B in GEN)
    assert sum((k*X for k, X in zip(row, GEN)), sp.zeros(4)) == K
    return row


def storage():
    for i in SPACE:
        k = prev(i)
        for side in (-1, 1):
            # One flagged j-edge starts at temporal index 0, coordinate j=2, k=0 mod 4.
            pt = move(O, i, 2)
            corners = (pt, move(pt, i), move(pt, k, side), move(move(pt, i), k, side))
            for x in corners:
                for j in SPACE:
                    possible = x[0] % 4 == x[prev(j)] % 4 == 0 and x[j] % 4 == 2
                    assert possible == (x == pt and j == i)
        for x in (O, move(O, i, 2), move(O, i, -2), move(O, i, 10)):
            k = tuple(4*z for z in x)
            P = I
            for b in R:
                P = P*D(1024, move(k, i, b), i)
            assert P == D(256, x, i)
        assert mark(256, move(O, i, 2), i)
        assert not mark(1024, move(O, i, 10), i)
    # On the first spatial ray out of zero at the coarse level:
    acc, P = sp.zeros(4, 1), I
    col = I[:, 1]
    for b in R:
        d = D(1024, move(O, 1, b), 1)
        acc += P*(I+d)*col/8
        P = P*d
    assert (I+D(256, O, 1))*col/2-acc == -col/4
    print("spatial flags isolated on each mixed square. Affine loss / h = -r1/4")


def link_terms():
    # Perturbed left multiplier R_new R^-1. Old rounding keeps degrees 0,1,2.
    for j in SPACE:
        i = prev(j)
        for A in (I, T[j], T[j].T):
            coeffs(tuple(A))
            F = (I+A)/2
            for X in GEN:
                Y = F*X*F.T
                Z = F*X*F*X*F.T/2
                assert all((4*v).is_Integer for v in Y)
                assert all((16*v).is_Integer for v in Z)
                assert Y*ETA+ETA*Y.T == sp.zeros(4)
                assert Z*ETA+ETA*Z.T == Y*Y*ETA
                assert all((Y*Y)[0, k] == (Y*Y)[k, 0] == 0 for k in SPACE)
                assert (Y*Y)[i, j] == (Y*Y)[j, i] == 0
                # On a spatial mixed square with a flag j, the local gauge preserves i.
                assert (Y*Y)[i, nxt(j)] == (Y*Y)[nxt(j), i] == 0
    print("all raw rotations and 6 generator directions: mixed quadratic entries vanish")


def face_terms():
    # Independent two-dimensional compression of a face before or after one variation.
    for vertical, alpha, beta, gamma in product((False, True), (-1, 1), (-1, 1), (-1, 1)):
        if beta == gamma == 1 or (vertical and alpha != 1):
            continue
        H = sp.diag(1 if vertical else -1, -1)
        D = [alpha*sp.eye(2), sp.diag(1, gamma), alpha*sp.eye(2), sp.diag(1, beta)]
        L0, L1 = sp.symbols("L0 L1")
        f = [L0, L1, L1, L0] if vertical else [L0]*4
        unit = sp.eye(2)
        vec = [unit[:, 0], unit[:, 1], -unit[:, 0], -unit[:, 1]]
        xy, yx = sp.symbols("xy yx")
        # Write the forward relative factor as I+A. When beta != gamma,
        # off-diagonal entries of A*H have opposite signs.
        B = sp.Matrix([[0, xy], [yx if beta == gamma else -xy, 0]])*H
        total = [0]*4
        J = sp.Matrix([[0, -1], [1, 0]])
        for origin in R:
            Q0, tau = sp.eye(2), sp.zeros(2, 1)
            for s in R:
                r = (origin+s)%4
                tau += Q0*(f[r]*unit+f[(r+1)%4]*D[r])*vec[r]/2
                Q0 = Q0*D[r]
            assert Q0 == sp.diag(1, beta*gamma)
            assert tau == -Q0*tau
            for edge in R:
                Q1 = sp.eye(2)
                for s in R:
                    r = (origin+s)%4
                    A = D[r]
                    if edge == r:
                        A = B*A if r < 2 else A*H*B.T*H
                    Q1 = Q1*A
                total[edge] += (J*Q1*H).trace()
        assert all(sp.expand(v) == 0 for v in total)
    print("all face types: reverse shifts equal, four-start sum zero on every varied edge")


def floor_exp(m, x):
    assert abs(x) <= 1
    w = sum((x**k/factorial(k) for k in range(9)), Q(0))
    r = 3*abs(x)**9/factorial(9)
    result = ((w-r)*m)//1
    assert result == ((w+r)*m)//1
    return result


def sample(n, center, rough):
    m = n**6
    @lru_cache(None)
    def read(v):
        x = tuple(a+b//2 for a, b in zip(center, v))
        P = U(n, x) if rough else I
        ks = []
        for i in R:
            A = P*D(n, x, i)*U(n, move(x, i)).T if rough else I
            ks += [m*q for q in coeffs(tuple(A))]
        lens = [floor_exp(m, Q(s*x[0], n)) for s in (-1, 1)] if rough else [m, m]
        return tuple([int(z*m) for z in P]+ks+ks+lens+[0]*8)
    return read


def numerical(n, center, rough):
    m, t = n**6, n**12*isqrt(n)
    read = sample(n, center, rough)
    rows = old.issued_differences(n, read, MARKERS, widths=(m, t), separate=True)
    assert len(rows) == 74 and all(len(pair) == 2 for pair in rows)
    assert all(len(block) == 2 and all(v == 0 for v in block) for pair in rows for block in pair)
    if center == O:
        for slot in (64, 65):
            p = sp.Rational(read(move(O, 0, 2))[slot], m)
            q = sp.Rational(read(move(O, 0, -2))[slot], m)
            V = D(n, move(O, 0), 1) if rough else I
            W = D(n, move(O, 1, -1), 1) if rough else I
            c = (p*V+q*W-2*I)*I[:, 1]
            assert verdict(n, c, verify=True, k=6) == ([0] if rough else [])
    print(f"n={n}, rough={int(rough)}, m={center}: all 148 numerical changes zero in each meter")


if __name__ == "__main__":
    storage()
    link_terms()
    face_terms()
    for n, center, rough in ((256, O, False), (256, O, True), (256, (0, 2, 0, 0), True),
                             (256, (0, 2, 0, -1), True), (256, (-1, 2, 0, 0), True),
                             (1024, (0, 10, 0, 0), True)):
        numerical(n, center, rough)
    print("S(+0,+1)r1: pass versus refusal on both signed y0 probes, both meters")
