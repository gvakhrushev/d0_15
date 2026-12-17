"""Operational admission on two real lines, including a one-contact test of (10)."""
from itertools import combinations, product
from pathlib import Path
import sys
import numpy as np
from check_two_lines import wiring, p, need, z

sys.path.insert(0, str(Path(__file__).resolve().parents[3] /
                       "d0_native_execution_domain_2026-10-24"))
from native_execution import Execution, Gate, DomainError, validate_execution

G = np.array([[np.sqrt(p), -p], [p, np.sqrt(p)]])
Z = np.diag([1., -1.])
J = np.array([[0., -1.], [1., 0.]])
d = 8
I = np.eye(d)
joint = np.eye(d*d)
kron = np.kron


def mul(a, b):
    return np.einsum("ij,j...->i...", a, b)


def close(x, y, msg):
    need(np.max(np.abs(x-y)) < 3.e-12, msg)


def cx(control, target):
    # Physical wire 0 is most significant. A occupies 0,1,2 and B 3,4,5.
    return joint[[i ^ (((i >> (5-control)) & 1) << (5-target)) for i in range(64)]]


def grammar():
    gates = (Gate("G", (0,)),)*2 + (Gate("CX", (0, 1)), Gate("CX", (0, 5)))
    def trial(old):
        validate_execution(Execution(7, (), (old,), gates),
                           max_qubits=7, max_expanded_stages=4)
    trial(6)
    try:
        trial(5)
    except DomainError as exc:
        need("old_right" in str(exc), "wrong rejection")
    else:
        raise AssertionError("protected target passed")
    parity = np.array([bin(i).count("1") % 2 for i in range(d*d)])
    c = cx(0, 5)
    cc = mul(c, cx(0, 1))
    close(mul(cc, parity), parity, "parity restored")
    F = mul(c, kron(G, np.eye(32)))
    close(mul(cx(0, 1), mul(F, kron(G.T, np.eye(32)))), cc, "literal fullStep route")
    need(np.any(mul(c, parity) != parity), "raw CX has changed control parity")
    for t in (0., .221, -.352):
        rot = np.eye(2)*np.cos(t)+np.sin(t)*J
        echo = mul(mul(c, kron(np.eye(32), rot)), c)
        close(echo, joint*np.cos(t)+np.sin(t)*kron(kron(Z, np.eye(16)), J),
              "two-contact identity")
    return cc


def algebra():
    for m in (5, 6, 8):
        for k in range(2, m+1):
            need(4*k*(m-k)+k*(k-1) > 4*m-4, "rank gap")
        signs = np.array([v for v in product((-1, 1), repeat=m) if np.prod(v) == 1])
        pairs = np.stack([signs[:, i]*signs[:, j] for i, j in combinations(range(m), 2)])
        gram = pairs @ pairs.T
        need(np.array_equal(gram, len(signs)*np.eye(len(pairs)))
             and not np.any(pairs.sum(axis=1)), "sign projection")
    e = np.eye(5, dtype=int)
    def unit(i, j):
        return np.outer(e[i], e[j])
    f, s = unit(0, 1)-unit(1, 0), unit(0, 1)+unit(1, 0)
    x, y = kron(f, unit(0, 0)), kron(f, s)
    need(np.array_equal(x@y-y@x, -kron(unit(0, 0)+unit(1, 1), f)), "bracket")
    print("rank gap, even sign projectors and mixed bracket checked")


def bit_tests():
    v, w = (joint[0]+joint[9])/np.sqrt(2), (joint[0]-joint[9])/np.sqrt(2)
    a, b = v.reshape(d, d), w.reshape(d, d)
    close(mul(a, a.T), mul(b, b.T), "A hidden")
    close(mul(a.T, a), mul(b.T, b), "B hidden")
    close(v@w, 0., "perfect joint distinction")
    def defect(u):
        table = u.reshape(d, d)**2
        return np.sum((table-np.outer(table.sum(1), table.sum(0)))**2)
    close(defect(v), .25, "maximum collision defect")
    full = mul(cx(2, 5), kron(kron(np.eye(4), G), I))
    close(full[:, 0], np.sqrt(p)*joint[0]+p*joint[9], "fullStep first")
    close(full[:, d], -p*joint[0]+np.sqrt(p)*joint[9], "fullStep second")
    close(defect(full[:, 0]), 4*p**6, "fullStep coincidence")
    close(mul(full, kron(kron(np.eye(4), G.T), I))[:, [0, d]],
          joint[:, [0, 9]], "old versus newly recorded bit")
    # Approximations to a locally indistinguishable pair by the specified G, CX.
    defects = []
    for k in range(0, 4097, 2):
        angle = k*np.arcsin(p)
        defects.append((abs(np.cos(2*angle)), k))
    gap, k = min(defects)
    rot = np.linalg.matrix_power(G, k)
    u = mul(cx(2, 5), kron(kron(np.eye(4), rot), I))
    close(defect(u[:, 0]), (1-gap**2)**2/4, "actual word defect")
    for side in (0, 1):
        vv = [u[:, i].reshape(d, d) for i in (0, d)]
        m, n = [mul(t, t.T) if side == 0 else mul(t.T, t) for t in vv]
        close(np.max(np.abs(m-n)), gap, "actual word marginal gap")
    need(gap < .01, "weak advantage")
    print("G^%d then CX: gap %.7g, defect %.10g" % (k, gap, defect(u[:, 0])))

    bits = [kron(kron(np.eye(2**j), Z), np.eye(2**(2-j))) for j in range(3)]
    def obstruction(U, T):
        transported = mul(mul(U, kron(T, I)), U.T).reshape(d, d, d, d)
        local = np.einsum("ikjk->ij", transported)/d
        return np.max(abs(transported.reshape(d*d, d*d)-kron(local, I)))
    cross = cx(0, 5)
    for t in bits:
        close(obstruction(cross, t), 0., "ordinary labels survive")
    for step in (G, mul(G, G)):
        r = kron(kron(step, step), step)
        Q = mul(mul(r, kron(kron(Z, Z), Z)), r.T)
        need(np.min(abs(Q)) > 1.e-4, "connected parity")
        need(obstruction(cross, Q) > .1, "hidden controlled block")
        close(obstruction(kron(r, r.T), Q), 0., "local test")
    # Rotating only the lowest bit leaves distinct high-bit components.
    low = kron(np.eye(4), mul(mul(G, Z), G.T))
    close(obstruction(cross, low), 0., "disconnected false positive")
    print("two input bases distinguish controlled dependence from separate words")


def plane(x, y):
    # SO rotation sending x to y. The prescribed vectors below are never antipodal.
    k = np.outer(y, x)-np.outer(x, y)
    need(1+x@y > 1.e-8, "angle")
    return np.eye(len(x))+k+mul(k, k)/(1+x@y)


def complete(first, second, i):
    a = plane(I[0], first)
    return mul(plane(a[:, i], second), a)


def probe(cc):
    # One anchor a, work v=a*r, l=a*tau, u=a^2-1. Last address is the reserve.
    def xy(i, j):
        b = np.outer(I[i], I[j])
        return (b+b.T)/2
    swap = joint.reshape(d, d, d, d).transpose(1, 0, 2, 3).reshape(d*d, d*d)
    D = swap.copy()
    for a, b in ((xy(0, 0)-I/d, xy(0, 2)), (xy(0, 1), xy(0, 0))):
        D += kron(a, b)+kron(b, a)
    r = .37
    ell = -1.5*r
    def column(u, l):
        a = np.sqrt(1+u)
        raw = (a*I[0]+r*I[1]+(l/a)*I[2])/np.sqrt(d)
        return raw+np.sqrt(1-raw@raw)*I[-1]
    eps = 1.e-18
    phi = column(0., ell)
    x = column(0., ell+eps*1j).imag/eps
    y = column(eps*1j, ell).imag/eps
    nxy = np.linalg.norm(x)*np.linalg.norm(y)
    x, y = x/np.linalg.norm(x), y/np.linalg.norm(y)
    g = kron(complete(phi, x, 6), complete(phi, y, 1))
    center = kron(phi, phi)
    lam = wiring(D, center)
    def path(t):
        R = np.eye(2)*np.cos(t)+J*np.sin(t)
        return mul(g, mul(cc, kron(R, np.eye(32))))
    for t in (0., .175, -.012):
        both = path(t)
        close(both[:, 0], np.cos(t)*center+np.sin(t)*kron(x, y), "one cross")
        first, second = [both[:, i].reshape(d, d) for i in (0, d)]
        close(mul(first.T, second), 0., "one specific old bit survives on A")
    # The same property holds for the actual even golden rotation.
    literal = mul(g, mul(cc, kron(mul(G, G), np.eye(32))))
    close(literal[:, 0], (p-p*p)*center+2*p*np.sqrt(p)*kron(x, y), "G^2 block")
    h = .25
    def q(v):
        return 2*p**3*(1+lam*(v@mul(D, v)))
    gain = 32*4*z/(1-z*q(center))*2*p**3*lam/(d*d*h*h)
    v = path(eps*1j)[:, 0]
    row = -4*np.log1p(-z*q(v)).imag/(eps*gain)
    close(row*nxy*64/(h*h), 1., "full normalized mixed price")
    print("mixed price row %.10g, scaled %.12g, old pair still readable" %
          (row, row*nxy*64/(h*h)))

    rng = np.random.default_rng(20261217)
    for t in (0., 1.e-6, .001):
        state = center+t*rng.normal(size=d*d)
        state /= np.linalg.norm(state)
        g0 = mul(plane(center, state), g)
        E = mul(D, state)-(state@mul(D, state))*state
        pulled = mul(g0.T, E).reshape(d, d)
        blocks = [(pulled[1:, 0], 0), (pulled[0, 1:], -1)]
        blocks += [(pulled[1:, j], j) for j in range(1, d)]
        close(sum(a@a for a, _ in blocks), E@E, "orthogonal split")
        for a, j in blocks:
            if np.linalg.norm(a) < 1.e-12:
                continue
            unit = np.r_[0., a/np.linalg.norm(a)]
            if j <= 0:
                bit = kron(unit, I[0]) if j == 0 else kron(I[0], unit)
            else:
                yrot = np.eye(d) if j == 1 else plane(I[1], I[j])
                dress = kron(plane(I[6], unit), yrot)
                close(mul(dress, joint[0]), joint[0], "fixed reset")
                bit = mul(dress, mul(cc, joint[32]))
            close(mul(g0, bit)@E, np.linalg.norm(a), "physical direction")
        best = max(np.linalg.norm(a) for a, _ in blocks)
        need(best*np.sqrt(d+1) >= np.linalg.norm(E) > .001, "one-contact bound")
    print("one-contact split checked on the product and two perturbed centers")


def local_comparison():
    # The NEW instrument, with its own unequal-price law and gain.
    import check_joint_stationarity as owner
    m, K = owner.n, owner.K
    k = next(i for i in range(100) if p**i <= 1/m)
    lam = z*owner.q0*p**(3+k)/(1-z*owner.q0)
    rng = np.random.default_rng(536)
    f = owner.unit(owner.raw(.37, -.45, np.zeros(3), np.array([.032, -.37, -1.])))
    center = np.outer(f, f)
    def density(u):
        return np.outer(u, u)
    def read(r):
        first = r[:-1, -1]/np.sqrt(r[-1, -1])
        return np.r_[first, np.sqrt(1-first@first)]
    def matrices(u):
        return [r.reshape(m, m) for r in owner.reduced(u[:, :, None])]
    def comm(a, b):
        return mul(a, b)-mul(b, a)
    def measure(u):
        return owner.potential(u[:, :, None], lam)[1:]
    def before(g, grad):
        pulled = mul(g.T, grad.ravel()).reshape(m, m)
        close(pulled[0, 0], 0., "physical radius")
        norms = [np.linalg.norm(pulled[1:, 0]), np.linalg.norm(pulled[0, 1:])]
        norms += [np.linalg.norm(pulled[1:, j]) for j in range(1, m)]
        need(np.linalg.norm(grad) <= np.sqrt(m+1)*max(norms)+2.e-11, "pre probes")
        return max(norms)
    # Strictly inside the reserve, local rotations can still miss a nonzero row.
    control = np.zeros_like(center)
    control[-1, -1], control[10, 10] = np.sqrt(.8), np.sqrt(.2)
    grad, a, b = measure(control)
    ra, rb = matrices(control)
    close(comm(a, ra), 0., "local A misses Schmidt variation")
    close(comm(b, rb), 0., "local B misses Schmidt variation")
    diff = before(plane(joint_vector(m), control.ravel()), grad)
    need(diff > 1., "one contact missed the control")
    print("local-only blind control, joint probe %.8g" % diff)

    worst = 0.
    # A pure mixed-direction perturbation. Both local matrices change quadratically.
    v = rng.normal(size=(m, m))
    orth = np.eye(m)-density(f)
    v = owner.normed(mul(mul(orth, v), orth))
    for t in (1.e-2, 5.e-3, 2.5e-3, 1.25e-3):
        state = owner.normed(center+t*v)
        g = plane(joint_vector(m), state.ravel())
        grad, a, b = measure(state)
        first = before(g, grad)
        r, s = matrices(state)
        x, y = read(r), read(s)
        new, ax, by = measure(np.outer(x, y))
        observed = [density(x), density(y)]
        eps2 = np.sum((state-center)**2)
        need(sum(2*(1-np.linalg.eigvalsh(r0)[-1]) for r0 in (r, s))
             <= 4*eps2+1.e-12, "quadratic projection")
        need(sum(np.linalg.norm(r0-pr) for r0, pr in zip((r, s), observed))
             <= 20*eps2, "observed product")
        for r0, u, A, B, grad0, new0, other in (
            (r, x, a, ax, grad[:, :, 0], new[:, :, 0], y),
            (s, y, b, by, grad[:, :, 0].T, new[:, :, 0].T, x)):
            # Use the *maximizing* direction of the observed product row.
            direction = new0@other
            direction -= u*(u@direction)
            direction = owner.normed(direction)
            skew = np.outer(direction, u)-np.outer(u, direction)
            prev = np.sum(A*comm(skew, r0))
            post = np.sum(B*comm(skew, density(u)))
            psi = state if r0 is r else state.T
            close(prev, np.sum(grad0*mul(skew, psi)), "true local rotation")
            close(post, np.linalg.norm(new0@other), "dual norm lift")
            loss = abs(post-prev)
            worst = max(worst, loss/(K*eps2))
            need(loss < 100*K*eps2, "quadratic commutator loss")
            need(post <= max(abs(prev), first)+100*K*eps2, "reduced probes")
    print("observed product: max transfer error / (K epsilon^2) %.8g" % worst)


def joint_vector(m):
    v = np.zeros(m*m)
    v[0] = 1.
    return v


if __name__ == "__main__":
    algebra()
    bit_tests()
    probe(grammar())
    local_comparison()
