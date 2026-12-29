"""К B51. Запись с тремя временами: точная вакуумная метрика 2 du dv + H du^2 - dt^2 - ds^2 + dx^2 + 4 плоских направления.
1. Точная проверка Ric = 0 (времена: t, s и одно в паре u, v).
2. Две повторные доставки: старые буквы (слой t = 0) округлены до h^2 независимо, новая буква на t = 1/2.
   а) счёт вперёд по соседям; б) то же, если буквы ограничены числом M на всём окне 0 <= t <= 1.
3. Сверка уже записанных букв той же пары.  4. Одно время для сравнения. Счёт вбок u_yy = u_tt - u_xx есть то же уравнение, что в столбце трёх времён."""
import numpy as np, sympy as sp

def ricci():
    u, v, t, s, x, k, A = X = sp.symbols('u v t s x k A', real=True); X = X[:5]
    H = A*sp.cos(2*k*s)*sp.cos(k*x)*sp.cosh(sp.sqrt(3)*k*t)
    g = sp.zeros(5); g[0, 0] = H; g[0, 1] = g[1, 0] = 1; g[2, 2] = g[3, 3] = -1; g[4, 4] = 1
    gi = g.inv(); R5 = range(5)
    G = [[[sum(gi[a, d]*(sp.diff(g[d, b], X[c])+sp.diff(g[d, c], X[b])-sp.diff(g[b, c], X[d])) for d in R5)/2 for c in R5] for b in R5] for a in R5]
    Ric = [sum(sp.diff(G[a][b][c], X[a])-sp.diff(G[a][b][a], X[c])+sum(G[a][a][d]*G[d][b][c]-G[a][c][d]*G[d][b][a] for d in R5) for a in R5) for b in R5 for c in R5]
    Ruu = -sp.diff(H, t, 2)/2   # одна из компонент кривизны R_{utut} с точностью до знака
    return all(sp.simplify(r) == 0 for r in Ric), sp.simplify(Ruu) != 0

def symbols(N, two):
    q = np.fft.fftfreq(N)*2*np.pi; L = (2*np.sin(q/2))**2        # шаг h = 1/N по обоим направлениям слоя
    a, b = np.meshgrid(L, L, indexing='ij'); return (b-a) if two else (a+b)
def ahead(u0, u1, w, r, n):                                       # u'' = -w u на сетке, w >= 0 колебания, w < 0 рост
    a, b = np.fft.fft2(u0), np.fft.fft2(u1)
    for _ in range(n-1): a, b = b, 2*b-a-r*r*w*b
    return b
def base(N, two, t):
    s, x = np.meshgrid(np.arange(N)/N, np.arange(N)/N, indexing='ij'); p = 2*np.pi
    f = np.cosh if two else np.cos
    return .02*np.cos(p*2*s)*np.cos(p*x)*f(p*t*np.sqrt(3 if two else 5))
def pair(N, two, rng, r=.5):
    h = 1/N; n = N; w = symbols(N, two); out = []                 # n шагов по r h дают t = 1/2
    for _ in range(2): out.append([base(N, two, j*r*h)+h**2*rng.uniform(-.5, .5, (N, N)) for j in (0, 1)])
    old = max(abs(out[0][j]-out[1][j]).max() for j in (0, 1))
    free = abs(np.fft.ifft2(ahead(*out[0], w, r, n)-ahead(*out[1], w, r, n)).real).max()
    return old, free
def bounded(N, two, M=1.):
    """наибольшая разница на t = 1/2 у двух точных записей: старые буквы H и H_t ближе h^2, на окне обе не больше M. По каждой волне."""
    d = 1/N**2; k = 2*np.pi*np.arange(1, min(N//2, 200)+1); a, b = np.meshgrid(k, k); w2 = (a**2-b**2) if two else -(a**2+b**2)
    lam = np.sqrt(np.maximum(w2, 0)); g = w2 > 0
    with np.errstate(over='ignore'): amp = np.minimum(d, 2*M/np.where(g, np.cosh(np.minimum(lam, 700)), 1))
    return (amp*np.where(g, np.cosh(np.minimum(lam, 700)/2), 1)).max()

if __name__ == '__main__':
    flat, curved = ricci(); print('Ric = 0 точно:', flat, ' кривизна не нуль:', curved); ok = flat and curved
    rng = np.random.default_rng(1); T = []
    print('   N  старые буквы | новая t=1/2: три времени, счёт вперёд | одно время, счёт вперёд')
    for N in (16, 32, 64, 128):
        o, f = pair(N, True, rng); _, c = pair(N, False, rng); T.append((f, c)); print(f'{N:4d}  {o:.1e}      | {f:.1e} | {c:.1e}')
    ok &= T[-1][0] > 1e6 and T[-1][1] < 1e-3
    print('граница M = 1 на окне 0 <= t <= 1, три времени:'); B = []
    for N in (64, 256, 1024, 4096, 16384):
        b = bounded(N, True); B.append(b); print(f'  старые буквы ближе {1/N**2:.1e}: новая на t = 1/2 отличается не больше {b:.1e}; оценка sqrt(2 M h^2) = {2**.5/N:.1e}')
        ok &= b <= 2**.5/N
    ok &= bool(np.all(np.diff(B) < 0))
    # сверка: записанные буквы верной записи и записи с источником; каждую доставку читают дважды
    N = 128; h = 1/N; r = .5; L = [base(N, True, .25+j*r*h) for j in (-1, 0, 1)]
    def res(L): return (L[2]-2*L[1]+L[0])/(r*h)**2+sum(sg*(np.roll(L[1], 1, ax)+np.roll(L[1], -1, ax)-2*L[1])/h**2 for ax, sg in ((0, 1), (1, -1)))
    good, bad = [], []
    for _ in range(2):
        e = [h**4*rng.uniform(-.5, .5, (N, N)) for _ in L]
        good.append(abs(res([l+d for l, d in zip(L, e)])).max()); bad.append(abs(res([L[0]+e[0], L[1]+e[1], L[2]+(r*h)**2+e[2]])).max())
    print('сверка, верная запись, два чтения: %.3f %.3f;  с источником 1: %.3f %.3f' % (*good, *bad))
    ok &= max(good) < .5*min(bad) and abs(bad[0]-bad[1]) < .05
    print('все ожидания выполнены:', bool(ok))
