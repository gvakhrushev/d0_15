"""Свидетель при четырёх координатах. Для найденной волны отдельно считаются строки ветви, строки боковых волн и ошибка хранения.
Вторая часть: сколько остаётся от роста, если за размер букв или за размах Phi платить (вес eta)."""
from margin_four import *
import margin_check as M
def paid(F, k, L, act, eta, part):
    """Усиление, когда к невязке добавлены eta * (буквы ветви на всех уровнях): part = 'all' или 'phi'."""
    old = F.__class__.__call__
    class G:
        e = F.e
        def __call__(s, q): return old(F, q)
    ks = None; x, ks = gain(F, k, L, act, True); R = np.zeros((45*(L+1),)*2, complex)
    for n in range(L+1): R[45*n:45*n+45, 45*n:45*n+45] = F(ks[n])
    sh = [np.pi*np.array([n[act.index(a)] if a in act else 0 for a in range(4)]) for n in itertools.product((0, 1), repeat=len(act))]; C = []
    for n in range(L):
        W = np.concatenate([down(q)[:, None]*ker(F(q)) for q in (ks[n]/2+d for d in sh) if abs(np.exp(1j*q)-np.exp(1j*ks[n+1])).max() > 1e-9], 1); u, s, _ = svd(W); P = u[:, int((s > 1e-10*s[0]).sum()):].conj().T; B = np.zeros((len(P), 45*(L+1)), complex); B[:, 45*n:45*n+45] = P; B[:, 45*n+45:45*n+90] = -P*down(ks[n+1]); C.append(B)
    Q = ker(np.concatenate(C)) if C else np.eye(45*(L+1)); d = np.ones(45*(L+1)) if part == 'all' else (np.arange(45*(L+1)) % 45 == 16)*1.
    A = np.concatenate([R@Q, eta*d[:, None]*Q]); u, s, V = svd(A, False); g = s > 1e-13*s[0]; return np.linalg.norm(circuit(ks[0])@Q[:45]@(V[g].conj().T/s[g]), 2)
if __name__ == '__main__':
    act = [0, 1, 2, 3]
    for seed, amp in ((8, .15), (1, .25)):
        E = I4+amp*np.random.default_rng(seed).normal(size=(4, 4)); F = Full(E); d = np.array([.1, .3, .95]); print('репер', seed)
        for dl in (.1, .03, .01, .005): print(f'   отклонение {dl}, уровней 3:', verify(F, (2*np.pi/3, *(dl*d)), 2, act), flush=True)
        for q in (1., 2.5): print(f'   k0 = {q}, уровней 3:', '; '.join('отклонение %.0e усиление %.1e' % (dl, gain(F, (q, *(dl*d)), 2, act)[0]) for dl in (1e-1, 1e-2, 1e-3)), flush=True)
        for part in ('phi', 'all'):
            for eta in (1., 1e-2, 1e-4): print(f'   плата {eta:.0e} за', 'размах Phi:' if part == 'phi' else 'все буквы:', '; '.join('отклонение %.0e усиление %.1e' % (dl, paid(F, (2*np.pi/3, *(dl*d)), 2, act, eta, part)) for dl in (1e-1, 1e-2, 1e-3)), flush=True)
