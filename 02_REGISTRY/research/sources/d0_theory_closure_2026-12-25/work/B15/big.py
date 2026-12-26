"""Волны, которые поворачивают старое ребро: доходят ли они до точных решений при конечном размахе."""
import numpy as np
from sym import *
from two import null, D
from search import setup, least_squares
from tower import old
np.seterr(all='ignore'); rng = np.random.default_rng(8)
for i in range(3):
    e = random_e(rng, .25) if i else I4; S = Sym(e)
    for shape in ((1, 1, 2, 2), (1, 2, 2, 2)):
        G = Torus(shape); k = np.pi*(np.array(shape)-1.); N = null(S.raw(k)); u, s, v = np.linalg.svd(D(k)[:, None]*N); z = np.real(N@v[0].conj()*np.exp(-1j*np.angle((N@v[0].conj())[np.abs(N@v[0].conj()).argmax()]))); ph = np.cos(G.X@k)
        F, J, up = setup(G, e, False)
        for amp in (.01, .1, .5, 1.):
            x = amp*np.concatenate([np.outer(ph, z[:24]).ravel(), np.outer(ph, z[24:]).ravel()]); r0 = abs(F(x)).max(); r = least_squares(F, x, J, max_nfev=200, xtol=1e-15, ftol=1e-15, gtol=1e-15); q = up(r.x)
            print(f'   репер {i}, ячейка {shape}, размах {amp}: строки до правки {r0:.0e}, после {abs(F(r.x)).max():.0e}; старый поворот {old(G, q[3])[0]:.3f}, новый {old(G, q[3])[1]:.3f}, max Y {abs(q[2]).max():.3f}', flush=True)
