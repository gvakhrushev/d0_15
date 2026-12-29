from null_diff import C, Er, K, M, N2, T as time_symbol, U2, sm
from null_eq import (
    D,
    G,
    H,
    axis_0,
    J,
    Mat,
    N,
    R,
    S,
    S0,
    V,
    W,
    Z,
    b,
    d,
    delta,
    derivative,
    fac,
    p,
    r,
    t,
    wedge,
    x,
    y,
)


def Kdt(i, q, z, s=S0, C=C):
    d = V[i]
    h = H * q
    w = q.dot(d)

    def term(x, T):
        return -w * d.dot(T * x) + x.dot(T * h) + 2 * d.dot(G * x) * d.dot(T * h)

    ans = (C * z).dot(w * G * d + q) + term(z, G * C - C.T * G)
    for j in (2, 3):
        ell = R[j].dot(z)
        m = (1 - R[j].dot(C * V[j])) / 2 * (1 - t * delta.dot(V[j]))
        ans += m * term(V[j], wedge(ell * s - s.dot(z) * R[j], G * V[j]))
    return ans


def reg(z):
    ret = [(z, G * C - C.T * G)]
    for j in [2, 3]:
        ret.append(
            (
                V[j],
                (1 - R[j].dot(C * V[j])) / 2 * wedge(R[j].dot(z) * N - N.dot(z) * R[j], G * V[j]),
            )
        )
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


T2 = Mat([y / x, 1])
Qrr = G[:2, :2] + M.multiply_elementwise(H[:2, :2])
qr = fac(T2.dot(Qrr * T2))
lr = fac(K(0, -axis_0, W) * y / x + K(1, -J, W))
r2 = Mat([x, y])


def kmix(i, j):
    return -M[i, j] * (H * delta)[j] - r2[j] - G[i, j] * r2[i] + int(i == j) * r2[i]


f1 = fac(sum(T2[j] * N2[i] * kmix(i, j) for i in range(2) for j in range(2)))
Qln = fac(f1 + K(0, -axis_0, Z) * y / x + K(1, -J, Z) + y * (K(0, N, N) + b * K(1, N, N)))
F = Kdt(0, N + t * delta, W - t * D * N, N + t * delta) + b * Kdt(
    1, N + t * delta, W - t * D * N, N + t * delta
)
Qwn = fac(derivative(F) + Kr(Z, W))
Gx = fac(sm(Qwn) - U2 * sm(Qln) + (sm(lr) - U2 * sm(qr)) * Er * x)
Gcoeff = [fac(Gx.expand().coeff(x, i).subs(y, 1)) for i in [-1, 0, 1]]
if __name__ == "__main__":
    for i, g in enumerate(Gcoeff):
        print(i - 1, g)
        print("e=.75", fac(g.subs(r, S.sqrt(3) / 2)))
        print("e other", fac(g.subs(time_symbol, 8 * r**4 * b * p * p / (4 * r * r * d * d - 1))))
