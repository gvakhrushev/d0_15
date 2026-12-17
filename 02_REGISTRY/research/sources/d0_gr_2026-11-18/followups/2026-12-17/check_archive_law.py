"""First archive entries, unobserved active stretches, root weighting and free ranks.

Numerical checks, not a trajectory simulation. The exact 11-stage examples
are in check_archive_interval.py. All powers are summed before taking means.
"""
import numpy as np

rng = np.random.default_rng(21987)
eye = np.eye
norm = np.linalg.norm
p = (5**.5-1)/2
z = 2.**-20


def need(x, label):
    if not x:
        raise ArithmeticError(label)


def mm(a, b):
    key = ("i" if a.ndim == 1 else "ji")+","+("i" if b.ndim == 1 else "ik")
    return np.einsum(key, a, b)


def near(a, b, label, tol=3.e-9):
    if not norm(a-b) <= tol:
        raise ArithmeticError((label, norm(a-b)))


def unitary(d):
    return np.linalg.qr(rng.normal(size=(d, d))+1j*rng.normal(size=(d, d)))[0]


def adj(x):
    return x.conj().T


def pure(x):
    return mm(x, adj(x))


def tr(x):
    need(abs(np.trace(x).imag) < 1.e-8, "nonreal trace")
    return np.trace(x).real


def proj(d, k):
    return pure(unitary(d)[:, :k])


def op(x):
    return np.kron(x, x.conj())


def vec(x):
    return x.reshape(-1)


def mat(x):
    d = int(round(len(x)**.5))
    return x.reshape(d, d)


def first_entries(U, active, seed, theta, m, unique):
    # Direct sums in active then archive coordinates. No phase/time data
    # are kept in the observed sequence other than positive Q durations.
    n = len(U)
    perm = np.r_[active, [i for i in range(n) if i not in active]]
    u = U[np.ix_(perm, perm)]
    t = theta[np.ix_(perm, perm)]
    r, q = len(active), n-len(active)
    a, c, g, b = u[:r, :r], u[:r, r:], u[r:, :r], u[r:, r:]
    f = mm(adj(g), g)
    seed = seed[np.ix_(active, active)]
    near(tr(seed), 1., "seed is active")
    near(mm(adj(u), u), eye(n), "unitary")
    near(mm(u, t), mm(t, u), "commutation")
    near(t[:r, r:], 0., "no mixing between P and Q")
    near(tr(mm(t[:r, :r], f)), float(q), "sector trace")
    ap = np.linalg.inv(eye(r*r)-op(a))
    aq = np.linalg.inv(eye(q*q)-op(b))
    # All lengths of the unobserved P visit, all lengths of the observed Q visit.
    to_q = mm(op(g), ap)
    to_p = mm(op(c), aq)
    channel = mm(to_q, to_p)
    near(mm(channel, vec(pure(g))), vec(pure(g)), "stationary entry flux")
    near(mm(vec(eye(q)), channel), vec(eye(q)), "preservation of mass")
    near(mm(aq, vec(pure(g))), vec(eye(q)), "one occupation of the archive")
    x = mm(to_q, vec(seed))
    x0 = x.copy()
    near(tr(mat(x)), 1., "first entry")
    L = tr(mm(t[:r, :r], seed))
    vp = np.zeros((r, r), dtype=complex)
    vq = np.zeros((q, q), dtype=complex)
    total = 0.
    for _ in range(m):
        visit = mat(mm(aq, x))
        total += tr(visit)
        vq += visit
        vp += mat(mm(mm(ap, to_p), x))
        x = mm(channel, x)
    near(tr(mm(vp, f)), m, "number of visits")
    near(tr(mm(mm(vp, t[:r, :r]), f)), m*L, "weighted visits")
    near(vp - mm(mm(a, vp), adj(a)) - mm(mm(c, vq), adj(c)), 0., "active balance")
    near(vq - mm(mm(g, vp), adj(g)) - mm(mm(b, vq), adj(b)), mat(x0-x), "archive balance")
    near(total-m*L, tr(vq)-tr(mm(mm(t[:r, :r], f), vp)), "boundary error")
    if unique:
        # Solve the duration Poisson equation on the two-block algebra.
        T = np.block([[op(a), op(c)], [op(g), op(b)]])
        unit = np.r_[vec(eye(r)), vec(eye(q))]
        rhs = np.r_[vec(mm(-t[:r, :r], f)), vec(eye(q))]
        y = np.linalg.solve(eye(len(unit))-adj(T)+np.outer(unit, unit)/n, rhs)
        near(y-mm(adj(T), y), rhs, "Poisson identity")
        near(total-m*L, np.vdot(y[r*r:], x0-x), "stopped error")
        need(abs(total/m-L) <= 2*norm(y)/m+3.e-9, "finite estimate")
    else:
        near(total/m, L, "deterministic mixture of complete periods")
    return L, q/tr(f)


def complex_cases():
    worst = 0.
    for j in range(32):
        n = 5+j % 4
        r = 1+(3*j) % (n-1)
        u = unitary(n)
        seed = mm(eye(n)[:1].T, eye(n)[:1])
        d = (n-r)/norm(u[r:, :r])**2
        L, global_mean = first_entries(u, list(range(r)), seed, d*eye(n), 23, True)
        worst = max(worst, abs(L-global_mean))
    print("complex clocks 32, largest flux mismatch", f"{worst:.2g}")


def sectors():
    # Both cyclic components start at phase zero. Root rank is two.
    u = np.kron(eye(2), np.roll(eye(8), 1, axis=0))
    h = eye(16)[:, [0, 8]]
    frames = [h]
    for _ in range(7):
        frames.append(mm(u, frames[-1]))
    near(sum(map(pure, frames)), eye(16), "resolution")
    for old, new in (("11100000"*2, "11100100"+"11100000"),
                     ("11100000"+"11100100", "11100000"+"11100101")):
        def cut(word):
            P = np.diag(np.array(list(word), dtype=float))
            F = mm(mm(mm(mm(P, u.T), eye(16) - P), u), P)
            return P, F
        e, f0 = cut(old)
        a, f1 = cut(new)
        x = a-e
        near(f1-f0, mm(mm(x, f1), x), "no cross term")
        near(pure(f1-f0), f1-f0, "zero spectral defect")
        root = sum(mm(mm(w.T, f0), w) for w in frames)/tr(f0)
        near(tr(root), 1., "old weighting")
        means = []
        for word, F in ((old, f0), (new, f1)):
            delays = [s.count("0")/s.count("10") for s in (word[:8], word[8:])]
            t = np.kron(np.diag(delays), eye(8))
            keep = np.flatnonzero(np.array(list(word), dtype=int)).tolist()
            mean, ratio = first_entries(u, keep, mm(mm(h, root), h.T), t, 12, False)
            means.append(mean)
            near(mean*tr(f0), tr(mm(t, f0)), "weight on old flux")
            near(ratio*tr(F), 16-len(keep), "global ratio")
            if word == new:
                near(tr(x)+tr(mm(t, f1 - f0)), tr(f0)*(means[0]-mean), "selection gap")
                if old == "11100000"*2:
                    near(mean, 3.5, "equal weights")
                    near(ratio, 3., "different global answer")
                else:
                    near(mean, 8/3, "nonuniform old root")
                    need(abs(mean-np.mean(delays)) > .5, "equal input weight fails")
        print("sectors", new, "weights", root.diagonal(), "means", list(map(float, means)))


def free_ranks():
    # T includes every position, also those empty after the verdict.
    # The free-rank lemma uses the trace ratio, hence the scalar-sector
    # hypothesis is checked separately by first_entries.
    strict = risks = equal = missing = 0
    for j in range(100):
        d, r, b, length = 4, 2, 2, 2 + (j % 5)
        T = length + 2 + (400 if j % 2 else 0)
        h = eye(d)[:, :r]
        C = proj(d, b)
        first = [pure(h)]
        for i in range(length-1):
            s = int(rng.integers(d+1))
            first.append(pure(h) if j % 7 == 0 else proj(d, s))
        cuts = first+[C]
        # These are in the frame of the actual unitary prefixes.
        B0 = mm(C, h)
        E0 = eye(r)-mm(adj(B0), B0)
        good = h
        histories = [h]
        ftrace = b
        j1 = -np.log1p(-z)
        cost = b*j1
        for a, v in zip(cuts, cuts[1:]):
            f = mm(a, mm(eye(d)-v, a))
            ftrace += tr(f)
            cost -= np.log1p(-z*np.linalg.eigvalsh(f)).sum()
            good = mm(v, good)
            histories = [mm(q, x) for x in histories for q in (v, eye(d)-v)]
        reject = sum(mm(adj(x), x) for x in histories[1::2])
        total = sum(mm(adj(x), x) for x in histories)
        near(total, eye(r), "probabilities at deadline")
        q = reject.diagonal().real
        M0 = b+sum(q)
        loss = ftrace-M0
        need(loss >= -1.e-10, "lower bound")
        n = length*(length-1)//2
        need(norm(B0-good)**2 <= n*loss+1.e-9, "first re-admission estimate")
        tag = 8*p**3*norm(E0-np.diag(E0.diagonal()))**2
        eta = 1-max(E0.diagonal().real)-(tag/(8*p**3))**.5
        if eta < 1.e-7:
            # Independently calibrated bare effect, at its true spectral gap.
            eta = min(np.linalg.eigvalsh(eye(r)-E0))
        k = r-np.linalg.matrix_rank(good, tol=1.e-10)
        missing += int(k > 0)
        s = sum(tr(a) for a in first) - length*r
        c = (length-1)*n/eta
        need(k*eta <= n*loss+1.e-8 and s >= -(length-1)*k-1.e-8, "rank cost")
        need(-s <= c*max(0., loss)+1.e-8, "total payment")
        dur0 = (T*d-length*r-b)/M0
        dur = (T*d-length*r-b-s)/ftrace
        near(s+dur0*loss, ftrace*(dur0-dur), "occupation difference")
        risks += int(dur > dur0+1.e-8)
        if dur0 > c:
            strict += 1
            need(dur <= dur0+1.e-9, "delay decrease")
            need((dur0-c)*loss <= ftrace*(dur0-dur)+1.e-8, "defect estimate")
        if abs(loss) < 1.e-10:
            equal += 1
        spread = norm(reject-np.diag(q))
        upper = np.sqrt(tag/(8*p**3))+(1+2*n**.5)*max(0., loss)**.5
        need(spread <= upper+1.e-7, "tag transfer to monitored data")
        diff = cost-b*j1+np.log1p(-z*q).sum()
        need(diff >= z*(1-z)*loss+z*z*spread**2/2-1.e-17, "price lower")
        need(diff <= z/(1-z)*loss+z*z*upper**2/(2*(1-z)**2)+1.e-17, "price upper")
    need(min(strict, equal, missing) > 0, "missing control")
    print("100 free cuts, strict reserve", strict, "zero defect", equal, "lost rank",
          missing, "longer with short reserve", risks)


def endpoint_failure():
    # Sharp single positive port. Same bare and measured final probability.
    u = np.array([[np.sqrt(1/3), -np.sqrt(2/3)],
                  [np.sqrt(2/3), np.sqrt(1/3)]])
    h = np.diag([1., 0.])
    c = mm(u.T, mm(h, u))
    out = []
    for early in (h, h*0):
        x = pure(mm(c, mm(early, h))) + pure(mm(c, mm(eye(2)-early, h)))
        near(tr(x), 1/3, "same success")
        rank = tr(h)+tr(early)+tr(c)
        m = tr(mm(h, eye(2)-early))+tr(mm(early, eye(2)-c))+tr(c)
        near((8-rank)/m, 3., "boundary durations")
        out.append(m)
    near(out[1]-out[0], 1/3, "different hidden mass")
    # Keeping amplitudes between all lengths instead of recording time.
    for a in (.4, .8):
        near(a-(1-a*a)/(1-a), -1., "coherent Schur value at one phase")
        need(1-a*a > .35, "nonzero flux")


def two_arms():
    # Work in the transported frame. All histories are kept before
    # squaring each return amplitude. The two arms vary separately.
    r, d, b = 2, 16, 8
    h = eye(d)[:, :r]
    accepted = np.array([.47, .54])
    cap = h*np.sqrt(accepted)+eye(d)[:, r:2*r]*np.sqrt(1-accepted)
    C = pure(cap)+pure(eye(d)[:, 2*r:r+b])
    near(tr(C), b, "central rank")
    M0 = b+2*(r-sum(accepted))
    j1 = -np.log1p(-z)
    base = b*j1-2*np.log1p(-z*(1-accepted)).sum()
    sharp = gaps = zeros = 0

    def branch(cuts):
        v = [h]
        for a in cuts[1:-1]:
            v = [mm(f, y) for y in v for f in (a, eye(d)-a)]
            v = [x for x in v if norm(x) > 1.e-12]
        out = [mm(C, y) for y in v]
        near(sum(mm(adj(x), x) for x in out), np.diag(accepted), "endpoint law")
        return out

    for j in range(64):
        l, k = 2+j % 4, 2+(j//4) % 4
        pieces = []
        for n in (l, k):
            inside = [np.diag(rng.integers(0, 2, size=d)) for _ in range(n-1)]
            if j % 4 == 0:
                inside = [pure(h)]*(n-1)
            if j % 4 == 1:
                inside = [np.zeros((d, d))]*(n-1)
            if j % 4 == 2:
                inside = [pure(h)]+inside[1:]
            pieces.append([pure(h)]+inside+[C])
        left, right = pieces
        ab, ba = branch(left), branch(right)
        t = sum(abs(mm(adj(y), x))**2 for x in ab for y in ba)
        near(t, np.diag(accepted**2), "same names on the actual two-arm instrument")
        path = left+right[-2::-1]+[np.zeros((d, d))]
        rr = sum(tr(v) for v in path)
        f = [mm(a, mm(eye(d)-b1, a)) for a, b1 in zip(path, path[1:]+path[:1])]
        M = sum(map(tr, f))
        cost = -sum(np.log1p(-z*np.linalg.eigvalsh(v)).sum() for v in f)
        delta = M-M0
        T = len(path)
        m0 = (T*d-(l+k)*r-b)/M0
        mu = (T*d-rr)/M
        coeff = (max(l, k)-1)/min(accepted)
        need(m0 > coeff and mu <= m0+2.e-11, "strict reserve on both arms")
        need((m0-coeff)*delta <= M*(m0-mu)+1.e-9, "independent-arm bound")
        need(cost-base >= z*(1-z)*delta-1.e-17, "two-arm lower price")
        need(cost-base <= z/(1-z)*delta+1.e-17, "two-arm upper price")
        gaps += int(delta > 1.e-5)
        zeros += int(abs(delta) < 1.e-9)
        if abs(mu-m0) < 1.e-9:
            near(cost, base, "selected price", 1.e-17)
            sharp += 1
    need(min(gaps, zeros, sharp) > 0, "both outcomes")
    # Exact boundary of the rank bound for two arms of two steps each.
    for s in (1., 0.):
        x = 1/3
        M = 1+2*(1-s*x)
        active = 3+2*s
        near((12-active)/M, 1/x, "same duration at the threshold")
    print("two arms 64, higher price", gaps, "zero defect", zeros, "selected", sharp)


if __name__ == "__main__":
    complex_cases()
    sectors()
    free_ranks()
    endpoint_failure()
    two_arms()
