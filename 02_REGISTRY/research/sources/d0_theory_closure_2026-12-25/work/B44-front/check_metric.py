"""Check the linear term of both meters, including the conformal Hessian."""
from fractions import Fraction as Q
from functools import lru_cache
from itertools import combinations_with_replacement, permutations, product
from math import isqrt

import numpy as np
import sympy as s

from check_anti import MARKERS, WORDS
from check_null_front import R as source, compare, family, predicate, transport, unit


I = np.eye(4, dtype=object)
ETA = np.diag(np.array([1, -1, -1, -1], dtype=object))
R = range(4)
TEN = list(combinations_with_replacement(R, 2))


def sym(i, j):
    a = np.outer(I[i], I[j])
    return a if i == j else a+a.T


def identities():
    t = s.symbols("t:4", nonzero=True)
    for i, j in permutations(R, 2):
        x, y = t[i], t[j]
        # The mixed ordinary difference on the parent uses a D_i P_j on its child.
        D = (x-1/x)*(1+y)/4
        assert s.expand((x**4-1)*(y**4-1)-4*x*(1+x*x)*(y-1)*(1+y*y)*D) == 0
        # One ordinary difference then uses the middle grid and its mixed difference.
        assert s.expand(x**4-1-(1+x*x)*(4*x*D-(x+1)*(x-1)*(y-1))/2) == 0
        C = lambda x: x+1/x-2
        assert s.expand(x*y*(C(x*y)-C(x/y))-(x*x-1)*(y*y-1)) == 0
    for i, j, k in permutations(R, 3):
        a, b, c = (t[z] for z in (i, j, k))
        assert s.expand((a*b-1)*a*c+(a*c-1)-a*a*(b*c-1)-(a*a-1)) == 0
    print("12 mixed and 24 pure difference identities. The scalar multiplier uses three grids.")


def complements():
    # The curvature term in every plane containing v ignores the v-column.
    E = s.Matrix([[2, 1, 0, 1], [1, 0, 1, 0], [0, 1, 1, -1], [0, 1, 0, 1]])
    d, q = s.symbols("d q")
    v = s.Matrix([2, 3, 5, 7])
    z = s.Matrix([11, 13, 17, 19])
    assert E.det()
    for i, j in permutations(R, 2):
        if 1 not in (i, j):
            continue
        p, b = sorted(set(R)-{i, j})
        F = E.copy()
        F[:, 1] += d*s.Matrix([-1, 1, 1, 2])
        F[:, p] += q*s.Matrix([23, -1, 2, -7])
        wedge = s.Matrix.hstack(v, z, F[:, p], F[:, b]).det()
        minors = F.adjugate()*s.Matrix.hstack(v, z)
        factor = s.LeviCivita(i, j, p, b)
        assert s.expand(minors[[i, j], :].det()-factor*F.det()*wedge) == 0
        assert d not in wedge.free_symbols and q in wedge.free_symbols
    assert Q(2*48*4*8*2**12, 64*2**22) < Q(1, 16)
    print("Both orders on three v-planes use complementary minors. Shift budget < sqrt(h)/16.")


def ric2(G, l, Z):
    """2 Ric'_g[Z] for the formal substitution d_i d_j -> l_i l_j."""
    v = Z@G@l
    return np.outer(l, v)+np.outer(v, l)-(l@G@l)*Z-np.trace(G@Z)*np.outer(l, l)


def curvature(G, l, H):
    # Connection of d g = H. Return the raised linear curvature for every i,j.
    gamma = [(G@(l[i]*H+np.outer(H[i], l)-np.outer(l, H[i])))//2 for i in R]
    for i in R:
        assert np.array_equal(2*gamma[i], G@(l[i]*H+np.outer(H[i], l)-np.outer(l, H[i])))
    return {(i, j): (l[i]*gamma[j]-l[j]*gamma[i])@G for i, j in permutations(R, 2)}


def check_metric(E):
    g = E.T@ETA@E
    inverse = s.Matrix(g).inv()
    assert abs(s.Matrix(E).det()) == 1 and all(x.is_integer for x in inverse)
    G = np.array(inverse.tolist(), dtype=object)
    # Ordinary Python integers, including non-orthogonal null coordinates.
    G = np.vectorize(int, otypes=[object])(G)
    assert np.array_equal(g@G, I)
    rank_one = [I[i]+I[j] if i != j else I[i] for i, j in TEN]
    assert s.Matrix([[(l[i]*l[j]) for i, j in TEN] for l in rank_one]).rank() == 10
    cols = []
    nonzero = 0
    probes = 0
    for l in rank_one:
        r = ric2(G, l, g)
        assert np.array_equal(-r, 2*np.outer(l, l)+(l@G@l)*g)
        assert np.array_equal(-6*r+g*np.trace(G@r), 12*np.outer(l, l))
        cols.append([r[i, j] for i, j in TEN])
        for i, j in TEN:
            A = sym(i, j)
            # J=-E A g tests d(g^-1)=2 A. The curl kills the pure frame derivative.
            tensors = curvature(G, l, -2*g@A@g)
            for a, b in product(R, repeat=2):
                # xi=E T ranges over all frame directions.
                T = np.outer(I[a], I[b])
                first = 0
                for (s1, s2), Z in tensors.items():
                    C = np.trace(T)*Z-T@Z-Z@T.T
                    first += C[s1, s2]-C[s2, s1]
                # 4 signs x 2 meters x 1/32. The Hessian of the physical action is
                # det(E)/2 times the linearized Einstein tensor against 2A.
                R2 = ric2(G, l, T.T@g+g@T)
                expected = np.trace((2*R2-np.trace(G@R2)*g)@A)
                assert first == expected, (l, i, j, a, b, first, expected)
                nonzero += first != 0
                probes += 1
    assert s.Matrix(cols).rank() == 10
    assert 0 < nonzero < probes == 1600
    print(f"g00={g[0,0]}  two meters, 16 x 10 x 10 equal coefficients, {nonzero} nonzero.")
    print("Conformal Hessian from Ricci: exact inverse and rank 10.")


def clock(n, layer):
    # Round n^6 * b_h/2 = n^6/2 + n^6 (v^2+h^1.5)^(2/3) / 2^23.
    extra_cube = Q(n**6, 2**23)**3 * Q(layer**2+isqrt(n), n*n)**2
    lo, hi = 0, n**6
    while lo+1 < hi:
        k = (lo+hi)//2
        if k**3 <= extra_cube:
            lo = k
        else:
            hi = k
    k = lo+(Q(2*lo+1, 2)**3 <= extra_cube)
    assert (2*k-1)**3 <= 8*extra_cube < (2*k+1)**3
    return n**6//2+k


def readout(n, t, layer, wrong=False, smooth=False):
    raw = family(n, t, source=-3*source if wrong else source, jump=0)

    @lru_cache(None)
    def read(x):
        data = list(raw(x))
        b = clock(n, layer+(0 if smooth else x[1]//2))
        data[1] = data[5] = b
        return tuple(data)
    return read


def check_level(n):
    layers = ((0, 0), (0, 1), (-n//16, isqrt(isqrt(n))), (n//16, -n//16))
    assert clock(n, 0)-n**6//2 == n**5//2**23
    for t, layer in layers:
        read = readout(n, t, layer)
        new = readout(4*n, 4*t, 4*layer)
        rows = compare(n, MARKERS, read)
        assert predicate(n, rows) == [set(), set()]
        smooth = compare(n, MARKERS, readout(n, t, layer, smooth=True))
        assert max(abs(p-q)*isqrt(n) for x, y in zip(rows, smooth)
                   for p, q in zip(x, y)) < Q(1, 16)
        first = transport(n, read)
        second = transport(4*n, new)
        for a in (0, 1):
            for i, u, j, v in WORDS:
                S = first(a, ((i, u), (j, v)))+first(a, ((j, -v), (i, -u)))-2*unit
                assert n*isqrt(n)*max(map(abs, S)) < 1
            for i in R:
                d = ((i, 1),)
                error = first(a, d)-second(a, 4*d)
                assert n*isqrt(isqrt(n))*max(map(abs, error)) < 1
    bad = predicate(n, compare(n, MARKERS, readout(n, 0, 0, wrong=True)))
    assert bad == [{1, 5}]*2
    print(f"n={n}  4 x 148 pass, 4 x 96 S < h^1.5, 4 x 8 errors < h^1.25.")
    print("Changing kappa to -3: both signs reject indices 1, 5.")


if __name__ == "__main__":
    identities()
    complements()
    check_metric(I)
    affine = I.copy()
    affine[1, 0] = affine[2, 1] = affine[3, 1] = affine[3, 2] = 1
    assert (affine.T@ETA@affine)[0, 0] == 0
    check_metric(affine)
    for count in (256, 4096, 65536):
        check_level(count)
