import sympy as S
from sympy import Matrix as Mat, diag, eye, factor as fac
from sympy.core.random import seed

# Fix Wang factorization choices for the multivariate identities in pole_check.
seed(0)

r, p, e, u, f, c, x, y, D, CP, A, B, t = S.symbols("r p e u f c x y D CP A B t")
b = 1 - 2 * r * r
d = 1 - r * r
v = e - r * u
G = Mat([[-1, r, -r * p, v], [r, -1, p, u], [-r * p, p, -p * p, 1 - p * u], [v, u, 1 - p * u, f]])
H = G.inv().applyfunc(fac)
axis_0, J, W, N = eye(4).columnspace()
V = [axis_0, J, W / 2 + N, -W / 2 + N]
R = [axis_0, J, W + N / 2, -W + N / 2]
S0 = N


def wedge(x, y):
    return x * y.T - y * x.T


C = diag(-1, -1, c, c)
C1 = CP * (W * N.T / 2 + 2 * N * W.T)
delta = x * axis_0 + y * J + D * W  # s'_k=D/2, s'_l=-D/2
Z = x * axis_0 + b * y * J
a = (1 - c) / 2


def K(i, q, z, s=S0, C=C):
    d = V[i]
    h = H * q
    w = q.dot(d)

    def term(x, T):
        return -w * d.dot(T * x) + x.dot(T * h) + 2 * d.dot(G * x) * d.dot(T * h)

    ans = (C * z).dot(w * G * d + q) + term(z, G * C - C.T * G)
    for j in (2, 3):
        ell = R[j].dot(z)
        m = a if C == globals()["C"] else a + t * (-R[j].dot(C1 * V[j]) / 2 - a * V[j].dot(delta))
        ans += m * term(V[j], wedge(ell * s - s.dot(z) * R[j], G * V[j]))
    return ans


def derivative(expr):
    return fac(S.diff(expr, t).subs(t, 0))


def short(expr):
    return fac(
        expr.subs(
            {
                D: p * ((1 + c) * x / (2 * r) - y),
                CP: -(1 - c * c) / (2 * c) * p * ((1 + c) * x / (2 * r) - y),
            }
        )
    )


if __name__ == "__main__":
    print("H", H)
    for i, d0 in enumerate([axis_0, J]):
        print("L", i, fac(K(i, N, W)))
        print("Lr", i, fac(K(i, -d0, W)))
        print("Lz", i, fac(K(i, -d0, Z)))
        print("Leta", i, fac(K(i, N, N)))
    F = K(0, N + t * delta, W - t * D * N, N + t * delta, C + t * C1) + b * K(
        1, N + t * delta, W - t * D * N, N + t * delta, C + t * C1
    )
    print("Qxiw", short(derivative(F)))
    print("Q lam", (H * delta)[:2, :].applyfunc(short))


def reg(z):
    ret = [(z, G * C - C.T * G)]
    for j in [2, 3]:
        ret.append((V[j], a * wedge(R[j].dot(z) * N - N.dot(z) * R[j], G * V[j])))
    return ret


def Kr(z, w):
    ans = 3 * (C * z).dot(G * C * w)
    for i, T in reg(w):
        ans += (C * z).dot(-T * i)
    for j, U in reg(z):
        ans += (C * w).dot(-U * j)
    for i, T in reg(w):
        for j, U in reg(z):
            ans += (
                (T * i).dot(H * U * j)
                - (T * j).dot(H * U * i)
                - (i.dot(G * j)) * (T.T * H * U * H).trace() / 2
            )
    return S.factor(ans)


def pair0(q, g):
    # pair of n⋅pole singular and regular
    return K(0, N, q) + b * K(1, N, q)
