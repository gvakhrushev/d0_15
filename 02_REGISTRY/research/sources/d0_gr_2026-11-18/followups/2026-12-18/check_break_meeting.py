"""First-break effects from alternating projectors and a returned amplitude.

All matrix products use the full ambient ports. No inverse is used to
prepare a return. Refinements below split an already stopped branch.
"""
import numpy as np


rng = np.random.default_rng(122918)
p = (np.sqrt(5)-1)/2


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


def close(u, v, reason):
    check(np.max(abs(u-v)) < 2.e-12, reason)


def iso(height, width):
    return np.linalg.qr(rng.normal(size=(height, width)))[0]


def read(a, b):
    # Two independent real probes, columns of a and b. Compare the zero
    # port of the golden splitter on b and -b. Other ports are not discarded
    # in the physical trial. Here only the marked output is evaluated.
    x, y = p*a.T[:, None, :], p**2*b.T[None, :, :]
    return np.sum((x+y)**2-(x-y)**2, axis=2)/(4*p**3)


def split(k, a, b, depth):
    # a,b are on the SAME stopped subspace. Every conditional refinement
    # acts on both copies. Each split uses a fresh, generally unrelated basis.
    width = len(a)
    if not depth or width == 1:
        return [(a.T@a, (-1)**k*b.T@a)]
    x = iso(width, width)
    j = int(rng.integers(1, width))
    return [pair for q in (x[:, :j], x[:, j:])
            for pair in split(k, q.T@a, q.T@b, depth-1)]


def history(T, J, n):
    d, r = T.shape
    s = J.shape[1]
    P, Q = T@T.T, J@J.T
    X, Y = np.eye(d)-Q, np.eye(d)-P
    e = J.T@T
    F, G = np.eye(r)-e.T@e, np.eye(s)-e@e.T
    check(0 < np.linalg.svd(e, compute_uv=False).min() and
          np.linalg.norm(e, 2) < 1, "nonzero singular values below one")
    t, u = T, J
    K, Z, R, S = [], [], [], []
    u0, v0 = iso(r, r), iso(r, r)
    for k in range(n):
        live, back = (X, Y) if k % 2 == 0 else (P, Q)
        failed = np.eye(d)-live
        a = failed@t
        R.append(a)
        S.append(u)
        b = (-1)**k*u.T@a
        K.append(a.T@a)
        Z.append(b)
        power = np.linalg.matrix_power(F, k)
        close(t.T@t, power, "still waiting")
        close(u.T@u, np.linalg.matrix_power(G, k), "other waiting arm")
        close(K[k], (np.eye(r)-F)@power, "first break as effect")
        close(b, e@power, "signed encounter")
        close((-1)**k*failed@u@e, a, "same final port")
        close(read(a@u0, a@v0), read(e@u0, b@v0), "crossed probes")
        close(u0@read(e@u0, b@v0)@v0.T, K[k], "full tomography")
        check(np.linalg.eigvalsh(K[k]).min() >= -1.e-13, "positivity")
        # Restrict to the accepted subspace, including the complementary
        # output at odd k. Both maps then have identical leaf coordinates.
        q = np.linalg.eigh(failed)[1][:, -round(np.trace(failed)):]
        leaves = split(k, q.T@a, q.T@u, 3)
        for effect, amplitude in leaves:
            close(e.T@amplitude, effect, "leaf in a refinement")
        close(sum(x for x, _ in leaves), K[k], "no lost leaf")
        close(sum(y for _, y in leaves), b, "refined return")
        t, u = live@t, back@u
    # A common orthogonal decomposition of the whole stopped register can
    # mix different stopping times. Pad each return into its exit sector.
    left = np.vstack(R)
    right = np.vstack([(-1)**k*(Q if k % 2 == 0 else Y)@S[k] for k in range(n)])
    close(right@e, left, "both sides of the complete stopped record")
    joint_leaves = split(0, left, right, 4)
    for effect, amplitude in joint_leaves:
        close(e.T@amplitude, effect, "new orthogonal branch")
    close(sum(y for _, y in joint_leaves), sum(Z), "change of stopping tree")
    # Changing the query for an already recorded time may erase that time.
    # Test an incomplete account and a basis change made only on one arm.
    check(np.linalg.norm(sum(y for _, y in joint_leaves[:-1])-sum(Z)) > 1.e-6,
          "lost a positive branch")
    check(np.linalg.norm(right.T@np.roll(left, 1, axis=0)-sum(Z)) > .01,
          "unmatched refinement")
    close(sum(K)+t.T@t, np.eye(r), "all breaks and the unfinished tail")
    close(e.T@sum(Z), np.eye(r)-np.linalg.matrix_power(F, n), "finite return")
    check(np.linalg.norm(e.T@S[1].T@R[1]-K[1]) > .01, "missing parity")
    return e, K, Z, R, S, t.T@t


def two_starts():
    n = 7
    e, K, Z, R, S, tail = history(iso(12, 4), iso(12, 4), n)
    g, L, A, _, _, rest = history(iso(15, 4), iso(15, 4), n)
    # Independent replacement of either delay. Sum the marked addresses
    # in a random interleaving. The two preparations can be entangled.
    pairs = rng.permutation([(k, l) for k in range(n) for l in range(n)])
    state = iso(16, 1)
    ledger = sum(np.kron(K[k], L[l]) for k, l in pairs)
    joint = sum(np.kron(Z[k], A[l]) for k, l in pairs)
    close(joint, np.kron(sum(Z), sum(A)), "two separate schedules")
    close(np.kron(e, g).T@joint, ledger, "two old-name tests")
    close(ledger, np.kron(np.eye(4)-tail, np.eye(4)-rest), "joint completion")
    close(ledger+np.kron(tail, np.eye(4))+np.kron(np.eye(4)-tail, rest),
          np.eye(16), "exhaustive paired outcomes")
    same = sum(np.kron(K[k], L[k]) for k in range(n))
    check((state.T@(ledger-same)@state).item() > .05, "forced synchrony")
    # Returned requests act before normalizing the work. The returned
    # amplitude is not a measured retry probability.
    D = rng.normal(size=(4, 4))
    close(sum(Z[k].T@D@A[l] for k, l in pairs), sum(Z).T@D@sum(A), "insertion")
    F = np.eye(4)-e.T@e
    measured = sum(v.T@v for v in Z)
    close(measured, sum((np.eye(4)-F)@np.linalg.matrix_power(F, 2*k)
                        for k in range(n)), "only one physical exit inspected")
    check(np.linalg.norm(measured-sum(K)) > .03, "lost odd exits")
    for k in range(n):
        fits = [i for i in range(n)
                if np.linalg.norm((-1)**k*S[i].T@R[k]-Z[k]) < 1.e-10]
        check(fits == ([0] if not k else [k-1, k]), "wrong waiting time")
    # Diagonal probes miss a skew response. A second input resolves it.
    skew = np.eye(4, k=1)-np.eye(4, k=-1)
    wrong = Z[0]+.001*np.linalg.solve(e.T, skew)
    probes = rng.normal(size=(4, 20))
    close(np.diag(read(e@probes, wrong@probes)), np.diag(read(R[0]@probes,
          R[0]@probes)), "same-input tests")
    check(np.linalg.norm(read(e, wrong)-K[0]) > .001, "cross probes needed")


def counts():
    n = 5
    f = np.linspace(.1, .88, n)
    table = (1-f[:, None])*f[:, None]**np.arange(n)
    all_pairs = np.outer(1-f**n, 1-f**n)
    close(table@np.ones((n, n))@table.T, all_pairs, "complete counting")
    check(np.linalg.matrix_rank(np.kron(table, table)) == n*n, "unique counts")
    wrong = np.ones((n, n))
    wrong[0, 1], wrong[1, 0] = 2., 0.
    bad = table@wrong@table.T
    close(np.diag(bad), np.diag(all_pairs), "common setting is blind")
    check(np.max(abs(bad-all_pairs)) > .05, "two independent settings")


def test():
    two_starts()
    counts()
    # Different port dimensions. Invisible components on the receiving
    # support are permitted by e.T Z=K if that support is too large.
    e, K, Z, _, _, _ = history(iso(14, 4), iso(14, 6), 11)
    invisible = np.outer(np.linalg.svd(e)[0][:, -1], np.eye(4)[0])
    close(e.T@(Z[0]+invisible), K[0], "null output direction")
    check(np.linalg.norm(invisible) > .9, "nonunique output")
    print("PASS first breaks, mixed inputs, 49 pairs, tree refinements and counts")


if __name__ == "__main__":
    test()
