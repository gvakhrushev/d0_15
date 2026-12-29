"""C8. The two terms in a null source and their compensation, NULL_ROW_RU.md."""
import numpy as np
import sympy as sp

from check import ETA, SKEW, site_rows
from curved_sign import I, R, D, Y, V, b, z, c, d, wedge, phase, rough, Data

N = c+b
P, J = wedge(N, d), wedge(N, z)
rho = D.copy()
rho[0] = 0.
xi = V-Y


def primitive(x, i):
    # Integral of the infinite series, exact tail integral at a dyadic vertex.
    y = 0.*x
    for k in range(i):
        u = x*(1 << k)
        p = u % 1
        y += 2.**(-4*k/3)*(np.floor(u)*.25+np.where(p < .5, p**2/2, .25-(p-1)**2/2))
    return x+1/8*(y+x*.25*2.**(-i/3)/(1.-2.**(-1/3)))


def tone(n):
    return np.where(n % 3 == 0, 1., -.5)


class NullData(Data):
    def __init__(self, i, lam, amp=1., extra=0.):
        super().__init__(i)
        self.lam, self.amp, self.extra = lam, amp, extra

    def e(self, p):
        X = primitive(p[..., 0], self.i)
        return (rough(p[..., 0], self.i)[..., None, None]*np.outer(z, R[0])
                + np.outer(d, D) + np.outer(b, Y)+np.outer(c, V)
                + (self.lam*X**2)[..., None, None]*np.outer(N, xi))

    def sign(self, p):
        return self.amp*phase(np.rint(p[..., 0]/self.h).astype(np.int64))

    def y(self, p, sector):
        return -2*self.sign(p)[..., None]*N

    def K(self, p, r, sector):
        X = primitive(p[..., 0], self.i)
        n = np.rint(p[..., 0]/self.h).astype(np.int64)
        k1 = self.h*(self.sign(p)*rho[r]+self.extra*tone(n)*xi[r])
        k2 = -2*self.h*self.lam*X*xi[r]
        return k1[..., None, None]*P+k2[..., None, None]*J


def rows(F, x):
    G, K, Phi, Yrow = site_rows(F, x, F.h, ETA, (0, 15))
    E, y = F.e(x), F.y(x, 0)
    det = np.linalg.det(E)[:, None, None]
    frame = G@E.swapaxes(-1, -2)
    ym = Yrow.sum(axis=0)
    ypart = np.einsum('xi,xj->xij', ym, y)-np.einsum('xi,xi->x', ym, y)[:, None, None]*I
    angle = np.zeros_like(frame)
    for r in range(4):
        k = F.K(x+F.h*I[r]/2, r, 0)
        # site_rows returns the gradient in the upper triangle of eta*K.
        w = k@ETA
        q = ETA@K[:, :, r].sum(axis=0)@ETA
        angle += q@w.swapaxes(-1, -2)-np.einsum('xij,xij->x', q, w)[:, None, None]*I/2
    # Check the full contraction directly on a nonsymmetric test.
    A = np.arange(16).reshape(4, 4)/13.
    direct = np.einsum("xij,xij->x", G, A@E)+np.einsum("xi,xi->x", ym, y@(A-np.trace(A)*I).T)
    for r in range(4):
        k = F.K(x+F.h*I[r]/2, r, 0)
        dk = (A@k@ETA+k@ETA@A.T-np.trace(A)*k@ETA)@ETA
        direct += .5*np.einsum("xij,xij->x", K[:, :, r].sum(0), ETA@dk)
    full = frame+ypart+angle
    assert np.max(abs(direct-np.einsum("ij,xij->x", A, full))) < 2.e-8
    return frame/det, ypart/det, angle/det, full/det, K*F.h, Phi, Yrow


def check_coefficients():
    assert np.array_equal(P@P@P, 0.*P)
    assert np.array_equal(J@J@J, 0.*J)
    assert np.array_equal(P@J, 0.*J) and np.array_equal(J@P, 0.*J)
    assert np.array_equal(P@P, np.outer(N, N)@ETA)
    assert np.array_equal(J@J, np.outer(N, N)@ETA)
    E = sp.Matrix(NullData(1, 0).e(np.zeros(4))).applyfunc(sp.Rational)
    g = E.T*sp.diag(1, -1, -1, -1)*E
    m, n, p = [sp.Matrix(v).applyfunc(sp.Rational) for v in (N, d, rho)]
    m, n = E.inv()*m, E.inv()*n
    X = m*n.T-n*m.T
    assert X*p == m and p.dot(m) == m.dot(g*m) == 0
    out = [(-2*(X*g*L*p)[3], 2*m[3]*(L*g)[0, 0]) for L in SKEW]
    assert out[3] == (sp.Rational(-36, 245), 0)
    assert out[0] == (sp.Rational(192, 245), -sp.Rational(192, 245))
    print("Exact passive coefficients (A,B):", out)
    # Average the two orientations of one mixed loop using commuting variables
    # x and y for h times the two link generators. Only degrees <= 2 survive.
    x, y, t = sp.symbols("x y t")
    def exp(a):
        return 1+t*a+t*t*a*a/2
    def reduce_poly(v):
        return sp.expand(v).as_poly(t).rem(sp.Poly(t**3, t)).as_expr()
    left = reduce_poly((1+exp(x-y))*(1+exp(y)))
    right = reduce_poly((1+exp(y-x))*(1+exp(x)))
    for v in [left, right]:
        assert sp.expand((v+v.subs(t, -t))/2-4-(x*x-x*y+y*y)*t*t) == 0
    v = reduce_poly((1+exp(x-y))*(1-exp(y)))
    assert sp.expand((v-v.subs(t, -t))/2+2*t*y) == 0
    print("Nilpotent generators and mixed loop parity are exact.")


def samples(i):
    q = np.rint(np.linspace(-.45, .45, 49)*2.**i)
    x = np.zeros((q.size, 4))
    x[:, 0], x[:, 1], x[:, 2] = q*2.**-i, .125, .25
    return x


def test():
    print("Peak absolute normalized components on 49 sites, two meters.")
    print(" i  lam   s   t    frame     K part    y part     full      omega      Phi        y")
    T = np.outer(ETA@N, N)
    for i in [4, 6, 8, 10, 12]:
        x = samples(i)
        for lam, amp, extra in [(0, 1, 0), (1, 0, 0), (1, 1, 0), (0, 1, 1), (1, 1, 1)]:
            f = NullData(i, lam, amp, extra)
            h, t = f.h, x[:, 0]
            g, w, a, full, r, p, y = rows(f, x)
            D0 = (primitive(t+h, i)-primitive(t-h, i))/(2*h*rough(t, i))
            assert np.max(abs(g+2*lam*D0[:, None, None]*T)) < 1.e-7
            assert np.max(abs(w-amp**2*T)) < 1.e-8
            assert np.max(abs(a-amp**2*T)) < .7*h
            assert np.max(abs(y+f.sign(x)[:, None]*np.linalg.det(f.e(x))[:, None]*(ETA@N)/4)) < 1.e-9
            assert np.max(abs(p)) < 1.e-9
            vals = np.array([np.max(abs(j)) for j in [g, a, w, full, r, p, y]])
            assert np.isfinite(vals).all()
            if amp:
                assert vals[4] > .5 and vals[6] > .2
                if lam:
                    assert vals[3] < .55*h**(1/3)
                else:
                    assert vals[0] < 1.e-7
            print(f"{i:2}   {lam}    {amp}   {extra} "+" ".join(f"{v:9.6f}" for v in vals))


def storage():
    # Include both sides of zero and all old labels.
    for i in [4, 7, 10, 13]:
        f, r = NullData(i, 1, extra=1), NullData(i+1, 1, extra=1)
        x = samples(i)
        assert np.max(abs(f.e(x)-r.e(x))) < 1.e-13
        assert not np.any(f.y(x, 0)-r.y(x, 0))
        for j in range(4):
            def link(data, u):
                k = data.K(u+data.h*I[j]/2, j, 0)
                return np.linalg.solve(I-k/2, I+k/2)
            assert np.max(abs(link(f, x)-link(r, x)@link(r, x+r.h*I[j]))) < 1.e-13
    print("Stored vertices and product of both half-links, all directions.")


def parity_blocks():
    from check import symbol, G
    a, b1, b2 = sp.symbols('a b1 b2')
    q = [a, b1, b2, sp.S.Zero]
    h = symbol(G, q)[:, 1:]
    # Equation (1743) in centered edge variables W. Only columns W and z.
    row = h[17+6*3+3, :]
    D = SKEW[3]
    expected = sp.zeros(1, 28)
    for j in (1, 2):
        for n, L in enumerate(SKEW):
            expected[0, 6*j+n] = -2*(L*G*D)[3, j]
    expected[0, 27] = G[1, 2]*((1-b2**2)/(1+b2**2)-(1-b1**2)/(1+b1**2))
    assert not any((row-expected).applyfunc(sp.cancel))
    # Equation (1745) in uncentered variables on the parity axis.
    for j in (1, 2):
        l = 3-j
        active = b1 if j == 1 else b2
        silent = b1 if l == 1 else b2
        raw = h[3, :].subs(silent, 0)*(1+a**2)/(2*a)
        raw = raw.applyfunc(lambda y: sp.limit(sp.cancel(y), active, sp.oo))
        for n in range(6):
            raw[0, 6*j+n] = 0  # factor cos(pi/2) converting W to raw X
        ex = sp.zeros(1, 28)
        ex[0, 27] = 1
        for n, L in enumerate(SKEW):
            ex[0, 6*l+n] = 2*L[3, l]
        assert not any((raw-ex).applyfunc(sp.cancel))
    print("C2 passive test (1743) at all frequencies and the two parities in (1745).")


def inheritance():
    i = np.arange(16*32)
    s = phase(i)
    t = (phase(i+1)+phase(i-1))/2
    wrong = []
    for r in (1, 3):
        n = i[i % 8 == r]
        v = np.zeros((len(n), 2))
        for sign in [-1, 1]:
            m = 2*n+sign
            b0 = phase(m)
            c0 = (phase(m+1)+phase(m-1))/2
            v += np.stack([b0, c0-b0], axis=1)/2
        row = (np.stack([s[n], t[n]-s[n]], axis=1)-v)*s[n, None]
        assert not np.any(row-row[0])
        wrong.append(row[0])
    assert np.array_equal(wrong, [[1., -1.5], [1., -2.]])
    print("Transfer discrepancy, two columns A and B:", np.array(wrong).tolist())
    l = np.arange(3*256, dtype=np.int64)
    assert np.array_equal(tone(2*l), tone(l))
    fine = (tone(2*l+1)+tone(2*l-1))/2
    assert np.array_equal(fine, -.5*tone(l))
    assert np.mean(2*tone(l)**2) == 1
    assert np.mean(2*tone(l)*fine) == -.5
    assert sp.Matrix([[sp.Rational(str(x)) for x in v[1:3]]
                      for v in [rho, xi]]).det() == sp.Rational(-3, 4)
    print("Second profile: old moment 1, shifted fine moment -1/2, direction minor -3/4.")


if __name__ == '__main__':
    check_coefficients()
    parity_blocks()
    inheritance()
    storage()
    test()
