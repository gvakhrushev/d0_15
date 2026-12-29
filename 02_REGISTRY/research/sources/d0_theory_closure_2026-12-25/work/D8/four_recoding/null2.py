from null_eq import (
    C,
    C1,
    CP,
    D,
    G,
    H,
    axis_0,
    J,
    K,
    Kr,
    Mat,
    N,
    S,
    W,
    Z,
    b,
    c,
    delta,
    derivative,
    diag,
    fac,
    p,
    pair0,
    r,
    short,
    t,
    x,
    y,
)


def op(a):
    return S.simplify(fac(a))


N2 = Mat([1, b])
M = Mat([[-1, b], [b, -1]])
p2 = Mat([0, p])
D0 = G[:2, :2]
r2 = Mat([x, y])
q1 = (1 + c) * p * x / r


def regmix(m):
    return (1 + c) * (-(sum(m)) * D0 - 2 * D0 * diag(*m) * D0) * p2


Al1 = fac((M * N2)[1] * q1 + y * regmix(N2)[1] + Z[:2, :].dot(regmix(Mat([0, 1]))))
gam = p * (1 + c)
eta1 = fac(-Al1 / p)
T = Mat([y / x, 1])
Qrr = D0 + M.multiply_elementwise(H[:2, :2])
qr = fac(T.dot(Qrr * T))
lr = fac(K(0, -axis_0, W) * y / x + K(1, -J, W))


def kmix(i, j):
    return -M[i, j] * (H * delta)[j] - r2[j] - G[i, j] * r2[i] + int(i == j) * r2[i]


f1 = short(sum(T[j] * N2[i] * kmix(i, j) for i in range(2) for j in range(2)))
Qln = fac(f1 + K(0, -axis_0, Z) * y / x + K(1, -J, Z) + y * pair0(N, None))
if __name__ == "__main__":
    print("gamma", gam, "eta1", eta1)
F = K(0, N + t * delta, W - t * D * N, N + t * delta, C + t * C1) + b * K(
    1, N + t * delta, W - t * D * N, N + t * delta, C + t * C1
)
Qwn = fac(short(derivative(F)) + Kr(Z, W))
Qww = Kr(W, W)
F = fac(Qww - 2 * gam * lr + gam**2 * qr)
Tn = fac(-(Qwn - gam * Qln + (lr - gam * qr) * eta1))
Den = fac(short(CP) + (1 + c) * gam * y / 2)
S0 = (1 + c) / 2 * (x * x + b * y * y + y * eta1)
poly = fac((Den * Tn - S0 * F) * x * x)
if __name__ == "__main__":
    print("eta1", eta1)
    print("Qww", Qww)
    print("F", F)
    print("Den", Den, "S0", fac(S0))
    print("Coefficients")
    for i in range(5):
        print(i, fac(poly.expand().coeff(x, i)))
