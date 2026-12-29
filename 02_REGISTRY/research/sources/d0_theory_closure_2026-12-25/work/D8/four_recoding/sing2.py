from sing import (
    A,
    B,
    C,
    G,
    H,
    axis_0,
    J,
    L,
    Mat,
    N,
    R,
    V,
    Z,
    a,
    b,
    delta,
    fac,
    mix,
    pair,
    u,
    v,
    wedge,
    x,
    y,
)


def Kr(z, w):
    def reg(z):
        ret = [(z, G * C - C * G)]
        for j in [2, 3]:
            ret.append(
                (V[j], (1 - C[j, j]) / 2 * wedge(R[j].dot(z) * N - N.dot(z) * R[j], G * V[j]))
            )
        return ret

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
    return ans


def qpol():
    X = Mat([[u - B / u, v], [-u, -v - B / v]])
    block_zero = A * N - B * (axis_0 / u + J / v)
    return -block_zero.dot(H * block_zero) + sum(
        G[ell, k] * (X[ell, ell] * X[k, k] + 2 * X[ell, k] * X[k, ell])
        + X[ell, ell] * X[k, ell]
        + X[k, k] * X[ell, k]
        for ell in [0, 1]
        for k in [0, 1]
    )


def rq(i):
    w = V[i]

    def term(x, T):
        return x.dot(T * H * N) + 2 * w.dot(G * x) * w.dot(T * H * N)

    return sum((1 - C[h, h]) / 2 * term(V[h], wedge(-R[h], G * V[h])) for h in [2, 3])


def qmix():
    return 2 * (
        A * mix(0, N, Z)
        + mix(0, delta, Z)
        - mix(1, delta, Z)
        - B * (mix(0, axis_0, Z) / u + mix(1, J, Z) / v)
        + pair(A * u * axis_0 + (B - u * u + v * v) * L)
        + (u * u - v * v) * (rq(0) - rq(1))
    )


def q2(sub):
    return fac(sum(fac(expr.subs(sub)) for expr in [qpol(), qmix(), Kr(Z, Z)]))


if __name__ == "__main__":
    for sub in [{b: a}, {b: 0, x: 0, y: 0}]:
        Q2 = q2(sub)
        print("test", sub)
        print("A", fac(Q2.diff(A)))
        print("B", fac(Q2.diff(B).subs({B: 0})))
        print("B=-u", fac(Q2.diff(B).subs({B: 0, v: -u})))
        print("q", fac(Q2.subs({A: 0, B: 0})))
