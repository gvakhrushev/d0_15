from sympy import Matrix, expand, eye, factor, symbols

u, m, n, p, d, f, g, h, ell = symbols("u m n p d f g h l")
v = u
x, y, r = f, h, g
j = k = ell
ell = -ell
D = Matrix([[x, r], [r, y]])
P = Matrix([[j, ell], [ell, k]])
U0 = Matrix(
    [
        [
            -2 * u * (2 * k * r * v + ell * u * x + ell * v * y - 2 * u + 3),
            u * (2 * j * u * x + 2 * j * v * y + 4 * ell * r * v - 2 * u - 1),
        ],
        [
            v * (2 * k * u * x + 2 * k * v * y + 4 * ell * r * u - 2 * v - 1),
            -2 * v * (2 * j * r * u + ell * u * x + ell * v * y - 2 * v + 3),
        ],
    ]
)
W = Matrix(
    [
        [
            4 * k * r**2 * u * v
            - k * (u * x + v * y) ** 2
            + 4 * u**2 * x
            + 2 * u * v * x
            + v**2 * y,
            -4 * ell * r**2 * u * v + ell * (u * x + v * y) ** 2 + 7 * r * u * v,
        ],
        [
            -4 * ell * r**2 * u * v + ell * (u * x + v * y) ** 2 + 7 * r * u * v,
            4 * j * r**2 * u * v
            - j * (u * x + v * y) ** 2
            + u**2 * x
            + 2 * u * v * y
            + 4 * v**2 * y,
        ],
    ]
)
alpha = expand(3 - 4 * ((j * x - 1) * u**2 + (k * y - 1) * v**2 + 2 * ell * r * u * v))
B = alpha * eye(2) + U0
M = B.T * P.adjugate() * B + P.det() * (alpha * W - U0.T * D * U0)
block_zero = Matrix([[1, 1], [1, -1]])
sub = {f: (m + n + 2 * p) / 2, h: (m + n - 2 * p) / 2, g: (m - n) / 2}


def mb(T):
    return (block_zero.inv() * T.subs(sub) * block_zero).applyfunc(factor)


if __name__ == "__main__":
    print("ab", factor(alpha.subs(sub)), mb(P), mb(U0), mb(B), mb(W))
    print("M", mb(M))
    print("PDU", mb(B - P * D * U0))
    print("DUW", mb(D * U0 + W))
