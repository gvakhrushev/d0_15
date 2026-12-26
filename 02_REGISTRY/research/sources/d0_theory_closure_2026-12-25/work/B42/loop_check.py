"""К B42. Предложение 2 из B4-09/LARGE_STEP_RU.md: разность строк y при двух коротких путях для одного составного ребра. Строки из B14/lat.py, повороты произвольные.
Ожидаем: формула верна для одного направления обхода, а строка счёта складывает оба, и при больших поворотах это разные числа."""
from recode_check import *
def coef(R): K = cay(R); return np.array([K[tuple(np.argwhere(m)[0])]/m[tuple(np.argwhere(m)[0])] for m in GEN])
if __name__ == '__main__':
    rng = np.random.default_rng(2); ok = True
    for n in (1, 2):
        for sz in (.001, .1, .8):
            E = I4+.2*rng.normal(size=(4, 4)); U_ = {}
            def link(q, a):   # перенос вдоль прежнего шага a из q
                k = (tuple(q), a)
                if k not in U_: U_[k] = rot(np.einsum('p,pab->ab', sz*rng.normal(size=6), GEN))
                return U_[k]
            def path(q, steps):
                R = I4; q = np.array(q)
                for a in steps: R = R@link(q, a); q[a] += 1
                return R
            G = Torus((5, 5, 5, 5)); A = np.eye(4, dtype=int); A[0, 1] = n   # u = ось 0, w = v + n u стоит на месте оси 1
            c = np.array([2, 2, 2, 2]); X = G.X-c; w = np.zeros((G.N, 4, 6)); e = np.broadcast_to(E@A, (G.N, 4, 4)).copy(); ip = i0 = None
            for i, x in enumerate(X):
                if not x.any(): i0 = i
                if (x == [1, 0, 0, 0]).all(): ip = i
                q = A@x
                for a in range(4): w[i, a] = coef(path(q, [0]+[1]+[0]*(n-1)) if a == 1 else link(q, a))
            r = []
            for st in ([1]+[0]*n, [0, 1]+[0]*(n-1)): w[ip, 1] = coef(path([1, 0, 0, 0], st)); r.append(G.grad(e, np.zeros(G.N), np.zeros((G.N, 4)), w)[3][i0])
            U = link([0, 0, 0, 0], 0); Fu = path([1, 0, 0, 0], [0, 1]); Fv = path([1, 0, 0, 0], [1, 0]); F = Fu@np.linalg.inv(Fv); Eu, Ew = E[:, 0], E[:, 1]+n*E[:, 0]; b = np.linalg.inv(E@A)[1]; dE = abs(np.linalg.det(E)); row = Eu@(r[1]-r[0])
            P = path([0, 0, 0, 0], [0, 1]+[0]*(n-1)); Uf = link([n, 1, 0, 0], 0); hs, Hs = [], []
            for st in ([1]+[0]*n, [0, 1]+[0]*(n-1)):
                Pp = path([1, 0, 0, 0], st); H = P@Uf@np.linalg.inv(Pp)@np.linalg.inv(U); Hs.append(H); hs.append((Ew+P@Ew)/2+P@(Eu+Uf@Eu)/2-H@((Eu+U@Eu)/2+U@(Ew+Pp@Ew)/2))
            one = b@(hs[1]-hs[0]); f = np.linalg.solve(U, Eu); prop = b@(U@(I4-np.linalg.inv(F))@(f+Eu+Ew))/2; both = b@((I4+np.linalg.inv(Hs[1]))@hs[1]-(I4+np.linalg.inv(Hs[0]))@hs[0])
            print(f'n = {n}, размах {sz}: один обход, формула предложения 2 расходится на {abs(abs(one)-abs(prop)):.0e}; строка счёта {row/dE*32:.9f}; два направления обхода {both:.9f}; удвоенная формула предложения 2: {2*one:.9f}'); ok &= abs(abs(one)-abs(prop)) < 1e-8*max(1, abs(one)) and abs(row/dE*32-both) < 1e-6*max(1, abs(both)) and (sz < .8 or abs(both-2*one) > .1)
    print('все ожидания выполнены:', bool(ok))
