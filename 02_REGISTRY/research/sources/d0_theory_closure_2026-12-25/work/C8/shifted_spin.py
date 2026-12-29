"""Passive comparisons, axial profiles and a concentrating spatial rotation."""
import numpy as np
import sympy as sp

from boost_peak import Wall, peak, shifts, halfsum2
from boost_wave import I, ETA, e0, g, a, d, wedge, rows, J13
from check import EYE, G, PAIRS, SKEW, symbol, wedge as sk

J = sp.Matrix([[0, 1], [-1, 0]])
G0 = sp.Matrix(g).applyfunc(sp.Rational)


def tests(M, j):
    H = [s for s in range(3) if s != j]
    r, u, B = M[H, j], M[H, 3], M[H, H]
    probes = (sk(EYE[:, H[0]], EYE[:, H[1]]),
              sk(EYE[:, j], EYE[:, H]*J*r))
    return H, r, u, B, probes


def algebra():
    p = sp.Symbol("p", real=True)
    for M in (G0, G):
        for j in range(3):
            H, r, u, B, probes = tests(M, j)
            T = H+[3]
            d1 = sp.Matrix.hstack(u, r).det()
            d2 = (r.T*B.adjugate()*u)[0]
            assert d1 and d2
            S = symbol(M, [p if t == j else 0 for t in range(4)])
            for D in probes:
                assert not any(D[:, 3]) and (D*M)[j, j] == 0
                R = sp.Matrix([[D[m, n] for m, n in PAIRS]])*S[35:41, :]
                assert not any(R[:, 25:].applyfunc(sp.cancel))
                for t in range(4):
                    for b, L in enumerate(SKEW):
                        assert R[1+6*t+b] == -2*(L*M*D)[3, t]
            assert any((L*M*probes[1])[3, j] for L in SKEW)

            def col(W):
                N = sp.Matrix([[(W[l]*M)[t, 3]-(W[3]*M)[t, l] for l in H] for t in H])
                X = [x for t in T for x in W[t][:, j]]
                return sp.Matrix(X+[N[0, 1], N[1, 0], N[0, 0]-N[1, 1]]
                                 +[-sum((W[t]*M*D)[3, t] for t in T) for D in probes])

            A = sp.Matrix.hstack(*(col({s: L if s == t else sp.zeros(4) for s in T})
                                   for t in T for L in SKEW))
            assert [A[:t, :].rank() for t in [15, 16, 17]] == [12, 13, 14]
            # A purely spatial plane in T, with W*g*e3=0.
            W = EYE[:, H]*J*EYE[:, H].T
            x = -J*u/M[3, 3]
            W += sk(EYE[:, H]*x, EYE[:, 3])
            assert W*M[:, 3] == sp.zeros(4, 1)
            v = M*W[:, 3]
            rho = EYE[:, H]*v[H, :]
            z = W*rho
            assert (W*M*z)[3] == 0 and (z.T*M*z)[0] < 0
            out = col({t: rho[t]*W for t in T})
            assert not any(out[:-1]) and out[-1] == v[j]*(J*r).dot(rho[H, :]) != 0
            print("axis", j, "det, adj, last scalar", d1, d2, out[-1])
    print("Passive symbol at a free frequency. Ranks 12, 13 and 14 out of 18.")


def stored_longitudinal():
    # Fine edge centered at its midpoint. Keep four times the centered averages.
    for n in (9, 14, 17, 32):
        for i in range(2*n):
            a = np.int64(np.arange(2*n) == i)
            twice_coarse = a[::2]+a[1::2]
            centered = a+shifts(a, -1)
            assert np.array_equal(twice_coarse+shifts(twice_coarse, -1),
                                  halfsum2(centered)[::2])
            if i == 0:
                assert not np.array_equal(twice_coarse+shifts(twice_coarse, -1),
                                          2*centered[::2])
    print("All longitudinal columns cancel. Negative control: even sites alone fail.")


P = wedge(a, d)
inv0 = np.linalg.inv(e0)
W0 = inv0@P@ETA@inv0.T
rho = g@W0[:, 3]
rho[[0, 3]] = 0.
m = e0@W0@rho
rho = rho/np.linalg.norm(m)
m = e0@W0@rho


class Spin(Wall):
    def K(self, p, r, sector):
        x = p[..., 0]-(np.asarray(r) == 0)*self.h/2
        u = peak(np.rint(x/self.h).astype(np.int64), self.i)
        return self.h*((self.amp*u*rho[r])[..., None, None]*P
                       - np.asarray(r == 0)[..., None, None]*J13)

    def y(self, p, sector):
        n = np.rint(p[..., 0]/self.h).astype(np.int64)
        return (-2*self.amp*peak(n, self.i))[..., None]*m


def physical():
    assert abs(m[0]) < 1.e-12 and abs(m@m-1) < 1.e-12
    assert abs(W0[:, 0]).max() < 1.e-12 and abs(W0@g[:, 3]).max() < 1.e-12
    S = I-2*np.outer(m, m)
    print(" i     stored K       even part      peak angle     peak y")
    for i in [6, 10, 14]:
        h = 2.**(-i)
        n = np.arange(-8, 9)
        x = np.zeros((len(n), 4))
        x[:, 0] = n*h
        F, F2 = Spin(i), Spin(i+1)
        assert np.array_equal(F.e(x), F2.e(x))
        assert np.array_equal(F.y(x, 0), F2.y(x, 0))
        err = 0.
        for t in range(4):
            def link(T, p):
                K = T.K(p+T.h*I[t]/2, t, 0)
                return np.linalg.solve(I-K/2, I+K/2)
            diff = link(F, x)-link(F2, x)@link(F2, x+F2.h*I[t])
            err = max(err, abs(diff).max()*h**(-9/4))
        inv = np.linalg.inv(F.e(x))
        W = inv@P@ETA@inv.swapaxes(-1, -2)
        assert np.min(np.linalg.norm(W[n != 0, :, 0], axis=1)/abs(x[n != 0, 0])) > .5
        plus, minus, zero = [rows(Spin(i, amp=b), x) for b in [1, -1, 0]]
        even = .5*(plus[3]+minus[3])-zero[3]
        dev = abs(even-((peak(n, i)**2)[:, None, None])*S).max()*h**.5
        ang, y = (abs(plus[j]).max()*h**.25 for j in (4, 6))
        print(f"{i:2}  {err:11.7f}    {dev:12.8f}    {ang:12.7f}   {y:9.7f}")
        assert err < .5 and dev < 10*h and min(ang, y) > .05


if __name__ == "__main__":
    algebra()
    stored_longitudinal()
    physical()
