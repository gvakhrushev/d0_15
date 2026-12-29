"""C3 (3224)–(3267). Exact algebra and scale checks, not an evolution solver."""
from fractions import Fraction as Q
from itertools import product

import sympy as s


def gram_check():
    # Compute C_G on each symmetric variation using Christoffel derivatives.
    # Use a nonorthogonal background with nonzero shift in all three directions.
    S = s.Matrix([[3, 0, 0, 0], [1, 2, 1, 0], [-1, 1, 3, 1], [1, 0, 1, 2]])
    G = S.T*s.diag(-1, 1, 1, 1)*S
    p = s.Matrix([1, 0, 0, 0])
    B = G.inv()
    q = B*p
    A, D = -B[0, 0], s.sqrt(-G.det())
    assert A > 0 and G[0, 0] < 0 and all(q[1:, 0])

    def C(H):
        def christ(k, i, j):
            return sum(B[k, a]*(p[i]*H[j, a]+p[j]*H[i, a]-p[a]*H[i, j])/2
                       for a in range(4))
        Ric = s.Matrix(4, 4, lambda i, j: sum(
            p[k]*christ(k, i, j)-p[j]*christ(k, i, k) for k in range(4)))
        return D*B*(Ric-G*(B*Ric).trace()/2)*B

    def closed(H, K):
        h, k = (B*H).trace(), (B*K).trace()
        return D/2*(A*(B*H*B*K).trace()+2*(q.T*H*B*K*q)[0]
                    -(q.T*H*q)[0]*k-(q.T*K*q)[0]*h-A*h*k)

    basis = []
    for a, b in product(range(4), repeat=2):
        if a <= b:
            H = s.zeros(4)
            H[a, b] = H[b, a] = 1
            basis.append(H)
    coeff = list(map(C, basis))
    assert all(Y[0, :] == s.zeros(1, 4) for Y in coeff)
    gram = s.Matrix(10, 10, lambda i, j: (coeff[i]*basis[j]).trace())
    assert gram == s.Matrix(10, 10, lambda i, j: closed(basis[i], basis[j]))
    assert gram == gram.T and gram.rank() == 6
    t = s.Symbol("t")
    w = s.Matrix([t**(a % 4+1)+a for a in range(10)])
    u = w.diff(t)
    f = (w.T*gram*w)[0]
    assert s.expand(f.diff(t)-2*(u.T*gram*w)[0]) == 0
    assert f.diff(t).subs(t, 1) != 0
    print("time symbol: 100 entries, symmetric rank", gram.rank(),
          "normal speed squared", 1/A, "derivative of quadratic at 1", f.diff(t).subs(t, 1))


def bounds():
    # Powers of rho for (3241). Constants are dropped. Large p,b concentrated
    # on a few cells are allowed. Weighted sums cannot use p=1 pointwise.
    for p, b, expected in [(Q(-1, 2), 0, (-Q(1, 4), -1, -Q(3, 2))),
                           (0, Q(1, 2), (0, -Q(1, 2), -1))]:
        # Absorb x^2 using the first row and Young in rho y.
        y = (min(2*p, 2*b-1)-1)*Q(1, 2)
        x = min(p, 1+y)*Q(1, 2)
        d = min(p-1, x-1, y)
        assert (x, y, d) == expected
        assert 2*y <= 0 and min(p+d, 2*b-2) >= 2*y
        assert min(x-Q(1, 2), Q(1, 2)+d) == y
    # Uniform control of w in L6 and the nearby time x scale yield the same gain.
    a = Q(2, 3)
    assert a-Q(1, 2) == (1-a)/2 == Q(1, 6)
    # Moving a peak of height rho^-1/2 takes order sqrt(rho) in (3230).
    assert 1-Q(1, 2) == Q(1, 2)
    # Volume rho^3 divided by ell, against a weighted mean fourth moment.
    assert 3-2+2*(-Q(1, 2)) == 0
    # A shell mean from H1 has factor rho^-1/2, squared and summed with ell.
    assert 2-1 == 1
    print("local powers x,y,d = -1/4,-1,-3/2. Weighted powers 0,-1/2,-1")
    print("oscillation exponent", (1-a)/2, "cell mean squared gradient price rho")


def change_of_axes():
    # By parity, every spatial derivative of the linear term vanishes at the
    # center. A mixed component from the wrong choice of gradient would break it.
    k, amp = Q(2, 5), -Q(1, 5)
    assert amp+1-2*k == 2*amp+k == 0
    assert amp+2*k == Q(3, 5) and amp+k > 0
    assert min(amp+2*(1-k), 2*amp+2*k) > amp
    assert amp-k < 0
    # Compute the exact central acceleration through the coordinate inverse.
    # sin(s/delta) sinc(q/delta); new time = s + a*delta^3*cos(s/delta).
    z, r, d = s.symbols("z r d", positive=True)
    J = 1-r*s.sin(z)
    def dt(x):
        return x.diff(z)/(d*J)
    acc = dt(dt(-1/J**2))
    assert s.simplify(acc.diff(r).subs(r, 0)-2*s.sin(z)/d**2) == 0
    assert s.simplify(acc.subs(z, s.pi/2)-2*r/(d**2*(1-r)**5)) == 0
    print("flat harmonic axes: linear and nonlinear gradient powers 0,0",
          "acceleration squared power", 2*amp)


if __name__ == "__main__":
    gram_check()
    bounds()
    change_of_axes()
