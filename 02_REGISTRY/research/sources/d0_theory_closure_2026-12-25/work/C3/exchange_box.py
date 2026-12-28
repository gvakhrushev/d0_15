"""Exact algebra and scale checks for (4709)-(4785), no spacetime solver."""

from itertools import product
from fractions import Fraction as F

from sympy import Matrix, diag, eye, expand, symbols, zeros, Rational


def ricci(g, k, H):
    a = g.inv()
    K = a*k
    h = a*H
    tr = h.trace()
    assert (k.T*K)[0] == 0
    assert H*K == k*tr/2
    B = (h*h).trace()-tr**2/2
    # Independently assemble Christoffel products, no trace reversal here.
    C = [Matrix(4, 4, lambda i, j: (k[i]*h[m, j]+k[j]*h[m, i]-K[m]*H[i, j])/2)
         for m in range(4)]
    rho = range(4)
    contraction = Matrix(4, 4, lambda i, j: sum(
        C[u][u, v]*C[v][i, j] - C[u][j, v]*C[v][i, u] for u, v in product(rho, repeat=2)))
    assert (contraction+B*k*k.T/4).applyfunc(expand) == zeros(4)
    return expand(B), contraction


def polarizations():
    flat = diag(-1, 1, 1, 1)
    k = Matrix([-1, 0, 0, 1])
    p, b, u, v, w, s = symbols("p b u v w s")
    T = Matrix([[0, 0, 0, 0], [0, p, b, 0], [0, b, -p, 0], [0, 0, 0, 0]])
    e = Matrix([u, v, w, s])
    H = T+k*e.T+e*k.T
    B, Q = ricci(flat, k, H)
    assert expand(B-2*(p**2+b**2)) == 0
    assert expand(Q[0, 0].subs({p: 1, b: -2})) == Rational(-5, 2)
    assert Q.applyfunc(lambda x: expand(x.subs({p: 0, b: 0}))) == zeros(4)
    # A rational, nonorthogonal change of all four coordinates.
    A = Matrix([[2, 1, 0, 0], [1, 3, 0, 0], [0, 1, 1, 2], [0, 0, 0, 2]])
    assert (A.T*flat*A)[0, 1] != 0
    B1, _ = ricci(A.T*flat*A, A.T*k, A.T*H*A)
    assert expand(B1-B) == 0
    bad = H+eye(4)
    assert bad*flat*k != k*(flat*bad).trace()/2
    print("4765-4767: all six polarization parameters in two frames; B =", B, "Ric00(1,-2) = -5/2")


def source():
    n = symbols("n", positive=True)
    N, D = symbols("N D", positive=True)
    turns = 0
    for i, j in product(range(-1, 2), repeat=2):
        g = diag(-N**2, 2, 5, 4)
        g[0, 1] = g[1, 0] = i
        g[0, 2] = g[2, 0] = j
        a = g.inv()
        # Ric / (8*pi), from 4758 with both indices down.
        R = n/(D*N)*(g[:, 0]*g[:, 0].T+N**2*g/2)
        T = (a*R*a-(a*R).trace()*a/2).applyfunc(lambda z: z.cancel())
        assert T == diag(n/(D*N), 0, 0, 0)
        flux = D*T*g[:, 0]
        assert flux == Matrix([-n*N, 0, 0, 0])
        assert (flux.diff(N)[0]-D*(T*g.diff(N)).trace()/2).cancel() == 0
        assert (flux.diff(N)[0]+D*(T*g.diff(N)).trace()/2).cancel() == -2*n
        turns += 1
    print("4758/4768: trace reversal and time balance on", turns, "shifted or diagonal metrics; opposite sign leaves -2*n")


def exponents():
    # Pair = constant + coefficient * nu. Individual margins below are exact.
    def mul(c, a):
        return tuple(c*i for i in a)

    def add(*args):
        return tuple(map(sum, zip(*args)))

    def sub(a, b):
        return add(a, mul(-1, b))

    ell, r, S, H, P, nu = (3, 0), (F(3, 2), 8), (1, 5), (1, 1), (0, -4), (0, 1)
    r2 = mul(2, r)
    assert sub(r2, ell) == mul(16, nu)
    assert sub(add(r2, P), ell) == mul(12, nu)
    assert sub(add(mul(3, S), mul(2, P)), ell) == mul(7, nu)
    assert sub(add((1, 0), mul(2, S)), ell) == mul(10, nu)
    assert sub(mul(4, r), add(ell, mul(3, H))) == mul(29, nu)
    assert sub(mul(4, r), add(ell, mul(3, S))) == mul(17, nu)
    assert sub(add(mul(3, r), mul(2, P)), ell) == (F(3, 2), 16)
    for v in (F(0), F(1, 500)):
        assert 4-2*v > (1+5*v)*(2+v/4)
        assert 1+5*v < F(3, 2)-8*v
        assert (1+5*v)/4 < 1
    print("4737,4742,4754,4780: exponents 12nu,7nu,10nu,29nu,17nu; Morrey and initial margins positive")


def mixed():
    # Derivatives of the mixed term in 4750 at one point.
    failures = 0
    length = 0
    for A, Ax, At, gt, gx, gxt in product(range(-1, 2), repeat=6):
        old = Ax*gt+At*gx+2*A*gxt
        new = 2*Ax*gt+2*A*gxt
        correction = Ax*gt-At*gx
        assert new-correction == old
        failures += int(new != old)
        length += 1
    assert failures
    print("4750:", length, "mixed derivative checks;", failures, "fail without quadratic correction")


def hostile():
    # n^4 full 4-cubes split each spatial cube into n^3 thinner disjoint
    # equal pieces. Move one pulse successively through them during a time r.
    for n in (2, 5, 11, 17):
        r = F(1, n)
        w2 = n**3
        # In each time interval of length r a fixed line sees the pulse once.
        active = r/n**3
        line = n*active*w2
        box = r*(r**3/n**3)*w2
        maximum = n*r*w2
        assert (line, box, maximum) == (1, r**4, n**3)
        assert (1/r)*r == 1 and (1/r)*r**4 == r**3
    print("4710/4785: line and normalized box = 1 while integral of spatial maximum reaches", maximum)


if __name__ == "__main__":
    mixed()
    polarizations()
    source()
    exponents()
    hostile()
