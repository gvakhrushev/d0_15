"""Unit check for the single plaquette reconstruction, both senses at all four edges.
The derivative is computed by the resolvent identity for a one-sided difference, not
by subtracting rounded floating-point matrices.  A bounded threshold perturbation
is added afterwards.  No use of the answer for the inferred variables.
"""

import numpy as np
from numpy.linalg import inv, norm, det, lstsq


E = np.eye(4)
eta = np.diag([1.0, -1.0, -1.0, -1.0])
seed = np.random.default_rng(50728)


def rnd(*size):
    return seed.normal(size=size)


def skew(X):
    return (X - X.T) @ eta


def boost(j):
    return skew(np.outer(E[0], E[j]))


def cay(K):
    return 2 * inv(E - K / 2) - E


def least(rows, targets):
    return lstsq(np.column_stack(rows).T, np.concatenate(targets), rcond=None)[0]


def read_rotation(items):
    j, k = items.keys()
    index = 6 - j - k
    B = {b: H @ eta for b, H in items.items()}
    A = np.eye(4)
    A[index] = least([B[j], B[k], E[index : index + 1].T], [np.zeros(8), np.ones(1)])
    for m in [j, k]:
        A[m] = least(
            [B[j + k - m], E[m : m + 1].T, E[index : index + 1].T],
            [np.zeros(4), np.array([1.0, -A[index, m]])],
        )
    A[0, 1:] = A[1:, 0]
    return 2 * inv(A) - E


def issue(h, p, fr, omega, beta, starts, amp, ys):
    # vertices [0,+i,+i+j,+j,0] in a single square. Pointwise scale jumps allowed.
    dx = np.diff(p, axis=0)
    e = [a * C @ (E + h * D) for a, C, D in zip(amp, fr, starts)]
    ell = [(1 + h * b) / a for b, a in zip(beta, amp)]
    R = [fr[index] @ cay(h * omega[index]) @ inv(fr[(index + 1) % 4]) for index in range(4)]
    # Baseline readout at each of the four nodes. Cyclic order is just a way to
    # generate independent O(h) starting approximations at the other vertices.
    out = []
    for j in range(4):
        P = E.copy()
        S = np.zeros(4)
        for k in range(4):
            index = (j + k) % 4
            b = (index + 1) % 4
            S += (
                P
                @ ((ell[index] * e[index] + R[index] @ (ell[b] * e[b])) @ dx[index])
                * (h / (2 * ell[j]))
            )
            P = P @ R[index]
        V = (P @ eta) @ inv(e[j]).T + np.outer(S, ys[j])
        out.append(V)
    # One side in the positive numerator, sign compensated for a reversed edge.
    derivatives = []
    P = E.copy()
    S = np.zeros(4)
    for index, r in enumerate(R):
        block = {}
        K = 2 * (E - 2 * inv(E + r))
        b = (index + 1) % 4
        for j in (1, 2, 3):
            Lp = inv(E - (K + h**6 * sum(dx[index]) * boost(j)) / 2)
            dr = Lp @ boost(j) @ ((E + r) / 2)
            # Independent evaluation: perturb just this side, explicitly transport
            # every remaining displacement along the differentiated prefix.
            Q = P @ dr
            dS = Q @ (e[b] @ dx[index]) * ell[b] * h / (2 * ell[0])
            for m in range(index + 1, 4):
                d = (m + 1) % 4
                dS += Q @ ((ell[m] * e[m] + R[m] @ (ell[d] * e[d])) @ dx[m]) * (h / (2 * ell[0]))
                Q = Q @ R[m]
            block[j] = Q @ eta @ inv(e[0]).T + np.outer(dS, ys[0]) + rnd(4, 4) * h**6.5
        derivatives.append(block)
        S += (
            P
            @ ((ell[index] * e[index] + R[index] @ (ell[b] * e[b])) @ dx[index])
            * (h / (2 * ell[0]))
        )
        P = P @ R[index]
    return [V + rnd(4, 4) * h**12.5 for V in out], derivatives, e, R


def infer(h, p, vs, derivatives, known_e=None, adaptive=True):
    dx = np.diff(p, axis=0)
    V = vs[0]
    e0 = [inv(eta @ Vn).T for Vn in vs]
    v = e0[0] @ dx[0]
    if adaptive:
        # A rational bisection would also work.
        a = (det(e0[1]) / det(e0[0])) ** 0.25
        R0 = a * e0[0] @ inv(e0[1])
        z = ((E + R0) / 2).T @ eta @ v
        jj = tuple(1 + np.argsort(abs(z[1:]))[-2:])
    else:
        jj = (1, 2, 3)
    vals = {j: eta @ derivatives[0][j] @ inv(V) for j in jj}
    C = max(vals.values(), key=lambda c: norm(c @ v))
    w = C @ v
    S = (C + C.T) / 2
    q = 2 * w @ S / (w @ w) - (w @ S @ w) / (w @ w) ** 2 * w
    y = -2 * q @ V / h
    P = E.copy()
    Rs = []
    for index in range(4 if known_e is None else 3):
        t = e0[0] @ p[index] + P @ e0[index] @ dx[index] / 2
        J = inv(V - h * np.outer(t, y))
        keys = jj[:2] if index == 0 else (1, 2)
        H = {j: inv(P) @ derivatives[index][j] @ J @ P for j in keys}
        r = read_rotation(H)
        Rs.append(r)
        P = P @ r
    if known_e is None:
        e = inv(eta @ inv(P) @ V).T
    else:
        e = known_e
        Rs.append(inv(P) @ V @ e.T @ eta)
    return e, Rs, y, len(jj) + 1 + 2 * (2 if known_e is not None else 3)


def check():
    for i, j in ((0, 1), (2, 3), (3, 2)):
        p = np.stack([np.zeros(4), E[i], E[i] + E[j], E[j], np.zeros(4)])
        fr = [cay(skew(rnd(4, 4)) * 0.07) if i != 3 else E for _ in range(4)]
        amp = [1.04, 0.78, 0.89, 1.17]
        omega = [[0.2 * skew(rnd(4, 4)) for _ in fr] for _ in range(2)]
        beta = rnd(2, 4) * 0.3
        starts = 0.1 * rnd(4, 4, 4)
        ys = 0.1 * rnd(2, 4, 4)
        for adaptive in (False, True):
            errs = []
            for n in [6, 8, 10, 12]:
                h = 2.0**-n
                yerr = rerr = eerr = 0.0
                known = None
                count = 0
                for a in range(2):
                    vs, derivs, e, R = issue(h, p, fr, omega[a], beta[a], starts, amp, ys[a])
                    known, Rs, y, k = infer(h, p, vs, derivs, known, adaptive)
                    count += k
                    eerr = max(eerr, norm(known - e[0]))
                    rerr = max(rerr, max(norm(A - B) for A, B in zip(Rs, R)))
                    yerr = max(yerr, norm(y - ys[a][0]))
                assert count == (16 if adaptive else 18)
                errs.append((eerr / h**2, rerr / h**2, yerr / h))
            print(
                "axes",
                i,
                j,
                "readings",
                count,
                "max(e/h², R/h², Y/h)",
                np.round(np.max(errs, axis=0), 5),
            )
            assert np.max(errs) < 100
            assert np.all(np.array(errs[-1]) < 2 * np.array(errs[0]))


def actual():
    from functools import lru_cache
    from math import isqrt
    import sympy as s
    from check_record import add, generators, zero, original, issued
    from check_negative_raw import setup

    flag = original.late_marker_table()
    sig = s.diag(1, -1, -1, -1)

    def fl(M):
        return np.array(M, dtype=float).reshape(4, 4)

    for n in (64, 256, 1024):
        m = n**6
        h = 1 / n
        scale = n**12 * isqrt(n)
        peak = np.zeros(3)
        cnt = 0
        readout = 0
        for start in (0, 1, 2):
            get = setup(n, start)
            assert not any(issued(n, flag, get)[3])
            for phase in (0, 1):

                def path(x, phase=phase):
                    i = (phase + sum(x) // 2) % 2 * 2
                    return ((i, 1), (i + 1, 1), (i, -1), (i + 1, -1))

                @lru_cache(None)
                def frm(x, get=get):
                    return s.Matrix(4, 4, list(get(x)[:16])) / m

                @lru_cache(None)
                def deliver(x, a, special=-1, column=1, get=get, path=path, frm=frm):
                    P = s.eye(4)
                    y = s.zeros(4, 1)
                    point = x
                    rotations = []
                    for count, (i, t) in enumerate(path(x)):
                        target = add(point, i, 2 * t)
                        base = 16 + 24 * a + 6 * i
                        rec = get(add(point, i, t))
                        D = sum(
                            (rec[base + j] * gen for j, gen in enumerate(generators)), s.zeros(4)
                        )
                        if count == special:
                            D -= generators[column - 1]
                        R = (2 * m * s.eye(4) - t * D).inv() * (2 * m * s.eye(4) + t * D)
                        rotations.append(fl(R))
                        y += (
                            t
                            * P
                            * (
                                get(point)[64 + a] * frm(point)[:, i]
                                + get(target)[64 + a] * R * frm(target)[:, i]
                            )
                            / (2 * n * get(x)[64 + a])
                        )
                        P = P * R
                        point = target
                    assert point == x
                    z = s.Matrix(get(x)[66 + 4 * a : 70 + 4 * a]) / m
                    V = (P * sig + y * z.T) * frm(x).inv().T
                    raw = V.applyfunc(lambda u: s.floor(scale * u + s.Rational(1, 2)))
                    assert max(map(abs, raw)) < 8 * scale
                    return raw, rotations

                p = [zero]
                for i, t in path(zero):
                    p.append(add(p[-1], i, 2 * t))
                coords = np.array(p, dtype=float) / 2
                assert np.all(np.linalg.norm(np.diff(coords, axis=0), axis=1) == 1)
                known = None
                for a in (0, 1):
                    baseV, rot = deliver(zero, a)
                    vs = [fl(deliver(pt, a)[0] / scale) for pt in p[:-1]]
                    # The adaptive choice uses only the unperturbed words at the two nodes.
                    appr = [inv(eta @ z).T for z in vs]
                    z = (
                        ((E + (det(appr[1]) / det(appr[0])) ** 0.25 * appr[0] @ inv(appr[1])) / 2).T
                        @ eta
                        @ appr[0]
                        @ coords[1]
                    )
                    dirs = tuple(1 + np.argsort(abs(z[1:]))[-2:])
                    ds = []
                    readout += 1
                    for idx in range(4 - a):
                        block = {}
                        for j in dirs if idx == 0 else (1, 2):
                            # R for the reversed word is formed with the opposite generator.
                            pert = deliver(zero, a, idx, int(j))[0]
                            block[j] = fl((pert - baseV) * m * path(zero)[idx][1] / scale)
                            readout += 1
                        ds.append(block)
                    known, calc, b, how_many = infer(h, coords, vs, ds, known, True)
                    cnt += how_many
                    orig = fl(frm(zero))
                    z = np.array(get(zero)[66 + 4 * a : 70 + 4 * a], float) / m
                    peak = np.maximum(
                        peak,
                        [
                            norm(orig - known) / h**2,
                            max(norm(x - y) for x, y in zip(rot, calc)) / h**2,
                            norm(b - inv(orig) @ z) / h,
                        ],
                    )
        assert cnt == readout == 96
        assert max(peak) < 3
        print(
            "n",
            n,
            "both parities, three phases: 16 selected matrices per site. Scaled errors",
            *[f"{x:.4f}" for x in peak],
        )


if __name__ == "__main__":
    check()
    actual()
