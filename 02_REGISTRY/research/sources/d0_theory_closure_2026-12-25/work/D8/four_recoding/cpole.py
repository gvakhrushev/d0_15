from sympy import Matrix, diag, factor, symbols
from check_clean import R, coefficient, r, wedge

A, B, H, Z, c, d, U, V, P, T = symbols("A B H Z c d U V P T")
X = Matrix([[-1, -R(1, 2), 1], [-R(1, 2), -1, 1], [1, 1, 0]])
Y = Matrix([A, B, H])
w = r[2] - r[3]
Basis = Matrix.hstack(r[0], r[1], w, r[2])
G = Basis.inv().T * (X.row_join(Y).col_join(Y.T.row_join(Matrix([[Z]])))) * Basis.inv()
I0 = Basis[:, :3] * X.inv() * Basis[:, :3].T
pi = -Basis[:, :3] * X.inv() * Y
s = Matrix([0, 0, 1, 1])
C = diag(-1, -1, c, d)
a = (0, 0, (1 - c) / 2, (1 - d) / 2)
D0 = G[:2, :2]
M = Matrix.ones(2) - 2 * D0.multiply_elementwise(D0)


def mix(z, h):
    col = I0[:, h]
    A = coefficient(G, C, s, a, z)
    return factor(
        sum(
            (A[m].T * (wedge(r[m], -col - r[h]) + 2 * G[m, h] * wedge(col, r[h]))).trace() / 2
            for m in range(4)
        )
    )


Ls = [mix(w, h) for h in range(2)]
if __name__ == "__main__":
    print("L", Ls)
    from sympy import solve

    sol = solve(Ls, [A, B], dict=True)[0]
    print("sol", sol)
    print("pi", pi.subs(sol).applyfunc(factor))
    print("schur", factor((Z - Y.dot(X.inv() * Y)).subs(sol)))
    sp = Matrix([U, V, P * U + T * V, 0])
    u = [U, V]
    z = Matrix([pi[0], pi[1], 1, 0])
    expr = sum(mix(z, h) / u[h] for h in range(2))
    expr += sum(
        pi[m]
        / (u[m] * u[h])
        * (-M[m, h] * (I0 * sp)[h] - u[h] - G[m, h] * u[m] + int(h == m) * u[m])
        for m in range(2)
        for h in range(2)
    )
    F = factor((expr * U**2 * V**2).subs(sol))
    print("F", F)
    print("H0", factor(F.subs(H, 0)))
