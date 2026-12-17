"""Direct tests of two binary witnesses, paired prices and a single bad assignment.
All probabilities include the idle suffix. No postselection or sampled trials.
"""
from functools import lru_cache
from itertools import product
from decimal import Decimal as Dec, localcontext
import numpy as np
from check_local_contrast import G, interference, p, q0 as g, mul, close, check, cell
import check_joint_stationarity as joint

Q = 2*g*(1-g)
c = g*p*(1-2*g)
B = 2*g*g*p*p
z = 2.**-20
good = (4, 2, 2, 0)
bad = (5, 1, 1, 1)
signs = ((1, 1), (1, -1), (-1, 1), (-1, -1))


def schedule(n, counts, eps=1, sigma=1):
    raw = np.ones(1)
    for _ in range(n+8):
        raw = np.kron(raw, G[:, 0])
    mass = raw**2
    active = 1 << np.arange(8)
    close(mass.sum(), 1., "all golden words")
    close(mass[active], np.full(8, p**(n+9)), "equal class")
    law = [(1.-mass[active].sum(), 0, 0, len(raw)-8)]
    i = 0
    for (a, b), count in zip(signs, counts):
        if count:
            law.append((mass[active[i:i+count]].sum(), eps*a, eps*sigma*b, count))
        i += count
    check(i == 8, "eight slots")
    return law


@lru_cache(maxsize=None)
def local(m, i, j, s):
    # Output matrices K_0,K_1 including both flags and the whole complement.
    t = cell(m, i, j)
    empty = interference(np.zeros_like(t), 1)
    used = interference(t, int(s)) if s else empty
    outputs = [np.vstack([np.sqrt(p)*used[b], p*empty[b]]) for b in (0, 1)]
    effects = np.array([mul(k.T, k) for k in outputs])
    close(effects.sum(axis=0), np.eye(m), "local norm")
    close(effects[1], g*(np.eye(m)+p*s*(t+t.T)/2), "local bit")
    return effects


def read_pair(m, i, j, k, l, law):
    # Keep both answers sharp, then ask for their inequality.
    H = (cell(m, i, j)+cell(m, j, i))/2
    T = (cell(m, k, l)+cell(m, l, k))/2
    pair = np.zeros((2, 2, m*m, m*m))
    eu = ev = euv = 0.
    rank = 0
    for prob, u, v, count in law:
        a, b = local(m, i, j, u), local(m, k, l, v)
        eu += prob*u
        ev += prob*v
        euv += prob*u*v
        for r, s in product((0, 1), repeat=2):
            effect = np.kron(a[r], b[s])
            check(np.linalg.eigvalsh(effect)[0] > .02, "unreachable pair")
            pair[r, s] += prob*effect
            if r == s:
                rank += count
    close(pair.sum(axis=(0, 1)), np.eye(m*m), "four addresses")
    xor = pair[1, 0]+pair[0, 1]
    expected = Q*np.eye(m*m)+c*(eu*np.kron(H, np.eye(m))+ev*np.kron(np.eye(m), T))
    close(xor, expected-B*euv*np.kron(H, T), "every joint column")
    return pair, xor, rank


def test_records():
    n, m = 2, 2
    w = p**(n+9)
    words = 2**(n+8)
    cases = 0
    for eps, sigma in signs:
        laws = [schedule(n, counts, eps, sigma) for counts in (good, bad)]
        for idx in product(range(m), repeat=4):
            a, e, r = read_pair(m, *idx, laws[0])
            b, f, s = read_pair(m, *idx, laws[1])
            close(a.sum(0), b.sum(0), "same second marginal")
            close(a.sum(1), b.sum(1), "same first marginal")
            check(r == s == 2*words, "live count")
            i, j, k, l = idx
            x = (cell(m, i, j)+cell(m, j, i))/2
            y = (cell(m, k, l)+cell(m, l, k))/2
            close(f-e, -4*B*w*sigma*np.kron(x, y), "only interaction differs")
            # Two unordered input lists, replayed under the two matchings.
            def controls(i, j):
                u = np.eye(m)[i]
                v = np.eye(m)[1-i] if i == j else np.sqrt(p)*u+p*np.eye(m)[j]
                return (u, v)
            left, right = controls(i, j), controls(k, l)
            def difference(probes, op):
                return sum(s*(u@mul(op, u)) for u, s in zip(probes, (1, -1)))
            dx, dy = difference(left, x), difference(right, y)
            check(abs(dx*dy) > .2, "calibration contrast")
            for effect, target in ((e, 0.), (f, -4*B*w*sigma*dx*dy)):
                table = np.empty((2, 2))
                for u, v in product((0, 1), repeat=2):
                    ket = np.kron(left[u], right[v])
                    table[u, v] = ket@mul(effect, ket)
                direct, crossed = np.trace(table), np.trace(table[:, ::-1])
                close(direct-crossed, target, "four known product inputs")
                mid = (direct+crossed)/2
                close(max(abs(mid-direct), abs(mid-crossed)), abs(target)/2,
                      "optimal error without a pair index")
            cases += 1
    # Known classical mixture and two separately drawn replicas.
    same = np.diag([p, 0., 0., p*p])
    repeat = np.kron(np.diag([p, p*p]), np.diag([p, p*p]))
    for counts, target in ((good, 0.), (bad, -4*B*w*p**3)):
        law = schedule(n, counts)
        pair, xor, r = read_pair(m, 0, 0, 0, 0, law)
        close(np.sum(xor*(same-repeat)), target, "replacement test")
        # A nonproduct state with the same two reductions as the mixture.
        vector = np.array([np.sqrt(p), 0., 0., p])
        close(np.sum(xor*(np.outer(vector, vector)-repeat)), target, "pure input")
        close(np.sum(xor*repeat), Q+8*c*w*p+target*p*p/(p**3), "product check")
    print("full pair operators", cases, "conditional live rank", r,
          "replacement defect %.10g" % (-4*B*w*p**3))


def test_cut():
    # One physical output axis for every word and pair. Restrict a diagonal
    # verdict projection to the reached column, then to every early address.
    n = 0
    law = schedule(n, good)
    probs, reject = [], []
    m = 2
    psi = joint.normed(np.array([1., .3, -.2, .4]))
    for mass, u, v, count in law:
        a, b = local(m, 0, 1, u), local(m, 1, 1, v)
        for i, j in product((0, 1), repeat=2):
            pxy = psi@mul(np.kron(a[i], b[j]), psi)
            probs.extend([mass*pxy/count]*count)
            reject.extend([i != j]*count)
    col = np.sqrt(np.array(probs))
    D = np.array(reject, dtype=float)
    close(np.sum(col*col), 1., "unit input after the step")
    loss = np.sum(col*D*col)
    close(loss, psi@mul(read_pair(m, 0, 1, 1, 1, law)[1], psi), "timing")
    check(0 < loss < 1 and np.all(col > 0), "nonprojective loss")
    check(np.all(D*D == D) and len(D) == 4*2**8, "early projectors")
    check(np.count_nonzero(D == 0) == 2*2**8, "surviving equal histories")
    # Two distinct old names stay readable on each output. No interference.
    x = np.kron(np.eye(2), col[:, None])
    close(mul(x.T, np.tile(D, 2)[:, None]*x), np.diag([loss]*2), "compression")
    print("simultaneous release %.12g, early-only eigenvalues 0,1" % loss)


def test_common_input():
    # Keep every number readable, yet change one column only. The extra test
    # applies the inverse to the address register alone, never to the work.
    for depth in (1, 3, 6):
        addr = np.ones(1)
        for _ in range(depth):
            addr = np.kron(addr, G[:, 0])
        w = addr**2
        for t in (0., .3, np.pi):
            columns = np.tile([1., 0.], (len(addr), 1))
            columns[-1] = [np.cos(t), np.sin(t)]
            result = addr[:, None]*columns
            close(np.sum(result**2, axis=1), w, "all number probabilities")
            amp = np.einsum("i,ia->a", addr, result)
            miss = 1.-np.dot(amp, amp)
            var = sum(w[i]*w[j]*np.sum((x-y)**2) for i, x in enumerate(columns)
                      for j, y in enumerate(columns[:i]))
            close(miss, var, "common-input defect")
            close(var, 2*w[-1]*(1-w[-1])*(1-np.cos(t)), "one changed name")
            if t:
                check(miss > 0, "change invisible to names alone")
    print("common address test: one altered column detected at 3 widths")


def finite_stopped(T, H, C, trial, expect):
    # All stopped paths at once. A separate diagnostic on arrival never
    # changes the prefix used for the next step. trial is a list of cuts.
    I = np.eye(len(H))
    r = round(np.trace(H))
    horizon = len(H)*len(trial)-r+1
    Y = H.copy()
    span = np.zeros((len(trial), len(H), len(H)))
    wrong = np.zeros(5)
    for step in range(horizon):
        j = step % len(trial)
        k = (j+1) % len(trial)
        span[j] += Y
        u = T[j]
        P, D = trial[j], trial[k]
        def sandwich(a, x):
            return mul(mul(a, x), a.T)
        if j == 0:
            wrong[1] += np.trace(sandwich(mul(D, u), sandwich(I-P, Y)))
            wrong[1] += np.trace(sandwich(mul(I-D, u), sandwich(P, Y)))
        X = sandwich(u, Y)
        wrong[4] += np.trace(Y)-np.trace(X)
        live, reject = sandwich(D, X), sandwich(I-D, X)
        if k == 0:
            wrong[0] += np.trace(sandwich(I-H, live))
            Y = reject
        elif k == 2:
            wrong[2] += np.trace(sandwich(I-C, live))+np.trace(sandwich(C, reject))
            Y = live+reject
        else:
            if k > 2:
                wrong[3] += np.trace(live)
            Y = live+reject
    if expect is None:
        check(np.linalg.norm(wrong) < 1.e-12, "exact-path acceptance")
        check(np.linalg.eigvalsh(span).min() > 1.e-9, "finite orbit covers all axes")
    else:
        check(wrong[expect] > 1.e-6, "missed forbidden outcome " + str(expect))
    return horizon


def test_open_port():
    # Compress each instrument to the four output probabilities on a single
    # input. This tests the port and stopped journal, not a gate synthesis.
    psi = joint.normed(np.array([1., .3, -.2, .4]))
    U = np.zeros((8, 8))
    q = []
    for i, eps in enumerate((1, -1)):
        pair, xor, _ = read_pair(2, 0, 0, 0, 0, schedule(2, good, eps, 1))
        v = np.sqrt(np.einsum("a,ijab,b->ij", psi, pair, psi).ravel())
        t = joint.normed(v-np.eye(4)[0])
        U[4*i:4*i+4, 4*i:4*i+4] = np.eye(4)-2*np.outer(t, t)
        q.append(psi@mul(xor, psi))
    I = np.eye(8)
    H = np.kron(np.eye(2), np.diag([1., 0., 0., 0.]))
    C = np.kron(np.eye(2), np.diag([1., 0., 0., 1.]))
    end = np.kron(np.eye(2), np.kron(np.linalg.matrix_power(G, 2),
                                      np.linalg.matrix_power(G, 4)))
    arrows = (I, U, I, mul(end, U.T))
    cuts = (H, H, C, 0.*I)
    T, P = np.zeros((32, 32)), np.zeros((32, 32))
    for j, u in enumerate(arrows):
        k = (j+1) % 4
        T[8*k:8*k+8, 8*j:8*j+8] = u
        P[8*j:8*j+8, 8*j:8*j+8] = cuts[j]
    close(mul(T.T, T), np.eye(32), "unitary cycle")
    leak = mul(mul(np.eye(32)-P, T), P)
    price = -np.log1p(-z*np.linalg.eigvalsh(mul(leak.T, leak))).sum()
    expected = -np.log1p(-z*np.array(q)).sum()-4*np.log1p(-z)
    check(abs(price-expected) < 1.e-18, "whole equality port")
    horizon = finite_stopped(arrows, H, C, cuts, None)
    for j in range(4):
        altered = list(cuts)
        altered[j] = (I, I, C-np.diag(I[3]), H)[j]
        finite_stopped(arrows, H, C, altered, j)
    finite_stopped((H+.8*(I-H), *arrows[1:]), H, C, cuts, 4)
    print("finite stopped certificate: horizon", horizon, "5 hostile controls")
    # Start with H (not H/2), so all counts already include the root rank.
    visits, Y = np.zeros((4, 8, 8)), H.copy()
    opened = 0.
    for step in range(16000):
        j, k = step % 4, (step+1) % 4
        visits[j] += Y
        if j == 0:
            opened += np.trace(mul(H, mul(mul(I-H, Y), I-H)))
        X = mul(mul(arrows[j], Y), arrows[j].T)
        if k == 2:
            Y = np.diag(np.diag(X))  # log each name and both bits
        elif k == 0:
            Y = mul(mul(I-H, X), I-H)        # stop on return
        else:
            Y = mul(mul(cuts[k], X), cuts[k])+mul(mul(I-cuts[k], X), I-cuts[k])
        if np.trace(Y) < 1.e-15:
            break
    missing = 32.-np.einsum("ijj->", visits)
    check(-1.e-10 < missing and missing+opened < 1., "finite opening criterion")
    check(np.linalg.norm(visits-I) < 1.e-10, "all visits before return")
    # A missing 11 address never passes the full comparison on all visits.
    for trial, target in ((C, 0), (C-np.diag(I[3]), 1)):
        mismatch = mul(mul(trial, I-C), trial)+mul(mul(I-trial, C), I-trial)
        check(abs(np.trace(mul(visits[2], mismatch))-target) < 1.e-10, "port mismatch")
    print("open equality port: full 32-axis price and journal, horizon", step+1)


def test_price_floor():
    # Rectangular noncommuting contractions. Use a larger z as well as
    # the physical value to make curvature effects directly measurable.
    rng = np.random.default_rng(5156)
    def dot(*a):
        x = a[0]
        for y in a[1:]:
            x = mul(x, y)
        return x
    def basis(n, r):
        return np.linalg.qr(rng.normal(size=(n, r)), mode="reduced")[0]
    def proj(x):
        return dot(x, x.T)
    def j(t, zz):
        return -np.log1p(-zz*t)
    def cost(a, zz):
        return j(np.linalg.eigvalsh(np.eye(a.shape[1])-dot(a.T, a)), zz).sum()
    hits = 0
    for zz in (z, .75):
        tol = 1.e-12*zz
        for trial in range(36):
            n, r = 9, 4
            H = np.eye(n)[:, :r]
            xs = [H]+[basis(n, int(k)) for k in rng.integers(1, n+1, 4)]
            xs.append(basis(n, 6))
            xs.append(np.zeros((n, 0)))  # terminal
            # Actual unread binary instrument on a family of input matrices.
            E = np.zeros((r, r))
            for a, b in product(range(r), repeat=2):
                Y = np.outer(H[:, a], H[:, b])
                for x in xs[1:-2]:
                    P = proj(x)
                    Qr = np.eye(n)-P
                    Y = dot(P, Y, P)+dot(Qr, Y, Qr)
                E[b, a] = np.trace(dot(np.eye(n)-proj(xs[-2]), Y))
            close(E, E.T, "actual final disagreement")
            K = np.eye(r)
            total = debt = 0.
            for x, y in zip(xs[:-2], xs[1:-1]):
                a = dot(y.T, x)
                F = np.eye(x.shape[1])-dot(a.T, a)
                refund = np.trace(dot(F, np.eye(x.shape[1])-proj(K)))
                bound = zz*(1-zz)*refund
                after = dot(a, K)
                gap = cost(K, zz)+cost(a, zz)-cost(after, zz)
                check(gap+tol >= bound >= -tol, "rectangular composition")
                total += cost(a, zz)
                debt += bound
                K = after
            returned = np.eye(r)-dot(K.T, K)-E
            check(np.linalg.eigvalsh(returned).min() > -1.e-12, "one passing path")
            groups = np.repeat(np.diag(E).reshape(2, 2).mean(axis=1), 2)
            debt += zz*np.trace(returned)+zz**2*np.sum((E-np.diag(groups))**2)/2
            total += cost(dot(xs[-1].T, xs[-2]), zz)
            floor = j(groups, zz).sum()+6*j(1., zz)
            check(total+tol >= floor+debt, "floor with three gaps")
            hits += 1
        # Paths with the sole loss first or last, same actual final law.
        # Rotate the intermediate axis while retaining its rank.
        theta = .61
        def row(t):
            return j(np.sin(t)**2, zz)+j(np.sin(theta-t)**2, zz)
        def observed(t):
            return (1-np.cos(2*t)*np.cos(2*(theta-t)))/2
        for t, sign in ((0., -1), (theta, 1)):
            step = 1.e-5
            deriv = (row(t+step)-row(t-step))/(2*step)
            truth = sign*zz*np.sin(2*theta)/(1-zz*observed(t))
            check(abs(deriv-truth) < 1.e-8*zz, "free-cut derivative")
            check(abs(row(t)-j(observed(t), zz)) < tol, "single loss attains")
        check(row(theta/2) < row(0.) and observed(theta/2) < observed(0.),
              "free geodesic changes the answer")
    # Extra unread refinement of the live branch would invalidate (20).
    v = np.ones(2)/np.sqrt(2)
    close(np.sum(v**4), .5, "unpaid dephasing")
    print("answer-preserving floor:", hits, "matrix paths and both free-cut signs")


def exact_prices():
    # Keep the large constant and the small field derivative in the same model.
    with localcontext() as ctx:
        ctx.prec = 100
        one = Dec(1)
        pp = (Dec(5).sqrt()-1)/2
        g0, zz = 2*pp**3, one/2**20
        base = 2*g0*(1-g0)
        step = 4*g0*pp*(1-2*g0)*pp**15
        lam = zz*step/(1-zz*base)
        r, L, K, m = 4, 64, 1024, 16
        h = one/2
        J = 2*2**14
        # A family with one varying contrast. Rest have t=0 but all ranks paid.
        count = L*K*m*m
        def price(q):
            return -(1-zz*q).ln()
        def total(t):
            return r*(2*count*J*price(one)+2*(count-L)*price(base)
                      + L*(price(base+step*t)+price(base-step*t)))
        def simplified(t):
            return 2*r*count*(price(base)+J*price(one))-r*L*(1-lam**2*t*t).ln()
        gain = 64*r*L*lam**2/(m*m*h*h)
        t, dt = Dec(".73"), Dec("1e-18")
        check(abs(total(t)-simplified(t)) < Dec("1e-90"), "complete price")
        observed = (total(t+dt)-total(t-dt))/(2*dt*gain)
        exact = m*m*h*h/32*t/(1-lam**2*t*t)
        check(abs(observed-exact) < Dec("1e-40"), "actual gain")
        print("100-digit check: gain %.9g, normalized derivative %.9g" %
              (float(gain), float(observed)))


def accurate_state_check(state, lam, rng):
    # At the two-bit gain, the log correction is below an ulp of the total.
    # Retain the joint-instrument inequalities and compute both totals separately.
    r, s = joint.reduced(state)
    K, m, eta = joint.K, joint.n, joint.eta
    t = r[joint.left] + joint.signs*s[joint.right]
    v, grad, a, b = joint.potential(state, lam)
    v0, grad0, a0, b0 = joint.potential(state, 0.)
    with localcontext() as ctx:
        ctx.prec = 100
        sq = Dec(float(lam))**2
        total, zero = Dec(0), Dec(0)
        for value, weight in zip(t, joint.weights):
            w = Dec(float(weight))
            tt = Dec(float(value))**2
            total -= w*(1-sq*tt).ln()/(2*sq)
            zero += w*tt/2
        check(0 <= total-zero <= 64*K*sq, "high-precision uniform price bound")
        close(float(total), v, "rounded full value")
        close(float(zero), v0, "rounded leading value")
        print("log correction %.6g, upper bound %.6g" % (total-zero, 64*K*sq))
    ideal = K/2*(r@r+s@s)+np.einsum("i,ij,j->", r, joint.W, s)
    joint.near(v0, ideal, "completed square")
    for mat, ref, rho in ((a, a0, r), (b, b0, s)):
        check(np.linalg.norm(mat-ref) <= 64*K*lam**2+1.e-10, "log derivative")
        check(np.linalg.norm(mat-K*rho.reshape(m, m), 2) <= K*eta/4, "perturbation")
    check(np.linalg.norm(grad-grad0) <= 256*K*lam**2+1.e-10, "uniform tangent bound")
    first, u = np.linalg.eigh(a)
    second, v = np.linalg.eigh(b)
    gap = min(first[-1]-first[-2], second[-1]-second[-2])
    check(np.linalg.norm(state[-1, -1])**2 >= .5+eta, "reserve")
    check(gap >= K*eta, "gap")
    axis = np.outer(u[:, -1], v[:, -1])
    memory = np.einsum("ij,ijk->k", axis, state)
    check(np.linalg.norm(memory)**2 >= eta, "common top weight")
    distance = np.linalg.norm(state-axis[:, :, None]*joint.normed(memory))
    check(distance <= np.linalg.norm(grad)/(gap*np.sqrt(2*eta))+1.e-12, "projection")
    direction = rng.normal(size=state.shape)+1j*rng.normal(size=state.shape)
    direction = joint.normed(direction-np.vdot(state, direction).real*state)
    step = 2.**-15
    vals = [joint.potential(joint.normed(state+j*step*direction), lam)[0]
            for j in (-2, -1, 1, 2)]
    actual = (vals[0]-8*vals[1]+8*vals[2]-vals[3])/(12*step)
    joint.near(actual, np.vdot(grad, direction).real, "joint derivative", 2.e-8)
    return grad


def test_full_gradient():
    m = joint.n
    n = next(i for i in range(100) if p**i <= 1/m)
    w = p**(n+9)
    k = 4*c*w
    lam = z*k/(1-z*Q)
    rng = np.random.default_rng(202612)
    tangent_rng = np.random.default_rng(5991)
    # The same exact weighted list as joint stationarity, now from two bits.
    mult = joint.weights
    a = m*m-1
    mask = (joint.left == a) & (joint.right == a) & (joint.signs == 1)
    check(mask.sum() == 1 and mult[mask][0] >= 1, "single reserve question")
    alpha = mult[mask][0]
    x = joint.unit(joint.raw(.37, -.45, np.zeros(3), np.array([.032, -.37, -1.])))
    center = np.outer(x, x)[:, :, None]
    for e in (0., .0001, .003):
        state = joint.normed(center+e*rng.normal(size=center.shape))
        grad = accurate_state_check(state, lam, tangent_rng)
        rs = joint.reduced(state)
        t = rs[0][a]+rs[1][a]
        d = np.sum(state[-1, -1, :]**2)
        dd = -2*d*state
        dd[-1, -1] += 2*state[-1, -1]
        dt = -2*t*state
        dt[-1] += 2*state[-1]
        dt[:, -1] += 2*state[:, -1]
        close(np.linalg.norm(dd), 2*np.sqrt(d*(1-d)), "reserve gradient")
        old = 2*lam**2*grad
        b = 4*B*w
        # Exact subtraction of the gradients of the two logs in (13).
        diff = np.zeros_like(grad)
        for eps in (1, -1):
            q = Q+eps*k*t
            diff += alpha*z*((eps*k*dt-b*dd)/(1-z*(q-b*d))-eps*k*dt/(1-z*q))
        leading = -2*alpha*z*b*dd/(1-z*Q)
        check(np.linalg.norm(diff-leading) < 1.e-6*np.linalg.norm(leading),
              "two log derivatives")
        rot = np.outer(np.eye(m)[-1], x)-np.outer(x, np.eye(m)[-1])
        rot /= np.sqrt(1-x[-1]**2)
        tangent = np.einsum("ij,jkl->ikl", rot, state)
        response = abs(np.sum((old+diff)*tangent))
        check(response > 10**4*np.linalg.norm(old), "one-question local obstruction")
        print("reserve %.8g, wrong / good (local vs full) %.6g" %
              (d, response/np.linalg.norm(old)))


if __name__ == "__main__":
    test_records()
    test_cut()
    test_common_input()
    test_open_port()
    test_price_floor()
    exact_prices()
    test_full_gradient()
