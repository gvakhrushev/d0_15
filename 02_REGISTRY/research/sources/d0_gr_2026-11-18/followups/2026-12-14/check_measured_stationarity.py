"""Measured LC1 graph, RC3, first return IF148–149 and joint rows JC9–10.

Use the short L=3 measured clock to check the two reduced trace equations.
This does not test the longer A67 layout, EK3 or exact physical stationarity.
"""
from itertools import combinations, product
from math import log, sqrt

import numpy as np

from check_common_reader import G, close, mul, need, p, proj, tensor, v, z


w = G[:, 1]
b = tensor(v, v, v)                    # WORK, head, tail
P = tensor(np.eye(4), proj(w))         # last birth defect
Qframe = tensor(np.eye(2), w[:, None], v[:, None])
Q = Qframe @ Qframe.T                  # penultimate birth defect
I = np.eye(8)
# The direct tail is unread. Keep the entire 11 sector in the clock.
split = I[[0, 1, 4, 5, 2, 6, 3, 7]]
sectors = (slice(0, 4), slice(4, 6), slice(6, 8))


def mm(left, *rest):
    for right in rest:
        left = mul(left, right)
    return left


def graph():
    """Three births, one square slot, measured router and leaf closure."""
    sizes = (1, 2, 4, 8, 8, 8)
    slots = np.split(np.eye(sum(sizes)), np.cumsum(sizes)[:-1], axis=1)
    births = [np.kron(np.eye(n), v[:, None]) for n in sizes[:3]]
    passive = [*births, I, split]
    shift = sum(mm(slots[i+1], E, slots[i].T) for i, E in enumerate(passive[:-1]))
    # Return each passive defect to its stage of birth, including the root.
    R = slots[-1]*0.
    back = I
    for i in reversed(range(len(passive))):
        E = passive[i]
        R += mm(slots[i+1], np.eye(len(E))-mm(E, E.T), back)
        back = mm(E.T, back)
    R += mm(slots[0], back)
    close(back[0], split @ b, "RC1 passive root")
    prefix = [slots[0][:, 0]]
    for E, slot, last in zip(passive[:-1], slots[:-2], slots[1:-1]):
        prefix.append(mm(last, E, slot.T, prefix[-1]))
    return shift + mm(R, slots[-1].T), slots[-2], slots[-1], prefix


base, pre, leaf, reached = graph()


def rows(U, dU):
    """Differentiate the actual shift and the marked, moving occupied cut."""
    T = base + mm(leaf, split, U, pre.T)
    dT = mm(leaf, split, dU, pre.T)
    close(mm(T.T, T), np.eye(len(T)), "RC1 all columns")
    close(mm(T.T, dT) + mm(dT.T, T), 0., "RC1 tangent")
    T2 = mm(T, T)
    close([np.trace(T), np.trace(T2)], 0., "no earlier return")
    close(np.trace(mm(T2, T))/3, np.trace(P @ U), "first return")
    slope = np.trace(mm(T2, dT))
    close(slope, np.trace(P @ dU), "first return derivative")

    x, dx = split @ U @ b, split @ dU @ b
    close([x[6:], dx[6:]], 0., "LC1 invalid effect and tangent")
    V, dV = list(reached), [np.zeros_like(t) for t in reached]
    for s in sectors[:2]:
        norm = np.linalg.norm(x[s])
        u = x[s]/norm
        V.append(leaf[:, s] @ u)
        dV.append(leaf[:, s] @ (dx[s]-u*(u @ dx[s]))/norm)
    V, dV = np.column_stack(V), np.column_stack(dV)
    # Nontrivial determinant of I-z P_cut T* (I-P_cut) T P_cut.
    out = mm(T, V)
    leak = out - mm(V, mm(V.T, out))
    dout = mm(dT, V) + mm(T, dV)
    dleak = dout - mm(dV, mm(V.T, out)) - mm(V, mm(dV.T, out) + mm(V.T, dout))
    D = np.eye(V.shape[1])-z*mm(leak.T, leak)
    dD = -z*(mm(dleak.T, leak) + mm(leak.T, dleak))
    J = -log(np.linalg.det(D))
    dJ = -np.trace(np.linalg.solve(D, dD))
    h = sum(((split @ b)[s] @ x[s])**2/(x[s] @ x[s]) for s in sectors[:2])
    close(J, -log(1-z)-log(1-z+z*h), "RC3 normalized image projections")
    return slope, J, dJ


def complement(frame):
    return np.linalg.svd(frame.T, full_matrices=True)[2][frame.shape[1]:].T


def completion(Y, sigma, fix_q=False):
    """Signed singular direction, with all remaining columns supplied."""
    E = np.kron(np.eye(4), w[:, None])
    F = (I-proj(Y)) @ E
    x = E.T @ Y
    s = sqrt(1-x @ x)
    W = F @ (np.eye(4)+(sigma/s-1)*proj(x)/(x @ x))
    src, dst = np.column_stack((b, E)), np.column_stack((Y, W))
    if fix_q:
        src = np.column_stack((src, Qframe))
        dst = np.column_stack((dst, Qframe))
    free = complement(src)
    U = dst @ src.T + complement(dst) @ free.T
    if np.linalg.det(U) < 0:
        U = U @ (I-2*proj(free[:, 0]))
    close(U @ b, Y, "true column")
    close(U @ E, W, "complete IF147 frame")
    close(np.linalg.det(U), 1., "orientation")
    return U


def planes(frame):
    for a, b1 in combinations(frame.T, 2):
        yield np.outer(b1, a)-np.outer(a, b1)


def check(q, a, sigma, rotation):
    e0, e1 = np.eye(2)
    # For the interior control the orthogonal WORK factor keeps j0 dark.
    work = w if a == p*p else v
    tail = sqrt(1-a)*v + sqrt(a)*w
    u0, u1 = tensor(work, e0, tail), tensor(v, e1, e0)
    close((b @ u0)**2/p, float(a == 0), "fixed j0 projection")
    close((b @ u1)**2/p**3, 1., "fixed j1 projection")
    Y = sqrt(1-q)*u0 + sqrt(q)*u1
    dY = -u0/(2*sqrt(1-q)) + u1/(2*sqrt(q))
    U = completion(Y, sigma)
    dU = (np.outer(dY, Y)-np.outer(Y, dY)) @ U
    A = Y @ P @ Y
    close(A, (1-q)*a + p*p*q, "IF146 last defect")
    s = sqrt(1-A)
    slope, J, dJ = rows(U, dU)
    close(J, -log(1-z)-log(1-z+z*(p*(a == 0)+p**3)), "LC2 passive weights")
    close(dJ/z, 0., "RC3 radial flatness")
    close(slope, -sigma*(p*p-a)/(2*s), "IF149 radial derivative")
    # Any fixed sector basis preserves radial flatness even away from
    # stationary images. The value of J itself need not be invariant.
    _, turned, dturned = rows(rotation @ U, rotation @ dU)
    close(dturned/z, 0., "RC3 radial flatness after sector rotations")
    need(abs((turned-J)/z) > 1.e-7, "sector rotation changes the value")
    for X in planes(complement(b[:, None])):
        heat, _, feedback = rows(U, U @ X)
        close([heat, feedback/z], 0., "all fixed-column completion rows")
    for sector in sectors:
        for X in planes(split[sector].T):
            heat, _, feedback = rows(U, X @ U)
            close(feedback/z, 0., "RC3 stationary sector row")
            close(heat, -sigma*((X @ Y) @ P @ Y)/s, "IF148 sector row")
            if a in (0., 1.):
                close(heat, 0., "stationary endpoint")
    if a in (0., 1.):
        need(abs(slope) >= p*p/2, "IF149 gain")
    else:
        close(slope, 0., "interior radial cancellation")
        X = tensor(np.eye(2), proj(e0), np.array([[0., -1.], [1., 0.]]))
        heat, _, feedback = rows(U, X @ U)
        close(heat, -sigma*(1-q)*sqrt(a*(1-a))/s, "interior tail rotation")
        close(feedback/z, 0., "interior feedback still flat")
        need(abs(heat) > .1, "radial cancellation fails internal stationarity")


def sector_rotation(rng):
    rotation = np.zeros_like(I)
    for s in sectors:
        n = len(split[s])
        Q = np.linalg.qr(rng.normal(size=(n, n)))[0]
        Q[:, 0] *= np.sign(np.linalg.det(Q))
        rotation += split[s].T @ Q @ split[s]
    return rotation


def joint_rows(q, a, sigma):
    """JC9–10. Align WORK components to attain the lower bound in JC10."""
    e0, e1 = np.eye(2)
    u0 = tensor(v, e0, sqrt(1-a)*v+sqrt(a)*w)
    Y = sqrt(1-q)*u0 + sqrt(q)*tensor(v, e1, e0)
    A, B = Y @ P @ Y, np.linalg.norm(Q @ Y)**2
    close(A, (1-q)*a+p*p*q, "JC9 first projection")
    close(B, p*p*(sqrt((1-q)*(1-a))-sqrt(q))**2, "JC10 aligned bound")
    close(np.linalg.norm(P @ (I-proj(Y)) @ Q), sqrt(A*B), "JC9 obstruction")
    zero = B < 1.e-24
    U = completion(Y, sigma, fix_q=zero)
    if zero:
        # QY=0 allows a completion fixing Q pointwise, also at q=1/2.
        close(U @ Q, Q, "JC9 second stationary completion")
    close(U.T @ U, I, "JC9 full completion")
    close(U @ b, Y, "JC9 column")
    T = base + mm(leaf, split, U, pre.T)
    T2 = mm(T, T)
    T3 = mm(T2, T)

    def traces(dU):
        dT = mm(leaf, split, dU, pre.T)
        pair = [np.trace(mm(T2, dT)), np.trace(mm(T3, dT))]
        close(pair, [np.trace(P @ dU), np.trace(Q @ dU)], "JC9 two clock rows")
        return np.array(pair)

    fixed = np.array([traces(U @ X) for X in planes(complement(b[:, None]))])
    sector = np.array([traces(X @ U) for s in sectors for X in planes(split[s].T)])
    close(fixed[:, 0], 0., "JC9 stationary first completion")
    if a == 0. or a == 1.:
        close(sector[:, 0], 0., "JC9 first sector row")
    if not zero:
        # Direct P/Q mixing fixes the true input. The second row must move.
        x, y = P @ Y/sqrt(A), Q @ Y/sqrt(B)
        X = np.outer(x, y)-np.outer(y, x)
        close(X @ b, 0., "JC9 unchanged input")
        close(traces(U @ X), [0., -sigma*sqrt(A*B/(1-A))], "JC9 mixing witness")
        need(np.linalg.norm(fixed[:, 1]) > 1.e-5, "JC9 second row fails")
    elif q < .5:
        # Forcing B=0 on the open interval makes a strictly interior.
        close(fixed, 0., "JC9 both completions stationary")
        need(np.linalg.norm(sector[:, 0]) > 1.e-5, "JC10 first sector row fails")
    else:
        close([q, a], [.5, 0.], "JC10 exceptional alignment")
        close(fixed, 0., "JC10 both completion rows stationary")
        close(sector, 0., "JC10 both sector rows stationary")


def main():
    close(z, 2.**-20, "JC2 actual tick", 0.)
    rng = np.random.default_rng(334)
    for q, a, sigma in product((p*p, .417, .451, .5), (0., 1., p*p), (-1, 1)):
        check(q, a, sigma, sector_rotation(rng))
    for q, sigma in product((p*p+p**3*.064, .417, p*p+p**3*.194, .49, .5), (-1, 1)):
        for a in (0., 1.):
            joint_rows(q, a, sigma)
        if q < .5:
            joint_rows(q, (1-2*q)/(1-q), sigma)
    print("RC1–3, IF148–149, JC9–10 measured LC1, both signs, interior controls "
          "and q=1/2 exception OK. GR_closed=false")


if __name__ == "__main__":
    main()
