"""Matrix checks for the step law and the single rotating bit.

Includes noncommuting translated questions, the endpoint ambiguity, an
invisible sector without cyclicity, and a counterexample to literal damping.
"""
from math import atan2, pi, sqrt
from itertools import combinations
import numpy as np

from check_archive_law import adj, eye, mm, near, need, norm, p, pure, tr, unitary
from check_archive_tick import paid_clock, questions

a = sqrt(p)
theta = atan2(p, a)
golden = np.array([[a, -p], [p, a]])
rng = np.random.default_rng(176011)


def mult(*xs):
    y = xs[0]
    for v in xs[1:]:
        y = mm(y, v)
    return y


def rot(t):
    return np.array([[np.cos(t), -np.sin(t)], [np.sin(t), np.cos(t)]])


def amplitude(X):
    return sum(a**i*x for i, x in enumerate(X))


def dense(u):
    x = np.zeros((len(u), len(u)))
    for j, c in enumerate(u):
        for i, v in c.items():
            x[i, j] = amplitude(v)
    return x


def legal_angle(n, ratio):
    lo = ratio/(64*n)
    k = next(j for j in range(2, 10000000, 2) if lo < j*theta % (2*pi) < 2*lo)
    t = (k*theta) % (2*pi)
    # Compare the actual repeated primary word rather than prescribing V.
    v = eye(2)
    b, j = golden, k
    while j:
        if j % 2:
            v = mm(v, b)
        j //= 2
        b = mm(b, b)
    near(v, rot(t), "golden exponent", 2.e-8)
    near(mm(eye(2)[::-1], mm(rot(t/2), eye(2)[::-1])), rot(-t/2), "CX echo")
    return t, k


def tag(layers, flags, root, steps, t):
    x, y = root, root*0
    c, s = np.cos(t), np.sin(t)
    for j in range(steps):
        u, z = layers[j % len(layers)], flags[j % len(flags)]
        v, w = mm(z, x), mm(z, y)
        x, y = mm(u, x+(c-1)*v-s*w), mm(u, y+s*v+(c-1)*w)
    near((norm(x)**2+norm(y)**2)/root.shape[1], 1., "tag total mass")
    return norm(p*x+a*y)**2/root.shape[1]


def example():
    u, _ = paid_clock()
    layers = [dense(x) for x in u]
    n, root = 176, eye(16)[:, :1]
    t, k = legal_angle(n, .5)
    for immediate in (False, True):
        freq = []
        for extra in (0, 4, 8):
            z = [dense(x) for x in questions(u, extra, immediate)]
            freq.append(tag(layers, z, root, n, t))
        for j in (1, 2):
            d = freq[0]-freq[j]
            need(d >= (1-p**3)*t*(2+int(immediate)*j)/2, "single tag on all layers")
        print("11 stages", "immediate", immediate, "power", k, "angle", t, "mass", freq)
    # For Q itself, the complete primary echo can be implemented with
    # one controlled bit flip and one companion flip around a common half.
    flip = eye(2)[::-1]
    for b in (0, 1):
        ctrl = np.kron(flip if b else eye(2), flip if b else eye(2))
        half = np.kron(rot(t/2), eye(2))
        near(mult(ctrl, adj(half), ctrl, half), np.kron(rot(b*t), eye(2)),
             "all four basis columns")


def step_test(d, r):
    u = unitary(d)
    q = d-r
    aa, c, g, b = u[:r, :r], u[:r, r:], u[r:, :r], u[r:, r:]
    f = mm(adj(g), g)
    lit = u.copy()
    lit[r:, r:] *= p
    near(np.linalg.det(lit)/np.linalg.det(u), p**q*np.linalg.det(eye(r)+p*f),
         "literal volume")
    near(mm(adj(aa), c)+p*mm(adj(g), b), (p-1)*mm(adj(g), b), "cross obstruction")
    near(mult(adj(g), b, adj(b), g), f-mm(f, f), "partial leakage")
    need(np.linalg.svd(lit, compute_uv=False)[0] > 1+1.e-7, "literal expansion")
    near(mult(adj(lit[:, :r]), lit[:, :r]), eye(r), "P columns unchanged")
    damped = u.copy()
    damped[:, r:] *= p
    for k in range(6):
        channel = mult(c, np.linalg.matrix_power(b, k), g)
        near(mult(damped[:r, r:], np.linalg.matrix_power(p*b, k), g),
             p**(k+1)*channel, "power on exit")
    # A partial calibration is essential. Passing the Q->Q test alone
    # allows arbitrary decay on the immediate exit space.
    sw = np.array([[0., 1.], [1., 0.]])
    for alpha in (0., p, .9, 1.):
        v = mm(sw, np.diag([1., alpha]))
        near(v[1:, 1:], p*sw[1:, 1:], "unseen degree")
        near(abs(np.linalg.det(v)), alpha, "exit weight")
    return norm(f-mm(f, f))


def projection_to_kernel(q, b):
    # b extended by zero off Q, so remove the whole initial P kernel.
    _, s, vh = np.linalg.svd(b)
    return q-pure(adj(vh[s > 1.e-8, :]))


def nested_case(d, r, count):
    # E is the first r, X the next count. The image U X is a direct
    # sum in P and Q; the first two P directions include E. Force one
    # incoming jump Q->X by reserving a preimage off E.
    e, x = eye(d)[:, :r], eye(d)[:, r:r+count]
    k = 1+count % 2
    k = min(count, k)
    j, q = r+count, d-r-count
    u = np.zeros((d, d), dtype=complex)
    u[r:r+count-k, r:r+count-k] = eye(count-k)
    u[j:j+k, j-k:j] = eye(k)
    u[j-k:j, j:j+k] = eye(k)
    idx = list(range(r))+list(range(j+k, d))
    u[np.ix_(idx, idx)] = unitary(len(idx))
    # Mix the X axes and the output Q independently, retaining EFE.
    v, w = np.eye(d, dtype=complex), np.eye(d, dtype=complex)
    v[r:j, r:j] = unitary(count)
    w[j:, j:] = unitary(q)
    u = mult(w, u, v)
    near(mm(adj(u), u), eye(d), "full system")
    X, E = pure(x), pure(e)
    P = E+X
    N, R, F, det = [], [], [], []
    for s in (E, P):
        z = eye(d)-s
        b = mult(z, u, z)
        n = projection_to_kernel(z, b)
        near(mm(n, n), n, "exit projector")
        near(mm(b, n), 0.*n, "immediate noncirculation")
        f = mult(s, adj(u), z, u, s)
        eig = np.linalg.eigvalsh(f)
        near(tr(n), float((eig > 1.-1.e-8).sum()), "two unit ranks")
        N.append(n)
        R.append(n+s)
        F.append(f)
        det.append(abs(np.linalg.det(u+(p-1)*b)))
    near(mult(E, F[1], E), F[0], "same work block")
    C = F[1]-F[0]
    near(mm(C, C), C, "zero defect")
    near(tr(C), k, "integer charge")
    near(det[1]/det[0], p**(-count-k), "volume ratio")
    Y = R[1]-R[0]
    near(mm(Y, Y), Y, "monotone extensions")
    near(tr(Y), count+k, "exposure")
    for alpha in (p, (1+p)/2, 1.):
        ts = []
        for i, s in enumerate((E, P)):
            W = p*eye(d)+(1-alpha)*s+(alpha-p)*R[i]
            T = mm(u, W)
            z = eye(d)-s
            near(mult(z, T, z), p*mult(z, u, z), "calibrated circulation")
            near(mm(T, s), mm(u, s), "active columns")
            near(abs(np.linalg.det(T)), alpha**tr(N[i])*p**(tr(z)-tr(N[i])),
                 "coherent volume")
            ts.append(mm(adj(T), T))
        gap = ts[1]-ts[0]
        near(gap, (1-alpha**2)*X+(alpha**2-p**2)*Y, "input norm gap")
        near(tr(gap), (1-p**2)*count+(alpha**2-p**2)*k, "total gain")


def frame_trial(d, r):
    # Tight-ish frame U^i J obtained by small noncommuting perturbations
    # of a cyclic permutation on the d coordinates. No auxiliary labels.
    e = eye(d)
    h = e[:, :r]
    raw = np.roll(e, 1, axis=0)+.02*unitary(d)
    u, _ = np.linalg.qr(raw)
    images = [h]
    for _ in range(d-1):
        images.append(mm(u, images[-1]))
    S = sum(pure(t) for t in images)
    lo, hi = np.linalg.eigvalsh(S)[[0,-1]]
    need(lo/hi > .5, "observability on every input")
    v = unitary(d)
    z = pure(v[:, :d//2])
    y = pure(v[:, d//2:-1])
    n = d
    t, _ = legal_angle(n, .5)
    old, new = (tag([u], [a0], h, n, t) for a0 in (z+y, z))
    w = tr(mm(S, y))/r
    linear = 2*p*(a*np.sin(t)+p*(np.cos(t)-1))*w
    rank = d-d//2-1
    need(abs(old-new-linear) <= 4*(2*n*t)/(1-4*n*t)*t*hi*rank/r + 1.e-12,
         "translated remainder")
    need(old-new >= lo*t*rank/(2*r), "one bit lower bound")
    # Directly check the counting of translation classes at all orders.
    if n <= 7:
        for k in range(1, 2*n+1):
            classes = {}
            for tup in combinations(range(2*n), k):
                j0 = min(i % n for i in tup)
                key = tuple(i-j0 for i in tup)
                classes[key] = classes.get(key, 0)+1
            need(all(c == n-max(i % n for i in key) for key, c in classes.items()),
                 "joint translation on both sides of trace")
            need(len(classes) <= 2*(2*n)**(k-1), "count")
    return old-new


def controls():
    e = eye(3)
    h = e[:, :1]
    z = pure(e[:, 1:2])
    # A dark block has no effect even with arbitrary strength.
    near(tag([e], [z], h, 15, .731), tag([e], [0*z], h, 15, .731), "dark input")
    # Even on a cyclic input an arbitrary final angle can read a false null.
    u = np.roll(eye(2), 1, axis=0)
    h = eye(2)[:, :1]
    z = pure(eye(2)[:, 1:])
    near(tag([u], [z], h, 4, pi/2), tag([u], [0*z], h, 4, pi/2),
         "wrapping on two visits")
    # In a two-dimensional passive rotation the compressed literal
    # transfer itself may have norm above one, even for rho(B)<1.
    c = -.2
    need(abs(c-(1-c*c)/(1-p*c)) > 1, "no normalized literal compressor")


def main():
    example()
    cases = 0
    for d in range(4, 12):
        for _ in range(4):
            step_test(d, int(rng.integers(1, d)))
            frame_trial(d, int(rng.integers(1, d)))
            cases += 1
    for r in (1, 2, 3):
        for c in (1, 2, 3, 4):
            nested_case(12, r, c)
    controls()
    print("PASS", cases, "complex clock and phase cases, 12 exact-rank patterns, 3 controls")


if __name__ == "__main__":
    main()
