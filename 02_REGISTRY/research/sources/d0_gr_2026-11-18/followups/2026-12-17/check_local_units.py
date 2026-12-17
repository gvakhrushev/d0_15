"""Local units in the affine loop. Finite edge pullbacks and exact channel algebra.

This checks an ideal arithmetic readout before the clock compilation. The
algebraic tests also use the continuum traces, without a convergence claim.
"""
import numpy as np
import sympy as sy

from check_affine_source import bases, eta, eye, ordered, need

gold = (np.sqrt(5.) - 1)/2
router = np.array([[gold, gold**2], [gold**2, gold]])


def close(left, right, name, tol=2.e-11):
    error = np.max(np.abs(np.asarray(left) - np.asarray(right)))
    need(error < tol, f"{name}: {error}")


def route(logs, coeff):
    t = np.tanh(logs/4)
    yes, no = gold*(1+t)**2/2, gold*(1-t)**2/2
    raw = np.stack([yes[:, 0]*no[:, 1], no[:, 0]*yes[:, 1]], axis=1)
    close(raw[:, 0]/raw[:, 1], np.exp(logs[:, 0]-logs[:, 1]), "opposite signs")
    out = raw @ coeff.T
    total = out.sum(axis=1)
    return total, out/total[:, None]


def loops(frame, logs, link, y, h):
    """On a square, the two arms are 0-1-3 and 0-2-3. All 12 face labels."""
    x = np.array([0, 1, 0, 2])
    z = np.array([1, 3, 2, 3])
    ratio = np.exp(logs[z] - logs[x])
    V = np.einsum("lak,kij->laij", link, bases)
    U = np.linalg.solve(eye - V/2, eye + V/2)
    B = ratio[:, :, None, None]*U
    # The same four matrices can act on four links in each test fixture.
    ii = np.array([[i, j, j, i] for i, j in ordered])
    ex = frame[x[None, :], :, ii]
    ey = frame[z[None, :], :, ii]
    G = np.zeros((12, 4, 2, 5, 5), dtype=B.dtype)
    G[..., :4, :4] = B
    G[..., :4, 4] = h/2*(ex[:, :, None, :] + np.einsum("laij,flj->flai", B, ey))
    G[..., 4, 4] = 1
    a = G[:, 0] @ G[:, 1]
    b = G[:, 2] @ G[:, 3]
    d = a @ np.linalg.inv(b) - b @ np.linalg.inv(a)
    inv = np.linalg.inv(frame[0])
    left = np.linalg.det(frame[0])*inv[ii[:, 0]]
    right = inv[ii[:, 1]] @ eta
    curv = np.einsum("fi,faij,fj->fa", left, d[..., :4, :4], right)
    shift = np.einsum("fai,fai->fa", y, d[..., :4, 4])
    return G, curv, shift


def square(v, h, compare=False):
    frame, logs = v[:64].reshape(4, 4, 4), v[64:72].reshape(4, 2)
    link = v[72:120].reshape(4, 2, 6)
    y, gain = v[120:216].reshape(12, 2, 4), np.exp(v[216:])
    total, prob = route(logs, router)
    c = gain*np.sqrt(total/2)
    weights = gain[0]**2*total[0]*prob[0]
    G, old_r, old_y = loops(frame, logs, link, y, h)
    new_g, new_r, new_y = loops(c[:, None, None]*frame, logs - np.log(c[:, None]),
                               link, y*(2*c[0]*prob[0, :, None]), h)
    old = (old_r+old_y)*weights
    new = 2*prob[0]*new_r+new_y
    if compare:
        scale = np.stack([*([c]*4), np.ones(4)], axis=1)
        change = (scale[[0, 1, 0, 2], :, None]/scale[[1, 3, 2, 3], None, :])
        close(new_g, G*change[:, None, :, :], "edge conjugacy")
        close(old, new, "24 separate outputs")
        need(np.max(abs((old_r+old_y)*weights - (old_r+old_y)*weights[::-1])) > 1.e-5,
             "wrong relative routing is visible")
    return np.array([old.sum(), new.sum()])


def finite():
    v = .09*np.random.default_rng(283).normal(size=220)
    v[:64] += np.tile(eye.reshape(-1), 4)
    # The response is based at vertex 0. No other local gain affects its raw value.
    rows = []
    for h in (.125, -.125):
        square(v, h, True)
        data = []
        for i in range(len(v)):
            u = v.astype(complex)
            u[i] += 1.e-19j
            data.append(square(u, h).imag/1.e-19)
        data = np.array(data)
        close(data[:, 0], data[:, 1], "all pullbacks")
        close(data[217:], 0, "gain at another base cancels")
        rows.append(data[:, 0])
    a, b = rows
    close(a[120:216]+b[120:216], 0, "opposite translations in this fixture")
    need(np.min(abs(a[:217])) > 1.e-10, "every non-neighbour input probed")
    close(a[216], 2*square(v, .125)[0], "absolute gain row")
    print("square: two signs, 48 face/ruler outputs, 220 derivatives per sign")


def null_metric():
    u, v, x, y, p0 = sy.symbols("u v x y p0")
    q = p0 + u
    coords = (u, v, x, y)
    g = sy.diag(3*(q-1)*(x*x+y*y), 0, -1, -1)
    g[0, 1] = g[1, 0] = 1
    inv = g.inv()
    I = range(4)
    def d(f, i):
        return f.diff(coords[i])
    def conn(k, i, j):
        return sum(inv[k, t]*(d(g[t, j], i)+d(g[i, t], j)-d(g[i, j], t))
                   for t in I)/2
    c = [[[conn(k, i, j) for j in I] for i in I] for k in I]
    def ricci(i, j):
        return sum(d(c[k][j][i], k)-d(c[k][k][i], j)
                   +sum(c[k][k][t]*c[t][j][i]-c[k][j][t]*c[t][k][i] for t in I)
                   for k in I)
    need(sy.Matrix(4, 4, ricci) == sy.diag(6*(q-1), 0, 0, 0), "null Ricci")
    need(g.det() == -1 and inv[:, 0] == sy.eye(4)[:, 1], "null flow")
    light = sy.Matrix([1, -g[0, 0]/2, 0, 0])
    need((light.T*g*light)[0].expand() == 0, "light")
    a, b, p, da, db, dp = sy.symbols("a b p da db dp")
    kinetic = p*da**2+(1-p)*db**2-dp*(da-db)
    path = {a: u, b: 0, p: q, da: 1, db: 0, dp: 1}
    for field, speed in ((a, da), (b, db), (p, dp)):
        term = inv[0, 0]*kinetic.diff(field).subs(path)
        flow = sum(d(inv[i, 0]*kinetic.diff(speed).subs(path), i) for i in I)
        need(term-flow == 0, "scalar Euler")
    need(6*kinetic.subs(path) == ricci(0, 0), "metric source")
    print("exact: null Ricci, three scalar equations and source")


def same_channel():
    s = sy.symbols("s")
    # The local gains and the bilateral coincidence factors can differ.
    base = sy.Matrix([2, 1, 1, 2]).T
    masses = sy.Matrix([sy.Rational(1, 35), sy.Rational(1, 66), sy.Rational(1, 57)])
    moved = sy.Matrix([s, -s, 0, 0]).T
    def defect(table):
        return sy.expand(sum((sum(table)*table[i, j]-sum(table[i, :])*sum(table[:, j]))**2
                             for i in range(3) for j in range(4)))
    need(defect(masses*base) == 0, "common channel")
    need(defect(masses*(base+moved)) == 0, "global drift passes if collar can move")
    delta = defect(masses*base+sy.Matrix([0, masses[1], 0])*moved)
    need(delta.subs(s, 0) == 0 and delta.diff(s).subs(s, 0) == 0 and
         delta.subs(s, sy.Rational(1, 2)) > 0, "one-center derivative misses drift")
    print("exact: four-outcome independence, fixed collar and moving local split")


def exact():
    x, A, B, C, D = sy.symbols("x A B C D")
    n, m = A*x+B, C*x+D
    f = n/(n+m)
    beta = f*(1-f)-x*f.diff(x)
    need(sy.cancel(beta - (n*C*x+B*m)/(n+m)**2) == 0, "channel identity")
    for j in range(1, 16):
        bit = [(j >> i) & 1 for i in range(4)]
        if not any(bit[:2]) or not any(bit[2:]):
            continue
        test = beta.subs(dict(zip((A, B, C, D), bit))).subs(x, 3)
        need((test > 0) == sy.sympify(bool(bit[1] or bit[2])), "binary support")
    # The common scale changes with the underlying pair. Do not freeze it.
    u, v = sy.symbols("u v", positive=True)
    # u=exp(phi0/2), v=exp(phi15/2). The numerator powers for Born masses are two.
    total = ((A+C)*u**2+(B+D)*v**2)/((1+u)**2*(1+v)**2)
    dc = (u*total.diff(u)+v*total.diff(v))/(4*total)
    need(sy.cancel(1-dc-(1+2*u+2*v+3*u*v)/(2*(1+u)*(1+v))) == 0, "scale Jacobian")
    p, r, a, b = sy.symbols("p r a b")
    Q = p*a*a+(1-p)*b*b-r*(a-b)
    need(sy.hessian(Q, (a, b, r)).det().expand() == -2, "free split has rank three")
    need(Q.subs({a: 1, b: 0, r: 1}) == p-1, "negative null source")
    # Coherent Hadamard instead of retaining alternatives. At amplitude ratio 1/2.
    t = sy.symbols("t")
    fc = (1+t)**2/(2*(1+t*t))
    need((fc*(1-fc)-t*fc.diff(t)/2).subs(t, sy.Rational(1, 2)) < 0, "coherent control")
    print("exact: channel, Jacobian, free split and coherent interference")


if __name__ == "__main__":
    finite()
    exact()
    null_metric()
    same_channel()
