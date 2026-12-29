"""Axial links in three active spatial directions. See AXIAL_LINKS_RU.md."""
from functools import lru_cache
from itertools import product

import numpy as np
import sympy as sp

import two_null as ex
from check import G, SKEW, PAIRS, symbol, wedge
from curved_sign import I, ETA
from null_row import rows


def visible(state):
    # 0: zero, 1: pi, 2: nonzero sine. Nonzero c_t rescales a row.
    s = sp.Matrix([2+i if v == 2 else 0 for i, v in enumerate(state)])
    op = sp.Matrix.vstack(*[
        (int(t == a)*s.T-s[a]*sp.eye(3)[t, :])*int(state[t] != 1)
        for t, a in product(range(3), repeat=2)])
    available = set()
    for t in range(3):
        if op.col_join(sp.eye(3)[t, :]).rank() == op.rank():
            available.add(t)
    formula = {t for t in range(3) if state[t] != 1}
    if 2 not in state or len(formula) < 2:
        formula = set()
    assert available == formula
    return available


def observations():
    masks = {st: visible(st) for st in product(range(3), repeat=3)}
    @lru_cache(None)
    def usable(state, depth):
        own = masks[state]
        if not depth:
            return own
        children = product(*[(0, 1) if v == 0 else (2, 2) for v in state])
        return own | set.intersection(*(usable(child, depth-1) for child in children))
    failures = [sum(len(usable(st, h)) < 3 for st in masks if any(st)) for h in range(3)]
    assert failures[1] > 0 and failures[2] == 0
    assert usable((1, 0, 0), 1) == set()
    print("26 nonzero frequency types, failures at depth 0,1,2:", failures)
    S = sp.Symbol("S", nonzero=True)
    assert sp.cancel((S-1/S)*4*S/2-2*(S**2-1)) == 0
    print("Central primitive on next level: exact, incl. alternating coarse weight.")


def check_minors():
    a = sp.Matrix([[2, -1, 1, 2], [0, 2, 0, 1], [1, 3, 2, -1], [2, 1, 0, -2]])
    b = sp.Matrix([[1, 2, 4, 1], [2, 3, 0, 1], [3, -2, 1, 2], [3, 1, 0, 4]])
    axis = sp.Matrix([1, -1, 0, 1])
    lam = lambda mat: axis.dot(mat[:, 3])
    assert a.det()*b.det()*lam(a)*lam(b) != 0
    u = lambda mat: mat[:, 3]/lam(mat)
    v = b.inv()*(u(a)-u(b))
    for r, t, l in product(range(3), repeat=3):
        M = b.det()*wedge(b.inv()[r, :].T, b.inv()[t, :].T)
        P = wedge(a[:, 3], a[:, l])
        q = b.inv()*a[:, l]
        direct = (M.T*P).trace()
        assert direct == 2*b.det()*lam(a)*(v[r]*q[t]-v[t]*q[r])
    print("All 27 active entries in the two-point minor identity.")


def test_projection():
    p = sp.Symbol("p", real=True)
    ranks = []
    for j in range(3):
        active = [t for t in range(3) if t != j]
        transverse = active+[3]
        H = symbol(G, [p if t == j else 0 for t in range(4)])
        all_tests = []
        for b in [sp.Matrix([[0, 1], [0, 0]]), sp.Matrix([[0, 0], [1, 0]]),
                  sp.diag(1, -1), sp.eye(2)]:
            r = sp.zeros(1, H.cols)
            want = sp.zeros(1, H.cols)
            for m, n in product(range(2), repeat=2):
                t, l = active[m], active[n]
                r -= b[m, n]*H[17+6*t+PAIRS.index((l, 3)), :]
                for k, W in enumerate(SKEW):
                    want[1+6*l+k] -= 2*b[m, n]*(W*G)[t, 3]
                    want[1+6*3+k] += 2*b[m, n]*(W*G)[t, l]
            if b.trace():
                assert any(r[0, 25:])
            else:
                assert not any((r-want).applyfunc(sp.cancel))
                all_tests.append(want)
        matrix = sp.Matrix.vstack(*all_tests)
        cols = [1+6*t+k for t in transverse for k in range(6)]
        mask = []
        for t in transverse:
            for k, pair in enumerate(PAIRS):
                if j in pair:
                    mask.append(sp.eye(29)[1+6*t+k, :])
        combined = sp.Matrix.vstack(matrix, *mask)[:, cols]
        ranks.append(combined.rank())
        assert len(combined.nullspace()) == 6
    print("C2 transverse projection incl. y and longitudinal rotation. Ranks out of 18:", ranks)


def shift_test():
    g0 = sp.diag(-1, -1, 1)
    w0 = wedge(sp.Matrix([1, 0, 1]), sp.Matrix([0, 1, 0]))
    rho = sp.Matrix(sp.symbols("a b c"))
    def N(w, g, r):
        M = w*g
        return M[:2, 2]*r[:2, :].T-r[2]*M[:2, :2]
    n = N(w0, g0, rho)
    tf = n-sp.eye(2)*n.trace()/2
    assert tf.reshape(4, 1).jacobian(rho).rank() == 3
    A = sp.Matrix([[1, -2], [3, 4]])
    x, y, d = sp.symbols("x y d", nonzero=True)
    R = sp.Matrix([[1, -2, 0], [3, 4, 0], [x, y, d]])
    changed = N(R.inv()*w0*R.inv().T, R.T*g0*R, R.T*rho)
    assert not any((changed-d*A.inv()*n*A).applyfunc(sp.cancel))
    # A non-null pure boost can escape this projection.
    boost = wedge(sp.eye(3)[:, 0], sp.eye(3)[:, 2])
    assert N(boost, g0, sp.eye(3)[:, 2]) == sp.zeros(2)
    print("Null plane: rank 3. Symbolic shift in two directions. Pure boost control invisible.")


def u(n):
    return np.array([0, 1, 1, -1, 1, -1, -1])[n % 7]


class Seven(ex.Two):
    def s(self, p, j):
        n = np.rint(p[..., j]/self.h).astype(np.int64)
        return np.sqrt(7/6)*self.sign[j]*u(n)


def seven():
    l = np.arange(-70, 70)
    assert np.array_equal(u(l), u(2*l))
    assert sum(u(l)) == 0 and sum(u(l)**2) == 120
    assert 7*sum((u(l+1)-u(l))**2) == 14*len(l)
    x = sp.symbols("x")
    assert sp.rem(sp.prod(1-x**j for j in range(1, 7))-7, sum(x**j for j in range(7)), x) == 0
    print("Period seven on both half-axes. Raw mean square 6/7. Squared block factor 7.")
    print(" i lam   max full   mean error   max angular  max y")
    for i in (6, 9, 12):
        n = np.indices((7, 7)).reshape(2, -1).T
        x = np.zeros((len(n), 4))
        x[:, :2] = n*2.**(-i)+[.125, -.25]
        for lam in (1, 0):
            F, F2 = Seven(i, lam), Seven(i+1, lam)
            assert np.array_equal(F.e(x), F2.e(x))
            assert np.array_equal(F.y(x, 0), F2.y(x, 0))
            for r in range(4):
                def link(data, p):
                    z = data.K(p+data.h*I[r]/2, r, 0)
                    return np.linalg.solve(I-z/2, I+z/2)
                assert np.max(abs(link(F, x)-link(F2, x)@link(F2, x+F2.h*I[r]))) < 5.e-14
            _, _, _, total, angular, _, y = rows(F, x)
            err = abs(total.mean(0)-4*(1-lam)*np.outer(ETA@ex.k, ex.k)).max()
            assert err < .5*F.h**(1/3)
            assert abs(angular).max() > .1 and abs(y).max() > .1
            print(f"{i:2}  {lam}  {abs(total).max():9.5f}  {err:11.7f}"
                  f"  {abs(angular).max():11.5f}  {abs(y).max():7.5f}")


if __name__ == "__main__":
    observations()
    check_minors()
    test_projection()
    shift_test()
    seven()
