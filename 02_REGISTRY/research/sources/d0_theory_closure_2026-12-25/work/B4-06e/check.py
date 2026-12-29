#!/usr/bin/env python3
"""Имя начала в регистре Q8: группа, знак энергии, масса при измельчении. Нужен numpy. Запуск: python3 -B check.py"""
import itertools, math
import numpy as np
np.seterr(all='ignore'); PHI = (1+math.sqrt(5))/2
def qm(a, b):
    a0, a1, a2, a3 = a; b0, b1, b2, b3 = b
    return np.array([a0*b0-a1*b1-a2*b2-a3*b3, a0*b1+a1*b0+a2*b3-a3*b2, a0*b2-a1*b3+a2*b0+a3*b1, a0*b3+a1*b2-a2*b1+a3*b0])
E = np.eye(4); L = [np.array([qm(E[r], x) for x in E]).T for r in range(4)]; R = [np.array([qm(x, E[r]) for x in E]).T for r in range(4)]
def commutant(gens):
    n = len(gens[0]); I = np.eye(n); M = np.vstack([np.kron(g, I)-np.kron(I, g.T) for g in gens]); u, s, v = np.linalg.svd(M); return v[(s > 1e-9).sum():].reshape(-1, n, n)
def names():
    J = np.array([[0, -1], [1, 0]]); X = np.array([[0, 1], [1, 0]]); D = np.diag([1, -1]); I2 = np.eye(2)
    for name, M in (('X', X), ('D', D)):
        K = [np.kron(J, np.eye(4))]+[np.kron(M, L[r]) for r in (1, 2, 3)]; C = commutant(K); Rs = [np.kron(I2, R[r]) for r in range(4)]
        inside = np.linalg.matrix_rank(np.vstack([C.reshape(len(C), -1)]+[r.reshape(1, -1) for r in Rs])); G = np.array([[np.trace(a.T@b)/8 for b in Rs] for a in Rs])
        rng = np.random.default_rng(1); u = rng.normal(size=4); u /= np.linalg.norm(u); g = sum(c*r for c, r in zip(u, Rs)); worst = 0
        for n in range(1, 6):
            for w in itertools.product(range(4), repeat=n):
                Kw = np.linalg.multi_dot([np.eye(8), np.eye(8)]+[K[r] for r in w])
                for i, j in itertools.combinations(range(4), 2):
                    a = K[i]@K[j]-K[j]@K[i]; worst = max(worst, abs(np.trace(a.T@Kw)-np.trace(a.T@g@Kw@g.T))/16)
        print(f'1) вариант {name}: не меняют команд {len(C)} независимых матриц, это правые сдвиги имени: {inside == 4 == len(C)}; их форма следа {np.round(np.linalg.eigvalsh(G), 6)}; сдвиг счёта (Кв8) на 1364 словах {worst:.1e}')
    e = np.eye(2); u = [np.outer(e[a], e[b]) for a in range(2) for b in range(2)]
    print('   два имени без Q8: команды M_2 на столбце, перестановочных матриц', len(commutant(u)), '; на самих показаниях правые сдвиги M_2 с формой следа', np.round(np.linalg.eigvalsh([[np.trace(a@b) for b in u] for a in u]), 3))
def energy():
    e = np.array([1, -1, -1, -1.]); kin = lambda s: [2*e[0]*e[i]*s for i in range(1, 4) for _ in range(3)]
    print('2) квадрат скорости у 9 пространственных чисел новой связи (у гравитона знак -1):', sorted({int(np.sign(x)) for x in kin(1)}), '; у поворотов с бустами было 9 плюсов и 9 минусов (B4-06г)')
    rng = np.random.default_rng(0); T = [];
    for _ in range(2000):
        F = rng.normal(size=(3, 4, 4)); F = F-F.transpose(0, 2, 1); Fu = np.einsum('iab,a,b->iab', F, e, e); T.append(-np.einsum('ib,ib->', F[:, 0], Fu[:, 0]*e[0]*1.)+np.einsum('iab,iab->', F, Fu)/4)
    print('   плотность энергии на 2000 случайных полях, наименьшая %.3f' % min(T))
EL = [s*E[r] for r in range(4) for s in (1, -1)]; ix = lambda q: next(i for i, x in enumerate(EL) if np.allclose(x, q)); MUL = np.array([[ix(qm(a, b)) for b in EL] for a in EL]); INV = np.array([ix(a*np.array([1, -1, -1, -1])) for a in EL])
def lattice(k, cold, N=6, sweeps=60, seed=2):
    """Решётка N^4, на рёбрах имена Q8, вес phi^(-k) за клетку, где имя не вернулось. Доля невернувшихся."""
    rng = np.random.default_rng(seed); U = np.zeros((4,)+(N,)*4, int) if cold else rng.integers(8, size=(4,)+(N,)*4); par = np.indices((N,)*4).sum(0) % 2; w = PHI**-k; out = []
    sh = lambda A, d, s: np.roll(A, -s, axis=d)
    def staple(d):
        st = []
        for t in range(4):
            if t == d: continue
            st.append(MUL[MUL[sh(U[t], d, 1), INV[sh(U[d], t, 1)]], INV[U[t]]])
            D = sh(U[t], t, -1); st.append(MUL[MUL[INV[sh(D, d, 1)], INV[sh(U[d], t, -1)]], D])
        return st
    for n in range(sweeps):
        for d in range(4):
            for p in (0, 1):
                W = np.ones((N,)*4+(8,))
                for s in staple(d): W *= np.where(np.arange(8) == INV[s][..., None], 1, w)
                c = W.cumsum(-1); new = (rng.random((N,)*4)[..., None]*c[..., -1:] > c).sum(-1); U[d] = np.where(par == p, new, U[d])
        if n >= sweeps//2: out.append(np.mean([(MUL[U[d], s] != 0).mean() for d in range(4) for s in staple(d)]))
    return np.mean(out)
def masses():
    print('3) имена Q8, 6^4 мест, вес phi^(-k) за невернувшееся имя: доля невернувшихся из беспорядка и из порядка, ведущая оценка m*h')
    for k in range(1, 9):
        p = PHI**-k; c = (1-p)/(1+7*p); a, b = lattice(k, False), lattice(k, True); print(f'   k = {k}: {a:.4f} и {b:.4f}', f'; клетка отдельно {7*p/(1+7*p):.4f}, m*h ~ {-4*math.log(c):.1f}' if abs(a-b) < .02 and a > .3 else '; порядок: имена почти везде возвращаются' if max(a, b) < .1 else '; ответ зависит от начала')
def running():
    need = 11*math.log(2)/(3*math.pi**2); print(f'4) непрерывные сдвиги: чтобы масса осталась конечной, вес beta должен расти на {need:.4f} при каждом делении шага пополам')
    for step in (0, need/2, need, 2*need): print(f'   рост {step:.4f}: масса в старых единицах после 10 делений умножается на {2**10*math.exp(-3*math.pi**2/11*step*10):.3g}')
if __name__ == '__main__': names(); energy(); masses(); running()
