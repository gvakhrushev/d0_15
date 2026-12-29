import sympy as S

a, b, m, c, h, s, t, A, x, y = S.symbols("a b m c h s t A x y", nonzero=True, real=True)
d = S.diag
M = S.Matrix
f = S.factor
e, k, E, W = S.eye(4).columnspace()
G = M([[1, 0, 0, a], [0, -1, b, 0], [0, b, -m - b * b, 0], [a, 0, 0, 0]])
H = G.inv()
C = d(-1, h, c, c)
R = G * C - C * G


def wedge(X, Y):
    return X * Y.T - Y * X.T


def pair(z, w):
    X, u = z
    Y, v = w
    return (
        (u * X).dot(H * v * Y)
        - (u * Y).dot(H * v * X)
        - X.dot(G * Y) * (u.T * H * v * H).trace() / 2
    )


def pk(Z, Y):
    return S.factor(sum(pair(z, w) for z in Z for w in Y))


def s0(z):
    return [(i, wedge(i, G * z)) for i in [e, k, E, W]]


s0r = s * E + t * k
Z = s0(c * W) + [(W, R), (E, A * wedge(s0r, G * W)), (W, A * wedge(s0r, G * E))]
X = [(e, wedge(s0r, G * e))]
Y = [(e, wedge(-e, G * e))]
P = M([[pk(i, j) for j in [X, Y, Z]] for i in [X, Y, Z]])
P = P.subs(A, (1 - c) / (2 * s))
