"""C8. Two noncommuting boosts. The unshifted commutator is not the plaquette source."""
from itertools import combinations
import numpy as np
import sympy as sp

from check import EYE, PAIRS, SKEW, wedge, ETA, site_rows
from dual_plane import I, Data, T, z, P, zero
from mixed_curl import E0, flow

d, b, c = P.T
U = (np.outer(z, c)-np.outer(c, z))@ETA
V = (np.outer(d, c)-np.outer(c, d))@ETA
eps = 1/64
alpha = np.array([0, 1, 1])
beta = np.array([1, 1, 1])


def boost(v, D):
    return I+np.sinh(v)[..., None, None]*D+(np.cosh(v)-1)[..., None, None]*(D@D)


def field(x, i, offset):
    """Tents of height 2^-j on 4Z^3+offset at level j. Levels j>i vanish on this grid."""
    t = np.zeros(x.shape[:-1])
    for j in range(2, i+1):
        y = ((x[..., :3]*2**j-offset+2) % 4)-2
        t += np.prod(np.maximum(0., 1-abs(y)*2**(j+2)), axis=-1)/2**j
    return eps*t


class Flat(Data):
    def frame(self, x):
        return boost(field(x, self.i, alpha), U)@boost(field(x, self.i, beta), V)

    def e(self, x):
        sig = eps*flow(x[..., 0], self.i, 1/3)
        return self.frame(x)@(E0+sig[..., None, None]*np.outer(E0[:, 3], I[0]))

    def K(self, mid, r, sector):
        step = self.h*I[r]/2
        a = self.frame(mid-step)
        b0 = self.frame(mid+step)
        Q = a@ETA@T(b0)@ETA
        return 2*np.linalg.solve(I+Q, Q-I)


def symbolic():
    e = sp.Matrix(E0).applyfunc(sp.Rational)
    eta = sp.diag(1, -1, -1, -1)
    A, B = (sp.Matrix(y).applyfunc(sp.Rational) for y in (U, V))
    D = e.inv()*(A*B-B*A)*eta*e.inv().T
    assert (D[0, 1]+D[0, 2])/64 == -sp.Rational(1, 70)
    print("Single-site projected commutator at the center before the small perturbation:",
          (D[0, 1]+D[0, 2])/64)
    # Arbitrary metric, arbitrary axial gauge. Skew matrices use frame coordinates.
    g = sp.Matrix(4, 4, lambda j, k: sp.Symbol("g%d%d" % tuple(sorted([j, k]))))
    A = sum((v*H for v, H in zip(sp.symbols("a:6"), SKEW)), sp.zeros(4))
    s = sp.Matrix([*sp.symbols("s:3"), 0])
    W = [s[j]*A for j in range(4)]
    m = sum((W[j][:, j] for j in range(4)), sp.zeros(4, 1))
    first = s.dot(m)*EYE-s*m.T+sp.Matrix.hstack(*[w*s for w in W]).T
    zero(first)
    # Under X_r -> X_r+d_r A the direction changes by -d_r (A g)_{*,3}.
    h = -(A*g)[:3, 3]
    for t in range(3):
        for l in range(3):
            Z = wedge(EYE[:, 3], EYE[:, l])
            sig = sum((Z*g*W[j]-W[j]*g*Z)[t, j] for j in range(4))
            zero([sig+int(t == l)*s[:3, 0].dot(h)-s[l]*h[t]])
    # Free passive reading on that same change.
    y = sum((W[j]*g)[j, 3] for j in range(4))
    zero([y+s[:3, 0].dot(h)])
    # Angular rows for the pure gradient at an arbitrary frequency.
    for t in range(4):
        for Z in SKEW:
            F = -(A*g)                  # metric variation is zero
            U0 = F.trace()*s-F.T*s
            Frow = -wedge(U0, EYE[:, t])+wedge(s, F[t, :].T)
            sig = sum((Z*g*W[j]-W[j]*g*Z)[t, j] for j in range(4))
            zero([sig+sum(Frow[r, k]*Z[r, k] for r, k in PAIRS)])
    u, v = sp.symbols("u v", nonzero=True)
    zero([(1+v)*(v-1)/(2*(u-1))-(v*v-1)*(1+u)/(2*(u*u-1))])
    print("Frozen gauge. 16 frame rows, angular rows, passive reading and transfer cancel.")


def marks(L, off):
    n = 4 << L
    f = np.zeros((n, n, n))
    for k in range(L+1):
        s = tuple(slice(int(j)<<k, n, 4 << k) for j in off)
        f[s] = 1 << k
    return f


def averages():
    print(" L   01 local   02 local   12 local    max loop mean    011 parity    111 parity")
    for L in [0, 1, 2, 4]:
        a, b0 = marks(L, alpha), marks(L, beta)
        def step(F, j):
            return np.roll(F, -1, axis=j)
        parity = (-1.)**(np.indices(a.shape).sum(axis=0) % 2)
        ans = []
        err = 0.
        for r, t in combinations(range(3), 2):
            da, db = step(a, r)-a, step(b0, r)-b0
            ea, eb = step(a, t)-a, step(b0, t)-b0
            ans.append((da*eb-ea*db).mean())
            path = [(da, db), (step(ea, r), step(eb, r)), (-step(da, t), -step(db, t)), (-ea, -eb)]
            Q = sum(x*p-y*q for (x, y), (q, p) in combinations(path, 2))/2
            err = max(err, abs(Q.mean()))
        ca, cb = (parity*a).mean(), (parity*b0).mean()
        tail = sum(4.**(-k) for k in range(1, L+1))/64
        assert ca == 1/64+tail and cb == -1/64+tail
        assert ans == [1/64, 1/64, 0.] and err == 0
        print(f"{L:2} {ans[0]:10.6f} {ans[1]:10.6f} {ans[2]:10.6f} {err:16.1f} {ca:13.9f} {cb:13.9f}")


def trial():
    print(" i   maximum raw row   storage error     boost residual/h^0.5")
    for i in [6, 8, 10]:
        F, H = Flat(i), Flat(i+1)
        grid = np.indices((4, 4, 4)).reshape(3, -1).T
        x = np.column_stack((grid, np.zeros(len(grid))))*F.h
        x = np.vstack((x, 2*x, 4*x+F.h*I[1]))
        raw = site_rows(F, x, F.h, ETA, (0, 15))
        err = np.max([abs(v).max() for v in raw])
        store = abs(F.e(x)-H.e(x)).max()
        deviation = 0.
        a0 = boost(field(x, i, alpha), U)
        B = a0@V@ETA@T(a0)@ETA
        for r in range(4):
            def turn(M, p):
                K = M.K(p+M.h*I[r]/2, r, 0)
                return np.linalg.solve(I-K/2, I+K/2)
            store = max(store, abs(turn(F, x)-turn(H, x)@turn(H, x+H.h*I[r])).max())
            diff = lambda a: (field(x+F.h*I[r], i, a)-field(x, i, a))/F.h
            test = F.K(x+F.h*I[r]/2, r, 0)/F.h+diff(alpha)[:, None, None]*U+diff(beta)[:, None, None]*B
            deviation = max(deviation, np.linalg.norm(test)/np.sqrt(len(x)*F.h))
        print(f"{i:2}  {err:16.5g}  {store:14.4g}    {deviation:18.5g}")
        assert np.isfinite([err, store, deviation]).all() and err < 1.e-5 and store < 1.e-10 and deviation < 1.e-5


if __name__ == "__main__":
    symbolic()
    averages()
    trial()
