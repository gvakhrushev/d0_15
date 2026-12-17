"""Direct finite checks of the local parity decoder and the two oriented prices.

All branches, including double rejection, are multiplied before any outcomes
are forgotten. Only the small examples use floating-point zero tests.
"""
from itertools import product

import numpy as np

from check_local_contrast import G
from check_m1_return import Q, c, check, mul, near, p, price, proj, rot, z


def block(x, y):
    zero = np.zeros((len(x), len(y)))
    return np.block([[x, zero], [zero.T, y]])


def centre(q, velocity):
    """C and its first variation on the actual principal planes."""
    x = np.sqrt(1-q)
    y = np.sqrt(q)
    v = np.vstack((np.diag(x), np.diag(y)))
    dv = np.vstack((np.diag(-velocity/(2*x)), np.diag(velocity/(2*y))))
    return proj(v), dv@v.T+v@dv.T


def histories(path):
    eye = np.eye(len(path[0]))
    parts = [(eye-P, P) for P in path]
    for bits in product(range(2), repeat=len(parts)):
        op = eye
        for bit, pair in zip(bits, parts):
            op = pair[bit]@op
        yield bits, op


def verify_decoder(path, j):
    """All 16 two-input Boolean readers versus the commutant criterion."""
    H, C = path[0], path[j]
    P, R = path[j-1], path[j+1]
    eye = np.eye(len(H))
    table = np.zeros((4, 2))
    for bits, op in histories(path):
        uv = 2*bits[j-1]+bits[j+1]
        table[uv, bits[0] ^ bits[-1]] += np.sum(op*op)/len(H)
    near(table.sum(), 1, "all branches on the faithful mixture")
    readers = {f for f in product(range(2), repeat=4)
               if sum(table[k, 1-f[k]] for k in range(4)) < 1e-23}

    def commutes(A, B):
        return np.linalg.norm(A@B-B@A) < 1e-11
    predicted = set()
    if (all(commutes(E, H) for k, E in enumerate(path) if k != j)
            and commutes((2*P-eye)@(2*H-eye), C)):
        if np.linalg.norm(P-R) < 1e-11:
            predicted.add((0, 1, 1, 0))
        if np.linalg.norm(P+R-eye) < 1e-11:
            predicted.add((1, 0, 0, 1))
    check(readers == predicted, "decoder on all histories")
    return readers


def test_readers():
    eye = np.eye(4)
    H = np.diag([1., 1., 0., 0.])
    P = np.diag([1., 0., 0., 1.])
    turns = [rot(4, 0, 1, .41)@rot(4, 2, 3, .41), rot(4, 0, 2, .17)]
    candidates = [np.diag(v) for v in product((0., 1.), repeat=4)]
    for U in turns:
        for B in (P, eye-P):
            candidates.append(U@B@U.T)
    total = valid = 0
    for q in ([.39, .57], [.39, .39]):
        C, _ = centre(np.array(q), np.zeros(2))
        for left, right in product(candidates, repeat=2):
            valid += bool(verify_decoder([H, left, C, right, H], 2))
            total += 1
        for side in candidates:
            for pair in ((side, H), (H, side)):
                path = [H, pair[0], P, C, P, pair[1], H]
                valid += bool(verify_decoder(path, 3))
                total += 1
        mixed = turns[0]@P@turns[0].T
        check(bool(verify_decoder([H, mixed, C, mixed, H], 2)) == (q[0] == q[1]),
              "rotation inside a multiple principal angle only")
    print("classified", total, "clocks with all 16 readers,", valid, "decodable")


def golden_test(path, j, s):
    """One old address qubit with two passive axes, including hidden outcomes."""
    r = len(s)
    passive = r//2
    g = G[:, 0]
    weights = g*g
    ops = np.array([op[:r, :r] for bits, op in histories(path)
                    if bits[0] == bits[j] == bits[-1] == 1])
    direct = np.kron(g[:, None], np.eye(passive))
    measured = sum(np.linalg.norm(direct.T@op@direct)**2 for op in ops)/passive
    k = ops.reshape(-1, 2, passive, 2, passive)
    near(k[:, 0, :, 1, :], 0, "return to address 1")
    near(k[:, 1, :, 0, :], 0, "return to address 0")
    columns = np.array([k[:, i, :, i, :].ravel() for i in range(2)])/np.sqrt(passive)
    amplitudes = np.linalg.norm(columns, axis=1)
    near(amplitudes, s[::passive], "unnormalised 111 probabilities")
    near(ops.sum(axis=0), np.diag(s), "operator sum, not a probability sum")
    bound = (weights@amplitudes)**2
    gap = weights[0]*weights[1]*np.prod(amplitudes)*np.linalg.norm(
        columns[0]/amplitudes[0]-columns[1]/amplitudes[1])**2
    near(bound-measured, gap, "weighted golden return identity")
    return gap


def full_price(path, j, dC, zz):
    """Trace log and direct differential on every clock axis, including closure."""
    d = len(path[0])
    path = [*path, np.zeros((d, d))]
    U = np.kron(np.roll(np.eye(len(path)), 1, axis=0), np.eye(d))
    P = np.zeros_like(U)
    dP = np.zeros_like(U)
    for k, X in enumerate(path):
        rows = slice(k*d, (k+1)*d)
        P[rows, rows] = X
        if k == j:
            dP[rows, rows] = dC
    I = np.eye(len(U))
    leak = mul(I-P, U, P)
    dleak = mul(I-P, U, dP)-mul(dP, U, P)
    F = mul(leak.T, leak)
    dF = mul(dleak.T, leak)+mul(leak.T, dleak)
    val = -np.log1p(-zz*np.linalg.eigvalsh(F)).sum()
    derivative = zz*np.trace(np.linalg.solve(I-zz*F, dF))
    near(val, price(path, zz), "full cyclic feedback", 1e-18)
    return val, derivative


def test_price(zz, k):
    r = 4
    eye = np.eye(r)
    H = block(eye, 0*eye)
    unit = -np.log1p(-zz)
    passive = rot(2, 0, 1, .38)
    delta = k*np.array([1., 1., -1., -1.])
    for t in (0., .67):
        q = Q+t*delta
        C, dC = centre(q, delta)
        fwd = zz*k/(1-zz*Q)
        rev = zz*k/(1-zz*(1-Q))
        for positive in range(3):
            D = np.kron(np.eye(2), proj(passive[:, :positive]))
            P = block(D, eye-D)
            for reverse in (False, True):
                R = np.eye(2*r)-P if reverse else P
                path = [H, P, C, R, H]
                check(bool(verify_decoder(path, 2)), "admitted orientation")
                near(golden_test(path, 2, 1-q), 0, "uniform passive split")
                val, slope = full_price(path, 2, dC, zz)
                # Reversing the second port interchanges the two weights.
                m = 2 if reverse else 2*positive
                n = 4-m
                const = (r+2*n)*unit
                expected = const-m*(2*np.log1p(-zz*Q)+np.log1p(-(fwd*t)**2))
                expected -= n*(2*np.log1p(-zz*(1-Q))+np.log1p(-(rev*t)**2))
                near(val, expected, "integer contribution and both orientations", 1e-18)
                gain = m*fwd**2+n*rev**2
                predicted = 2*t*(m*fwd**2/(1-(fwd*t)**2)+n*rev**2/(1-(rev*t)**2))
                near(slope/gain, predicted/gain, "true gain after paired cancellation",
                     3e-5 if zz == z else 2e-11)
    print("both paired gains at z =", zz, "for 0, 1, 2 direct axes per name")


def test_hidden_angles():
    eye = np.eye(4)
    H = block(eye, 0*eye)
    P = np.kron(np.eye(2), np.diag([1., 0.]))
    port = block(P, eye-P)
    q = np.array([.33, .33, .54, .54])
    C, _ = centre(q, np.zeros(4))
    zz = .29
    def cost(t):
        R = np.kron(np.eye(2), rot(2, 0, 1, t))
        E = block(R@P@R.T, np.zeros_like(P))
        path = [H, E, port, C, port, H]
        check(bool(verify_decoder(path, 3)), "commuting hidden split")
        near(golden_test(path, 3, 1-q), 0, "same passive operation on both names")
        return price([*path, 0*H], zz)
    for t in (0., .3, np.pi/2):
        step = 1e-5
        observed = (cost(t+step)-cost(t-step))/(2*step)
        expected = 2*zz*np.sin(2*t)/(1-zz*np.sin(t)**2)
        near(observed, expected, "independent hidden angle gradient", 2e-10)


def test_orientation_obstruction():
    eye = np.eye(4)
    H = block(eye, 0*eye)
    k = 4*c*p**9
    dq = k*np.array([1., 1., -1., -1.])
    C, dC = centre(np.full(4, Q), dq)
    good = np.diag([1., 0., 1., 0.])
    bad = np.diag([1., 1., 0., 0.])
    twisted = block(good[:2, :2], good[2:, 2:][::-1, ::-1])
    vals, slopes, gaps = [], [], []
    for D in (good, bad, twisted):
        P = block(D, eye-D)
        path = [H, P, C, P, H]
        check(bool(verify_decoder(path, 2)), "blind equality alone")
        gaps.append(golden_test(path, 2, np.full(4, 1-Q)))
        value, slope = full_price(path, 2, dC, z)
        vals.append(value)
        slopes.append(slope/(z*k))
    near(vals, vals[0], "same ranks and same central price", 1e-18)
    near(slopes, [0., 4/(1-z*Q)+4/(1-z*(1-Q)), 0.], "unbalanced orientations")
    check(gaps[0] < 1e-20 and min(gaps[1:]) > .01, "coherence is stronger than equal ranks")
    print("same price, slopes/(zk)", np.round(slopes, 8), "golden gaps", np.round(gaps, 8))


def test_end_channels():
    # r=2, with one extra principal eigenvalue 0 and 1 on H-perp.
    H = np.diag([1., 1., 0., 0., 0., 0.])
    I = np.eye(6)
    K = I-H
    C0, _ = centre(np.array([.38, .56]), np.zeros(2))
    C = block(C0, np.diag([1., 0.]))
    def ideal(bits):
        op = I
        for bit, side in zip(bits, (H, C, H)):
            op = (side if bit else I-side)@op
        return op
    def cells(path):
        actual = {}
        for bits, w in histories(path):
            label = bits[0], bits[3], bits[-1]
            actual[label] = actual.get(label, 0.)+np.outer(w.ravel(), w.ravel())
        return {bits: np.linalg.norm(g-np.outer(ideal(bits), ideal(bits))) < 1e-10
                for bits, g in actual.items()}
    sides = [H, K, I, 0*I]
    side_trials = [np.diag(a) for a in product((0., 1.), repeat=6)]
    side_trials.append(proj(rot(6, 2, 5, .47)[:, (2, 3)]))
    labels = ((1, 1, 1), (0, 1, 0), (0, 0, 0))
    for D, rev in product(side_trials, (False, True)):
        path = [H, D, H, C, K, H, H]
        if rev:
            path = path[::-1]
        ok = cells(path)
        discrete = any(np.linalg.norm(side-D) < 1e-10 for side in sides)
        check(all(ok[b] for b in labels) == discrete == all(ok.values()),
              "three channel criterion")
    paying = [H, H, H, C, H, H, H]
    idle = [H, H, I, C, I, H, H]
    for path in (paying, idle):
        check(all(cells(path).values()), "same eight maps")
        for bits, op in histories(path):
            if np.linalg.norm(op) > 1e-10:
                check(bits[1] ^ bits[-2] == bits[0] ^ bits[-1], "delayed equality")
    check(verify_decoder(paying, 3) and not verify_decoder(idle, 3),
          "same delayed equality does not imply local comparison")
    # Stopped histories on a physical order-6 rotation of the basis.
    M = np.roll(I, 1, axis=0)
    rho, total = H.copy(), 0*I
    for _ in range(6-2+1):
        total += rho
        rho = sum((K@M@w)@rho@(K@M@w).T for _, w in histories(paying))
    check(np.linalg.matrix_rank(total) == 6, "full support on stopped words")
    # Without cyclicity the unseen complement really can stay dark.
    rho, total = H.copy(), 0*I
    for _ in range(6-2+1):
        total += rho
        rho = sum((K@w)@rho@(K@w).T for _, w in histories(paying))
    check(np.linalg.matrix_rank(total) == 4, "dark complement")
    print("three and eight channels, stopped support 6 / 4, delayed control")


def test_address_roles():
    # Exact exterior lifts of integer-scaled rational boosts.
    from itertools import combinations, permutations
    def minor(A, rows, cols):
        val = 0
        for perm in permutations(cols):
            inv = sum(y > x for k, x in enumerate(perm) for y in perm[:k])
            term = (-1)**inv
            for i, j in zip(rows, perm):
                term *= A[i][j]
            val += term
        return val
    def addr(mask):
        return [i for i in range(4) if mask & (1 << i)]
    valid = set(range(16))
    for j in (1, 2, 3):
        U = [[4*int(i == k) for k in range(4)] for i in range(4)]
        U[0][0] = U[j][j] = 5
        U[0][j] = U[j][0] = 3
        for mask in range(16):
            rows = addr(mask)
            fixed = all(minor(U, rows, cols) == 4**len(rows)*int(list(cols) == rows)
                        for cols in combinations(range(4), len(rows)))
            check(fixed == (int(bool(mask & 1)) == int(bool(mask & (1 << j)))),
                  "one boost tests one role pair")
            if not fixed:
                valid.discard(mask)
        if j == 2:
            check(len(valid) == 4, "disconnected roles")
    check(valid == {0, 15}, "only two occupation labels")
    words = set()
    for a, sign, i, j in product(valid, (-1, 1), range(1, 5), range(1, 5)):
        if i != j:
            x, y = sign*i, sign*j
            word = (x, y, -x, -y)
            check(tuple(-v for v in reversed(word)) == (y, x, -y, -x),
                  "two relative paths are mutual inverses")
            words.add((a, i, j, word))
    check(len(words) == 48, "distinct labelled probes")
    print("exterior scalar addresses", sorted(valid), "labelled probes", len(words))


def test_paid_records():
    # Order: old, left neighbour, central, right neighbour, returned.
    # Both outcomes are actually written. Bit 5 maintains the parity.
    H = np.diag([1., 0.])
    I, reg = np.eye(2), np.eye(64)
    big = np.eye(128)
    up = np.kron(reg, G)
    C = G.T@H@G
    for p0, p1 in product((H, I-H), repeat=2):
        mem = np.kron(reg[:, [0]], I)
        total = big
        loss = 0.
        cut = np.kron(reg, H)
        def advance(U, after, blank=False):
            nonlocal mem, total, loss, cut
            out = mul(U, cut)
            leak = out-mul(after, out)
            if blank:
                near(leak, 0, "holding a question costs no leakage")
            else:
                loss -= np.log1p(-z*np.linalg.eigvalsh(mul(leak.T, leak))).sum()
            total = mul(U, total)
            mem = mul(U, mem)
            cut = after
        def put(bit, E, moving):
            old = cut
            T = np.kron(reg, E)
            X = reg[:, np.arange(64) ^ (1 << bit) ^ 32]
            flip = np.kron(X, E) + np.kron(reg, I-E)
            if moving:
                advance(up.T, T, True)
            advance(flip, T, True)
            if moving:
                advance(up, old, True)
        put(0, H, False)
        advance(up, np.kron(reg, G@p0@G.T))
        put(1, p0, True)
        advance(big, np.kron(reg, H))
        put(2, H, False)
        advance(big, np.kron(reg, G@p1@G.T))
        put(3, p1, True)
        advance(up.T, np.kron(reg, H))
        put(4, H, False)
        advance(big, 0*big)
        path = [H, p0, C, p1, H]
        for bits, w in histories(path):
            idx = sum(x << j for j, x in enumerate(bits)) + 32*(sum(bits) % 2)
            near(mem[2*idx:2*idx+2], w, "five registers and parity")
        near(mul(total.T, total), big, "complete inverse on the archive")
        near(loss, 64*price([*path, 0*H], z), "full payment for all 64 inputs", 3e-18)
    print("five answers plus parity: all 64 paid, four orientations")


if __name__ == "__main__":
    test_paid_records()
    test_address_roles()
    test_end_channels()
    test_readers()
    test_price(z, 4*c*p**9)
    test_price(.37, .13)
    test_hidden_angles()
    test_orientation_obstruction()
