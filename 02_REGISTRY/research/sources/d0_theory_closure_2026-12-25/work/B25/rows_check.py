"""Формулы доказательства против прямых производных счёта (B14/lat.py). Случайный репер, случайные коммутирующие повороты:
T_t(x) = exp(lam_t(x) N), U(x) = exp(s_x N + th_x N*), y = 0, ячейка 1x1x1x4. N либо растяжение, либо вращение, строка b^3 в нужной плоскости."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'B14')); from lat import *
from scipy.linalg import expm
def w_of(R):
    K = 2*np.linalg.solve(R+I4, R-I4); A = np.array([[GEN[p][a, b] for p in range(6)] for a, b in PAIRS]); return np.linalg.solve(A, np.array([K[a, b] for a, b in PAIRS]))
def frame(rng, kind):
    """Лоренцев базис L: столбцы t, x | y, z. Растяжение в (t,x), вращение в (y,z). Строка b^3 лежит в плоскости вращения (kind 0) или растяжения (kind 1)."""
    K = np.einsum('p,pab->ab', .4*rng.normal(size=6), GEN); L = expm(K); Li = np.linalg.inv(L)
    B = np.zeros((4, 4)); B[0, 1] = B[1, 0] = 1; R = np.zeros((4, 4)); R[2, 3] = -1; R[3, 2] = 1
    b = I4+.3*rng.normal(size=(4, 4)); q = b[3]@L; q[[0, 1] if kind == 0 else [2, 3]] = 0
    if kind: q[1] = 1.3; q[0] = .4
    b[3] = q@Li; return b, L@B@Li, L@R@Li
def run(kind, seed):
    rng = np.random.default_rng([kind, seed]); b, Bo, Ro = frame(rng, kind); e = np.linalg.inv(b); N, M = (Bo, Ro) if kind == 0 else (Ro, Bo)
    lam = .8*rng.normal(size=(4, 3)); s = .6*rng.normal(size=4); th = .8*rng.normal(size=4); Uu = [expm(s[x]*Bo+th[x]*Ro) for x in range(4)]; TT = [[expm(lam[x, t]*N) for t in range(3)] for x in range(4)]
    w = np.array([[w_of(R) for R in TT[x]+[Uu[x]]] for x in range(4)]); G = Torus((1, 1, 1, 4)); _, ge, gf, gy, gw = G.grad(np.broadcast_to(e, (4, 4, 4)), np.zeros(4), np.zeros((4, 4)), w)
    d = np.linalg.det(e); err = {}
    # собственные ковекторы плоскостей: для E веса (eps, kap)
    evB, VB = np.linalg.eig(Bo); evR, VR = np.linalg.eig(Ro); f = {eps: VB[:, np.argmin(abs(evB-eps))].astype(complex) for eps in (1, -1)}; h = {kap: VR[:, np.argmin(abs(evR-1j*kap))].astype(complex) for kap in (1, -1)}
    c_ = lambda v: b@v; low = lambda v: ETA@v
    def var(x, r, E):
        """производная счёта при R_r(x) -> R^{1/2}(1+E)R^{1/2} (E комплексная), через сырые буквы"""
        R = (TT[x]+[Uu[x]])[r]; K = np.einsum('p,pab->ab', w[x, r], GEN); H = expm(.5*lam[x, r]*N) if r < 3 else R; dR = H@E@H if r < 3 else E@R
        J = (np.linalg.inv(I4-K/2)@GEN@(R+I4)/2).reshape(6, 16).T; dw = np.linalg.lstsq(J.astype(complex), dR.ravel(), rcond=None)[0]; return gw[x, r]@dw
    ref = None; out_ = []
    al = lambda t, x, eps, kap: (eps if kind == 0 else 1j*kap)*lam[x % 4, t]; u = lambda x, eps, kap: eps*s[x % 4]+1j*kap*th[x % 4]; ch, sh = np.cosh, np.sinh
    rat = {'T': [], 'U': []}
    for eps in (1, -1):
        for kap in (1, -1):
            F, H = f[eps], h[kap]; E = np.outer(F, low(H))-np.outer(H, low(F)); O = lambda r, t: c_(H)[r]*c_(F)[t]-c_(F)[r]*c_(H)[t]
            for x in range(4):
                for t in range(3):
                    # d = (alpha - nu)/2, sigma = alpha + nu: одна из двух частей нулевая, поэтому обе суть +-lam/2 и lam
                    cp = ch((al(t, x+1, eps, kap)-al(t, x, eps, kap))/2)*ch(al(t, x+1, eps, kap)/2); cm = ch((al(t, x-1, eps, kap)-al(t, x, eps, kap))/2)*ch(al(t, x-1, eps, kap)/2)
                    val = O(3, t)*2*(cm*(1+np.exp(u(x-1, eps, kap)))-cp*(1+np.exp(-u(x, eps, kap))))+sum(O(r, t)*4*sh(al(r, x, eps, kap))*ch(al(t, x, eps, kap)/2) for r in range(3) if r != t)
                    rat['T'].append((var(x, t, E), val))
                val = sum(O(3, t)*ch((al(t, x+1, eps, kap)-al(t, x, eps, kap))/2)*(sh(al(t, x+1, eps, kap)/2)*ch(al(t, x, eps, kap)/2)+np.exp(-u(x, eps, kap))*sh(al(t, x, eps, kap)/2)*ch(al(t, x+1, eps, kap)/2)) for t in range(3))
                rat['U'].append((var(x, 3, E), val))
    res = []
    for k in 'TU':
        a, v = np.array(rat[k]).T; c = (v.conj()@a)/(v.conj()@v); res.append((k, np.round(c/d, 6), abs(a-c*v).max()/abs(a).max()))
    # строка y: коэффициент при b^t
    q = 0; ty = []
    for x in range(4):
        co = gy[x]@np.linalg.inv(b)   # разложение по строкам b
        D = np.array([sum(np.cos(lam[x, r]) * (b[r]@N@e[:, r]) if kind else np.cosh(lam[x, r])*(b[r]@N@e[:, r]) for r in range(3))]); S_ = np.sin if kind else np.sinh; C_ = np.cos if kind else np.cosh
        J1 = sum(S_(lam[x, r])*b[r] for r in range(3))@N
        for t in range(3): ty.append((co[t], 2*(b[3]@(Uu[x]-np.linalg.inv(Uu[(x-1) % 4]))@e[:, t]), S_(lam[x, t])*D[0], (1+C_(lam[x, t]))*(J1@e[:, t])))
    ty = np.array(ty); c, *_ = np.linalg.lstsq(ty[:, 1:], ty[:, 0], rcond=None); res.append(('y', np.round(c/d, 6), abs(ty[:, 1:]@c-ty[:, 0]).max()/abs(ty[:, 0]).max()))
    return res
if __name__ == '__main__':
    for kind in (0, 1):
        for seed in range(3): print('N растяжение' if kind == 0 else 'N вращение', seed, *[f'| {k}: множитель {np.array2string(np.asarray(c))}, расхождение {r:.1e}' for k, c, r in run(kind, seed)])
