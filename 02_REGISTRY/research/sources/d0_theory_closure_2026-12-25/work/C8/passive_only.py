"""C8. Passive edge, active variations and a diagonal sign profile."""
from itertools import product
import numpy as np
import sympy as sp

from check import G, EYE, PAIRS, SKEW, symbol, wedge as sk
from curved_sign import phase
from boost_wave import I, ETA, Boost, e0, rows, wedge


def matrix(g, tan):
    cs = [1/(1+t*t) for t in tan]
    chi = [2*c-1 for c in cs]
    s = sp.Matrix([2*t*c for t, c in zip(tan, cs)])
    cols = []
    for j in range(13):
        W = SKEW[j] if j < 6 else sp.zeros(4)
        z = EYE[:, j-6] if 6 <= j < 10 else sp.zeros(4, 1)
        b = EYE[:, j-10] if j >= 10 else sp.zeros(4, 1)
        m = W[:, 3]
        e = sp.Matrix(4, 4, lambda i, q:
                      -2*(int(i == q)*s.dot(m)-s[i]*m[q]+int(i == 3)*(W*s)[q])
                      +s[i]*cs[q]*z[q]-int(i == q)*cs[i]*s.dot(z))
        phi = sum(s[q]*(cs[q]-sum(cs))*z[q] for q in range(4))
        part = list(e)+[phi]
        for t, l in product(range(3), repeat=2):
            D = sk(EYE[:, 3], EYE[:, l])
            B = D*g
            a = int(t == l)*s.dot(b)-b[t]*s[l]+2*(B*m)[t]-2*(W*g*D)[t, 3]
            a += sum(chi[q]*(B[t, q]*z[q]-B[q, q]*z[t]) for q in range(4))
            a -= tan[t]*sum(s[q]*(B[t, t]*z[q]-B[q, t]*z[t]) for q in range(4))/2
            part.append(a)
        cols.append(sp.Matrix(part))
    return sp.Matrix.hstack(*cols)


def blocks():
    for q in (sp.Matrix([sp.Rational(2, 5), sp.Rational(1, 3), sp.Rational(-1, 4), 0]),
              sp.Matrix([1, 0, 1, 0]), sp.Matrix([0, 0, 0, 0])):
        H = symbol(G, q)
        R = matrix(G, q)
        assert R[:17, :10] == H[:17, 19:]
        for t, l in product(range(3), repeat=2):
            b = 17+6*t+PAIRS.index((l, 3))
            assert R[17+3*t+l, :10] == -H[b, 19:]
    print("Direct comparison to C2: all 26 rows, ten columns of W and z.")


def ranks():
    ok = 0
    for x, y, z in product((-1, 0, 2), repeat=3):
        if not (x or y or z):
            continue
        T = sp.Matrix([x, y, z, 0])
        s = T.applyfunc(lambda a: 2*a/(1+a*a))
        p = next(i for i in range(3) if s[i]**2 != s.dot(s))
        H = sp.diag(-1, -1, -1, 1)
        # Removing the shift always leaves a kernel.
        assert matrix(H, T).rank() < 13
        H[p, 3] = H[3, p] = 1
        assert matrix(H, T).rank() == 13
        ok += 1
    print("Full rank with the chosen shift, deficient rank at zero shift:", ok, "tests.")


def pairing():
    k0, k1, k2 = sp.symbols("s0 s1 s2")
    x = sp.Symbol("x")
    t = sp.Matrix([k0*x/2, k1*x/2, k2*x/2, 0])
    H = symbol(G, t)[:16, 19:].diff(x).subs(x, 0)
    for j in range(10):
        W = SKEW[j] if j < 6 else sp.zeros(4)
        z = EYE[:, j-6] if j >= 6 else sp.zeros(4, 1)
        b = 2*W[:, 3]+z
        u = sp.Matrix([k0, k1, k2, 0])
        for i, q in product(range(3), repeat=2):
            assert sp.expand(H[4*i+q, j]-u[i]*b[q]+int(i == q)*u.dot(b)) == 0
        for q in range(3):
            assert H[12+q, j] == -2*(W*u)[q]
    print("All first moments in (1871) and the three extra rows for singular G.")

    for M in [G, sp.diag(-1, -1, 0, 1)]:
        if M != G:
            M[2, 3] = M[3, 2] = 1
        def tf(A):
            return A-sp.eye(3)*A.trace()/3
        A = sp.Matrix.hstack(*(sp.Matrix(list(tf((W*M)[:3, :3]))) for W in SKEW))
        assert A.rank() == 6
        if M == G:
            continue
        G3 = M[:3, :3]
        a, b, c = sp.symbols("a b c")
        W = sp.Matrix([[0, a, b], [-a, 0, c], [-b, -c, 0]])
        assert sp.expand(-(W.T*W*G3).trace()) == 2*a*a+b*b+c*c
        # Trace-free angular row alone would not suffice at a singular G.
        R = W.subs({a: 0, b: 1, c: 0})*G3
        assert tf(R).rank() == 1
    print("Angular map injective. Rank-one obstruction at singular G, positive extra form.")
    u = sp.Matrix(sp.symbols("u:3"))
    G3 = -sp.eye(3)+u*u.T
    Hstar = sp.eye(3)+u*u.T
    assert ((Hstar*W).T*W*G3).trace().expand() == -(W.T*W).trace()
    print("Identity in (1874) for G=-I+u*u^t with arbitrary u.")

    E = sp.Matrix([[1, 2, -1, 1], [3, 1, 1, 0], [0, 1, 1, 2], [0, 2, 0, 1]])
    eta = sp.diag(1, -1, -1, -1)
    for m in range(10):
        W = SKEW[m] if m < 6 else sp.zeros(4)
        z = EYE[:, m-6] if m >= 6 else sp.zeros(4, 1)
        if m < 6:
            W = E.T*W*E
            z = EYE[:, (m+2) % 4]
        else:
            W = SKEW[m-6]+SKEW[-1]
        Q = E.inv().T*E.inv()
        L = eta*Q/2-sp.eye(4)*(eta*Q).trace()/4
        D = E.T*(L.T*eta+eta*L-L.trace()*eta)*E
        assert D == EYE
        assert sum((W*D)[3, q]*z[q]-(W*D)[q, q]*z[3] for q in range(4)) == -W[:, 3].dot(z)


def identity():
    # Exact discrete integration by parts for piecewise-constant differences.
    rng = np.random.default_rng(6044)
    for n in [11, 12, 24]:
        a = rng.integers(-7, 8, (n, n+1, n+2))
        for i in range(3):
            d = np.roll(a, -1, axis=i)-a
            lap = np.roll(d, 1, axis=i)-d
            assert np.sum(a*lap) == np.sum(d*d)
    print("Exact identity underlying (1877) on three rectangular grids.")


vec = e0[:, 2]
P = wedge(vec, e0[:, 3])
S = I+2*np.outer(ETA@vec, vec)
assert abs(vec@ETA@vec+1.) < 1.e-14


class Diagonal(Boost):
    def __init__(self, i, amp=1):
        super().__init__(i, 0, amp)

    def sign(self, p):
        return self.amp*phase(np.rint(p[..., :3].sum(-1)/self.h).astype(np.int64))

    def K(self, p, r, sector):
        return (self.h*(r == 3)*self.sign(p))[..., None, None]*P

    def y(self, p, sector):
        return (-2*self.sign(p))[..., None]*vec


def diagonal():
    print(" i    autocorrelation    trace")
    for i in [6, 10, 14, 18]:
        l = np.arange(-(1 << i), 1 << i)
        z = phase(l)
        assert np.array_equal(z, phase(l*2))
        y = phase(l+1)
        r = np.mean(z*y)
        assert abs(r+1/3) < (i+2)*2.**(-i)
        print(f"{i:2}    {r:14.9f}    {r*np.trace(S):12.9f}")
    print(" i      link/h^3      even part      angle       y")
    for i in [6, 10, 14]:
        x = np.zeros((49, 4))
        x[:, 0] = np.arange(-24, 25)*2.**(-i)
        F, F2 = Diagonal(i), Diagonal(i+1)
        assert np.array_equal(F.e(x), F2.e(x))
        assert np.array_equal(F.y(x, 0), F2.y(x, 0))
        err = 0.
        for t in range(4):
            def link(T, p):
                K = T.K(p+T.h*I[t]/2, t, 0)
                return np.linalg.solve(I-K/2, I+K/2)
            diff = link(F, x)-link(F2, x)@link(F2, x+F2.h*I[t])
            err = max(err, abs(diff).max()/F.h**3)
        r = rows(F, x)
        even = (r[3]+rows(Diagonal(i, -1), x)[3])/2
        u = F.sign(x)*(F.sign(x+I[2]*F.h)+F.sign(x-I[2]*F.h))/2
        dev = abs(even-u[:, None, None]*S).max()
        ang, y = abs(r[4]).max(), abs(r[6]).max()
        assert err < .5 and dev < 4*F.h**2 and min(ang, y) > .05
        print(f"{i:2}    {err:11.7f}    {dev:12.9f}    {ang:9.6f}   {y:9.6f}")


if __name__ == "__main__":
    blocks()
    ranks()
    pairing()
    identity()
    diagonal()
