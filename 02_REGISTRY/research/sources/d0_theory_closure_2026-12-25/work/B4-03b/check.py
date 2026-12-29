#!/usr/bin/env python3
"""Проверка к теореме о связи: места прихода и неизменность старых показаний заменяют условие (У2).
Нужен numpy. Запуск: python3 -B check.py (несколько секунд)."""
import itertools
import numpy as np
ETA = np.diag([1., -1, -1, -1]); I4 = np.eye(4); PAIRS = list(itertools.combinations(range(4), 2)); SG = list(itertools.product((1, -1), repeat=2))
GEN = []
for a, b in PAIRS:
    m = np.zeros((4, 4)); m[a, b] = ETA[b, b]; m[b, a] = -ETA[a, a]; GEN.append(m)
GEN = np.array(GEN); rng = np.random.default_rng(5)
def rot(K): return np.linalg.solve(I4-K/2, I4+K/2)
def unit(r, s=1): v = [0]*4; v[r] = s; return tuple(v)
def add(*v): return tuple(map(sum, zip(*v)))

def expansion():
    """1) точная разность мест прихода против ведущей формулы при рваной связи"""
    A = .3*rng.normal(size=(4, 4, 4)); E0 = I4+.2*rng.normal(size=(4, 4)); bump = {}
    def om(x, r):                                   # независимое случайное число на каждом ребре
        if (x, r) not in bump: bump[x, r] = np.einsum('p,pab->ab', rng.uniform(-1, 1, 6), GEN)
        return bump[x, r]
    jag = {}
    def th(x, h):                                   # липшицев репер с рваной первой разностью
        if x not in jag: jag[x] = rng.uniform(-1, 1, (4, 4))
        return E0+np.einsum('abi,i->ab', A, h*np.array(x))+h*jag[x]
    for n in (8, 32, 128, 512, 2048):
        h = 1/n; worst = 0
        for r, t in itertools.permutations(range(4), 2):
            for s, u in SG:
                def step(x, d, g):
                    lo = x if g > 0 else add(x, unit(d, -1)); return om(lo, d), add(x, unit(d, g))
                def path(d1, g1, d2, g2):
                    o = (0,)*4; w1, m = step(o, d1, g1); w2, z = step(m, d2, g2); R1 = rot(g1*h*w1); R2 = R1@rot(g2*h*w2)
                    D = g1*h/2*(th(o, h)[:, d1]+R1@th(m, h)[:, d1])+g2*h/2*(R1@th(m, h)[:, d2]+R2@th(z, h)[:, d2])
                    return D, w1, w2, m, z
                D1, wr, wt2, mr, z = path(r, s, t, u); D2, wt, wr2, mt, _ = path(t, u, r, s); o = (0,)*4; T = th(o, h)
                lead = .5*(wr-wr2)@T[:, r]+.5*(wt2-wt)@T[:, t]+s*u*(wr@T[:, t]-wt@T[:, r])
                q = lambda x, d: th(x, h)[:, d]/h
                lead = lead+s/2*(q(mr, r)-q(mt, r)+q(o, r)-q(z, r))+u/2*(q(z, t)-q(o, t)+q(mr, t)-q(mt, t))
                worst = max(worst, abs((D1-D2)/h**2-lead).max())
        print(f'   n = {n:4}: отличие {worst:.2e}, умноженное на n {worst*n:.2f}')

def rows(e, k):
    """Строки четырёх знаков (96 x 24) и трёх соотношений (72 x 24) в точке k."""
    G = np.einsum('pab,bq->paq', GEN, e); C, S = np.cos(k/2), np.sin(k/2); four, three = [], []
    def row(terms):
        M = np.zeros((4, 24), complex)
        for c, d, q in terms: M[:, 6*d:6*d+6] += c*G[:, :, q].T
        return M
    for r, t in PAIRS:
        for s, u in SG:
            p, q = np.exp(.5j*s*k[r]), np.exp(.5j*u*k[t])
            four.append(row([(.5*p*(1-q*q), r, r), (.5*q*(p*p-1), t, t), (s*u*p, r, t), (-s*u*q, t, r)]))
        three += [row([(S[r], t, t), (-S[t], r, t)]), row([(S[r], t, r), (-S[t], r, r)]), row([(C[t], r, t), (-C[r], t, r)])]
    return np.vstack(four), np.vstack(three)
def symbol():
    """2) ядро: равенство двух систем и его место"""
    dev = 0; full = 1e9; part = 0; near = []
    for _ in range(300):
        e = I4+.3*rng.normal(size=(4, 4))
        if abs(np.linalg.det(e)) < .2: continue
        for zeros in range(5):
            k = rng.uniform(-2.6, 2.6, 4); k[rng.permutation(4)[:zeros]] = np.pi
            F, T = rows(e, k); dev = max(dev, abs(F.conj().T@F-4*(T.conj().T@T)).max()); sv = np.linalg.svd(T, compute_uv=False)[-1]
            if zeros < 2: full = min(full, sv)
            else: part = max(part, sv)
    print(f'   четыре знака против трёх соотношений: {dev:.1e}')
    print(f'   наименьшее сингулярное число: не больше одной координаты pi -> не меньше {full:.3f}; две и больше -> не больше {part:.1e}')
def doubling():
    """3) удвоение частоты на сетке кратных pi/8"""
    m = 16; Z = {k for k in itertools.product(range(m), repeat=4) if sum(v == m//2 for v in k) >= 2}
    dbl = lambda A, q: {tuple(q*v % m for v in k) for k in A}
    for q in (2, 4):
        A1 = Z & dbl(Z, q); A2 = Z & dbl(A1, q); print(f'   измельчение в {q} раза: ложных частот {len(Z)}, после второй записи {len(A1)}, после третьей {len(A2)}')
def example():
    """4) ложная связь: e = I, поворот в плоскости 12 со знаком (-1)^(x1+x2) на рёбрах 1 и 2"""
    J = GEN[PAIRS.index((1, 2))]; h = 1/16; bad = 0; amp = .7
    def w(x, d): return amp*(-1)**(x[1]+x[2])*J if d in (1, 2) else 0*J
    for x in itertools.product(range(2), repeat=4):
        for r, t in itertools.permutations(range(4), 2):
            for s, u in SG:
                def path(d1, g1, d2, g2):
                    lo = x if g1 > 0 else add(x, unit(d1, -1)); m = add(x, unit(d1, g1)); lo2 = m if g2 > 0 else add(m, unit(d2, -1))
                    R1 = rot(g1*h*w(lo, d1)); R2 = R1@rot(g2*h*w(lo2, d2)); return g1*h/2*(I4+R1)[:, d1]+g2*h/2*(R1+R2)[:, d2], R2
                D1, R1 = path(r, s, t, u); D2, R2 = path(t, u, r, s); bad = max(bad, abs(D1-D2).max(), abs(R1-R2).max())
    x = (0,)*4; two = rot(h*w(x, 1))@rot(h*w(add(x, unit(1)), 1))
    print(f'   расхождение мест прихода и поворотов на всех петлях {bad:.1e}; связь на ребре {amp}; двойное ребро даёт {abs(two-I4).max():.1e}')
if __name__ == '__main__':
    np.seterr(all='ignore')                         # ложные предупреждения умножения матриц на macOS
    print('1) места прихода при рваной связи и рваных первых разностях:'); expansion()
    print('2) какие колебания связи места прихода не видят:'); symbol()
    print('3) неизменность старых показаний:'); doubling()
    print('4) пример невидимого колебания:'); example()
