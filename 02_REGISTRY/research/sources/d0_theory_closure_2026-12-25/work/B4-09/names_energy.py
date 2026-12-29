"""К NAMES_ENERGY_RU.md. plane: плоская волна как решение от трёх координат: Ric(gh) = 2 da^2, gh = f^2 q, f = F e^{-b}; growth: энергия в именах записи и в световых именах
по блокам; packet: вклад одиночного сгустка энергии eta в шаре радиуса s, где имена растянуты в A раз."""
import sys
import numpy as np, sympy as sp
def plane():
    u, v, x = X = sp.symbols('u v x'); F, b = sp.Function('F', positive=True)(v), sp.Function('b')(v); f2 = F**2 * sp.exp(-2 * b); g = f2 * sp.Matrix([[0, 1, 0], [1, 0, 0], [0, 0, F**2 * sp.exp(2 * b)]]); gi = g.inv(); R3 = range(3); al = sp.log(F) - b; ok = True
    Ga = [[[sum(gi[a, d] * (g[d, p].diff(X[q]) + g[d, q].diff(X[p]) - g[p, q].diff(X[d])) for d in R3) / 2 for q in R3] for p in R3] for a in R3]
    for p in R3:
        for q in R3:
            R = sum(Ga[a][p][q].diff(X[a]) - Ga[a][p][a].diff(X[q]) + sum(Ga[a][a][d] * Ga[d][p][q] - Ga[a][q][d] * Ga[d][p][a] for d in R3) for a in R3) - 2 * al.diff(X[p]) * al.diff(X[q]); ok &= sp.simplify(R.doit().subs(F.diff(v, 2), -b.diff(v)**2 * F)) == 0
    print('plane: Ric(gh) = 2 da^2:', bool(ok)); return bool(ok)
def growth():
    print('growth: блоков, энергия в световых именах, энергия в именах записи'); out = []; sg = .5; L = 1.; light = 0.; rec = 0.; k = 1
    for n in range(1, 49):
        L *= np.cosh(sg)**2
        if L >= 4.**k: light += 2.**-k * .05; rec += 2.**-k * .05 * L; k += 1
        if n in (6, 12, 24, 48): out.append((light, rec)); print(f'   {n:3d} {light:.4f} {rec:.3f}')
    return out[-1][0] < .06 and out[-1][1] > 10 * out[1][1]
def packet():
    print('packet: k, A: A^2 s^2, где s = A^(-1/k)'); r = []
    for k in (.2, .1):
        for A in (10., 100., 1000.): r.append(A**(2 - 2 / k)); print(f'   {k} {A:6.0f} {r[-1]:.1e}')
    return max(r) < 1e-7
if __name__ == '__main__': r = [plane(), growth(), packet()]; print('все ожидания выполнены:', all(r)); sys.exit(0 if all(r) else 1)
