"""C8. Two sparse scalar waves, one affine and one discontinuous at a joint zoom."""

from math import pi

import numpy as np
import sympy as sp

from check import BASE, ETA, PAIRS, SKEW, symbol, site_rows, wedge
from continuous import frequency


def restricted_symbol():
    # Full symmetric g in the basis (e0+e1,v,w,l), including the shift.
    U, H, I0, J, h, i, j, k, m, P = sp.symbols("U H I J h i j k m P")
    x, y, b, X, Y, B = sp.symbols("x y b X Y B")
    u, v = sp.Matrix([1, 1, 0, 0]), sp.Matrix([1, -1, 0, 0])
    w, l = sp.eye(4)[:, 2], sp.eye(4)[:, 3]
    basis = sp.Matrix.hstack(u, v, w, l)
    gram = sp.Matrix([[U, H, I0, J], [H, h, i, j], [I0, i, k, m], [J, j, m, P]])
    metric = basis.T.inv()*gram*basis.inv()
    t = sp.Symbol("t", real=True)
    C = 1/(1+t*t)
    d = 2*C-1
    V = sp.zeros(29, 1)
    V[0] = sp.Symbol("potential")
    for r, (a0, a1, a2) in [(2, (x, y, b)), (3, (X, Y, B))]:
        W = a0*wedge(v, w)+a1*wedge(v, l)+a2*wedge(w, l)
        for idx, (a0, a1) in enumerate(PAIRS):
            V[1+6*r+idx] = W[a0, a1]
    A0 = x+Y
    V[25:, 0] = -2*(A0/C*v+B*w-b*l)
    raw = symbol(metric, [t, t, 0, 0])*V
    assert raw[:17, :].applyfunc(sp.cancel).is_zero_matrix

    def connection(r, first, second):
        M = sum((raw[17+6*r+n]*L/2 for n, L in enumerate(SKEW)), sp.zeros(4))
        return first.dot(M*second)

    yrows = raw[41:, :]
    M = sp.Matrix([[x, y], [X, Y]])
    c, R = sp.Matrix([i, j]), sp.Matrix([B, -b])
    D = sp.Matrix([[k, m], [m, P]])
    identities = [
        connection(0, v, w)+(M*c)[0]+t*t*A0*i,
        connection(0, v, l)+(M*c)[1]+t*t*A0*j,
        v.dot(yrows)+d*(h*A0+c.dot(R)),
        w.dot(yrows)-((1-d)*M*c-A0*c-D*R)[0],
        l.dot(yrows)-((1-d)*M*c-A0*c-D*R)[1],
        connection(2, v, w)-(-t*t*Y*h+(1-t*t)*x*h-(1-d)*B*i-j*b),
        connection(2, w, l)-(-(D*R)[1]+(M*c)[1]+(t*t-1)*A0*j),
    ]
    assert all(sp.cancel(val) == 0 for val in identities)
    assert sp.cancel((1-d)*t*t-(2*t*t-(1-d))) == 0
    # Selected identities force T only. In the diagonal case they leave
    # at least y and X free. The complete active rows eliminate both.
    diag = {H: 0, I0: 0, J: 0, i: 0, j: 0, m: 0, U: -2, h: -2, k: -1, P: 1}
    unknowns = (x, y, b, X, Y, B)
    partial = sp.Matrix([connection(0, v, w), connection(0, v, l),
                         v.dot(yrows), w.dot(yrows), l.dot(yrows),
                         connection(2, v, w), connection(2, w, l)]).jacobian(unknowns)
    full = raw[17:35, :].col_join(basis.T[1:, :]*yrows).jacobian(unknowns)
    for value in (2, sp.sqrt(3), sp.Rational(1, 3)):
        subs = {**diag, t: value}
        M0 = partial.subs(subs)
        assert M0.rank() < 6 and M0[:, [1, 3]].is_zero_matrix
        assert full.subs(subs).rank() == 6
    print("Diagonal control: (138) alone loses two columns, complete active system has rank 6")
    print("All 17 leading rows, seven identities in (138) and final coefficient: exact, general g")


def three_axes():
    U, H, I0, J, h, i, j, k, m, P = sp.symbols("U H I J h i j k m P")
    g = sp.Matrix([[U, H, I0, J], [H, h, i, j], [I0, i, k, m], [J, j, m, P]])
    t = sp.Symbol("t", real=True)
    V = sp.zeros(29, 1)
    V[0] = sp.Symbol("p")
    X = sp.zeros(4)
    for idx, L in enumerate(SKEW):
        V[19+idx] = sp.Symbol("l"+str(idx))
        X += V[19+idx]*L
    Y = (symbol(g, [t, t, t, 0])*V)[41:, :]
    C = 1/(1+t*t)
    T = X[:, 3]
    # The W3 block in y is independent of the z columns.
    y = Y+(2*C-1)*g*T
    assert all(sp.cancel(y[i]-y[0]) == 0 for i in [1, 2])
    assert sp.cancel(y[3]) == 0
    print("Three active components: the transverse y rows and the passive y row agree identically")


def sparse_grid(t, w, j):
    # All later indices have one common residue for f. Each subsequent
    # contribution to the tail after m=32 is below 2^-250 on test grids.
    f = np.zeros_like(t)
    g = np.zeros_like(w)
    for m in (2, 32):
        L = frequency(4*m) % (2**j)
        f += 2.**(-m/2)*(np.cos(2*pi*L*t)-1)
        if m < j:
            g += 2.**(-m/4)*np.sin(2*pi*2**m*w)
    return f, g


def physical():
    I = np.eye(4)
    rng = np.random.default_rng(16123)
    for label, a, b in [("111", [1, 1, 0, 0], [1, 0, 1, 0]),
                        ("211", [0, 1, -1, 0], [1, -1, -1, 0])]:
        a, b = np.array(a), np.array(b)
        n = np.cross(a[:3], b[:3])
        for j in [5, 6, 7, 9]:
            size = 2**j
            x = rng.integers(size, size=(8, 4))/size
            for old, new in zip(sparse_grid(x@a, x@b, j), sparse_grid(x@a, x@b, j+1)):
                assert np.max(abs(old-new)) < 1.e-10

            class Record:
                def e(self, x):
                    f, g = sparse_grid(x@a, x@b, j)
                    return BASE+(f[..., None, None]*np.outer(I[0], a)
                                 + g[..., None, None]*np.outer(I[1], b))/128

                def K(self, x, r, k):
                    return np.zeros(x.shape[:-1]+(4, 4))

                def phi(self, x, k):
                    return np.zeros(x.shape[:-1])

                def y(self, x, k):
                    return np.zeros(x.shape)

            ge, gk, gp, gy = site_rows(Record(), x, 1/size, ETA, (0, 15))

            def product_at(y):
                f, g = sparse_grid(y@a, y@b, j)
                return f*g

            W = sum(d*(product_at(x+I[i]/size)-product_at(x-I[i]/size))*size/2
                    for i, d in enumerate(n))
            expected = np.zeros_like(gk)
            expected[:, :, 3, 2, 3] = -W/(2*128**2)
            expected -= np.swapaxes(expected.copy(), -1, -2)
            assert np.max(abs(gk/size-expected)) < 1.e-9
            assert max(np.max(abs(y)) for y in [ge, gp, gy]) < 1.e-8
            if j == 6:
                t = np.arange(size)/size
                f, g = sparse_grid(t, t, j)
                fg = np.outer(f, g)
                grid = size/2*sum(d*(np.roll(fg, (-a[i], -b[i]), (0, 1))
                                     -np.roll(fg, (a[i], b[i]), (0, 1)))
                                  for i, d in enumerate(n))
                p, q = 2*pi*frequency(j)/size, 2*pi*4/size
                slope = n@np.sin(p*a[:3]+q*b[:3])
                harmonic = size/4*slope*(2**-1+2**-16)*2**(-.5)
                assert abs(np.fft.fft2(grid)[frequency(j), 4]/size**2-harmonic) < 1.e-10
        print(label, "old nodes and the mixed row of both sensors on four levels, complete FFT at j=6")


def limiting_coefficients():
    # Use q=2*pi*2^(-2m) before scaling. At m=32 the direct subtraction
    # sin(p+q)-sin(p) would lose the signal, so use the half-angle identity.
    for m in [2, 32, 512, 8192]:
        j = 3*m
        assert frequency(4*m) % (2**j) == frequency(j)
        assert frequency(4*16*m) % (2**j) == frequency(j)
        p = 2*pi*(frequency(j)/(2**j))
        q = 2*pi*2.**(-2*m)
        ratio = np.sinc(q/pi)
        tail = 1+2.**(-15*m/2)
        one = tail*pi/2*abs((np.cos(p)-1)*ratio-np.sin(p)*q/2*np.sinc(q/(2*pi))**2)
        two = tail*pi*abs((1-np.cos(p))*ratio)
        if m >= 32:
            assert abs(one-3*pi/4)+abs(two-3*pi/2) < 1.e-12
    print("Aliasing through m=8192 exactly, scaled analytic factors tend to 3pi/4 and 3pi/2")


if __name__ == "__main__":
    restricted_symbol()
    three_axes()
    physical()
    limiting_coefficients()
