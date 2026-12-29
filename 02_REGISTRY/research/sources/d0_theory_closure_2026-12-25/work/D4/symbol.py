"""Exact arithmetic for the sign and kernel in D4. Needs sympy."""
from itertools import combinations, permutations
import sympy as s

I = s.eye(4)
E = s.diag(1, -1, -1, -1)
Q = s.diag(1, 0, 0, 0)
R = range(4)
pairs = list(combinations(R, 2))
trips = list(combinations(R, 3))
p, q, f, g = s.symbols("p q f g", real=True)


def skew(i, j):
    a = s.zeros(4)
    a[i, j], a[j, i] = 1, -1
    return a


def minor_forms():
    # Derivatives of the polynomial B evaluated from complements.
    # Return a list of terms (r,t,a,b,u,v,c,d,sign).
    perms = list(permutations(R))
    signs = {x: (-1) ** sum(x[i] > x[j] for i, j in pairs) for x in perms}
    for r, t, u, v in perms:
        for a, b, c, d in perms:
            yield r, t, a, b, u, v, c, d, signs[r, t, u, v]*signs[a, b, c, d]


terms = list(minor_forms())
coef = s.Matrix(s.symbols("v0:32"))
V = [sum((coef[6*r+k]*skew(a, b)*E for k, (a, b) in enumerate(pairs)),
         s.zeros(4)) for r in R]
W = [coef[24:28, :], coef[28:32, :]]


def principal(xi, gauge=True):
    x = s.Matrix(xi)
    rows = []
    if gauge:
        for a, b in pairs:
            rows.append(sum(x[r]*V[r][a, b] for r in R))
    for r, t, u in trips:
        for a in R:
            rows.append(sum(x[i]*(V[j][a, k]-V[k][a, j])
                            for i, j, k in ((r,t,u), (t,u,r), (u,r,t))))
    curv = s.zeros(4)
    for r, t, a, b, u, v, c, d, sign in terms:
        if v == d:
            curv[c, u] += sign*x[r]*V[t][a, b]*E[b,b]
    rows.extend(curv)
    for w in W:
        rows.extend(x[r]*w[t]-x[t]*w[r] for r,t in pairs)
        rows.append(x.dot(E*w))
    return s.Matrix(rows).jacobian(coef)


def gravity(Z):
    comm = {(r,t): (Z[r]*Z[t]-Z[t]*Z[r])*E for r in R for t in R}
    a1, a2 = 0, 0
    for r, t, a, b, u, v, c, d, sign in terms:
        if v == d:
            a1 += sign*Q[c,u]*comm[r,t][a,b]
        a2 += sign*Z[r][c,u]*Q[d,v]*Z[t][a,b]*E[b,b]
    return s.expand(a1/4+a2/2)


def scalar(w):
    return s.expand(-s.Rational(3,2)*w.dot((Q.trace()*E-Q*E-E*Q.T)*w))


def check():
    for x, null in [((1,0,0,0), False), ((0,1,0,0), False),
                    ((1,0,0,1), True), ((1,0,0,-1), True),
                    ((5,3,0,4), True), ((6,3,0,4), False), ((4,3,0,4), False)]:
        A = principal(x)
        k = 32-A.rank()
        b = 32-principal(x, False).rank()
        print("xi", x, "kernel", k, "without divergence", b)
        assert (k,b) == ((4,10) if null else (0,6))

    x = s.Matrix([1,0,0,1])
    h = s.zeros(4)
    h[1,1] = p
    h[2,2] = -p
    h[1,2] = h[2,1] = q
    Z = [E*(h[i,:].T*x.T-x*h[i,:])/2 for i in R]
    amplitudes = s.Matrix([(z*E)[a,b] for z in Z for a,b in pairs]+list(f*x)+list(g*x))
    basis = amplitudes.jacobian([p,q,f,g])
    A = principal(x)
    assert A*basis == s.zeros(A.rows,4) and basis.rank() == 4
    assert all(a*b == b*a for a,b in combinations(Z,2))
    energy = gravity(Z)+scalar(f*x)+scalar(g*x)
    gram = s.hessian(energy, (p,q,f,g))/2
    assert gram == s.diag(s.Rational(1,2),s.Rational(1,2),3,3)
    print("energy", energy)
    print("inertia of sign-reversed matter", (2,2,0))
    assert (gram*s.diag(1,1,-1,-1)).diagonal() == s.Matrix([[s.Rational(1,2),s.Rational(1,2),-3,-3]])
    u = [x[i]*skew(0,1)*E for i in R]
    assert gravity(u) == 0 and any(z != s.zeros(4) for z in u)
    print("pure infinitesimal frame change without divergence: energy", gravity(u))
    print("D4 symbolic controls OK")


if __name__ == "__main__":
    check()
