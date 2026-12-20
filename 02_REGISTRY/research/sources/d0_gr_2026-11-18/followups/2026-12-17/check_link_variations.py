"""Independent variation checks for a paid succession of binary witnesses."""
import numpy as np
from check_archive_law import mm, tr, near, need, adj, pure, norm, eye, unitary, p
from check_tick_law import mult

rng = np.random.default_rng(33417)
g = np.array([[p**.5, -p], [p, p**.5]])
slope = 4*p**3
d, r, b = 7, 2, 4
e = eye(d)
J = e[:, :r]
H = pure(J)
z = 2.**-20


def anti():
    a = rng.normal(size=(d,d))+1j*rng.normal(size=(d,d))
    return (a-adj(a))/(2*d)


def turn(a, t):
    w, v = np.linalg.eigh(1j*a)
    return mm(v*np.exp(-1j*t*w), adj(v))


def comm(a, p0):
    return mm(a, p0)-mm(p0, a)


def move(p0, a, t):
    u = turn(a, t)
    return mult(u, p0, adj(u))


def inner(a, b):
    return np.vdot(a, b).real


def loss(p0, p1):
    f = mult(p0, e-p1, p0)
    return -np.log1p(-z*np.linalg.eigvalsh(f)).sum()


def simple(u, p0, p1):
    w = mult(2*p1-e, u, 2*p0-e)
    return p*u+p**2*w, p**1.5*(w-u)


def direct_link(u, x, y):
    ctrl1 = np.block([[e, 0*e], [0*e, 2*x-e]])
    ctrl2 = np.block([[e, 0*e], [0*e, 2*y-e]])
    a = mult(np.kron(g.T, e), ctrl2, np.kron(eye(2), u), ctrl1, np.kron(g, e))
    near(mm(adj(a), a), eye(2*d), "complete word")
    k, f = simple(u, x, y)
    near(a[:d, :d], k, "kept")
    near(a[d:, :d], f, "bad")
    delta = mm(y, u)-mm(u, x)
    near(mm(adj(f), f), slope*mm(adj(delta), delta), "full defect")
    return a


def check_history(n):
    columns = np.vstack((J, np.zeros((n*d, r), dtype=complex)))
    kept = J
    bare = J
    viol = event = 0.
    for i in range(n):
        x, y = (pure(unitary(d)[:, :rng.integers(0,d+1)]) for _ in range(2))
        u = unitary(d)
        k, f = simple(u, x, y)
        m = direct_link(u, x, y)
        # The next two-port mixes only the clean and first unused address.
        framed = np.vstack((columns[:d], columns[d*(i+1):d*(i+2)]))
        transitioned = mm(m, framed)
        columns[:d] = transitioned[:d]
        columns[d*(i+1):d*(i+2)] = transitioned[d:]
        for j in range(i):
            columns[d*(j+1):d*(j+2)] = mm(u, columns[d*(j+1):d*(j+2)])
        viol += norm(mm(mm(y, u)-mm(u, x), bare))**2
        event += norm(mm(f, kept))**2
        kept = mm(k, kept)
        bare = mm(u, bare)
    near(columns[:d], kept, "kept prefix")
    near(norm(columns[d:])**2, event, "first breakdown measured once")
    near(norm(columns)**2, float(r), "all old inputs")
    coeff = 1+2*p*p*np.sqrt(n*(n-1)/2)
    need(slope*viol <= coeff**2*event+1.e-11 and event <= slope*coeff**2*viol+1.e-11,
         "two-sided estimate")


def diff_list(xs):
    return [x-y for x, y in zip(xs[1:], xs[:-1])]


def paired(left, right):
    return sum(inner(x, y) for x, y in zip(left, right))


def verify_tangent(l, h):
    # The lists run inwards, anchored by H on either side. Connections
    # are varied independently in the two lists, before imposing retention.
    c = pure(unitary(d)[:, :b])
    c0 = anti()
    a0 = anti()
    a1, a2 = [a0]+[anti() for _ in range(l)], [a0]+[anti() for _ in range(h)]
    S = mult(adj(J), c, J)
    W = mult(J, np.linalg.inv(eye(r)-z*(eye(r)-S)), adj(J))
    t0 = mult(e-H, c, W)
    normal = -t0-adj(t0)  # work in units of z
    near(norm(normal)**2, 2*tr(mult(W, W, c, e-H, c)), "pressure")
    dp, dq = [comm(a, H) for a in a1], [comm(a, H) for a in a2]
    delta = diff_list(dp)+diff_list(dq)
    # True scale of the field plus both unconstrained contact rows.
    motion = 2*(inner(normal, dp[0])-inner(W, comm(c0, c)))
    pressure = inner(normal, dp[-1]+dq[-1]-2*dp[0])
    near(pressure, paired([normal]*(h+l), delta), "all paired normals")

    def curve(t):
        left = [move(H, a, t) for a in a1]
        right = [move(H, a, t) for a in a2]
        centre = move(c, c0, t)
        sequence = left+[centre]+right[::-1]+[0*e]
        price = sum(loss(x,y) for x,y in zip(sequence, sequence[1:]))/z
        base = (2*loss(left[0], centre)-b*np.log1p(-z))/z
        violation = sum(norm(a-b)**2 for x in (left, right)
                        for a, b in zip(x[1:], x[:-1]))
        cost_bound = (violation+sum(k*violation+2*np.sqrt(r*k*violation)
                                   for k in (h,l)))/(1-z)
        need(abs(price-base) <= cost_bound+1.e-9, "secant defect")
        return price, base

    eps = .00002
    fd = (np.array(curve(eps))-np.array(curve(-eps)))/(2*eps)
    near(fd, [motion+pressure, motion], "field and free derivatives", 1.e-7)
    near(fd[0]-paired([normal]*(h+l), delta), fd[1], "reaction", 1.e-7)
    return abs(pressure)


def tangent_frame(n):
    # Each lap has a tested edge H -> p1 via u, then two identity
    # edges via C returning to the root. Only the first edge is tested.
    # We accumulate S on its input alone. Record C on one lap.
    u = np.roll(eye(d), 1, axis=0)
    v = H
    c = pure(unitary(d)[:, :2])
    a, w, t0 = anti(), anti(), anti()
    p1 = mult(u, v, adj(u))
    delta = comm(w, p1)
    b0 = mult(2*p1-e, delta, u)
    # On the enlarged frame the two output labels are orthogonal.
    S, m = 0*e, J
    for i in range(n):
        S = S+pure(m)
        m = mm(u, m)
        if i == 0:
            m = np.hstack((mm(c, m), mm(e-c, m)))
    lo = np.linalg.eigvalsh(S)[0]
    need(lo >= (n//d)*r/2-1.e-9, "recorded frame lower bound")
    exact = slope*tr(mult(b0, S, adj(b0)))/r

    def event(t):
        # Common moving frame conjugates H, v, u and C; the separate
        # relative rotation exp(t*w) is free only on the tested output.
        R = turn(a, t)
        y = mult(R, move(p1, w, t), adj(R))
        x = mult(R, v, adj(R))
        U = mult(R, u, adj(R))
        C = mult(R, move(c, t0, t), adj(R))
        k, f = simple(U, x, y)
        m = mm(R, J)
        bad = 0.
        for i in range(n):
            bad += norm(mm(f, m))**2/r
            m = mm(k, m)
            if i == 0:
                m = np.hstack((mm(C, m), mm(e-C, m)))
        return bad

    dt = 1.e-5
    near((event(dt)+event(-dt))/(2*dt**2), exact, "second derivative", 4.e-7)
    near((event(dt)-event(-dt))/(2*dt), 0., "first derivative is blind", 1.e-8)
    # Construct and verify a covector on actual first-failure amplitudes.
    # L(D) = -sqrt(slope/r) sign(p1) D [m_0 ... m_(n-1)].
    T = anti()
    sign0 = 2*p1-e
    W = -np.sqrt(r/slope)*mult(sign0, T, np.linalg.inv(S))
    near(-np.sqrt(slope/r)*tr_real(mm(adj(W), mult(sign0, delta, u, S))),
         inner(T, mm(delta, u)), "lift a normal back from the emitted columns")
    need(tr(mult(W, S, adj(W))) <= r*norm(T)**2/(slope*lo)+1.e-9,
         "reaction in the finite norm")


def tr_real(x):
    return np.trace(x).real


def cancellation():
    # Two false edges. A reused, unshifted pair can undo its failure
    # perfectly. With a protected address the error is positive.
    m = direct_link(e, H, e-H)
    j = np.vstack((J, np.zeros_like(J)))
    near(mult(m, m, j), j, "false unmarked identity")
    k, f = simple(e, H, e-H)
    near((norm(mm(f, J))**2+norm(mult(f, k, J))**2)/r,
         slope*(1+p**6), "two distinct alarms")


def main():
    cancellation()
    largest = 0.
    for j in range(36):
        check_history(1+j%9)
        largest = max(largest, verify_tangent(1+j%4, 1+(5*j)%7))
        tangent_frame(7+j%10)
    need(largest > .1, "free rows really present")
    print("PASS 36 full words, 36 independent two-arm variations, 36 differentiated records")
    print("largest omitted contact reaction in units of z", largest)


if __name__ == "__main__":
    main()
