"""C8. A product of separated waves: surviving row, both units, and line probes."""
import numpy as np
import sympy as sp
import mpmath as mp

from birth import BASE, ETA, PAIRS, SKEW, site_rows, I, a, b, Trial

d = a-b
u = I[3]
kappa = 1/32


def indices(j, ratio):
    m = 1
    while m < j:
        yield m
        m *= ratio


def phase(t, m):
    return 2*np.pi*np.remainder(2**m*t, 1.)


def forms(j, ratio, t, w, diagonal=True):
    p = sum(2**(-i/3)*abs(t*2**i-np.rint(t*2**i)) for i in range(j))
    f = np.ones_like(t)
    q = np.zeros_like(w)
    h = np.zeros_like(t+w)
    c = np.zeros_like(t+w)
    terms = []
    for m in indices(j, ratio):
        z = kappa*2**(-m/3)
        x = z*np.sin(phase(t, m))
        y = z*np.sin(phase(w, m))
        f /= 1-x
        q += y
        if diagonal:
            h += z**2/2*(np.cos(phase(t+w, m))-1)
            c += z**2/2*(np.cos(phase(t-w, m))-1)
        terms.append((x, y))
    beta = kappa*p[..., None]*a+q[..., None]*b+h[..., None]*(a+b)+c[..., None]*d
    scalar = h+(f-1)*(q+h-c)
    if diagonal:
        folded = sum(y*f*(1-x) for x, y in terms)
        assert np.max(abs(scalar-(folded+c-q))) < 1.e-15
    return f, beta, scalar


class Record(Trial):
    def __init__(self, j, ratio, diagonal):
        super().__init__(j)
        self.ratio, self.diagonal = ratio, diagonal

    def e(self, points):
        F, beta, _ = forms(self.j, self.ratio, points@a, points@b, self.diagonal)
        return BASE@(I+np.outer(d, a)*(F-1)[..., None, None]+u[:, None]*beta[..., None, :])


def scalar(j, ratio, t, w, diagonal):
    h = 2.**(-j)
    z = lambda s, v: forms(j, ratio, t+s*h, w+v*h, diagonal)[2]
    return (z(1, 1)-z(-1, -1)-z(1, 0)+z(-1, 0)-z(0, 1)+z(0, -1))/2


def loops():
    tests = np.stack([ETA@BASE@np.array(B, float)@BASE.T@ETA for B in SKEW])
    for ratio in (2, 3):
        for j in (3, 5, 7, 10, 12):
            N = 2**j
            x = np.random.default_rng(427+j).integers(N, size=(24, 4))/N
            for diagonal in (False, True):
                record = Record(j, ratio, diagonal)
                assert np.array_equal(record.e(x), Record(j+1, ratio, diagonal).e(x))
                E, K, phi, y = site_rows(record, x, 1/N, ETA, (0, 15))
                H = np.einsum('sxrab,kab->sxrk', K/N**2, tests)/np.linalg.det(BASE)
                expect = np.zeros_like(H)
                z = scalar(j, ratio, x@a, x@b, diagonal)
                expect[:, :, 3, :2] = z[None, :, None]
                assert np.max(abs(H-expect)) < 3.e-14
                assert np.max(abs(y/N)) < 3.e-14
                assert np.max(abs(E)) == np.max(abs(phi)) == 0
                if j == 3 and diagonal:
                    assert np.max(abs(z)) < 1.e-16
                if j == 7 and not diagonal:
                    assert np.max(abs(z)) > 1.e-6
    print("20 records: exact old sites, both sectors, 74 differential rows, omission of H and C detected")


def both_signs():
    step = sp.symbols("step", positive=True)
    eta = sp.diag(1, -1, -1, -1)
    for (i, j), skew in zip(PAIRS, SKEW):
        B = skew*eta
        for sign in (-1, 1):
            z = sign*step
            R = (sp.eye(4)-z*B/2).inv()*(sp.eye(4)+z*B/2)
            A = ((R-sp.eye(4))*eta)/z
            expected = skew/(1+eta[i, i]*eta[j, j]*step**2/4)
            assert ((A-A.T)/2-expected).applyfunc(sp.cancel).is_zero_matrix
    print("both signs of six Cayley probes exact before threshold rounding")


def scalar_sample(ratio, m, j):
    # One marked site: t=1/(4*2^m), w=0. All earlier waves are retained.
    with mp.workdps(160):
        h = mp.power(2, -j)
        t = mp.power(2, -m-2)
        S = lambda v, i: mp.sinpi(2**(i+1)*v)
        amplitude = lambda i: mp.power(2, -mp.mpf(i)/3)/32

        def mixed(dt, dw):
            l = list(indices(j, ratio))
            x = [1-amplitude(i)*S(t+dt*h, i) for i in l]
            y = [amplitude(i)*S(dw*h, i) for i in l]
            return mp.fdot(x, y)/mp.fprod(x)

        val = (mixed(1, 1)-mixed(-1, -1)+mixed(0, -1)-mixed(0, 1))/2
        norm = amplitude(m)*amplitude(m//ratio)*2**(m//ratio)
        return float(val/h/norm)


def moments():
    # On the active grids sample all 4 x 4 slots of the new frequency
    # and all phases of the preceding frequency, separately on t and w.
    for ratio in (2, 3):
        m = ratio**(4 if ratio == 2 else 2)
        prev = m//ratio
        phases = 2**(m+2-prev)
        x = np.arange(phases)
        high = np.sin(np.pi*x/2)
        low = np.cos(2*np.pi*x/phases)
        probe = np.outer(high, low)+np.outer(low, high)
        assert abs(probe.mean()) < 1.e-13
        assert abs(np.mean(probe**2)-.5) < 1.e-12
        seq = [ratio**k for k in ((4, 5, 6, 7, 8) if ratio == 2 else (2, 3, 4, 5))]
        vals = [scalar_sample(ratio, v, v+2)/(-2*np.pi) for v in seq]
        assert abs(vals[-1]-1) < 1.e-9
        assert abs(scalar_sample(ratio, seq[-1], seq[-1]+3)/(-2*np.pi)-(1-np.sqrt(.5))) < 1.e-9
        print("ratio", ratio, "mean square 1/2, -N/(2*pi*h*A) at active sites:",
              ", ".join(f"{v:.7f}" for v in vals))


def probes():
    E = sp.eye(4)
    v = [E[:, 1]-E[:, 0], E[:, 2], E[:, 3]]
    n = E[:, 0]+E[:, 1]
    zero = sp.zeros(4)
    wedge = lambda x, y: x*y.T-y*x.T
    P = [wedge(v[(i+1) % 3], v[(i+2) % 3]) for i in range(3)]
    sym, G = [], sp.zeros(3)
    for i in range(3):
        for j in range(i, 3):
            S = sp.zeros(3)
            S[i, j] = S[j, i] = 1
            sym.append(S)
            G += S*sp.Symbol(f"g{i}{j}")
    g = sp.diag(0, G)
    basis = [[zero]+[sum((S[i, j]*P[j] for j in range(3)), zero)
                     for i in range(3)] for S in sym]
    contraction = lambda B: sum((B[i][:, i] for i in range(4)), sp.zeros(4, 1))
    for B in basis:
        assert all((A*n).is_zero_matrix for A in B)
        assert contraction(B).is_zero_matrix

    def bilinear(B, W):
        return 2*sum((X*g*Y-Y*g*X)[i, j] for i, X in enumerate(B)
                     for j, Y in enumerate(W))

    gram = sp.Matrix([[bilinear(B, W) for W in basis] for B in basis])
    assert sp.expand(gram.det(method="domain-ge")+1024*G.det()**2) == 0
    z = sp.Matrix.hstack(*v)*sp.Matrix(sp.symbols("z:3"))
    W = [zero]+[wedge(bi, z)/4 for bi in v]
    assert (contraction(W)+z/2).is_zero_matrix
    assert all(sp.expand(bilinear(B, W)) == 0 for B in basis)
    L = -wedge(n+E[:, 2], -E[:, 0])
    assert L[0, 1] == L[0, 2] == -1 and L[1, 2] == 0
    assert sum(P[2].multiply_elementwise(L)) == 2
    p = sp.Symbol("p")
    t, c = sp.symbols("t c")
    Wp = [zero, t*W[1], W[2], W[3]]
    zp = -2*sp.diag(2/(1+c), 2/(1+c), 1, 1)*contraction(Wp)
    assert sp.simplify(zp[3]-z[3]*(1+t)/2) == 0
    B3 = [zero, zero, zero, P[2]]
    assert sp.expand(bilinear(B3, Wp)-(t-1)*bilinear(B3, [zero, W[1], zero, zero])) == 0
    # The third row of P[2] is zero. Only the weighted trace contributes.
    g = sp.Matrix(4, 4, lambda i, j: sp.Symbol(f"h{min(i, j)}{max(i, j)}"))
    Z = P[2]*g
    full = sum(w*(Z[3, q]*zp[q]-Z[q, q]*zp[3]) for q, w in enumerate((c, c, 1, 1)))
    assert sp.cancel(full-(1-c)*(Z[0, 0]+Z[1, 1])*z[3]*(1+t)/2) == 0
    functions = (1-sp.sin(p)/p, (1-sp.cos(p))*(1+sp.sin(p)/p), 1-sp.cos(p))
    J = sp.Matrix([[sp.series(f, p, 0, 8).removeO().coeff(p, i)
                   for f in functions] for i in (2, 4, 6)])
    assert J.det() == sp.Rational(1, 50400)
    print("six probes: det = -1024*det(G)^2, contraction = -z/2, pairing = 2, Taylor det = 1/50400")


if __name__ == "__main__":
    loops()
    both_signs()
    moments()
    probes()
