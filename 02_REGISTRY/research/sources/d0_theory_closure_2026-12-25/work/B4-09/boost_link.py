"""К BOOST_LINK_RU.md. flux: поток связи поворота, умноженный на площадь, есть точная дивергенция (символьно, по полному тензору Риччи);
wente: сеточная проверка оценки связи через якобиан."""
import sys
import numpy as np, sympy as sp
def ricci(g, x):
    n = len(x); gi = g.inv(); Ga = [[[sum(gi[i, l] * (sp.diff(g[l, j], x[k]) + sp.diff(g[l, k], x[j]) - sp.diff(g[j, k], x[l])) for l in range(n)) / 2 for k in range(n)] for j in range(n)] for i in range(n)]
    return lambda j, k: sum(sp.diff(Ga[i][j][k], x[i]) - sp.diff(Ga[i][j][i], x[k]) + sum(Ga[i][i][l] * Ga[l][j][k] - Ga[i][k][l] * Ga[l][j][i] for l in range(n)) for i in range(n))
def flux():
    u, v, y, z = X = sp.symbols('u v y z'); W, R, B, P = (sp.Function(n)(u, v) for n in ('W', 'R', 'B', 'P')); E = sp.exp
    g = sp.zeros(4); g[0, 1] = g[1, 0] = E(W); g[2, 2] = -E(R + 2 * B); g[3, 3] = -E(R - 2 * B); Ric = ricci(g, X); d = sp.diff
    e1 = sp.simplify(Ric(0, 1) - 3 * d(P, u) * d(P, v)); s = {}; ruv = -d(R, u) * d(R, v); buv = -(d(R, u) * d(B, v) + d(R, v) * d(B, u)) / 2; puv = -(d(R, u) * d(P, v) + d(R, v) * d(P, u)) / 2
    A = [sp.simplify((Ric(i, i) / g[i, i] * E(W)).subs({d(R, u, v): ruv, d(B, u, v): buv})) for i in (2, 3)]
    wuv = sp.solve(e1.subs(d(R, u, v), ruv), d(W, u, v))[0]; r = E(R); f = lambda b, c: d(r * b * d(c, v), u) + d(r * b * d(c, u), v)       # div(r b grad c) для b, c
    lhs = r * wuv; rhs = f(R, R) / 4 - f(B, B) - sp.Rational(3, 2) * f(P, P); rep = {d(R, u, v): ruv, d(B, u, v): buv, d(P, u, v): puv}
    q = sp.simplify((rhs - lhs).subs(rep)); print('flux: уравнения для площади и формы сняты с Риччи:', A == [0, 0], '; площадь * поток = точная дивергенция, остаток:', q); return A == [0, 0] and q == 0
def wente():
    n = 128; k = np.fft.fftfreq(n, 1 / n); KX, KY = np.meshgrid(k, k, indexing='ij'); K2 = KX**2 + KY**2; K2[0, 0] = 1; rg = np.random.default_rng(0); r = []
    for s in range(200):                          # dsigma: Lap sigma = {a, b}; ||grad sigma|| против osc(a) ||grad b||
        c = 2 + 30 * rg.random(); a, b = (np.fft.ifft2(np.fft.fft2(rg.normal(size=(n, n))) * np.exp(-K2 / c**2) * (K2 < 32**2)).real for _ in range(2)); D = lambda f, Q: np.fft.ifft2(1j * Q * np.fft.fft2(f)).real
        J = D(a, KX) * D(b, KY) - D(a, KY) * D(b, KX); S = np.fft.ifft2(-np.fft.fft2(J) / K2).real; nr = lambda f: np.sqrt(np.mean(D(f, KX)**2 + D(f, KY)**2)); r.append(nr(S) / (abs(a - a.mean()).max() * nr(b)))
    print(f'wente: 200 случайных пар, наибольшее отношение к размаху, умноженному на средний квадрат: {max(r):.3f}'); return max(r) <= 1
if __name__ == '__main__':
    r = [flux(), wente()]; print('все ожидания выполнены:', all(r)); sys.exit(0 if all(r) else 1)
