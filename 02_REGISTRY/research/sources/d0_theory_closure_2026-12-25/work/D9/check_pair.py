from check_skew_sum import D, basis, brackets, diagonal, random_scalar, rng, skew, times, zero
from itertools import permutations, product


def matmult(C, A, k):
    return [[v * k for v in row] for row in A]


def diff(U, V):
    return [[x - y for x, y in zip(r, s)] for r, s in zip(U, V)]


def bracket(U, V, m, axis, c):
    return times(U, V)[m][axis] * c[m] - times(U, V)[axis][m] * c[axis]


def check():
    for a, i, j, d in permutations(D):
        for _ in range(50):
            c = [rng.choice([1, 2, 3, -4]) for _ in D]
            H = diagonal(c)
            V = skew()
            assert brackets(basis(i, j), H, V, a, i) == c[j] * V[a][j]
            assert brackets(basis(i, j), H, V, a, j) == -c[i] * V[a][i]
            assert brackets(basis(j, a), H, V, i, j) == -c[a] * V[a][i]
            assert brackets(basis(j, a), H, V, i, a) == -c[j] * V[i][j]
            assert brackets(basis(i, a), H, V, j, i) == -c[a] * V[a][j]
            assert brackets(basis(i, a), H, V, j, a) == c[i] * V[i][j]


def loop_check():
    # Compare variation of RARE (8) directly and formulas (8),(9) diagonal_pair.
    # Row m=a with longitudinally arbitrary p(y_m) times a skew E_lk.
    n = 7
    for a, axis, k, d in permutations(D):
        c = [rng.choice([1, 2, 3, -4]) for i in D]
        H = diagonal(c)
        E = basis(axis, k)
        T = times(E, H)
        P = [random_scalar() for i in range(n)]
        V = [skew() for i in range(n)]
        W = [skew() for i in range(n)]
        F = [[random_scalar() for j in range(n)] for i in range(n)]
        for own in [0, 1]:
            total = 0
            pred = 0
            for x, y, s, t in product(range(n), range(n), [-1, 1], [-1, 1]):
                x1 = (x + s) % n
                y1 = (y + t) % n
                if own:
                    A = times(V[y], H)
                    A2 = times(V[y1], H)
                    B = zero()
                    B2 = zero()
                else:
                    A = zero()
                    A2 = zero()
                    B = times(W[x], H)
                    B2 = times(W[x1], H)
                p = P[(x + (s - 1) // 2) % n]
                # Test varies A and A2 by pT, difference A2-A unchanged.
                total += (
                    s
                    * t
                    * F[x][y]
                    * p
                    * (
                        s * t * (bracket(T, B2, a, axis, c) - bracket(B, T, a, axis, c))
                        - s
                        * (
                            t * bracket(diff(B2, B), T, a, axis, c)
                            - s * bracket(diff(A2, A), T, a, axis, c)
                        )
                    )
                )
                if own:
                    pred += s * t * F[x][y] * p * brackets(V[y1], H, E, a, axis) * c[a] * c[axis]
                else:
                    pred += F[x][y] * p * 2 * brackets(E, H, W[x1], a, axis) * c[a] * c[axis]
            assert total == pred, (a, axis, k, d, own, total, pred)


if __name__ == "__main__":
    check()
    loop_check()
    print("Exact transverse K tests and both signed terms passed.")
