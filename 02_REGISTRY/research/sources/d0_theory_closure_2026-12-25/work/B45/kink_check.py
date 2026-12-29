"""К B45. Излом метрики на поверхности u = 0: волна без источника, волна с источником, времениподобная стена. Строки из B14/lat.py, замены шагов как в B42.
Поля зависят от одной формы u = h (2 x0 - x1 + x2) - h/3, поэтому строки зависят только от слоя m = 2 x0 - x1 + x2."""
import os, sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', d) for d in ('B14', 'B31', 'B41', 'B42')]; from recode_check import *
from scipy.linalg import expm
s2 = 2**.5
M = np.array([[2., -1, 1, 0], [.3, 1, 0, .2], [0, .4, 1, .3], [.1, 0, -.2, 1]])   # du, dv, dX, dY через шаги сетки
def wave(a, b):
    def th(u): F, G = 1+a*max(u, 0), 1+b*max(u, 0); return np.array([[1/s2, 1/s2, 0, 0], [1/s2, -1/s2, 0, 0], [0, 0, F, 0], [0, 0, 0, G]])
    def om(X, Y):   # связь на u > 0: d(F dX) = a du dX
        n = np.array([1, 1, 0, 0])/s2; k = np.array([1, -1, 0, 0])/s2; o = np.zeros((4, 4))   # du = (t0+t1)/sqrt2
        for i, c in ((2, a*X), (3, b*Y)): o[i] += c*n; o[0, i] += c/s2; o[1, i] -= c/s2
        return o
    return th, om
def wall(a):
    def th(u): return np.array([[0, 1., 0, 0], [1, 0, 0, 0], [0, 0, 1+a*max(u, 0), 0], [0, 0, 0, 1]])
    def om(X, Y): o = np.zeros((4, 4)); o[2, 1] = a*X; o[1, 2] = -a*X; return o
    return th, om
def check_torsion(th, om):   # d theta + omega ^ theta = 0 при u > 0
    u, d = .3, 1e-6; D = (th(u+d)-th(u-d))/2/d; e = th(u); T_ = np.zeros((4, 4, 4)); W = [np.zeros((4, 4)), np.zeros((4, 4)), om(1, 0), om(0, 1)]; dl = [1, 0, 0, 0]
    return max(abs(dl[r]*D[:, t]-dl[t]*D[:, r]+W[r]@e[:, t]-W[t]@e[:, r]).max() for r in range(4) for t in range(4))+abs(om(1, 2)@ETA+(om(1, 2)@ETA).T).max()
def layer(th, om, A, m, h):
    """Строки в узле слоя m: e, Phi / h^2, y, K / h."""
    G = Torus((5,)*4); X = G.X-2; x = X@A.T; l = m+x@np.array([2, -1, 1, 0]); e = np.array([th(h*(v-1/3)) for v in l])@M@A; w = np.zeros((G.N, 4, 6))
    for r in range(4):
        s = A[:, r].astype(float); du = s@np.array([2, -1, 1, 0]); dx = h*(M@s)
        u0 = l-1/3; u1 = u0+du; fr = np.where(du == 0, u0 > 0, np.clip(np.maximum(u0, u1), 0, None)-np.clip(np.minimum(u0, u1), 0, None)); fr = fr/abs(du) if du else fr.astype(float)
        K = cay(np.array([expm(f*om(dx[2], dx[3])) for f in fr]))
        for p, g in enumerate(GEN): i, j = np.argwhere(g)[0]; w[:, r, p] = K[:, i, j]/g[i, j]
    g = G.grad(e, np.zeros(G.N), np.zeros((G.N, 4)), w); c = np.where(~X.any(1))[0][0]; return (g[1][c]/h**2, g[2][c]/h**2, g[3][c]/h, g[4][c]/h)
if __name__ == '__main__':
    ok = True; R = 7
    for nm, f, src in (('волна без источника, b = -a', wave(.6, -.6), 0), ('волна с источником, b = a', wave(.6, .6), 1), ('стена', wall(.6), 1)):
        t = check_torsion(*f); print(f'{nm}: кручение гладкой части {t:.0e}', flush=True); ok &= t < 1e-8; out = []
        for j in (4, 7, 10):
            h = 2.**-j; sup = me = I = 0
            for A in AS[:4]:
                q = [layer(*f, A, m, h) for m in range(-R, R+1)]; sup = max(sup, max(max(abs(v[2]).max(), abs(v[3]).max()) for v in q)); me = max(me, max(abs(v[0]).max() for v in q)); I = max(I, abs(sum(v[0] for v in q)*h).max())
            out.append(I); print(f'  шаг 2^-{j}: строки связи и y до {sup:.2f}; строка e до {me:.1e}; её сумма поперёк слоя {I:.2e}', flush=True)
        ok &= (out[-1] > .1) if src else out[-1] < out[0]/30
    print('все ожидания выполнены:', bool(ok))
