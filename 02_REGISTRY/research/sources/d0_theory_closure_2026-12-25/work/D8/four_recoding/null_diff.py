from null_eq import (
    D,
    G,
    H,
    axis_0,
    Mat,
    N,
    R,
    S,
    S0,
    V,
    W,
    Z,
    b,
    c,
    d,
    delta,
    diag,
    e,
    fac,
    p,
    r,
    u,
    wedge,
    x,
    y,
)

T = S.symbols("T")
C = diag(-1, -1, c, c) + T * (W * N.T / 4 + N * W.T)


def K(i, q, z, s=S0, C=C):
    d = V[i]
    h = H * q
    w = q.dot(d)

    def term(x, T):
        return -w * d.dot(T * x) + x.dot(T * h) + 2 * d.dot(G * x) * d.dot(T * h)

    ans = (C * z).dot(w * G * d + q) + term(z, G * C - C.T * G)
    for j in (2, 3):
        ell = R[j].dot(z)
        m = (1 - R[j].dot(C * V[j])) / 2
        ans += m * term(V[j], wedge(ell * s - s.dot(z) * R[j], G * V[j]))
    return ans


U1 = T / (2 * r * p)
U2 = r * (3 - 4 * r * r) * U1 / b
Delta = (-U1 + U2 / (2 * r)) * x + (-p + b * U1 / (2 * r)) * y
ps = {e: d / (2 * r * p), u: d / (b * p) - p * (1 + c) / T, D: Delta}


def sm(f):
    return fac(f.subs(ps))


Er = -d * U1 / (b * p)
A = K(0, -axis_0, Z, C=C)
ps0 = ps | {x: 0}
M = Mat([[-1, b], [b, -1]])
N2 = Mat([1, b])
suml = fac(sum(N2[i] * (-M[i, 0] * (H * delta)[0] - G[i, 0] * delta[i]) for i in range(2)))
lr = sm((suml + A).subs(x, 0)).subs(x, 0)
if __name__ == "__main__":
    print("L left", sm(K(0, N, W, C=C)), sm(K(1, N, W, C=C)))
    print("U2", fac(sm(K(1, N, W, C=C)) - p * U2))
    print("singular L", fac(lr))
    print("singular correction", fac(lr + Er * (r * r / d) * y))
    print("Lxi0", fac(sm(K(1, N, Z, C=C))))
    print("W", fac(sm(K(0, N, Z, C=C))))
