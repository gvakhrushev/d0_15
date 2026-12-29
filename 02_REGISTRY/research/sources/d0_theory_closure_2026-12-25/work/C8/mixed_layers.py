"""C8. Several independent rotations in a common spatial layer."""
from itertools import combinations, product
import numpy as np
import sympy as sp

from shifted_spin import EYE, PAIRS, SKEW, G, G0, sk, symbol
from boost_wave import I, ETA, e0, rows, Boost
from curved_sign import phase


def layout(j):
    H = [t for t in range(3) if t != j]
    T = H+[3]
    basis = [sk(EYE[:, r], EYE[:, t]) for r, t in combinations(T, 2)]
    rows0 = [(3, D) for D in SKEW]
    rows0 += [(t, sk(EYE[:, 3], EYE[:, l])) for t in H for l in range(3)]
    return H, T, basis, rows0


def matrices(g, j):
    H, T, basis, rr = layout(j)
    def col(W):
        m = sum((W[t][:, t] for t in T), sp.zeros(4, 1))
        R = [-sum((W[b]*g*D)[t, b] for b in T) for t, D in rr]
        return sp.Matrix(R+list(m[T, :]))
    M = sp.Matrix.hstack(*(col({s: K if s == t else sp.zeros(4) for s in T})
                           for t in T for K in basis))
    A, V = M[:12, :], M[12:, :]
    chi = sp.eye(4)
    chi[j, j] = -1
    B = sp.Matrix.vstack(*[(D*g)[j, j]*EYE[t, T] for t, D in rr])
    C = sp.Matrix.vstack(*[(D*g)[t, :]*chi+2*(D*g)[j, j]*EYE[t, :] for t, D in rr])
    return A, V, B, C


def square_tests():
    for g in (G, G0):
        for j in range(3):
            A, V, B, C = matrices(g, j)
            k = A.row_join(B)
            l = A.row_join(C).col_join(V.row_join(sp.zeros(3, 4)))
            minor = l[list(range(12))+[14], :]
            print(j, k.det(), minor.det(), l.rank())
            if g == G or j != 1:
                assert k.det() and minor.det()
            else:
                assert not k.det() and l.rank() == 13
    a, b, z, d, e, u, f, t, w = sp.symbols("a b z d e u f t w")
    g = sp.Matrix([[sp.Symbol("v"), a, b, z], [a, d, e, u],
                   [b, e, f, t], [z, u, t, w]])
    A, V, B, C = matrices(g, 0)
    minor = g[[0, 1, 2], [3, 1, 2]].det()
    det = z**2*(a*t-b*u)**2*g[1:, 1:].det()*minor
    assert sp.expand(A.row_join(B).det(method="domain-ge")-det) == 0
    print("Factored the first determinant for a free symmetric metric.")


def dependent_rank():
    q, d, e, f = sp.symbols("q d e f")
    g = sp.Matrix([[q, 1, 0, 1], [1, d, e, 0], [0, e, f, 1], [1, 0, 1, 1]])
    A, V, B, C = matrices(g, 0)
    Y = A.row_join(C).col_join(V.row_join(sp.zeros(3, 4)))
    delta = d*(f-1)-e**2
    for i, val in [(7, -4*f*(e+3)*delta),
                   (4, -16*f*(d*(f-3)-e**2-2*e)),
                   (3, 24*(-2*delta-(e-1)**2))]:
        X = Y[[k for k in range(15) if k not in [2, i]], :]
        if i == 3:
            val, X = val.subs(f, 0), X.subs(f, 0)
        assert sp.expand(X.det(method="domain-ge")-val) == 0
    print("Three exact minors imply the second rank under the first condition.")


def check_symbol():
    p = sp.Symbol("p")
    chi = (1-p*p)/(1+p*p)
    for j in range(3):
        H, T, basis, rr = layout(j)
        A, V, B, C = matrices(G, j)
        S = symbol(G, [p if q == j else 0 for q in range(4)])
        for i, (t, D) in enumerate(rr):
            h = sp.Matrix([[D[r, s] for r, s in PAIRS]])*S[17+6*t:23+6*t, :]
            Z = h[:, 25:]
            assert not any((Z.limit(p, sp.oo)-C[i, :]).applyfunc(sp.cancel))
            for l, (b, W) in enumerate(product(T, basis)):
                K = sum(h[1+6*b+q]*W[r, s] for q, (r, s) in enumerate(PAIRS))
                m = W[:, b]
                assert sp.cancel(K/2-(Z*m)[0]-A[i, l]-(chi-1)*(B[i, :]*V[:, l])[0]) == 0
            assert not any((h[:, 1+6*j:7+6*j]).diff(p))
    print("36 unmasked rows, arbitrary axial angle, including y and the limit at pi.")


def masks():
    # c=Delta^2 p. Odd lift twice, or an even restriction when moving back.
    s = sp.Symbol("s")
    for order in [1, 2]:
        m = 2**order
        assert sp.rem((s**m-1)**2, s*s-1, s) == 0
    assert sp.rem((s**4-1)**2, (s**4-1)*(1+s)**2, s) != 0
    assert sp.rem((s**4-1)**2, (s**4-1)*(s*s-1), s) == 0
    assert sp.rem((s*s-1)**5, (s-1)**5*(s+1), s) == 0
    assert sp.rem((s*s-1)**4, (s-1)**5*(s+1), s) != 0
    assert sp.rem((s-1)**5, (s-1)**5*(s+1), s) != 0
    # H=1,2. qH in units pi/2 on the second refinement.
    for q1, q2 in product(range(4), repeat=2):
        seen = [r for r, q in enumerate([q1, q2], 1) if q % 2]
        if not seen:
            continue
        missing = [r for r, q in enumerate([q1, q2], 1) if q == 2]
        for r in missing:
            k = seen[0]
            D = sk(EYE[:, k], EYE[:, r])
            assert (D*G)[0, r] == 0 and (D*G)[k, r]
        s0 = sp.Symbol("s0")
        sin = sp.Matrix([s0, [0, 1, 0, -1][q1], [0, 1, 0, -1][q2]])
        v = sp.Matrix(sp.symbols("v:3"))
        # Visible M_t factors removed separately, at nonzero cos(q_t/2).
        L = sp.eye(3)*(sin.dot(v))-v*sin.T
        for t in seen:
            assert L[t, 0] == -s0*v[t]
        if len(seen) == 2:
            assert sp.expand(L[1, 1]+L[2, 1]*sin[2]/sin[1]) == s0*v[0]
    print("All 12 transverse lifts. Axial divisibility and three failed shortcuts.")


def centered_transfer():
    for n in [13, 16, 21]:
        rng = np.random.default_rng(7842+n)
        f = rng.integers(-9, 10, (2*n, 6, 8))
        shift = lambda x, d: np.roll(x, -d, axis=0)
        coarse = f[::2, ::2, ::2]
        odd = f[1::2, ::2, ::2]
        a = f[:, ::2, ::2]
        chi2 = shift(a, 1)+shift(a, -1)
        delta2 = shift(a, 1)-shift(a, -1)
        assert np.array_equal(delta2[1::2]+shift(delta2[1::2], -1),
                              shift(coarse, 1)-shift(coarse, -1))
        assert np.array_equal(chi2[1::2]+shift(chi2[1::2], -1),
                              2*coarse+shift(coarse, 1)+shift(coarse, -1))
        assert not np.array_equal(shift(odd, 1)-odd, shift(coarse, 1)-coarse)
    print("Exact central derivative and cosine on three rectangular lattices.")


def candidate():
    A, V, B, C = matrices(G0, 0)
    N = A[:6, :].col_join(A[8, :]).col_join(A[10, :]).col_join(A[7, :]-A[11, :])
    assert N.rank() == 8
    minor = N[[0, 1, 3, 4, 5, 6, 7, 8], :8]
    assert minor.det() == -sp.Rational(309729, 134217728)
    assert minor.inv().norm(sp.oo) == sp.Rational(95211, 2107) < 46
    print("N after deleting 03 and the last column:", minor.det(), minor.inv().norm(sp.oo))
    X = N.nullspace()[0]/32
    assert X[-1] == sp.Rational(1, 32)
    assert sp.Matrix(3, 3, list(X)).rank() == 2
    H, T, basis, rr = layout(0)
    F = [sp.zeros(4)]+[sum((X[n+3*t]*basis[n] for n in range(3)), sp.zeros(4))
                       for t in range(3)]
    Y = sp.Matrix([0]+list(V*X))
    W = np.array([e0@np.array(w, float)@e0.T@ETA for w in F])
    y = -2*e0@np.array(Y, float).ravel()
    assert abs(y).max() < 2. and abs(W).max() < 1.

    def value(D):
        return (sum((F[t]*D*F[r]-F[r]*D*F[t])[t, r] for t in T for r in T)
                +2*(Y.T*D*Y)[0])/2
    ans = value(-2*G0)
    assert ans == sp.Rational(5117175, 8388608) == (-2*Y.T*G0*Y)[0]
    S = np.empty((4, 4))
    for r, t in product(range(4), repeat=2):
        U = np.outer(I[r], I[t])
        S[r, t] = value(sp.Matrix(e0.T@(U.T@ETA+ETA@U-np.trace(U)*ETA)@e0))
    np.testing.assert_allclose(np.trace(S), float(ans), atol=1.e-12)
    print("Stored rank-two mixture. Trace:", ans, "active row:", (A*X)[7])
    return W, y, S


class Mixture(Boost):
    def __init__(self, i, data):
        super().__init__(i, 0)
        self.w, self.z, _ = data

    def sign(self, p):
        return phase(np.rint(p[..., 0]/self.h).astype(np.int64))

    def K(self, p, r, sector):
        return self.h*self.sign(p)[..., None, None]*self.w[r]

    def y(self, p, sector):
        return self.sign(p)[..., None]*self.z


def physical():
    data = candidate()
    print(" i       link/h^3    full error    angle       y")
    for i in [6, 10, 14]:
        x = np.zeros((49, 4))
        x[:, 0] = np.arange(-24, 25)*2.**(-i)
        F, F2 = Mixture(i, data), Mixture(i+1, data)
        assert np.array_equal(F.e(x), F2.e(x))
        assert np.array_equal(F.y(x, 0), F2.y(x, 0))
        err = 0.
        for t in range(4):
            def link(T, p):
                K = T.K(p+T.h*I[t]/2, t, 0)
                return np.linalg.solve(I-K/2, I+K/2)
            diff = link(F, x)-link(F2, x)@link(F2, x+F2.h*I[t])
            err = max(err, abs(diff).max()/F.h**3)
        allrows = rows(F, x)
        dev = abs(allrows[3]-data[2]).max()
        ang = abs(allrows[4]).max()
        y = abs(allrows[6]).max()
        print(f"{i:2}    {err:11.7f}   {dev:10.7f}   {ang:9.6f}   {y:9.6f}")
        assert err < .5 and dev < 10*F.h and min(ang, y) > .01


if __name__ == "__main__":
    square_tests()
    dependent_rank()
    check_symbol()
    masks()
    centered_transfer()
    physical()
