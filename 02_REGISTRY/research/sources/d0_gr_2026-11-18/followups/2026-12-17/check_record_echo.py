"""One golden probe on a closed question. Exact formulas, numerical tests.

The probe never resolves which interior position changed. Compare summing
amplitudes, partial recording and full Lueders recording on the same cuts.
"""
from itertools import product
from math import atan2, pi, remainder

import numpy as np

from check_local_contrast import G, p
from check_m1_return import check, near, price, proj, rot, z
from check_record_parity import histories


def norm2(x):
    return np.vdot(x, x).real


def tint(n):
    # The primary word is G**m. Only its small residue matters in the proof.
    angle = atan2(G[1, 0], G[0, 0])
    m = 2
    while True:
        t = remainder(m*angle, 2*pi)
        if 1/(8*n) < 2*t < 1/(2*n):
            return m, t
        m += 2


def grouped(path, centre, tau, keep, omit=()):
    """Retained words are orthogonal. Forgotten amplitudes sum within a word."""
    shadow, mass, lone = {}, [0., 0.], [0., 0.]
    d = len(path[0])
    for bits, op in histories(path):
        a, e, c = bits[0], bits[-1], bits[centre]
        if a != e:
            continue
        k = sum(bits[i] != a for i in range(1, len(path)-1)
                if i != centre and i not in omit)
        key = (a, c, *(bits[i] for i in keep))
        shadow[key] = shadow.get(key, np.zeros((d, d))) + np.sin((1-2*a)*2*tau*k)*op
        lone[a] += float(k > 0)*norm2(op)
    for key, op in shadow.items():
        mass[key[0]] += norm2(op)
    return np.array(mass), np.array(lone)


def bound(path, centre, tau):
    """Flag-transfer amplitude obtained without expanding the histories."""
    H = path[0]
    cuts = [x for i, x in enumerate(path[1:-1], 1) if i != centre]
    I = np.eye(len(H))
    n, d, r, s = len(cuts), len(H), np.trace(H), 2*tau
    check(0 < s <= 1/(2*n), "small residue")
    gap = sum(norm2(x-H) for x in cuts)
    measured = []
    for a, A in enumerate((I-H, H)):
        sign = 1-2*a
        U = A.astype(complex)
        D = np.zeros_like(H)
        for x in cuts:
            Q = x if a == 0 else I-x
            U = U + np.expm1(1j*sign*s)*Q@U
            D += A@Q@A
        V = sign*(A@U).imag
        measured.append(V)
        lower = (V+V.T)/2 - (s/2)*D
        check(np.linalg.eigvalsh(lower).min() >= -2e-12, "positive angular lower bound")
    # Direct coherent sum over histories, including the central alternatives.
    for a, V in enumerate(measured):
        raw = np.zeros_like(H)
        for word, op in histories(path):
            if word[0] == a and word[-1] == a:
                k = sum(bit != a for i, bit in enumerate(word[1:-1], 1) if i != centre)
                raw += np.sin(s*k)*op
        near(raw, V, "linear sum after forgetting the central bit")
    sector = all(norm2(H@x-x@H) < 1e-22 for x in cuts)
    pay = price([*path, 0*H], z)
    target = price([H, path[centre], H, 0*H], z)
    error = (5*gap+2*np.sqrt(2*r*gap))*z/(1-z)
    check(abs(pay-target) <= error+2e-16, "full price error")
    levels = [i for i in range(1, len(path)-1) if i != centre]
    for keep in ([], levels[1::2], levels):
        mass, bad = grouped(path, centre, tau, keep)
        q = 2**len(keep)
        for a in range(2):
            check(norm2(measured[a]) <= 2*q*mass[a]+1e-14, "Cauchy on recorded cells")
        check(gap <= 2*np.sqrt(2*d*q*mass.sum())/s+2e-10, "all ranks")
        if 8*q*mass.sum() < s*s:
            check(all(abs(np.trace(x)-r) < 1e-10 for x in cuts), "rank forced")
            check(gap <= 4*np.sqrt(2*q*r*mass[1])/s+2e-10, "only old width")
        if sector and gap > 1e-10:
            check(4*q*mass.sum() >= s*s-1e-12, "commuting discrete threshold")
        if len(keep) == n:
            if sector:
                check(8*mass.sum() >= s*s*gap-1e-12, "threshold independent of words")
            check(np.all(np.sin(s)**2*bad <= mass+2e-14), "classical histories")
        check((gap < 1e-22) == (mass.sum() < 1e-22), "equality exactly on old cuts")
    return gap


def trials():
    rng = np.random.default_rng(640317)
    checked = 0
    for d, r, n in ((2, 1, 2), (4, 2, 3), (6, 2, 4), (8, 3, 6)):
        H = np.diag([1.]*r+[0.]*(d-r))
        def sample(rank):
            frame = np.linalg.qr(rng.normal(size=(d, d)))[0]
            return proj(frame[:, :rank])
        m, tau = tint(n)
        near(np.linalg.matrix_power(G, m), rot(2, 0, 1, tau).T, "literal golden power")
        cases = [[H]*n, [np.eye(d)-H]*n, [H]*n]
        cases[2][n//2] = np.eye(d)
        for t in (.0001, .01, .2, 1.):
            cases.append([proj(rot(d, 0, r, t*(-1)**i)[:, :r]) for i in range(n)])
        # Noncommuting neighbours can each preserve the old decomposition.
        for j in range(4):
            row = []
            for _ in range(n):
                U = np.zeros((d, d))
                for a, b in ((0, r), (r, d)):
                    local = np.linalg.qr(rng.normal(size=(b-a, b-a)))[0]
                    U[a:b, a:b] = proj(local[:, :int(rng.integers(b-a+1))])
                row.append(U)
            cases.append(row)
        for j in range(12):
            cases.append([sample(r if j % 2 else int(rng.integers(d+1))) for _ in range(n)])
        for i, cuts in enumerate(cases):
            k = 1+n//2
            C = sample((r, 0, d, d-r)[i % 4])
            bound([H, *cuts[:k-1], C, *cuts[k-1:], H], k, tau)
            checked += 1
        print("d,r,n,m,2tau:", d, r, n, m, round(2*tau, 8))
    print("arbitrary ranks, partial and full registrations:", checked, "paths")


def controls():
    H, I = np.diag([1., 0.]), np.eye(2)
    C = G.T@H@G
    _, t = tint(2)
    path = [H, I, C, H, H]
    allmass = grouped(path, 2, t, [1, 3])[0]
    check(allmass[0] > 1e-4 and allmass[1] == 0, "double rejection essential")
    check(sum(grouped(path, 2, t, [1, 3], (1,))[0]) == 0, "missed position")
    path = [H, I-H, C, I-H, H]
    check(sum(grouped(path, 2, t, [1, 3])[0]) > .001, "reversed orientation")
    check(sum(grouped(path, 2, pi/4, [1, 3])[0]) < 1e-25, "even mistakes cancel")
    _, t = tint(4)
    path = [H, H, I, C, I, H, H]
    check(sum(grouped(path, 3, t, [1, 2, 4, 5])[0]) > .001, "delayed witness")
    # First-order cancellation in a coherent test. The ratio is bounded as u -> 0.
    values = []
    for u in (.08, .04, .02, .01):
        left = proj(rot(2, 0, 1, u)[:, :1])
        right = proj(rot(2, 0, 1, -u)[:, :1])
        path = [H, left, right, H, H]
        gap = norm2(left-H)+norm2(right-H)
        mass = grouped(path, 3, t, [])[0].sum()
        values.append(mass/gap**2)
    check(min(values) > 1e-8 and max(values) < 1.1*min(values), "quartic probability")
    print("reject-only witness", allmass, "coherent mass / squared gap", np.round(values, 9))


if __name__ == "__main__":
    trials()
    controls()
