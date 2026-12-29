from check_clean import answer, coefficient, lower_first, pair, r, wedge
from sympy import Matrix, diag, factor, symbols, zeros

x, c = symbols("x c")
G = Matrix([[-1, x, 1, 1], [x, -1, 1, 1], [1, 1, -1, 1], [1, 1, 1, -1]])
C = diag(-1, c, 1, 1)
s = r[1]
H = G.inv()
N = [[G[k, 0] * wedge(q, G[:, 0]) for k in range(4)] for q in [r[0], r[1]]]
for j in r[2:]:
    N.append(lower_first(G, coefficient(G, C, s, [0, (1 - c) / 2, 0, 0], j)))
V = [answer(G, n)[0] for n in N]
Q = Matrix(4, 4, lambda i, j: factor(pair(G, N[i], V[j])))
print("H", H, "Q", Q, "det", factor(Q.det()))


A = 2 * c * c * x + c * c - 2 * c + 12 * x + 11
p0 = 2 * c * x + c + 4 * x + 3
q0 = -2 * c * x - c + 2 * x + 3
expect = Matrix([[-(2 * x + 1), -1, p0, p0], [-1, 1, q0, q0], [p0, q0, -A, A], [p0, q0, A, -A]]) / (
    2 * x + 2
)
assert (Q - expect).applyfunc(factor) == zeros(4)
