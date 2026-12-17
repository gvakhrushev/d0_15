"""Golden step obstruction over Z[a], a^4 + a^2 = 1.

All polynomial equalities, norm products, and separation checks below are
integer operations. The counter-controls test the range of the obstruction.
"""
from itertools import permutations


class R(tuple):
    def __new__(cls, x=0, y=0, u=0, v=0):
        return super().__new__(cls, (x, y, u, v))

    def __add__(self, z):
        if isinstance(z, int):
            z = R(z)
        return R(*(x+y for x, y in zip(self, z)))

    __radd__ = __add__

    def __neg__(self):
        return R(*(-x for x in self))

    def __sub__(self, z):
        return self+(-z)

    def __rsub__(self, z):
        return (-self)+z

    def __mul__(self, z):
        if isinstance(z, int):
            return R(*(z*x for x in self))
        c = [0]*7
        for i, x in enumerate(self):
            for j, y in enumerate(z):
                c[i+j] += x*y
        for k in (6, 5, 4):
            c[k-4] += c[k]
            c[k-2] -= c[k]
        return R(*c[:4])

    __rmul__ = __mul__

    def __pow__(self, n):
        if n < 0:
            raise ValueError("Use nonnegative powers")
        result = R(1)
        base = self
        while n:
            if n % 2:
                result = result*base
            base = base*base
            n //= 2
        return result


a = R(0, 1)
p = a**2
f = 1+p


def check(ok, label):
    if not ok:
        raise AssertionError(label)


def determinant(M):
    out = 0
    for perm in permutations(range(len(M))):
        s = (-1)**sum(u > v for k, v in enumerate(perm) for u in perm[:k])
        for i, j in enumerate(perm):
            s *= M[i][j]
        out += s
    return out


def norm(x):
    return determinant([x*(a**i) for i in range(4)])


def positive_even(x):
    # 2*(b+c*p) = 2*b-c + c*sqrt(5)
    b, y, c, v = x
    check(y == v == 0, "quadratic subfield")
    t = 2*b-c
    if t == 0:
        return c > 0
    if c == 0 or (c > 0) == (t > 0):
        return t > 0
    return (t > 0) == (t*t > 5*c*c)


def mat(A, B):
    return [[sum(x*y for x, y in zip(row, col)) for col in zip(*B)] for row in A]


def transpose(M):
    return [list(row) for row in zip(*M)]


def identity(n):
    return [[R(int(i == j)) for j in range(n)] for i in range(n)]


def combine(A, B, k=1):
    return [[x+k*y for x, y in zip(row, col)] for row, col in zip(A, B)]


def twice(A):
    return combine(A, A)


def pair(n, i, j):
    A = identity(n)
    A[i][i] = A[j][j] = a
    A[i][j], A[j][i] = -p, p
    return A


def projection(n, axes):
    return [row if i in axes else [R()]*n for i, row in enumerate(identity(n))]


def step(F, L):
    one = identity(len(F))
    prev, cur = projection(len(F), []), F
    for _ in range(1, L):
        # f_(l+1)=2F+2(I-2F)f_l-f_(l-1).
        prev, cur = cur, combine(twice(combine(F, mat(combine(one, F, -2), cur))), prev, -1)
    return cur


def compressed(P, C):
    return mat(P, mat(combine(identity(len(P)), C, -1), P))


def repeat(x, m):
    out = identity(len(x))
    for _ in range(m):
        out = mat(x, out)
    return out


def test():
    check(a**4+p == R(1) and f*f == f+1, "minimal polynomial")
    check(positive_even(1024-3*f**12), "strict norm box")
    check(positive_even(5-3*f) and 3*55**2 < 9*1024,
          "rational upper bound from f^6 = 8*f+5")
    check(3*f**12 == R(699, 0, 432, 0), "explicit quadratic value")
    check(norm(p) == norm(f) == 1 and norm(a) == -1, "basis norms")
    G = pair(2, 0, 1)
    H = projection(2, [0])
    check(mat(G, transpose(G)) == identity(2), "golden orthogonal matrix")
    F = compressed(H, mat(transpose(G), mat(H, G)))
    check(F[0][0] == p**2 and positive_even(4*p**2-1), "first violation of small-step box")
    for L in (2, 3, 4, 7, 13):
        W = repeat(G, L)
        E = compressed(H, mat(transpose(W), mat(H, W)))
        check(step(F, L) == E, "a long unshortened path has the same polynomial")
        if L == 2:
            check(E[0][0] == 4*p**3 and positive_even(4*E[0][0]-3),
                  "two-step counter-control beyond 3/4")
    # Two distinct old axes and noncommuting golden gates on four coordinates.
    H = projection(4, [0, 2])
    B = projection(4, [1, 3])
    V = mat(pair(4, 1, 2), mat(pair(4, 2, 3), pair(4, 0, 1)))
    C = mat(transpose(V), mat(B, V))
    X = compressed(H, C)
    check(X[0][2] != R(), "not diagonal in the old basis")
    Z = mat(X, combine(identity(4), X, -1))
    w = Z[0][0]*Z[2][2]-Z[0][2]*Z[2][0]
    check(abs(norm(w)) >= 1, "nonzero principal pseudo-determinant")
    S = mat(combine(twice(H), identity(4), -1), combine(twice(C), identity(4), -1))
    for L in (1, 2, 4, 8):
        check(twice(step(X, L)) == compressed(H, repeat(S, L)), "reflection identity")
    print("3 phi^12 < 1024, difference", 1024-3*f**12, "pseudo-det norm", norm(w))
    # Coordinate cuts on one plane, checked as characteristic polynomials.
    for i in range(4):
        P = projection(2, [k for k in range(2) if (i >> k) & 1])
        for j in range(4):
            Q = projection(2, [k for k in range(2) if (j >> k) & 1])
            Z = compressed(P, mat(transpose(G), mat(Q, G)))
            A = Z
            for root in (p**2, p, R(1)):
                A = mat(A, combine(Z, [[root, R()], [R(), root]], -1))
            check(A == projection(2, []), "coordinate spectrum")
    print("16 coordinate pairs, two-step equality outside window, longer winding controls")


if __name__ == "__main__":
    test()
