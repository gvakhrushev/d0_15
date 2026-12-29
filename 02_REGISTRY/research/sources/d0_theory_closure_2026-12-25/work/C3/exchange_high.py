"""Exact checks for (743)-(756); no input from the proof scripts."""

import sympy as s


def charges():
    # Fourier symbol of an arbitrary metric jet. The zero mode is included
    # by polynomial identity. Use an orthonormal frame in symmetric gauge.
    d = s.symbols("d:4")
    xi = s.symbols("xi:4")
    sig = [-1, 1, 1, 1]
    F = range(4)
    I = range(1, 4)
    k = s.Matrix(4, 4, lambda i, j: s.Symbol(f"k{min(i,j)}{max(i,j)}"))
    eta = s.diag(*sig)
    K = s.Matrix(3, 3, lambda a, b: (d[0]*k[a+1, b+1]-d[a+1]*k[0, b+1]
                                     -d[b+1]*k[0, a+1])/2)
    pi = K-s.eye(3)*s.trace(K)
    G = eta*s.trace(eta*k)/2-eta*k*eta

    def h(a, b, c, e):
        return (G[a, c]*eta[b, e]+eta[a, c]*G[b, e]
                -G[a, e]*eta[b, c]-eta[a, e]*G[b, c])

    def w(i, b, c):
        return sig[b]*sig[c]*(d[c]*k[i, b]-d[b]*k[i, c])/2

    def nest(j, a):
        return -sig[a]*sum(s.LeviCivita(a, b, c, m)*s.LeviCivita(j, i, m)
                           * w(i, b, c)
                           for b in F for c in F for m in I for i in I)

    U = s.Matrix(3, 4, lambda j, a: sum(d[e]*h(0, j+1, a, e) for e in F))
    N = s.Matrix(3, 4, lambda j, a: nest(j+1, a))
    # At fixed radius the two translation fluxes differ by a curl.
    assert all(s.expand(q) == 0 for q in s.Matrix(d[1:]).T*(U-N))
    for j in I:
        for a in I:
            gauge = int(j == a)*sum(d[l]*k[0, l] for l in I)-d[a]*k[0, j]
            if j == 1 and a == 2:
                # Substituting just the antisymmetric derivative fails.
                assert s.expand(N[j-1, a]+2*pi[j-1, a-1]-d[j]*k[0, a]+d[a]*k[0, j]) == -d[1]*k[0, 2]
            assert s.expand(N[j-1, a]+2*pi[j-1, a-1]-gauge) == 0
            assert s.expand(h(0, j, a, 0)-h(0, a, j, 0)) == 0
    # Explicit antisymmetry of the angular current and conservation.
    S = s.Matrix(4, 4, lambda a, c: sum(d[b]*d[e]*h(a, b, c, e)
                                       for b in F for e in F))
    assert all(s.expand(q) == 0 for q in S-S.T)
    assert all(s.expand(q) == 0 for q in s.Matrix(d).T*S)
    assert all(s.expand(sum(d[a]*(xi[i]*S[a,j]-xi[j]*S[a,i]) for a in F)
                        +S[i,j]-S[j,i]) == 0 for i in F for j in F)
    print("metric jet: translation divergence agrees in 4 components; rotation sign -2 Pi")
    print("ten currents conserved; internal time derivative in angular moment cancels")


def tilts():
    eta = s.diag(-1, 1, 1, 1)
    q = s.Rational(80, 1601)
    boost_factor = s.Rational(1601, 1599)
    variables = s.symbols("a:6")
    M = s.zeros(4)
    it = iter(variables)
    for i in range(4):
        for j in range(i+1, 4):
            M[i, j] = next(it)
            M[j, i] = -M[i, j]
    rows = [M[k,0] for k in range(1,4)]
    ranks = []
    for j in range(1,4):
        ranks.append(s.Matrix(rows).jacobian(variables).rank())
        L = s.eye(4)
        L[0,0] = L[j,j] = boost_factor
        L[0,j] = L[j,0] = -q*boost_factor
        assert L.det() == 1 and L*eta*L.T == eta
        moving = L*M*L.T
        for k in range(1,4):
            if k != j:
                assert (moving[k,0]-boost_factor*(M[k,0]-q*M[k,j])).expand() == 0
            rows.append(moving[k,0])
    ranks.append(s.Matrix(rows).jacobian(variables).rank())
    assert ranks == [3,5,6,6]
    print("moment ranks with 0,1,2,3 independent axis tilts:", ranks)


def moving_wall():
    R, A, b, c = s.symbols("R A beta c", positive=True)
    D = (2*A*b+A**2/2)/R**3
    dr = D.diff(R)+D.diff(A)*2*b/R+D.diff(b)*A/(2*R)
    dt = D.diff(A)*(-2*c)/R+D.diff(b)*c/R
    assert s.cancel(R**4*dr-4*b*b+4*A*b+A*A/2) == 0
    assert s.cancel(dt+4*b*c/R**4) == 0
    speed, rate, density = s.symbols("speed rate density")
    moving = -rate*dt-speed*density+(rate*dt+speed*dr)
    assert s.cancel(moving-speed*(dr-density)) == 0
    test = moving.subs({A:1, b:s.Rational(-1,2), R:1, speed:1, density:0})
    assert test == s.Rational(5,2)
    print("moving wall: correct static cancellation; omitting the radial endpoint loses 5/2")

    k, T, u = s.symbols("k T u", positive=True)
    kernel = (s.exp(k*(T-u))-1)/k
    assert s.simplify(kernel.diff(T)-k*kernel-1) == 0
    assert kernel.subs(u, T) == 0
    # Check a signed pair of equal impulses with earlier influx.
    pair = (-kernel.subs({k:1,T:2,u:0})+kernel.subs({k:1,T:2,u:1}))
    assert s.simplify(pair+s.E**2-s.E) == 0
    print("weighted integral: earlier incoming unit and later outgoing unit give exp(1)-exp(2)")


if __name__ == "__main__":
    charges()
    tilts()
    moving_wall()
