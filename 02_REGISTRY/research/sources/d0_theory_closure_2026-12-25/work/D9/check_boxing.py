"""Exact weighted identity (14), every unordered pair independently."""

from sympy import Matrix, eye, zeros, diag
from random import Random
from itertools import combinations

r = Random(4924)


def random_matrix(n):
    return Matrix(n, n, lambda i, j: r.randrange(-4, 5))


def cross(v):
    a, b, c = v
    return Matrix([[0, c, -b], [-c, 0, a], [b, -a, 0]])


def variation(H, D, V, axis):
    ii = [i for i in range(4) if i != axis]
    J = eye(4)[:, ii + [axis]]
    H0 = J.T * H * J
    P = eye(4)
    P[3, :3] = -H0[3, :3] / H0[3, 3]
    P = J * P
    H0 = P.T * H * P
    D0 = P.T * D * P
    G = H0[:3, :3]
    c = H0[3, 3]
    assert H0 == diag(G, c)
    B = zeros(4)
    B[3, :] = D0[3, :] / c
    B[3, 3] /= 2
    M = G.inv() * D0[:3, :3]
    L = (M.trace() * eye(3) / 2 - M).T
    S = P.inv() * V * P.inv().T
    v = Matrix([S[1, 2], S[2, 0], S[0, 1]])
    A = B * S + S * B.T + diag(cross(L * v), 0)
    return P * A * P.T


def bracket(X, D, Y):
    return X * D * Y - Y * D * X


def main():
    count = 0
    for axis in range(4):
        for s in range(7):
            H = random_matrix(4)
            H = H + H.T
            while not H.det() or not H[axis, axis]:
                H = random_matrix(4)
                H = H + H.T
            for t in range(3):
                D = random_matrix(4)
                D = D + D.T
                U = random_matrix(4)
                U = U - U.T
                V = random_matrix(4)
                V = V - V.T
                X = variation(H, D, U, axis)
                Y = variation(H, D, V, axis)
                assert X + X.T == zeros(4) and Y + Y.T == zeros(4)
                A = bracket(U, D, V) - bracket(X, H, V) - bracket(U, H, Y)
                for i, j in combinations(set(range(4)) - {axis}, 2):
                    assert not A[i, j]
                    count += 1
    print("exact weighted pair checks", count)


if __name__ == "__main__":
    main()
