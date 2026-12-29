"""Две точные сверки к разделу 6: волна поля вещества и составной срез Казнера. Нужен sympy."""
import sympy as S

def ricci(g, X):
    G = g.inv(); n = len(X); d = S.diff
    C = [[[sum(G[l, s] * (d(g[s, m], X[k]) + d(g[s, k], X[m]) - d(g[m, k], X[s])) for s in range(n)) / 2 for k in range(n)] for m in range(n)] for l in range(n)]
    return S.Matrix(n, n, lambda m, k: S.simplify(sum(d(C[l][m][k], X[l]) - d(C[l][m][l], X[k]) + sum(C[l][l][s] * C[s][m][k] - C[l][k][s] * C[s][m][l] for s in range(n)) for l in range(n))))

s, x, a, b = S.symbols('s x a b', positive=True)
print('Казнер, срез пары с составным шагом, R_xx =', ricci(S.diag(-s**S.Rational(4, 3), 1, 1, -1), [x, s, a, b])[0, 0], '(не нуль)')
u, v, xa, xb, q = S.symbols('u v x_a x_b q'); f = S.Function('f')(u)
g = S.Matrix([[q * f**2 * xa**2, 1, 0, 0], [1, 0, 0, 0], [0, 0, -1, 0], [0, 0, 0, -1]]); G = g.inv(); X = [u, v, xa, xb]
F = S.zeros(4); F[2, 0] = f; F[0, 2] = -f; Fup = G * F * G.T
print('волна поля: F^2 =', S.simplify(sum(F[i, j] * Fup[i, j] for i in range(4) for j in range(4))), ' дивергенция F:', [S.simplify(sum(S.diff(Fup[i, j], X[i]) for i in range(4))) for j in range(4)])
print('  Риччи:', ricci(g, X).tolist()); print('  F_ms F_n^s:', S.simplify(F * G * F.T).tolist())
