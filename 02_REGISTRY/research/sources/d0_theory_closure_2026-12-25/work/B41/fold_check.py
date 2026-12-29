"""К B41. Независимая проверка складки из B4-09/FOLD_RU.md.
Своя запись с целыми буквами: Y = (|d0| - |d1|, |d0 - d1| - |d0 + d1|), d = x - (1/3, 1/5), репер dY; K = y = 0, Phi постоянно. Знаки берутся в точных дробях.
Строки: градиент счёта из B14/lat.py (не rows.py третьей ветки) и отдельно конечные приращения самого счёта в обе стороны."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'B14')); from lat import *
from fractions import Fraction as Q
C = (Q(1, 3), Q(1, 5)); sg = lambda x: 1 if x > 0 else -1 if x < 0 else 0
def letter(a, b):
    """Целая матрица 2 x 2 репера в точном месте (a, b)."""
    u, v = a-C[0], b-C[1]; s = [sg(u), sg(v), sg(u+v), sg(u-v)]; assert all(s); return np.array([[s[0], -s[1]], [s[3]-s[2], -s[2]-s[3]]])
def frame(j, n, tt, cen=None):
    """Окно n x n узлов шага 2^-j вокруг оси (или cen), по двум пассивным осям по tt узлов. Внутренние номера: 0 время вдоль x3, 1 и 2 плоскость, 3 вдоль x2."""
    H = 2**j; c = [round(x*H) for x in (cen or C)]; G = Torus((n, n, tt, tt)); e = np.zeros((G.N, 4, 4)); P = {}
    for i, x in enumerate(G.X):
        k = (c[0]+int(x[0])-n//2, c[1]+int(x[1])-n//2)
        if k not in P: P[k] = letter(Q(k[0], H), Q(k[1], H))
        e[i, 1:3, :2] = P[k]; e[i, 3, 2] = 1; e[i, 0, 3] = 1
    inn = np.array([min(x[0], x[1], n-1-x[0], n-1-x[1]) >= 3 for x in G.X]); return G, e, inn
def rows(G, e, w=None, y=None): z = np.zeros((G.N, 4)); r = G.grad(e, z[:, 0], z if y is None else y, np.zeros((G.N, 4, 6)) if w is None else w); return dict(e=r[1].reshape(G.N, -1), Phi=r[2][:, None], y=r[3], K=r[4].reshape(G.N, -1))
if __name__ == '__main__':
    rng = np.random.default_rng(1); ok = True; T_ = I4+.15*rng.normal(size=(4, 4))
    if np.linalg.det(T_) < 0: T_[0] *= -1
    seen = {}
    for nm, A in (('целые буквы', I4), ('общая постоянная T слева', T_)):
        for j in (2, 5, 10, 20):
            G, e, inn = frame(j, 11, 3); e = A@e; d = np.linalg.det(e); r = rows(G, e); m = {k: abs(v[inn]).max() for k, v in r.items()}; ok &= max(m.values()) < 1e-14 and d.min() > .1
            print(f'{nm}, шаг 2^-{j}: строки у оси, узлов {inn.sum()}:', ', '.join(f'{k} {v:.0e}' for k, v in m.items()), f'; det e от {d.min():.3f} до {d.max():.3f}; сингулярные числа e от {np.linalg.svd(e, compute_uv=False).min():.2f} до {np.linalg.svd(e, compute_uv=False).max():.2f}')
            if A is I4:
                for x in e: g = x.T@ETA@x; seen[tuple(g.ravel())] = g
    print('разных метрик:', len(seen), '; активный блок -g положителен, наименьшее собственное число', min(np.linalg.eigvalsh(-g[:3, :3]).min() for g in seen.values()), '; g_33 =', sorted({float(g[3, 3]) for g in seen.values()}))
    old = all((letter(Q(a, 2**j), Q(b, 2**j)) == letter(Q(2*a, 2**(j+1)), Q(2*b, 2**(j+1)))).all() for j in range(1, 7) for a in range(-2**j, 2**j) for b in range(-2**j, 2**j)); print('хранение репера в старых узлах точное:', old, '; связь и y нулевые, поэтому их хранение точное'); ok &= old
    # обе стороны конечных сравнений
    G, e, inn = frame(8, 9, 1); e = T_@e; w0, y0, f0 = np.zeros((G.N, 4, 6)), np.zeros((G.N, 4)), np.zeros(G.N); L0 = G.grad(e, f0, y0, w0)[0]; S = [i for i in np.where(inn)[0]]
    for s in (1e-2, 1e-3, 1e-4):
        mx = [0., 0., 0., 0.]
        for i in S:
            for c in range(45):
                for sd in (s, -s):
                    z = [e.copy(), f0.copy(), y0.copy(), w0.copy()]; q = 0 if c < 16 else 1 if c == 16 else 2 if c < 21 else 3; z[q][i].reshape(-1)[c-(0, 16, 17, 21)[q]] += sd if q != 1 else 0
                    if q == 1: z[1][i] += sd
                    mx[q] = max(mx[q], abs(G.grad(*z)[0]-L0)/s)
        print(f'конечная смена одной буквы на +-{s:g}, {len(S)} узлов у оси: приращение счёта / смену: e {mx[0]:.1e}, Phi {mx[1]:.1e}, y {mx[2]:.1e}, K {mx[3]:.1e}')
        ok &= max(mx) < 20*s
    # контроли
    G, e, inn = frame(8, 11, 1); b = e.copy(); i = int(np.where(inn)[0][len(np.where(inn)[0])//2]); b[i, 1, 0] += .01; m = max(abs(v[inn]).max() for v in rows(G, b).values()); print(f'контроль: одна испорченная на 0,01 буква даёт строку {m:.1e}'); ok &= m > 1e-4
    b = e.copy(); X = G.X-5; al = 1.1   # обычный угол 2,2 pi, связь нулевая
    P = lambda a, c: (lambda t, r_: np.array([r_*np.cos(al*t), r_*np.sin(al*t)]))(np.arctan2(c-.2, a-.3), np.hypot(a-.3, c-.2))
    for n_, x in enumerate(X): a, c = x[0], x[1]; h_ = 1e-6; b[n_, 1:3, :2] = np.stack([(P(a+h_, c)-P(a-h_, c))/2/h_, (P(a, c+h_)-P(a, c-h_))/2/h_], 1)
    m = max(abs(v[inn]).max() for v in rows(G, b).values()); print(f'контроль: угол 2,2 pi при нулевой связи даёт строку {m:.1e}'); ok &= m > 1e-3
    # геометрия
    Y = lambda u, v: np.stack([abs(u)-abs(v), abs(u-v)-abs(u+v)], -1); t = np.linspace(0, 2*np.pi, 200001); v = Y(np.cos(t), np.sin(t)); a = np.unwrap(np.arctan2(v[:, 1], v[:, 0])); print(f'полный угол вокруг оси по буквам {abs(a[-1]-a[0])/np.pi:.6f} pi, монотонно: {(np.diff(a) < 0).all()}'); ok &= abs(abs(a[-1]-a[0])/np.pi-4) < 1e-6
    th = np.linspace(0, 2*np.pi, 721)[:-1]; c1 = Y(np.cos(th), np.sin(th)); D = np.linalg.norm(c1[:360]-c1[360:], axis=1).max(); print(f'противоположные места (d и -d): смещение по буквам {D:.0e}, расстояние в именах 2'); ok &= D < 1e-12
    print('все ожидания выполнены:', bool(ok))
