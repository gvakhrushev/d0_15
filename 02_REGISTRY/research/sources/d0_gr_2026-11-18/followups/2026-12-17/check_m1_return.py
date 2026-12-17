"""Executable checks of M1 return, hidden variations, and signed registers.
Use full matrices on small clocks. Count the joint-program names exactly.
"""
from itertools import product
import numpy as np
from check_two_witnesses import Q, c, z, p, good
from check_joint_stationarity import n, K, left, right, signs, weights, unit, raw


def check(ok, label):
    if not ok:
        raise AssertionError(label)


def near(x, y, label, atol=3e-11):
    np.testing.assert_allclose(x, y, atol=atol, rtol=2e-10, err_msg=label)


def mul(a, *xs):
    for x in xs:
        a = np.einsum("ij,j...->i...", a, x)
    return a


def proj(v):
    return mul(v, v.T)


def tr(v):
    return np.trace(v)


def rot(n, i, j, t):
    a = np.eye(n)
    a[i, i] = a[j, j] = np.cos(t)
    a[i, j], a[j, i] = np.sin(t), -np.sin(t)
    return a


def test_two_inputs():
    tables = [(a, b, d, e) for a, b, d, e in product(range(9), repeat=4)
              if a+b+d+e == 8 and a+b == a+d == 6 and a-b-d+e == 0]
    check(tables == [good], "unique orientation allocation")
    # Real symmetric but nonlocal instrument, invisible on real product states.
    y = np.array([[0., 1.], [-1., 0.]])
    S = np.kron(y, y)
    E = (np.eye(4)+S)/2
    near(mul(E, E), E, "nonlocal projector")
    psi = np.array([1., 0., 0., 1.])/np.sqrt(2)
    rho = np.outer(psi, psi)
    flat = np.eye(4)/4
    for axes in ("ijil->jl", "ijkj->ik"):
        near(np.einsum(axes, (rho-flat).reshape(2, 2, 2, 2)), 0, "same local records")
    near(tr(mul(E, rho-flat)), .5, "old third argument visible")
    for a, b in product((0., .3, .7, 1.2), repeat=2):
        u = np.kron(rot(2, 0, 1, a)[:, 0], rot(2, 0, 1, b)[:, 0])
        near(np.dot(u, mul(E, u)), .5, "product input")
    print("two inputs: forced slots", tables[0], "nonlocal difference 1/2")


def J(X, Y, zz):
    f = mul(X, np.eye(len(Y))-Y, X)
    return -np.log1p(-zz*np.linalg.eigvalsh(f)).sum()


def price(path, zz):
    return sum(J(a, b, zz) for a, b in zip(path, path[1:]))


def test_clock():
    # H = 3, Z = 3, L1 = 2, L0 = 2. First two eigenvalues coincide.
    r, d = 3, 10
    I = np.eye(d)
    e = I[:, :r]
    H = proj(e)
    Z = I[:, r:2*r]
    def C(A):
        eig, v = np.linalg.eigh(A)
        live = mul(e, v)*np.sqrt(1-eig)+mul(Z, v)*np.sqrt(eig)
        return proj(live)+proj(I[:, 6:8])
    A = np.diag([.43, .43, .65])
    cert = C(A)
    R = np.eye(r)-A
    B = mul(I-H, cert, e)
    near(mul(B.T, B), mul(A, R), "two returned branches")
    # All hidden cuts have the same rank 2. Some are not stationary.
    for t in (0., .19, .8, np.pi/2):
        D = proj(rot(d, 3, 8, t)[:, [6, 8]])
        old = mul(cert, e, R)
        new = mul(cert, D, B)
        near(mul(old.T, new), mul(R, B.T, D, B), "blind cross matrix")
        yes = np.linalg.norm(mul(D, B))**2
        near(yes, .43*.57*np.sin(t)**2, "forbidden path probability times r")
        pinched = mul(D, cert, D)+mul(I-D, cert, I-D)
        near(tr(mul(cert, cert))-tr(mul(pinched, pinched)),
             2*np.linalg.norm(mul(D, cert, I-D))**2, "lost purity")
    u = np.array([.6, .8, 0.])
    V = np.array([[.09, -.12, .04], [-.12, .03, -.11], [.04, -.11, .13]])
    W = np.array([[-.05, .09, .12], [.09, -.1, .02], [.12, .02, .15]])
    rng = np.random.default_rng(42)
    ntests = 0
    for zz, erased in product((z, .64), (False, True)):
        live = I[:, [6]]
        other = mul(Z, u[:, None]) if erased else I[:, [8]]
        last = proj(live)+proj(other)
        Pi = np.outer(u, u) if erased else np.zeros((r, r))
        first = proj(I[:, [6, 9]])
        chain = [H, H+first, H+last, cert, np.zeros_like(H), H]
        for X in chain:
            near(mul(X, X), X, "cut is a projector")
        n0 = 1+int(not erased)
        exact = -(5+n0+int(erased))*np.log1p(-zz)
        kept = np.eye(r)-Pi
        exact -= np.dot(np.diag(kept), np.log1p(-zz*np.diag(A)))
        near(price(chain, zz), exact, "entire stationary price", 1.e-14)
        # Arbitrary hidden rotations in H-perp and a splitting of the degeneracy.
        # If erased, the moving eigenspaces of A need not preserve Pi.
        for change in (np.zeros_like(A), V, W):
            for _ in range(4):
                pairs = [rng.choice(np.arange(r, d), 2, replace=False) for _ in range(2)]
                def run(s):
                    a, b = [rot(d, *pair, s) for pair in pairs]
                    path = [H, H+mul(a, first, a.T), H+mul(b, last, b.T),
                            C(A+s*change), np.zeros_like(H), H]
                    return price(path, zz)/zz
                h = .0003
                num = (run(-2*h)-8*run(-h)+8*run(h)-run(2*h))/(12*h)
                expected = tr(mul(kept, np.linalg.inv(np.eye(r)-zz*A), change))
                near(num, expected, "full differential at coincident roots", 1.e-8)
                ntests += 1
    print("full clock: same rank, both return branches, differential tests", ntests)


def test_same_price():
    o = n*n-1
    a = (left == o) & (right == o) & (signs == -1)
    check(a.sum() == 1 and weights[a][0] >= 2, "two copies per sign available")
    depth = next(i for i in range(100) if p**i <= 1/n)
    k = 4*c*p**(depth+9)
    x = unit(raw(.37, -.45, np.zeros(3), np.array([.032, -.37, -1.])))
    dx = np.eye(n)[-1]-x[-1]*x
    dx /= np.linalg.norm(dx)
    dt = 2*x[-1]*dx[-1]
    lam = z*k/(1-z*Q)
    def cases(t):
        # Three equal-width output planes, one non-erased plane.
        C = np.zeros((3, 6))
        for i, sign in enumerate((1, 1, -1)):
            q = Q+sign*k*t
            C[i, i] = np.sqrt(1-q)
            C[i, i+3] = np.sqrt(q)
        out = proj(C.T)
        H = np.diag([1., 1., 1., 0., 0., 0.])
        costs = []
        for hidden in ((3, 5), (3, 4)):
            cut = H+proj(np.eye(6)[:, hidden])
            near(mul(cut, H), H, "every ordinary prefix")
            costs.append(price([H, cut, out, 0*H, H], z))
        near(costs[1]-costs[0], np.log1p(-lam*t)-np.log1p(lam*t),
             "difference with one sign exchanged", 1.e-19)
        return np.array(costs)
    near(*cases(0), "absolute prices coincide", 1.e-19)
    step = .001
    def moved(t):
        return cases((x[-1]*np.cos(t)+dx[-1]*np.sin(t))**2-x[-1]**2)
    deriv = (moved(-2*step)-8*moved(-step)+8*moved(step)-moved(2*step))/(12*step)
    near((deriv[1]-deriv[0])/lam, -2*dt, "reserve direction", 1.e-7)
    print("same center and forward record, derivative difference / lambda",
          round((deriv[1]-deriv[0])/lam, 8), "K", K)


def test_paid_return():
    # A two-name old register with two genuine golden letters, VJ=e.
    from check_local_contrast import G
    d = 8
    I = np.eye(d)
    lift = np.kron(np.eye(2), np.kron(G[:, 0], G[:, 0])[:, None])
    decode = np.kron(np.eye(2), np.kron(G, G)).T
    V = decode[[0, 4, 1, 5, 2, 6, 3, 7]]
    e = I[:, :2]
    near(mul(V, lift), e, "one projection for source and output")
    H = proj(e)
    null = 0*I
    p0, p1 = H+proj(I[:, [4, 6]]), H+proj(I[:, [5]])
    wrap = np.kron(G, np.kron(G, G))
    def run(q, a, b, full=False):
        live = e*np.sqrt(1-q)+I[:, 2:4]*np.sqrt(q)
        C = proj(live)+proj(I[:, 4:6])
        path = [I, a, C, b, null, null]
        S = np.diag(1-q)
        T = mul(V.T, b, C, a, V)
        chan = mul(lift.T, T)-mul(S, lift.T)
        resp = mul(lift.T, T.T, T)-mul(S, S, lift.T)
        old = mul(T, lift)-mul(lift, S)
        if np.linalg.norm(chan) < 1.e-12:
            near(mul(resp, lift), mul(old.T, old), "positive gap under channel descent")
        val = price(path, z)
        expected = (d-tr(a)+tr(C))*(-np.log1p(-z))+J(a, C, z)+J(b, C, z)
        near(val, expected, "both independent port prices", 1.e-18)
        if full:
            clock = np.zeros((6*d, 6*d))
            P = np.zeros_like(clock)
            for i, u in enumerate((V, I, I, I, V.T, wrap)):
                j = (i+1) % 6
                clock[j*d:j*d+d, i*d:i*d+d] = u
                P[i*d:i*d+d, i*d:i*d+d] = path[i]
            leak = mul(np.eye(6*d)-P, clock, P)
            price0 = -np.log1p(-z*np.linalg.eigvalsh(mul(leak.T, leak))).sum()
            near(price0, val, "all 48 axes", 1.e-18)
            near(mul(clock.T, clock), np.eye(6*d), "paid unitary")
        return val, np.linalg.norm(chan), np.linalg.norm(resp)
    q = np.array([.36, .51])
    price0, a, b = run(q, p0, p1, True)
    near([a, b], 0, "both obligations")
    near(price0, -(d-4+4+1)*np.log1p(-z)-2*np.log1p(-z*q).sum(),
         "integer and two responses", 1.e-18)
    best = run(q, H+proj(I[:, 4:6]), H, True)[0]
    near(best, -d*np.log1p(-z)-2*np.log1p(-z*q).sum(), "minimum", 1.e-18)
    step = 1.e-4
    dq = np.array([.16, -.09])
    def delta(t):
        L = rot(d, 4, 7, t)
        R = rot(d, 5, 6, -2*t)
        return run(q+t*dq, mul(L, p0, L.T), mul(R, p1, R.T))[0]/z
    near((delta(step)-delta(-step))/(2*step), 2*np.sum(dq/(1-z*q)),
         "independent cuts, doubled gain", 1.e-8)
    _, ch, re = run(q, H, I)
    check(ch < 1.e-12 and re > .1, "channel alone")
    y = e*(1-q)+I[:, 2:4]*np.sqrt(q*(1-q))+I[:, 6:8]*np.sqrt(q)
    _, ch, re = run(q, H, proj(y))
    check(re < 1.e-12 and ch > .1, "response alone")
    # Random completions. A single positive defect detects the wrong right port.
    rng = np.random.default_rng(413)
    for _ in range(10):
        D = proj(np.linalg.qr(rng.normal(size=(d-2, 2)))[0])
        cut = H.copy()
        cut[2:, 2:] += D
        _, ch, re = run(q, H, cut)
        check(ch < 1.e-12 and re > 1.e-6, "hidden mode")
        _, ch, re = run(q, cut, H)
        check(ch > 1.e-6, "left port hidden mode")
    # Fixed equality port. Nonorthogonal golden deliveries cannot share even
    # one old acceptance projector when their exact eigenvalues differ.
    R = np.diag([1., 0., 0.])
    extra = np.diag([0., 0., 1.])
    u = np.r_[G[:, 0], 0.][:, None]
    v = np.r_[mul(G, G)[:, 0], 0.][:, None]
    s = np.sum(u*mul(R, u))
    t = np.sum(v*mul(R, v))
    lhs = abs(s-t)*abs(np.sum(u*v))
    check(lhs > .1, "genuine finite change")
    for F in (0*extra, extra):
        A, B = proj(u)+F, proj(v)+F
        x, y = mul(A, R, A), mul(B, R, B)
        near(mul(x, u), s*u, "old delivery")
        near(mul(y, v), t*v, "new delivery")
        check(lhs <= np.linalg.norm(y-x, 2)+1.e-13, "two-end budget")
        check(np.linalg.norm(mul(x, v)-t*v) >= lhs-1.e-13, "frozen port")
    print("golden endpoints: fixed-port obstruction", round(lhs, 8))
    print("paid return: full 48-axis price, doubled response, independent failures")


def test_endpoints():
    # Physical readouts at the two ends of the word, in the common frame.
    # No normalisation on any of the eight blocks, including the double refusal.
    eye = np.eye(8)
    zero = 0*eye
    h, k = eye[:, :2], eye[:, 2:4]
    H, K0 = proj(h), proj(k)
    L1 = proj(eye[:, 4:6])
    q = np.array([.39, .57])
    dq = np.array([.09, -.12])
    j1 = -np.log1p(-z)
    def centre(t):
        w = q + t*dq
        return proj(h*np.sqrt(1-w)+k*np.sqrt(w))+L1
    C = centre(0)
    B = mul(eye-H, C, H)
    def full(left, right, t=0.):
        return [H, *left, centre(t), *right[::-1], H, zero]
    def run(left, right, endpoints=False):
        path = full(left, right)[:-1]
        cut = 1+len(left)
        defect = np.zeros((2, 2))
        norm = 0.
        nonzero = set()
        for bits in product(range(2), repeat=len(path)):
            a, c, e = bits[0], bits[cut], bits[-1]
            u, v = bits[cut-1], bits[cut+1]
            op = eye
            for p0, bit in zip(path, bits):
                op = mul(p0 if bit else eye-p0, op)
            if endpoints:
                ideal = mul(H if e else eye-H, C if c else eye-C, H if a else eye-H)
                if (a, c, e) in nonzero:
                    near(op, zero, "no second history")
                elif np.linalg.norm(op) > 1e-10:
                    near(op, ideal, "full Kraus matrix, including rejected inputs")
                    nonzero.add((a, c, e))
            prob = (op*op).sum()
            norm += prob
            if (a and not all(bits[1:cut])) or (e and not all(bits[cut+1:-1])):
                near(prob, 0., "both transmissions")
            if a != e and u == v:
                defect[c, a] += prob
        if endpoints:
            check(len(nonzero) == 8, "eight operators")
        near(norm, 8, "no history lost")
        near(defect[0], defect[1], "the central answer may also be hidden")
        near(defect[1], [np.linalg.norm(mul(p0-H, B))**2 for p0 in (left[-1], right[-1])],
             "both blind errors on a faithful input")
        def chain(seq):
            return price([H, *seq, C], z)
        near(price(full(left, right), z), tr(C)*j1+chain(left)+chain(right),
             "reverse telescoping with all ranks", 1e-18)
        return defect[1]
    slopes = []
    for U, V in product((eye, H), repeat=2):
        left, right = [U, U], [V]*3
        defect = run(left, right, True)
        copies = int(U is H)+int(V is H)
        near(sum(defect), (2-copies)*sum(q*(1-q)), "missing axes")
        def cost(t):
            val = price(full(left, right, t), z)
            near(val, (tr(C)+(2-copies)*(len(eye)-tr(C)))*j1
                 -copies*np.log1p(-z*(q+t*dq)).sum(), "whole price", 1e-18)
            return val
        step = 1e-4
        slope = (cost(step)-cost(-step))/(2*step*z)
        near(slope, copies*sum(dq/(1-z*q)), "absolute gain", 4e-10)
        slopes.append(slope)
    # Hidden projections may mix different angles and unused directions.
    D = proj(rot(8, 2, 4, .39)[:, [2, 5]])
    E = proj(rot(8, 3, 5, -.8)[:, [3, 6, 7]])
    run([H+D, eye, H+E], [H+K0, H+D])
    run([H+E, H+D, H+L1], [H+K0, H+proj(eye[:, 6:])])
    print("eight equal endpoint operators, slopes/z", np.round(slopes, 9))


def test_fills_and_source():
    # Every coefficient is an integer in units 1/d. Distinguish all token IDs.
    m = 16
    d = 2*m
    L = d*d
    eye = np.eye(m*m, dtype=np.int64)
    const = (d//m)*np.eye(m, dtype=np.int64).ravel()
    def h(i, j):
        return d//2*(eye[i*m+j]+eye[j*m+i])
    def sym(f, g):
        return np.outer(f, g)+np.outer(g, f)
    b0, b1, ba = h(0, 0), h(2, 2), h(4, 4)
    v0, v1 = h(0, 1), h(2, 3)
    plus = h(4, 5)-h(4, 6)-h(4, 7)
    checks = [(plus, h(4, 8)), (b0-const, h(0, 9)), (b1-const, h(2, 10)),
              (ba-const, h(4, 11)), (v0-h(6, 6), h(0, 12)), (v1-h(7, 7), h(2, 13))]
    def tokens(f):
        return [(i, s, int(np.sign(f[i]))) for i in np.flatnonzero(f)
                for s in range(abs(f[i]))]
    def finish(pact):
        x, y = pact
        remainder = K*L-(x+y).sum(axis=1)
        check(min(remainder) >= 0 and not (remainder % 2).any(), "integral spare")
        for t in (x, y):
            t += np.diag(remainder//2)
        for ax in (0, 1):
            check(np.all((x+y).sum(axis=ax) == L*K), "each local capacity")
        return pact
    # Coordinate comparisons have d choices on each side per coordinate.
    pos, neg = L*eye, 0*eye
    ref = L*eye
    for f, g in checks+[(v0, b0), (v1, b1)]:
        ref += sym(f, g)
        for a, b in ((f, g), (g, f)):
            for (i, _, si), (j, _, sj) in product(tokens(a), tokens(b)):
                (pos if si == sj else neg)[i, j] += 1
    finish((pos, neg))
    check(np.array_equal(pos-neg, ref), "signed incidence from actual product sets")
    # Positive and negative copies in the same cell are not silently erased.
    check(int((pos+neg).sum()) == K*L*m*m, "full paid sum")
    B = L*eye + sum(sym(f, g) for f, g in checks) + 2*sym(v0, b0)
    D = sym(v0-v1, b1+plus)
    check(not np.any(B*D) and not np.any(D.sum(axis=1)), "disjoint balanced support")
    tables = [np.stack(finish((np.maximum(W, 0), np.maximum(-W, 0))))
              for W in (B-D, B+D)]
    for axis in (0, 1, 2):
        check(np.array_equal(*(t.sum(axis=axis) for t in tables)), "all three margins")
    check(np.array_equal(*(np.sort(t.ravel()) for t in tables)), "all anonymous counts")
    check(not np.array_equal(*tables), "assignment must really change")
    # Exact good arithmetic with independently controllable x and y.
    for x, y in ((1, 2), (2, 1), (2, -3)):
        u = np.array([1, x*x, 1, y*y, 1, x+y, x, y]+[0]*8, dtype=np.int64)
        r = np.outer(u, u).ravel()
        for W, desired in ((B-D, x*x+y*y), (B+D, 3*x*x-y*y)):
            check(r@((W-L*eye)@r) == 2*L*desired, "two different signed work sums")
    print("signed fills: exact counts", int(2*(pos+neg).sum()),
          "three matching margins, different weights (1,1) and (3,-1)")


if __name__ == "__main__":
    test_two_inputs()
    test_clock()
    test_same_price()
    test_fills_and_source()
    test_paid_return()
    test_endpoints()
