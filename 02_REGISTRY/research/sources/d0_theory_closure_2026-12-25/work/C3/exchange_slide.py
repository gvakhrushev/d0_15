"""Check the two velocity tests and the curvature symbols in (760)–(768)."""
from itertools import product

from sympy import Matrix, Rational, cos, diff, eye, integrate, pi, simplify, sin, symbols, zeros


def test_product():
    t = symbols("t", real=True)
    omega, energy = symbols("omega energy", positive=True)
    z = sin(omega*t) / 4
    Q = energy*cos(omega*t)/(2*omega)
    assert simplify(diff(Q, t) + 2*energy*z) == 0
    s = symbols("s", real=True)
    values = [simplify(integrate(sign*energy*sin(s)**2 / 16, (s, 0, 2*pi))/(2*pi*energy))
              for sign in (-1, 1)]
    assert values == [-Rational(1, 32), Rational(1, 32)]
    # Smooth velocity z(t), P^1 = P^0 z + Q' and test z.
    # In one full cycle int z Q' = - int z' Q, with an arbitrary amplitude.
    r = symbols("r", real=True)
    v = 2*r*sin(s) + cos(2*s)
    q = 3*cos(s) + r*sin(2*s)
    assert integrate(v*diff(q, s)+diff(v, s)*q, (s, 0, 2*pi)) == 0
    print("760: moving wall x momentum / energy", values[0],
          "wall squared", values[1], "moment identity exact")


def sym_gradient(x, u):
    return x*u.T+u*x.T


def test_projections(dim):
    k = Matrix(range(1, dim+1))
    z = (k.T*k)[0]
    Q = k*k.T / z
    P = eye(dim)-Q
    raw = Matrix(dim, dim, lambda i, j: symbols("h%d%d" % (min(i,j), max(i,j))))
    T = P*raw*P
    l = (k.T*raw*k)[0]/z**2
    u = (eye(dim)-Q/2)*raw*k/z
    assert (raw - T - sym_gradient(k, u)).applyfunc(simplify) == zeros(dim)
    assert (T*k).applyfunc(simplify) == zeros(dim, 1)
    assert simplify((k.T*(raw-l*k*k.T)*k)[0]) == 0
    print("767: dimension", dim, "both projections exact for general symmetric input")


def test_riemann(dim):
    I = range(dim)
    xi = Matrix(symbols("x0:%d" % dim))
    u = Matrix(symbols("u0:%d" % dim))
    H = sym_gradient(xi, u)
    G = Matrix(dim, dim, lambda a, b: symbols("g%d%d" % (min(a,b), max(a,b))))
    # Symbol before raising the first index.
    C = {}
    for a, i, j in product(I, repeat=3):
        C[a, i, j] = ((xi[i]*H[a,j]+xi[j]*H[a,i]-xi[a]*H[i,j])/2).expand()
        assert C[a, i, j] == u[a]*xi[i]*xi[j]
    U = G*u
    A = [U*xi.T*xi[i] for i in I]
    for i, j in product(I, repeat=2):
        assert xi[i]*A[j] == xi[j]*A[i]
        # Matrix commutator after raising. No orthogonality or null restriction.
        assert (A[i]*A[j]-A[j]*A[i]).applyfunc(lambda x: x.expand()) == zeros(dim)
    if dim == 3:
        L = symbols("l")*xi*xi.T
        for i,j,k,a in product(I, repeat=4):
            assert L[i,k]*L[j,a]-L[i,a]*L[j,k] == 0
            assert xi[j]*L[i,k]-xi[k]*L[i,j] == 0
            assert A[j][a,i]*L[a,k]-A[k][a,i]*L[a,j] == 0
    print("768: dimension", dim, "antisymmetry exact for symbolic covector and inverse metric")


def test_null_and_slice():
    # Null covector, off-diagonal inverse 0--1 block. Check ranks for all
    # components of the Ricci and screen conditions together.
    g = Matrix([[0,-1,0,0],[-1,0,0,0],[0,0,1,0],[0,0,0,1]])
    k = Matrix([1,0,0,0])
    H = Matrix(4,4, lambda i,j: symbols("a%d%d" % (min(i,j),max(i,j))))
    b = H*g*k - k*(g*H).trace()/2
    F = Matrix(list(sym_gradient(k, b))+[H[2,2], H[2,3]])
    assert F.jacobian(sorted(H.free_symbols, key=str)).rank() == 6
    a = Matrix(symbols("a0:4"))
    assert sym_gradient(k,a).reshape(16,1).jacobian(a).rank() == 4
    assert F.xreplace({H[i,j]:sym_gradient(k,a)[i,j] for i,j in product(range(4),repeat=2)}) == zeros(18,1)
    X = Matrix([1,0,0])
    L = H[:3,:3]
    constraints = list(L*X-X*L.trace())+list(L[1:,1:])
    assert Matrix(constraints).jacobian(sorted(L.free_symbols, key=str)).rank() == 5
    print("null Ricci + zero screen: kernel 4; slice momentum + zero screen: kernel 1")


if __name__ == "__main__":
    test_product()
    test_null_and_slice()
    for n in (3,4):
        test_projections(n)
        test_riemann(n)
