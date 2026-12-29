import sympy as S
from sympy import Matrix as Mat, diag, eye, factor as fac

a, b, f, g, h, x, y, c, d, u, v, D, CP, A, B, t = S.symbols("a b f g h x y c d u v D CP A B t")
G = Mat(
    [
        [-1, 1, (a + x) / 2, (b + y) / 2],
        [1, -1, (a - x) / 2, (b - y) / 2],
        [(a + x) / 2, (a - x) / 2, f, g],
        [(b + y) / 2, (b - y) / 2, g, h],
    ]
)
H = G.inv().applyfunc(fac)
axis_0, J, K, L = eye(4).columnspace()
V = R = [axis_0, J, K, L]
W = K - L
N = K + L
S0 = N


def wedge(x, y):
    return x * y.T - y * x.T


C = diag(-1, -1, c, d)
delta = u * axis_0 + v * J + D * K
Z = u * axis_0 - v * J


def mix(i, q, z, s=S0, C=C):
    d = V[i]
    vec = H * q
    w = q.dot(d)

    def term(x, T):
        return -w * d.dot(T * x) + x.dot(T * vec) + 2 * d.dot(G * x) * d.dot(T * vec)

    ans = (C * z).dot(w * G * d + q) + term(z, G * C - C.T * G)
    for j in (2, 3):
        ell = R[j].dot(z)
        m = (1 - C[j, j]) / (2 * s[j])
        ans += m * term(V[j], wedge(ell * s - s.dot(z) * R[j], G * V[j]))
    return ans


def pair(z):
    return fac(mix(0, N, z) - mix(1, N, z))


if __name__ == "__main__":
    print("det", fac(G.det()), "Hkk", H[2:, 2:])
    print("kz", pair(Z))
    print("L", pair(W))
