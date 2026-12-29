"""Точное семейство с кривизной: U_r(x) имеет период 2 по всем осям и U_r(x) U_r(x+e_r) = 1. На ячейке 2^4 это 32 любых поворота."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'B14')); from lat import *
rot = lambda w: np.linalg.solve(I4-np.einsum('...p,pab->...ab', w, GEN)/2, I4+np.einsum('...p,pab->...ab', w, GEN)/2)
def fam(rng, amp, X, own=True, per=True):
    w = np.zeros((len(X), 4, 6)); D = {}
    for i, x in enumerate(X):
        for r in range(4):
            key = [int(q) % 2 if per else int(q) for q in x]; sg = 1
            if own: sg = (-1)**int(x[r]); key[r] = 0
            w[i, r] = sg*D.setdefault((r, *key), amp*rng.normal(size=6))
    return w, len(D)
if __name__ == '__main__':
    rng = np.random.default_rng(29)
    for amp in (.1, .5, 1.):
        e = random_e(rng, .25); G = Torus((2, 4, 2, 4)); E = np.broadcast_to(e, (G.N, 4, 4)); Z = np.zeros(G.N), np.zeros((G.N, 4))
        for nm, own, per in (('семейство', True, True), ('контроль: нет чередования вдоль своей оси', False, True), ('контроль: нет периода 2 поперёк', True, False)):
            w, n = fam(rng, amp, G.X, own, per); g = G.grad(E, Z[0], Z[1], w)[1:]; U = rot(w); c = max(abs(U[:, 0]@U[G.nb[0, 1]][:, t]@np.linalg.inv(U[G.nb[t, 1]][:, 0])@np.linalg.inv(U[:, t])-I4).max() for t in (1, 2, 3)); old = max(abs(U[:, r]@U[G.nb[r, 1]][:, r]-I4).max() for r in range(4))
            print(f'размах {amp} | {nm}: разных поворотов {n}, петля - 1: {c:.1e}, старый поворот - 1: {old:.0e} | строки e, Phi, y, K:', [f'{abs(q).max():.0e}' for q in g], flush=True)
