"""C8. Joint dyadic amplitudes, angular test and low-frequency coefficient."""
from collections import defaultdict
from itertools import combinations, product

import numpy as np
import sympy as sp

from angle import A, B, Grid, analytic, wave
from check import ETA, I, SKEW, site_rows, symbol


directions = [a for a in product((-1, 0, 1), repeat=3) if a > (0, 0, 0)]


def first(s):
    # Mixed block after taking the first moment in C2.
    L = sp.zeros(17, 28)
    for i, j in product(I, I):
        L[4*i+j, 24+j] += s[i]
        L[4*i+i, 24+j] -= s[j]
    for r, (n, D) in product(I, enumerate(SKEW)):
        for j, a in product(I, I):
            L[4*a+a, 6*r+n] -= 2*s[j]*D[j, r]
            L[4*j+a, 6*r+n] += 2*s[j]*D[a, r]
            L[4*r+a, 6*r+n] += 2*s[j]*D[j, a]
    for i in I:
        L[16, 24+i] = -3*s[i]
    return L


def eliminated(g, s):
    L = first(s)
    lower = symbol(g, [0]*4)[17:, 1:]
    assert lower.det() == 81*2**24*g.det()**7
    return L*lower.inv()*L.T


def moment_test():
    g = sp.diag(-1, -1, -1, 1)
    s = sp.eye(4)[:, 0]
    T = eliminated(g, s)
    ids = [5, 6, 7, 10, 11, 15]
    C = sp.Matrix([[0, 0, 0, 2, 0, 2], [0, -1, 0, 0, 0, 0],
                   [0, 0, 1, 0, 0, 0], [2, 0, 0, 0, 0, 2],
                   [0, 0, 0, 0, 1, 0], [2, 0, 0, 2, 0, 0]])
    assert T[ids, ids] == C and T.rank() == 7
    assert T[16, :16].is_zero_matrix and T[16, 16] == -12
    assert C.det() != 0
    # Test a nonorthogonal change of basis, including mixing with the passive axis.
    P = sp.Matrix([[1, 2, 3, 1], [0, 1, -2, 0], [1, 0, 0, 3], [2, -3, 1, 4]])
    action = sp.diag(sp.kronecker_product(P.inv(), P.T), sp.ones(1))
    T1 = eliminated(P.T*g*P, P.T*s)
    assert action.T*T1*action == T
    g1, s1 = P.T*g*P, P.T*s
    norm = (s1.T*g1.inv()*s1)[0]
    Q = g1.inv()-g1.inv()*s1*s1.T*g1.inv()/norm
    blocks = [Q*(g1*M+M.T*g1) for i in range(16) for M in [sp.eye(16)[:, i].reshape(4, 4)]]
    F = sp.Matrix(16, 16, lambda i, j: norm*((blocks[i]*blocks[j]).trace()
                                             -blocks[i].trace()*blocks[j].trace())/2)
    assert T1 == sp.diag(F, sp.Matrix([[12*norm]]))
    print("C2: rank 7, six-by-six determinant", C.det(), "scalar -12, GL change exact")


class Masked(Grid):
    def angle(self, p):
        q = p.copy()
        q[..., 2] = 0
        return super().angle(q)

    def e(self, p):
        v = super().e(p)
        for a in directions:
            u = np.array(a+(0,))
            alpha = A if a[0] == 1 and a[1:] == (0, 0) else B if a == (0, 1, 0) else 1/3
            v += np.outer(self.E[:, 2], u)*wave(p@u, alpha, self.j)[..., None, None]/256
        return v


def actual_rows():
    for j in (4, 6, 8):
        g = Masked(j, boosted=j != 6)
        h = g.h
        points = h*np.array([[0, 0, 0, 0], [3, 5, -1, 0], [1, 1, 2, 0],
                             [-1, 4, 7, 0], [2, 1, -2, 0]])
        fine = Masked(j+1, boosted=j != 6)
        assert np.max(abs(fine.e(points)-g.e(points))) < 1e-14
        ge = site_rows(g, points, h, ETA, (0, 15))[0]
        seen = ge[:, :, 2]@g.E[:, 2]
        unmodulated = points.copy()
        unmodulated[:, 2] = 0
        test = analytic(g, unmodulated)
        assert np.max(abs(seen-test)) < 1e-9
        assert np.max(abs(seen-np.sum(ge[:, :, 2]*g.e(points)[:, :, 2], axis=-1))) > 1e-5
    print("all 13 waves, two sectors, j=4,6,8: fixed-column variation unchanged")


def separated():
    assert len(directions) == 13
    last = 12
    n = 2**last

    def key(r, a, sign=1):
        return tuple(sign*i*2**(last-r) % n for i in a)

    def plus(u, v):
        return tuple((x+y) % n for x, y in zip(u, v))

    single = {key(r, a, sign) for a, r, sign in product(directions, range(1, last+1), (-1, 1))}
    pairs = defaultdict(int)
    for u, v in combinations(single, 2):
        pairs[plus(u, v)] += 1
    cases = 0
    for a, b, sign, r, gap in product(directions, directions, (-1, 1), range(4, 7), range(4, 7)):
        if a == b:
            continue
        k = plus(key(r, a), key(r+gap, b, sign))
        assert k not in single and pairs[k] == 1
        cases += 1
    near = plus(key(4, (1, 0, 0)), key(5, (0, 1, 0)))
    assert pairs[near] > 1
    print(cases, "isolated signed pairs, an adjacent pair has", pairs[near], "representations")


if __name__ == "__main__":
    moment_test()
    separated()
    actual_rows()
