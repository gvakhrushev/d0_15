"""Independent pointwise checks for (1270), (1271), (1274), (1279).

Build a four-metric from jets, using the 4-dimensional definition of Ricci.
All calculations use rational numbers. No equations of motion are imposed.
"""
from random import Random

from sympy import Matrix, Rational as Q, diag, eye, trace, zeros


def ricci(g, first, second):
    """Compute Ricci via Christoffel symbols and their derivatives."""
    n = len(first)
    d = range(n)
    inv = g.inv()

    def lowered(h):
        return [[Matrix([h[i][k, j]+h[j][i, k]-h[k][i, j] for k in d])/2
                 for j in d] for i in d]

    c = lowered(first)
    gamma = [[inv*w for w in row] for row in c]
    dg = []
    for a in d:
        dc = lowered(second[a])
        dg.append([[inv*(dc[i][j]-first[a]*gamma[i][j])
                    for j in d] for i in d])
    r = zeros(n)
    for i in d:
        for j in d:
            r[i, j] = sum(dg[k][i][j][k]-dg[j][i][k][k] for k in d)
            r[i, j] += sum(gamma[k][l][k]*gamma[i][j][l]-
                           gamma[j][l][k]*gamma[i][k][l] for k in d for l in d)
    return r, gamma


def check(seed, rate):
    rng = Random(seed)
    d = range(4)
    q = range(3)
    draw = lambda: Q(rng.randint(-7, 7), 5)

    def symmetric():
        a = Matrix(3, 3, lambda i, j: draw())
        return a.T+a

    c = eye(3)*4+symmetric()/7
    b = c.T*c
    a = b.inv()
    v = Q(7, 11)
    dv = [rate, draw(), draw(), draw()]
    d2v = Matrix(4, 4, lambda i, j: draw())
    d2v = d2v+d2v.T
    db = [symmetric() for _ in d]
    ddb = [[None]*4 for _ in d]
    for i in d:
        for j in range(i, 4):
            ddb[i][j] = ddb[j][i] = symmetric()
    metric = diag(-v**2, b)
    dg = [diag(-2*v*dv[i], db[i]) for i in d]
    ddg = [[diag(-2*(dv[i]*dv[j]+v*d2v[i, j]), ddb[i][j])
            for j in d] for i in d]
    r4, conn = ricci(metric, dg, ddg)
    inv = metric.inv()
    g = r4-metric*trace(inv*r4)/2
    r3, cs = ricci(b, db[1:], [row[1:] for row in ddb[1:]])
    k = db[0]/(2*v)
    dk = [(ddb[i][0]-2*dv[i]*k)/(2*v) for i in d]
    th = trace(a*k)
    dt_th = trace(a*dk[0]-a*db[0]*a*k)
    hess = Matrix(3, 3, lambda i, j: d2v[1+i, 1+j]-cs[i][j].dot(dv[1:]))
    cov = []
    for i in q:
        h = Matrix.hstack(*cs[i])
        cov.append(dk[i+1]-h.T*k-k*h)
    momentum = Matrix([sum(a[i, l]*(cov[i][l, j]-cov[j][i, l])
                           for i in q for l in q) for j in q])
    assert trace(a*r3)+th**2-trace(a*k*a*k) == 2*g[0, 0]/v**2
    assert momentum == g[1:, 0]/v
    assert v*r4[1:, 1:] == dk[0]-hess+v*(r3+th*k-2*k*a*k)
    # J divided by sqrt(det b)/(8*pi)
    current = v*inv*g*inv*diag(v, c).T
    assert current[1:, 0] == v*c.inv()*current[0, 1:].T
    flux = v*current[0, 0]+trace(c*current[1:, 1:])
    assert trace(a*hess) == (dt_th+v*th**2)-v*th**2+v*trace(a*k*a*k)+flux/2

    # Timelike tangent via a rational velocity, then the momentum derivative
    # via the full spacetime connection at the chosen event.
    u = Matrix([Q(2, 3), Q(1, 3), Q(2, 3)])
    z = Matrix([u[0]*Q(3, 4), u[1]*Q(3, 4), u[2]*Q(3, 4)])
    energy = Q(5, 4)
    tangent = Matrix([energy/v, *(c.inv()*z)])
    assert tangent.dot(metric*tangent) == -1
    assert energy+z.dot(z)/energy == 2*energy-1/energy
    assert energy+z.dot(z)/energy != 2*energy
    momentum = c.T*z
    for i in q:
        transported = sum((metric*conn[j][1+i]).dot(tangent)*tangent[j] for j in d)
        canonical = -energy*dv[i+1]+v*momentum.dot(a*db[1+i]*a*momentum)/(2*energy)
        assert v*transported/energy == canonical
    return g[0, 0], trace(a*hess), flux


if __name__ == "__main__":
    for seed in (4, 9, 11, 19, 21):
        r, _, _ = check(seed, 0)
        assert r != 0
        # Changing N_t alone leaves the constraints and the computed lapse
        # Hessian fixed, but changes the extrinsic-curvature derivative.
        r0, h0, f0 = check(seed, -10**6)
        r1, h1, f1 = check(seed, 10**6)
        assert r0 == r1 == r and h0 == h1 and f0 != f1
    print("1271,1274,1279: exact in 15 full 4D jets, N_t=0,+/-1000000, nonzero trace terms")
    print("1270: 45 geodesic components, E=5/4, E+|U|^2/E=2E-1/E=17/10")
    for h in map(Q, ("1/8", "1/16", "1/64", "1/256")):
        # Initial BL flux divided by 4*pi*alpha. At radius d*h the pole
        # contributes h^2/(2*d). A regular positive constant is left in f.
        a, d = Q(6, 5), Q(1, 10)
        n = 1/(a+h**2/(2*d))
        ratio = (a*n)/(Q(1, 2))
        assert 0 < 2-ratio <= h**2/(a*d)
        print(f"h={h}: required/instantaneous flux at rest = {float(ratio):.7f}")
