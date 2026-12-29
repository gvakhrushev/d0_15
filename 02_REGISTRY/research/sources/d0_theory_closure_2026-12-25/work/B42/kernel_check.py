"""К B42. Проверка B4-09/SHORT_KERNEL_RU.md на своих строках (B14/lat.py через B31/margin_check.py): формула строки y и лемма.
Берутся только строки связи и y одной мерки, 28 на замену. Неизвестных 45: e 16, Phi 1, y 4, K 24."""
import os, sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', d) for d in ('B14', 'B31')]; from symbol_check import *
def subs(N, d=1):
    """v_i -> v_i + n u, пары (i, j) со знаком: наборы из доказательства, шаги 1-5, для одного u = ось 0. Волны берутся с sin k_0 не 0."""
    I_ = np.eye(4, dtype=int); o = {}
    for u in range(d):
        V = [i for i in range(4) if i != u]
        for n in N:
            for i in V: A = I_.copy(); A[u, i] += n; o[tuple(A.ravel())] = A
            for i, j in itertools.permutations(V, 2):
                for s in (1, -1):
                    A = I_.copy(); A[j, i] += s; A[u, i] += n; o[tuple(A.ravel())] = A
    return list(o.values())
def yrow(E, k, v):
    """Сумма по r b^r(X_rt) по формуле раздела 2 SHORT_KERNEL."""
    b = np.linalg.inv(E); z = v[:16].reshape(4, 4)+v[16]*E; K = np.einsum('rp,pab->rab', v[21:].reshape(4, 6), GEN); s, C, c, S = np.sin(k), np.cos(k), np.cos(k/2), np.sin(k/2); o = np.zeros(4, complex)
    for t in range(4):
        for r in range(4):
            if r != t:
                h = lambda r, t: 4*C[r]*c[t]*K[t]@E[:, r]-2*s[r]*S[t]*K[t]@E[:, t]
                o[t] += b[r]@(2j*(s[r]*(1+C[t])*z[:, t]-s[t]*(1+C[r])*z[:, r])-(h(r, t)-h(t, r)))
    return o
def gram(S_, k, rows):
    G = np.zeros((45, 45), complex)
    for A, X, M in S_.D:
        Q = np.tensordot(np.exp(-1j*(X@(A.T@k))), M, 1)[rows]
        for rev in (False, True): R = Q@letters(A, k, rev); G += np.conj(R.T)@R
    return np.sqrt(np.maximum(np.linalg.eigvalsh(G), 0))
if __name__ == '__main__':
    ok = True; rng = np.random.default_rng(1); L = subs(range(-2, 4)); fr = {'случайный': I4+.25*np.random.default_rng(11).normal(size=(4, 4)), 'оси, шаг 0 световой': np.array([[1, 0, 0, 1.], [1, 1, 0, 0], [0, 0, 1, 0], [0, 1, 0, 1]]), 'обычные оси': np.eye(4)}
    for nm, E in fr.items():
        F = Full(E); w = 0; q = []
        for _ in range(4):   # связь стоит в середине ребра или в его начале: берём тот множитель, при котором совпадает
            k = rng.uniform(-3, 3, 4); R = F(k)[17:21]; B = []
            for p in (0, .5, -.5):
                P = np.concatenate([np.ones(21), np.repeat(np.exp(1j*p*k), 6)]); Y = np.array([yrow(E, k, np.eye(45)[i]*P[i]) for i in range(45)]).T
                for T in (Y, E.T@Y, b_ @ Y if (b_ := np.linalg.inv(E)) is not None else Y, b_.T@Y): a = np.vdot(T, R)/np.vdot(T, T); B.append(np.linalg.norm(R-a*T)/np.linalg.norm(R))
            w = max(w, min(B))
        S_ = Sys(E, L); ks = [np.array(v, float) for v in ([np.pi/2, 0, 0, 0], [np.pi/2, np.pi, np.pi, 0], [2*np.pi/3, 0, np.pi, 2*np.pi/3], [.5, 0, 0, 0], [np.pi-.4, np.pi, np.pi, np.pi])]+[np.r_[rng.uniform(.5, 2.6), rng.uniform(-3, 3, 3)] for _ in range(5)]
        r = [gram(S_, k, slice(17, 45)) for k in ks]; ya = [gram(S_, k, slice(17, 21)) for k in ks[:4]]; pr = gram(S_, np.array([np.pi, 0, 0, np.pi]), slice(17, 45))
        lo = max(v[5] for v in r); hi = min(v[6] for v in r); print(f'{nm}: формула строки y, расхождение {w:.0e}; замен {len(L)}; строки связи и y: шестое до {lo:.0e}, седьмое от {hi:.2f}; одни строки y: нулей {sorted({int((v < 1e-5).sum()) for v in ya})}; точка чётности: нулей {int((pr < 1e-5).sum())}', flush=True); ok &= w < 1e-8 and lo < 1e-5 and hi > .05
    print('все ожидания выполнены:', bool(ok))
