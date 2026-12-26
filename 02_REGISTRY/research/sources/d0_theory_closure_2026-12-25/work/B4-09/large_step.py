"""К LARGE_STEP_RU.md. Без аргумента: тождество разности путей и поиск на ячейке 1x1x1x2; search: весь поиск; records ПУТЬ: записи B18, ПУТЬ есть папка work второго агента.
 Постоянный репер, буквы K, y любого размера, ячейка повторяется. Строки связи, y, e, Phi при заменах шагов x = A p.
Соседи берутся по модулю ячейки, буква нового шага есть произведение прежних переносов по короткому пути. Счёт строк свой, по формуле петли (Ск21-23)."""
import os, sys, itertools
for v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'VECLIB_MAXIMUM_THREADS'): os.environ.setdefault(v, '1')
import time
import numpy as np
from concurrent.futures import ProcessPoolExecutor
np.seterr(all='ignore')
ETA = np.diag([1., -1, -1, -1]); I4 = np.eye(4); PAIRS = list(itertools.combinations(range(4), 2))
GEN = np.zeros((6, 4, 4))
for n, (a, b) in enumerate(PAIRS): GEN[n, a, b] = ETA[b, b]; GEN[n, b, a] = -ETA[a, a]
T = lambda m: np.swapaxes(m, -1, -2)
mv = lambda m, v: (m @ v[..., None])[..., 0]
inv = lambda R: ETA @ T(R) @ ETA
def rot(w): K = np.tensordot(w, GEN, (-1, 0)); return np.linalg.solve(I4 - K / 2, I4 + K / 2)
class Cell:
    def __init__(s, shape): s.shape = np.array(shape); s.X = np.array(list(itertools.product(*map(range, shape)))); s.N = len(s.X); s.mul = np.array([int(np.prod(shape[i + 1:])) for i in range(4)])
    def at(s, X): return (X % s.shape) @ s.mul
    def step(s, R, x, v, order):
        """Перенос из x в x + v: v целый, шаги по осям в порядке order. R (C, N, 4, 4, 4)."""
        P = np.broadcast_to(I4, R[:, :, 0].shape)
        for r in order:
            for _ in range(abs(int(v[r]))):
                g = int(np.sign(v[r]))
                if g > 0: P = P @ R[:, s.at(x), r]; x = x + I4[r].astype(int)
                else: x = x - I4[r].astype(int); P = P @ inv(R[:, s.at(x), r])
        return P
    def rows(s, e, y, w, A=None, order=(0, 1, 2, 3), f=None):
        """Строки K (C,N,4,6), y (C,N,4), e (C,N,4,4), Phi (C,N) при постоянном e; множитель 1/32 опущен."""
        A = np.eye(4, dtype=int) if A is None else np.array(A); C = len(w); N = s.N; R0 = rot(w); ea = e @ A; b = np.linalg.inv(ea); d = np.linalg.det(ea); X = s.X
        ty = R0.dtype; U, V = {}, {}
        for r in range(4):
            R = s.step(R0, X, A[:, r], order); z = s.at(X - A[:, r]); U[r, 1] = R; U[r, -1] = inv(R[:, z])
            for g in (1, -1): V[r, g] = g * (ea[:, r] + mv(U[r, g], np.broadcast_to(ea[:, r], (C, N, 4)))) / 2
        gK = np.zeros((C, N, 4, 4, 4), ty); gy = np.zeros((C, N, 4), ty); ge = np.zeros((C, N, 4, 4), ty); at = {(r, g): np.zeros((C, N, 4), ty) for r in range(4) for g in (1, -1)}; aB = {k: np.zeros((C, N, 4, 4), ty) for k in at}
        for r, t in itertools.permutations(range(4), 2):
            for g, u in itertools.product((1, -1), repeat=2):
                a, c = s.at(X + g * A[:, r]), s.at(X + u * A[:, t]); B1, v1, B2, v2, B3, v3, B4, v4 = U[r, g], V[r, g], U[t, u][:, a], V[t, u][:, a], U[t, u], V[t, u], U[r, g][:, c], V[r, g][:, c]
                Po, p, Q, q = B1 @ B2, v1 + mv(B1, v2), B3 @ B4, v3 + mv(B3, v4); Qi = inv(Q); H = Po @ Qi; wv = p - mv(H, q); W = g * u * d * (np.outer(b[r], b[t]) - np.outer(b[t], b[r])); XX = H @ ETA + wv[..., None] * y[..., None, :]
                l = (W * XX).sum((-1, -2)); ge += l[..., None, None] * b.T - (W @ T(XX) @ b.T + W.T @ XX @ b.T); gy += mv(W.T, wv)
                pb = mv(W, y); Ab = W @ ETA - pb[..., None] * q[..., None, :]; qb = -mv(T(H), pb); Pb = Ab @ T(Qi); Qb = -T(H) @ Ab @ T(Qi)
                def add(k, idx, Bb, vb):
                    if idx is None: aB[k] += Bb; at[k] += vb
                    else: aB[k][:, idx] += Bb; at[k][:, idx] += vb
                add((r, g), None, Pb @ T(B2) + pb[..., None] * v2[..., None, :], pb); add((t, u), a, T(B1) @ Pb, mv(T(B1), pb)); add((t, u), None, Qb @ T(B4) + qb[..., None] * v4[..., None, :], qb); add((r, g), c, T(B3) @ Qb, mv(T(B3), qb))
        gP = np.zeros((C, N), ty)
        for r in range(4):
            for g in (1, -1):
                Bb = aB[r, g] + g / 2 * at[r, g][..., None] * ea[:, r]; ge[..., r] += g / 2 * at[r, g]; z = s.at(X + g * A[:, r]); E = ge[..., r]; E[:, z] += g / 2 * mv(T(U[r, g]), at[r, g]); l = (Bb * U[r, g]).sum((-1, -2)); gP -= l; gP[:, z] += l
                if g > 0: gK[:, :, r] += Bb @ T(U[r, g])                 # вариация dR = X R, X из алгебры
                else: E = gK[:, :, r]; E[:, s.at(X - A[:, r])] -= T(U[r, g]) @ Bb
        return np.einsum('cnrab,pab->cnrp', gK, GEN), gy, ge, gP
S1 = [np.eye(4, dtype=int)] + [np.eye(4, dtype=int) + n * np.outer(I4[a], I4[b]).astype(int) for a, b in itertools.permutations(range(4), 2) for n in (1, -1)]
S2 = S1 + [np.eye(4, dtype=int) + n * np.outer(I4[a], I4[b]).astype(int) for a, b in itertools.permutations(range(4), 2) for n in (2, 3)]
# поиск: res строки при всех заменах из S1 в двух порядках пути и условие на размах; lm шаги Левенберга-Марквардта; info обход клетки и старый поворот
def res(C,e,v,L,c,part=(0, 1, 2, 3)):
    n=C.N; m=len(v); y=v[:,:4*n].reshape(m,n,4); w=v[:,4*n:].reshape(m,n,4,6); o=[]
    for A,od in L:
        r=C.rows(e,y,w,A,od); o+=[r[i].reshape(m,-1)/32 for i in part]
    o.append((((w**2).sum((1,2,3))/n-c**2)/c)[:,None]); return np.concatenate(o,1)
def lm(C,e,v,L,c,it=80):
    mu=1e-2; f=lambda V:res(C,e,V,L,c); r=f(v[None])[0]; F=r@r; n=len(v)
    for k in range(it):
        J=np.concatenate([f(v+1e-30j*np.eye(n)[i:i+56]).imag/1e-30 for i in range(0,n,56)]).T; A=J.T@J; b=J.T@r
        for _ in range(8):
            d=np.linalg.solve(A+mu*np.eye(n),-b); r2=f((v+d)[None])[0]; F2=r2@r2
            if F2<F: break
            mu*=5
        else: break
        done=(F-F2)<1e-5*F; v,r,F=v+d,r2,F2; mu=max(mu/5,1e-13)
        if F<1e-22 or (done and k>15): break
    return v,F**.5
def info(C,w):
    R=rot(w)[None] if w.ndim==3 else rot(w); X=C.X; cur=0; old=0
    for r in range(4):
        old=max(old,abs(R[:,:,r]@R[:,C.at(X+I4[r].astype(int)),r]-I4).max())
        for t in range(r):
            cur=max(cur,abs(R[:,:,r]@R[:,C.at(X+I4[r].astype(int)),t]-R[:,:,t]@R[:,C.at(X+I4[t].astype(int)),r]).max())
    return cur,old
def job(a):
    sh,fr,c,sd,full=a; C=Cell(sh); rng=np.random.default_rng([sd,fr,int(100*c)]+list(sh)); e=I4 if fr==0 else I4+.25*np.random.default_rng(100+fr).normal(size=(4,4)); n=C.N
    L=[(A,o) for A in (S1 if full else S1[:1]) for o in ((0,1,2,3),(3,2,1,0))[:1 if (abs(A).sum()==4) else 2]]
    v=np.concatenate([.1*rng.normal(size=4*n),.25*c*rng.normal(size=24*n)]); t=time.time(); v,f=lm(C,e,v,L,c); w=v[4*n:].reshape(1,n,4,6); return a,f,abs(v[:4*n]).max(),abs(w).max(),*info(C,w),time.time()-t
def two_paths():
    """Вклад петли (w, u) в строку y при двух путях обратного шага, w = v + n u: разность равна -U (1 - F^-1) z / 2, z = U^-1 E_u + E_u + E_w."""
    rng = np.random.default_rng(5); E = I4 + .2 * rng.normal(size=(4, 4)); R = {}; m = 0
    def L(x, r): return R.setdefault((tuple(x), r), rot(.7 * rng.normal(size=6)))
    def path(x, seq):
        x = np.array(x); M = np.eye(4)
        for r in seq: M = M @ L(x, r); x = x + I4[r].astype(int)
        return M, x
    for n in (1, 2, 3):
        x = np.zeros(4, int); p = x + I4[0].astype(int); Eu, Ew = E[:, 0], E[:, 1] + n * E[:, 0]; U = L(x, 0); P, q = path(x, [0, 1] + [0] * (n - 1)); Uf = L(q, 0); h = []
        for s in ([1] + [0] * n, [0, 1] + [0] * (n - 1)): Pp, _ = path(p, s); H = P @ Uf @ inv(Pp) @ inv(U); h.append((Ew + P @ Ew) / 2 + P @ (Eu + Uf @ Eu) / 2 - H @ ((Eu + U @ Eu) / 2 + U @ (Ew + Pp @ Ew) / 2))
        F = path(p, [0, 1])[0] @ inv(path(p, [1, 0])[0]); z = inv(U) @ Eu + Eu + Ew; m = max(m, abs(h[0] - h[1] + U @ (I4 - inv(F)) @ z / 2).max())
    return m
def no_curvature():
    """Предложение 3. Вклад петли (w, t) в строку y вместе с обратной петлёй: S = (1 + H^-1) A - (1 + H) B. Два пути P' и оба порядка опоры; сумма изменений против (F + F^-1 - 2)(U^-1 E_w0 - E_w0 - 2 E_t)."""
    rng = np.random.default_rng(6); E = I4 + .2 * rng.normal(size=(4, 4)); R = {}; m = [0, 0]
    def L(x, r): return R.setdefault((tuple(x), r), rot(.7 * rng.normal(size=6)))
    def path(x, seq):
        x = np.array(x); M = np.eye(4)
        for r in seq: M = M @ L(x, r); x = x + I4[r].astype(int)
        return M, x
    for t, rest in (([0], []), ([0], [2]), ([0], [0]), ([0], [1, 2]), ([2], []), ([2], [3]), ([2, 3], [0]), ([1], [0, 3])):
        x = np.zeros(4, int); U, p = path(x, t); Et = E[:, t].sum(1); seq = ([0, 1] + rest, [1, 0] + rest); Ew0 = E[:, seq[0]].sum(1); Ew = Ew0 + Et
        def S(i, j):                                                     # i: путь P и опоры, j: путь P'
            Po, q = path(x, t + seq[i]); Uf, _ = path(q, t); Pp, _ = path(p, seq[j] + t); H = Po @ Uf @ inv(Pp) @ inv(U); A = Ew + Po @ Ew + Po @ Et + Po @ Uf @ Et; B = Et + U @ Et + U @ Ew + U @ Pp @ Ew; h2 = (Ew + Po @ Ew + Po @ (Et + Uf @ Et) - H @ (Et + U @ Et + U @ (Ew + Pp @ Ew)))
            m[1] = max(m[1], abs((I4 + inv(H)) @ A - (I4 + H) @ B - (I4 + inv(H)) @ h2).max() / max(1, abs((I4 + inv(H)) @ A).max())); return (I4 + inv(H)) @ h2
        F = path(p, seq[1])[0] @ inv(path(p, seq[0])[0]); d = inv(U) @ (S(0, 1) - S(0, 0) + S(1, 0) - S(1, 1)); z = (F + inv(F) - 2 * I4) @ (inv(U) @ Ew0 - Ew0 - 2 * Et); m[0] = max(m[0], abs(d - z).max() / abs(S(0, 0)).max() / max(1, abs(F).max(), abs(inv(U)).max()))
    return m
def record(a):
    """Две ступени B18: своя сетка и другие шаги, строки связи и y."""
    import tower3 as t3
    fr, c, sd = a; sh = (1, 1, 4, 4); rng = np.random.default_rng([sd, fr, int(100 * c)]); e = np.eye(4) if fr == 0 else t3.random_e(np.random.default_rng(100 + fr), .25)
    S = t3.Sys(sh, e, c, 2); v, f = t3.solve(S, np.concatenate([.1 * rng.normal(size=64), .25 * c * rng.normal(size=384)]), it=60); y = v[:64].reshape(1, 16, 4); w = v[64:].reshape(1, 16, 4, 6); Q = [(Cell(sh), y, w)]; T1 = S.tor(sh, 1); s2, y2, w2 = t3.coarse(T1.X, T1.nb, sh, y, w); Q.append((Cell(s2), y2, w2))
    g = lambda q, A, o: max(abs(r).max() / 32 for r in q[0].rows(e, q[1], q[2], A, o)[:2]); return a, f**.5, [g(q, S1[0], (0, 1, 2, 3)) for q in Q], [max(g(q, A, o) for A in S1[1:] for o in ((0, 1, 2, 3), (3, 2, 1, 0))) for q in Q]
if __name__ == '__main__':
    k = sys.argv[1] if len(sys.argv) > 1 else ''
    if k == 'records':
        for b in ('B14', 'B18'): sys.path.insert(0, os.path.join(sys.argv[2], b))
        print('репер, размах, старт | остаток B18 | своя сетка: мелкий, старый | другие шаги: мелкий, старый')
        with ProcessPoolExecutor(3) as ex:
            for r in ex.map(record, [(1, .3, 1), (1, .3, 3), (1, 1., 2), (1, 1., 3), (0, 1., 1), (0, 1., 3)]): print(r[0], '| %.0e | %.0e %.0e | %.1e %.1e' % (r[1], *r[2], *r[3]), flush=True)
        sys.exit()
    if not k: print('тождество разности путей: %.0e; тождество предложения 3: %.0e, запись S: %.0e' % (two_paths(), *no_curvature()))
    J = [((1, 1, 1, 2), fr, c, sd, 1) for fr in (0, 1) for c in (.3, 1.) for sd in range(2)]
    if k == 'search': J = [(sh, fr, c, sd, 1) for sh in ((1, 1, 2, 2), (1, 1, 1, 4)) for fr in (0, 1) for c in (.3, 1., 2.) for sd in range(3)] + [((1, 2, 2, 2), fr, 1., 0, 1) for fr in (0, 1)]
    print('ячейка, репер, размах, старт | остаток | y | K | обход клетки минус 1 | старый поворот минус 1')
    with ProcessPoolExecutor(5) as ex:
        for r in ex.map(job, J): print(r[0][:4], '|', ' | '.join('%.1e' % x for x in r[1:6]), flush=True)
