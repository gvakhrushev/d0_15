"""К B33. 1: старый обход есть сумма четырёх новых с ошибкой |K| * |Q - 1|, даже если сами повороты много больше обхода.
2: где волна имён размаха a, у которой нет связи и y, впервые даёт невязку: порядок a^2 в строке y. Матрицы из ../B14/lat.py."""
import os, sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', d) for d in ('B14', 'B31')]; from lat import *
from margin_check import Full
cay = lambda w: (lambda K: np.linalg.solve(I4-K/2, I4+K/2))(np.einsum('...p,pab->...ab', w, GEN))
def loops(R, n):
    """Обходы Q(x; r, t) по кубической сетке n^3 с периодом; R[r][x] поворот ребра x, x + r."""
    out = {}; sh = lambda M, r: np.roll(M, -1, axis=r)
    for r, t in itertools.combinations(range(3), 2): out[r, t] = R[r]@sh(R[t], r)@np.linalg.inv(sh(R[r], t))@np.linalg.inv(R[t])
    return out
if __name__ == '__main__':
    rng = np.random.default_rng(2); n = 8; print('1. кубическая сетка 8^3, повороты вида L(x) (1 + b) L(y)^-1')
    for kap in (.2, .1, .05, .025):
        L = cay(kap*rng.normal(size=(n, n, n, 6))); b = 1e-6; R = [L@cay(b*rng.normal(size=(n, n, n, 6)))@np.linalg.inv(np.roll(L, -1, axis=r)) for r in range(3)]; Q = loops(R, n)
        C = [(R[r]@np.roll(R[r], -1, axis=r))[::2, ::2, ::2] for r in range(3)]; P = loops(C, n//2); err = top = 0.
        for (r, t), q in Q.items(): F = q-I4; S = F+np.roll(F, -1, r)+np.roll(F, -1, t)+np.roll(np.roll(F, -1, r), -1, t); err = max(err, abs(P[r, t]-I4-S[::2, ::2, ::2]).max()); top = max(top, abs(F).max())
        print(f'   поворот {kap}: наибольший |Q - 1| {top:.1e}, ошибка суммы четырёх {err:.1e}, отношение к |Q - 1|, делённое на поворот {err/top/kap:.1f}')
    print('2. три волны имён сразу, частоты m * 2 pi (1, 2, 3)/7, m = 1, 2, 3'); G = Torus((7, 7, 7, 1)); E = I4+.3*rng.normal(size=(4, 4)); F = Full(E); w0 = 0.
    for m in (1, 2, 3):
        k = 2*np.pi*m*np.array([1, 2, 3, 0])/7; M = F(k); u, s, V = np.linalg.svd(M[:, :17]); ker = V[int((s > 1e-9*s[0]).sum()):]; z = (rng.normal(size=len(ker))+1j*rng.normal(size=len(ker)))@ker.conj(); w0 = w0+(np.exp(1j*G.X@k)[:, None]*z).real; print(f'   m = {m}: волн без связи и y {len(ker)}')
    for a in (1e-1, 1e-2, 1e-3):
        w = a*w0; r = [G.grad(E+q*w[:, :16].reshape(-1, 4, 4), q*w[:, 16], np.zeros((G.N, 4)), np.zeros((G.N, 4, 6))) for q in (1, -1)]; ev = lambda i: abs(r[0][i]+r[1][i]).max()/2/a**2
        print(f'   a = {a:.0e}: первый порядок {max(abs(r[0][i]-r[1][i]).max()/2/a for i in range(1, 5)):.0e}; второй порядок, делённый на a^2: строки e и Phi {max(ev(1), ev(2)):.0e}, y {ev(3):.4f}, связи {ev(4):.4f}')
