"""Rank-four A67 cut after E0. Compare the two occupied ranges in RC3.

This tests the final cut only. General paid columns need not be isometries.
"""
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "2026-12-14"))
from check_common_reader import CX, G, close, mul, need, p, tensor, v, z


r = 4
root = np.eye(r)
rng = np.random.default_rng(334)
encoder = mul(CX, mul(tensor(np.eye(2), G), CX))
# Basis order: WORK, r, t, Spin. The head-zero sector keeps both tails.
labels = np.repeat(np.tile([0, 0, 1, 2], 2), r)
mask = [labels == i for i in range(3)]
B = tensor(tensor(v, v, v)[:, None], root)


def random_matrix(shape):
    return rng.normal(size=shape)+1j*rng.normal(size=shape)


def star(X):
    return X.conj().T


def op(X):
    return np.linalg.svd(X, compute_uv=False)[0]


def bank(Q, angle):
    """JG7 in an independently rotated common WORK frame followed by E0."""
    plane = np.array([[np.cos(angle), -np.sin(angle)], [np.sin(angle), np.cos(angle)]])
    Y = mul(plane, np.array([np.sqrt(1-Q)*v, -np.sqrt(Q)*v[::-1]]))
    coded = mul(tensor(Y, v[None, :]), encoder.T)
    close(coded[:, 3], 0., "structural zero at 11")
    close(coded[:, :2], np.outer(Y[:, 0], mul(G, v)), "unread tail")
    close(coded[:, 2], Y[:, 1], "10")
    # Use the exact E0 zero, not an SVD cutoff on the illegal branch.
    X = tensor(np.column_stack([coded[:, :3], np.zeros(2)]).reshape(-1, 1), root)
    q = p*p+p**3*Q
    close(mul(star(X), X), root, "full isometry")
    for rows, mass in zip(mask, (1-q, q, 0.)):
        close(mul(star(X[rows]), X[rows]), mass*root, "scalar effect")
    return X, np.array([1-q, q])


def retained(W):
    # Reduce the cut by the classical addresses, retaining every reached
    # column. The rank is tested relative to each nonzero branch separately.
    P = np.zeros((len(W), len(W)), dtype=complex)
    ranks = []
    for rows in mask:
        U, s, _ = np.linalg.svd(W[rows], full_matrices=False)
        rank = np.count_nonzero(s > s[0]*1.e-12)
        P[np.ix_(rows, rows)] = mul(U[:, :rank], star(U[:, :rank]))
        ranks.append(rank)
    h = mul(star(B), mul(P, B))
    J = -(sum(ranks)-r)*np.log1p(-z)-sum(np.log1p(-z*(1-np.linalg.eigvalsh(h))))
    leakage = P-mul(mul(P, B), mul(star(B), P))
    close(J, -sum(np.log1p(-z*np.linalg.eigvalsh(leakage))), "RC3 identity", 2.e-18)
    return P, h, J, ranks


def defect(X, W):
    A = mul(star(X), W)
    E = W-mul(X, A)
    U, s, Vh = np.linalg.svd(A)
    need(min(s) > 0, "invertible paid echo block")
    inverse = mul(star(Vh)/s, star(U))
    return op(mul(E, inverse)), op(E)


def compare(X, masses, W):
    d, _ = defect(X, W)
    P, h, J, ranks = retained(X)
    R, g, paid, new = retained(W)
    need(new == ranks == [r, r, 0], "fixed support and both full ranks")
    for i in range(2):
        gap = op((R-P)[mask[i]])
        need(gap <= min(1., d/np.sqrt(masses[i]))+1.e-11, "branch angle")
    limit = min(1., d/np.sqrt(min(masses)))
    need(op(g-h) <= limit+1.e-11, "passive compression")
    need(abs(paid-J)*(1-z)/(r*z) <= limit+1.e-11, "full determinant bound")
    return d, paid, R


def main():
    close(mul(star(B), B), root, "passive embedding")
    right = np.eye(r)+.24*random_matrix((r, r))
    need(op(mul(star(right), right)-root) > .1, "nonorthogonal recalibration")
    for Q, angle in ((.064, -.39), (.121, .4), (.194, 1.)):
        X, f = bank(Q, angle)
        _, J, _ = compare(X, f, mul(X, right))
        close(J, retained(X)[2], "uncalibrated absolute scale cancels", 1.e-18)
        noise = random_matrix(X.shape)
        noise[mask[2]] = 0
        for scale in (.0002, .012, .25):
            W = X+scale*noise
            d, price, P = compare(X, f, W)
            new, cost, R = compare(X, f, mul(W, right))
            close(new, d, "same conditioned defect")
            close(P, R, "same reached columns")
            close(price, cost, "same RC3 price", 1.e-18)
        # Independent changes of the event weight and the output frame.
        for other in (bank(.15, angle)[0], bank(Q, angle+.08)[0]):
            d, price, _ = compare(X, f, other)
            need(d > 1.e-5 and abs(price-J) > 1.e-12, "moving live cut")

    # A weak input column can hide a substantial change on one branch.
    X, f = bank(.12, .2)
    P, _, J, _ = retained(X)
    u = random_matrix((len(X), 1))
    u[~mask[1]] = 0.
    u -= mul(P, u)
    u /= op(u)
    weak = 1.e-7
    W = X.astype(complex)
    W[:, -1:] = weak*(X[:, -1:]+.05*u)
    d, _, R = compare(X, f, W)
    close(d, .05, "inverse conditioning")
    gap = op(R-P)
    close(gap, d/np.sqrt(f[1]+d*d), "single tilted column")
    need(gap > 1.e6*defect(X, W)[1], "raw residual misses weak direction")

    # An arbitrarily small leak to a fresh address creates r new modes.
    W = X.copy()
    W[mask[2]] = 1.e-12*B[mask[2]]
    d, _ = defect(X, W)
    _, _, changed, ranks = retained(W)
    need(ranks == [r, r, r] and d < 1.e-11, "new occupied 11 sector")
    need((changed-J)*(1-z)/(r*z) > .8, "fixed-rank estimate fails across rank jump")
    print("A67 rank-four echo, RC3, conditioning and 11 rank jump OK. GR_closed=false")


if __name__ == "__main__":
    main()
