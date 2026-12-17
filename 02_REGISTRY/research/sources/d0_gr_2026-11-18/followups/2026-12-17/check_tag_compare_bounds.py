"""Deterministic finite controls. The exact clock example is in check_tag_compare.py."""
from math import cos, sin, sqrt

import numpy as np

from check_tag_coverage import (
    adj, close, cyclic, error, frame, gram, h0, mat, need, norm2, p, pro, tr, z,
)

sine = 2*p*sqrt(p)
beta = 2*p*p
colors = np.repeat(np.arange(3), (9, 11, 13))
adj_s = (colors[:, None] != colors[None, :]).astype(float)
c = 1/(adj_s.sum(axis=1)+2)
B = np.sqrt(c[:, None]*c[None, :])*adj_s
C = np.diag(c)


def witness_sign(block, P, x):
    # A numerical check of the sign on a specific coherent implementation.
    # The existence of this dilation alone gives no access to the actual T.
    d = len(block)
    i, o = np.eye(d), np.zeros_like(block)
    u, vals, v = np.linalg.svd(block)
    need(vals[0] <= 1+2e-13, "contraction")
    rest = np.diag(np.sqrt(np.maximum(0., 1.-vals**2)))
    w = np.block([[block, mat(u, rest)], [mat(rest, v), -np.diag(vals)]])
    close(gram(w), np.eye(2*d), "unitary trial")
    I = np.eye(2*d)
    O = np.zeros_like(w)
    controlled = np.block([[w, O], [O, I]])
    gate = np.kron(np.array([[sqrt(p), -p], [p, sqrt(p)]]), I)
    sign = np.block([[I, O], [O, -I]])
    phase = mat(adj(controlled), gate, sign, adj(gate), controlled)
    close(adj(phase), phase, "Hermitian mark")
    close(gram(phase), np.eye(4*d), "involution")
    cut = np.kron(np.eye(2), np.block([[P, o], [o, 0*i]]))
    old = np.r_[x, np.zeros(3*d)]
    y = mat(cut, phase, old)
    target = mat(P, block, x)
    close(y, np.r_[h0*x, np.zeros(d), sine*target, np.zeros(d)], "actual joint admission")
    e = error(phase, old, cut)
    close(e, 8*p**6*norm2(target), "symmetric readout")
    need(norm2(y) >= h0*h0-2.e-13, "double pass")
    return e


def price(T, P):
    # Exact functional form of G12 before any unitary limit.
    d = len(T)
    times = np.linalg.eigvalsh(T+adj(T)+np.eye(d)-gram(T))
    heat = sum(np.exp(-beta*np.linalg.eigvalsh(np.eye(33)-B-x*C)).sum() for x in times)
    part = np.log(359*d+2*heat)/beta
    f = gram(mat(np.eye(d)-P, T, P))
    return part, -np.log1p(-z*np.linalg.eigvalsh(f)).sum()


def delays(M, J, n):
    values = [J]
    for _ in range(2*n-1):
        values.append(mat(M, values[-1]))
    return np.hstack(values)


def test(n, r, eps, complex_data):
    d = 2*n*r
    I, J = np.eye(d), np.eye(d)[:, :r]
    U = cyclic(np.kron(np.array([[h0, -sine], [sine, h0]]), np.eye(r)), n)
    R = delays(U, J, n)
    W = np.kron(np.array([[1., -h0], [-h0, 1.]]), np.eye(n*r))/(1-h0**2)
    close(mat(R, W, adj(R)), I, "known dual")
    E = pro(I[:, :2*r])

    g = np.eye(d, dtype=complex if complex_data else float)
    g[r:, r:] = frame(d-r, complex_data)
    T = (1-eps)*mat(g, U, adj(g)) + eps*frame(d, complex_data)
    alter = np.eye(d)
    alter[r, r] = alter[2*r, 2*r] = cos(eps)
    alter[r, 2*r] = -sin(eps)
    alter[2*r, r] = sin(eps)
    P = mat(g, alter, E, adj(alter), adj(g))
    close(mat(P, J), J, "guaranteed root")
    X = delays(T, J, n)
    G, K = gram(X)-gram(R), mat(adj(X), T, X)-mat(adj(R), U, R)
    clk = 8*p**9*(norm2(G)+norm2(K))
    V = mat(X, W, adj(R))
    t, l, f = 1, 1, 1
    while f < 4*n:
        t, l, f = t+1, f, l+f
    κ = p**t
    cut = 8*p**6*norm2(4*h0*κ*mat(P, V, I-E))
    signal = 0.
    if n == 2 and r == 1:
        for i in range(d):
            block = 4*h0*κ*np.outer(mat(V, I-E)[:, i], J[:, 0].conj())
            signal += witness_sign(block, P, J[:, 0])
        close(signal, cut, "raw cut signals")
        for i, j in ((0, 1), (1, 3), (3, 2)):
            h = G[i, j] if i != j-1 else K[i, j]
            e = witness_sign(sqrt(p)*p*h*pro(J), P, J[:, 0])
            close(e, 8*p**9*abs(h)**2, "raw clock signals")
    tau = sqrt(clk/(8*p**9))/(1-h0)
    need(tau < 1, "regular comparison")
    u = tau/(1+sqrt(1-tau))
    step_bound = tau + (1+sqrt(1+tau))*u
    cut_bound = sqrt(2)*(sqrt(cut/(128*p**12*κ**2))+u)
    g1, _, g2 = np.linalg.svd(V)
    Q = mat(g1, g2)
    need(sqrt(norm2(V-Q)) < u+1e-12, "polar recovery")
    need(sqrt(norm2(T-mat(Q, U, adj(Q)))) < step_bound+1e-12, "full step bound")
    need(sqrt(norm2(P-mat(Q, E, adj(Q)))) < cut_bound+1e-12, "application to real P")
    heat, fb = price(T, P)
    h, b = price(U, E)
    need(abs(heat-h) < 4*max(c)*step_bound+5e-13, "all heat modes")
    need(abs(fb-b) < z/(1-z)*(sqrt(tr(P))+sqrt(tr(E)))*
         (2*cut_bound+step_bound)+5e-19, "logarithm and gain")


def first_order():
    # In cyclic coordinates the columns are 0,2,1,3 in chronological order.
    U = cyclic(np.array([[h0, -sine], [sine, h0]]), 2)
    root, x, y = np.eye(4)[:, 0], np.eye(4)[:, 2], np.eye(4)[:, 3]
    E = pro(np.column_stack((root, x)))
    for dt in (1.e-2, 1.e-4, 1.e-6):
        costs = []
        for s in (-dt, dt):
            P = pro(np.column_stack((root, cos(s)*x+sin(s)*y)))
            leak = norm2(mat(P, np.eye(4)-E))
            close(leak, sin(s)**2, "second-order tag")
            _, b = price(U, P)
            expect = -np.log1p(-z*sin(s)**2)-np.log1p(-z*(sine*cos(s)+h0*sin(s))**2)
            need(abs(b-expect) < 2.e-20, "true tilted spectrum")
            costs.append(b)
        slope = (costs[1]-costs[0])/(2*dt)
        exact = 2*z*sine*h0/(1-z*sine**2)
        need(abs(slope/exact-1) < dt**2+1.e-8, "nonzero slope despite small e")


if __name__ == "__main__":
    for n, r in ((2, 1), (3, 2), (5, 4)):
        for complex_data in (False, True):
            for eps in (0., 1.e-6, 1.e-4, .001):
                test(n, r, eps, complex_data)
    first_order()
    print("24 real/complex controls, full returned signs, polar and heat bounds OK")
    print("four axes: e=O(t^2) with nonzero first variation OK")
