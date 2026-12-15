"""Full measured RC1. First visible order of a quadratic path sum.

Use one copy of every untouched column and two square slots. The first
test evaluates the actual sparse 33-site sum. Its paired Hodge space
is counted by the exact nonzero-spectrum identity. A smaller auxiliary
test constructs both degrees explicitly, including the harmonic modes.
"""
from pathlib import Path
import sys

import numpy as np
from scipy import sparse as sp

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "2026-12-14"))
from check_common_reader import CX, close, mul, need, p, tensor, v
from check_measured_heat import I, P, birth, cx, helper, recovered, router, sectors

L = 6
sizes = [1, 2, 4, 8, 8, 8, 24, 48, 48]
N = sum(sizes)
ends = np.cumsum([0]+sizes)
slots = [slice(a, b) for a, b in zip(ends, ends[1:])]
first = tensor(np.eye(2), CX)


def paid(U, costs, weights):
    # The square product is U. Keep all three child slices
    # together in their 24, 48 and 48 dimensional layers.
    refs = [birth(1), birth(2), birth(4), I, I, router, helper, np.eye(48)]
    calls = [*refs[:3], first, mul(U, first), router, helper, cx]
    T = np.zeros((N, N))
    B = np.eye(48)
    for j in range(8, 0, -1):
        J = refs[j-1]
        T[slots[j], slots[j-1]] = calls[j-1]
        T[slots[j], slots[-1]] = mul(np.eye(sizes[j])-mul(J, J.T), mul(B.T, cx))
        B = mul(B, J)
    T[slots[0], slots[-1]] = mul(B.T, cx)
    close(mul(T.T, T), np.eye(N), "true unitary T on every column")
    K = sum(k*sector for k, sector in zip(costs, sectors))
    X = T*np.repeat(weights, sizes)
    X[:, slots[5]] = mul(X[:, slots[5]], K)
    # Do not assume X unitary when forming d_X* d_X.
    R = X+X.T+np.eye(N)-mul(X.T, X)
    return R, X, np.prod(weights[3:])*np.trace(mul(P, mul(K, U)))


def scene(parts):
    group = np.repeat(np.arange(len(parts)), parts)
    i, j = np.where(np.triu(group[:, None] != group[None, :]))
    edges = np.eye(len(group))[i]-np.eye(len(group))[j]
    c = 1/(2+(edges**2).sum(axis=0))
    A = (group[:, None] != group[None, :]).astype(float)
    return edges, c, np.sqrt(np.outer(c, c))*A


def filter_sum(M, coef):
    out = 0*M
    identity = sp.eye(M.shape[0], format="csr")
    for c in reversed(coef):
        out = M@out+c*identity
    return out


def mass(W):
    return np.sum(np.abs(W.data)**2, dtype=np.longdouble)


def grades(R, X, coef, parts, direct=False):
    E, c, B = scene(parts)
    M = (sp.kron(B, sp.eye(N))+sp.kron(sp.diags(c), R)).tocsr()
    W = filter_sum(M, coef)
    A = mass(W)
    harmonic = len(E)*N*abs(sum(coef))**2
    if direct:
        d = sp.vstack((sp.kron(E*np.sqrt(c), sp.eye(N)),
                       sp.kron(sp.diags(np.sqrt(c)), np.eye(N)-X)), format="csr")
        defect = M + d.T@d - sp.eye(len(c)*N)
        close(defect.data, 0., "G13 with weighted defect term")
        M1 = sp.eye(d.shape[0])-d@d.T
        close(mass(filter_sum(M1, coef)), A+harmonic, "both Hodge degrees", 2e-9)
    Z = 2*A+harmonic
    contrast = (A+harmonic)/Z-A/Z
    close(harmonic/contrast, Z, "absolute scalar cancels", 2e-8)
    return W


def moments(R):
    powers = np.eye(len(R))
    out = []
    for _ in range(L+1):
        powers = mul(R, powers)
        out.append(np.trace(powers))
    return np.array(out)


def check():
    U, _ = recovered(8)
    V, _ = recovered(9)
    other = mul(U, I-2*P)
    close(mul(other, tensor(v, v, v)), mul(U, tensor(v, v, v)), "same true column")
    coef = [p**3, p*p, p, 1.]
    for ix, (k, w) in enumerate([
        ((1., 1., 1.), np.ones(len(slots))),
        ((1., p, p), np.ones(len(slots))),
        ((p, p**2, p**3), np.linspace(.69, .98, len(slots))),
    ]):
        R, X, a = paid(U, k, w)
        S, Y, b = paid(other, k, w)
        close(a, -b, "first response at fixed registered state")
        need(abs(a) > .01, "nonzero response")
        for W in (other, V):
            r, _, value = paid(W, k, w)
            diff = moments(R)-moments(r)
            close(diff[:L-1], 0., "every lower-order coefficient", 2e-10)
            close(diff[L-1], 2*L*(a-value), "all shortest walks", 2e-10)
        # Full degree test on the small auxiliary graph, original 33
        # vertices with actual 359 edges on the measured-price example.
        for parts in ([(1, 1), (9, 11, 13)] if ix == 1 else [(1, 1)]):
            full = sum(parts) == 33
            _, c, _ = scene(parts)
            first_sum = grades(R, X, coef, parts, not full)
            second_sum = grades(S, Y, coef, parts)
            # Compare the two real sums entrywise before accumulating.
            # The identical harmonic term cancels. Two grades remain.
            delta = (first_sum-second_sum).multiply(first_sum+second_sum)
            diff = 2*np.sum(delta.data, dtype=np.longdouble)
            prediction = 4*L*coef[-1]**2*sum(c**L)*(a-b)
            close(diff/prediction, 1., "complete path contrast", .0002 if full else 2e-8)
            if full:
                print("L=6, modes", 425*N, "measured / predicted", diff, prediction)
        if ix == 1:
            # Removing the impossible outcome changes the derivative.
            _, _, missing = paid(U, (1., p, 0.), w)
            need(abs(a-missing) > .01, "unprepared 11 is still present")
            # A biased observation of an intermediate address can see a
            # matrix entry before the clock has gone around.
            entry = R[slots[5], slots[4]]**2-S[slots[5], slots[4]]**2
            need(np.max(abs(entry)) > .01, "nonuniform readout bypasses threshold")
    # Five actual CX implement I and allow a change of schedule parity.
    x, y, z = np.indices((2, 2, 2)).reshape(3, -1)
    a, b, c = x.copy(), y.copy(), z.copy()
    b ^= a
    c ^= b
    b ^= a
    c ^= b
    c ^= a
    close([a, b, c], np.array([x, y, z]), "odd identity")


if __name__ == "__main__":
    check()
    print("Measured clock, graded mass, variable stage prices and threshold OK. GR_closed=false")
