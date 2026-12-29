"""Волна вне семейства: частота pi вдоль оси r, любая вдоль оси s. Её вид на старшем и мелком уровнях и точность при большом размахе."""
import os, sys
from fam_linear import *
np.set_printoptions(precision=4, suppress=True, linewidth=170)
def bivK(q): return np.einsum('p,pab->ab', q, GEN)
if __name__ == '__main__':
    e = random_e(np.random.default_rng(101), .25); b = np.linalg.inv(e); S = Sym(e); g = e.T@ETA@e   # g_rt = e_r . e_t
    for r, s in ((2, 3), (0, 1), (3, 0)):
        for al in (.7, 2.1):
            k = np.zeros(4); k[r] = np.pi; k[s] = al; C, fr = [], []
            for n in itertools.product((0, 1), repeat=4):
                q = k/2+np.pi*np.array(n); Z = ker(S.raw(q)); D = np.concatenate([np.repeat(1+np.exp(1j*q), 6), 2*np.ones(4)])
                if Z.shape[1]: C.append(D[:, None]*Z); fr.append((n, Z))
            M = np.concatenate(C, 1); c = ker(S.raw(k)@M); X = M@c; u, sv, _ = np.linalg.svd(X); v = u[:, 0]; v = v/v[np.argmax(abs(v))]
            print('оси r, s =', r, s, 'частота вдоль s', al, '| размер по осям K', np.round(np.linalg.norm(v[:24].reshape(4, 6), axis=1), 4), 'y', np.round(abs(v[24:]).max(), 6), '| мелкие частоты с ядром', [(n, Z.shape[1]) for n, Z in fr])
            K = bivK(v[6*r:6*r+6]); K = K/abs(K).max(); o = [t for t in range(4) if t not in (r, s)]; print('   K вещественный:', abs(K.imag).max() < 1e-8, '| K e_t, t = 0..3 (нормы)', np.round(np.linalg.norm(K@e, axis=0), 4), '| b^t K', np.round(np.linalg.norm(b@K, axis=1), 4), '| собств.', np.round(np.linalg.eigvals(K), 3), '| K в плоскости e_a, e_b двух других осей:', np.round(abs((b@K@ETA@b.T)), 3).tolist() if al < 1 else '')
