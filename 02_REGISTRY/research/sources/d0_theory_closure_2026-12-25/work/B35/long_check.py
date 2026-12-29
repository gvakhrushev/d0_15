"""К B35. Одни и те же 13 волн имён низких частот на торе n^3 с растущим n: как падает их вклад в счёт и в среднюю строку e.
Размах репера один и тот же. Матрицы из ../B14, ../B31, ../B34."""
import os, sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', d) for d in ('B14', 'B31', 'B34')]; from source_check import *
ms = [m+(0,) for m in itertools.product((-1, 0, 1), repeat=3) if m > (0, 0, 0)]; ok = True
for seed, time in ((3, 0), (6, 0), (8, 0), (3, 1), (6, 1)):
    rng = np.random.default_rng(seed); E = I4+.2*rng.normal(size=(4, 4)); E = E if time else np.roll(E, -1, axis=1); g = E.T@ETA@E; co = {m: rng.normal(size=17)+1j*rng.normal(size=17) for m in ms}; L = []; print('репер', seed, 'активно время (для сравнения)' if time else 'три пространственные оси', 'знаки активного блока', np.sign(np.linalg.eigvalsh(g[:3, :3])).astype(int))
    for n in (7, 9, 11, 13):
        R = Per(E, n, 3); w = 0
        for m in ms: i = int(np.ravel_multi_index(tuple(np.array(m) % np.array(R.sh)), R.sh)); p = R.P[i]; w = w+(np.exp(1j*R.G.X@R.ks[i])[:, None]*(p@(p.conj().T@co[m]))).real
        w = np.concatenate([w, np.zeros((R.G.N, 28))], 1); t = 3e-3; z = R.solve(t*w, 6); s, r = R.rows(z); L.append((n, abs(s)/t**4, abs(r.mean(0)[:16]).max()/t**4))
        print('   период %d шагов: счёт / t^4 = %.2e, средняя строка e / t^4 = %.2e' % L[-1], flush=True)
    p = [np.log(L[0][i]/L[-1][i])/np.log(13/7) for i in (1, 2)]; print('   показатель убывания: счёт %.1f, средняя строка %.1f' % tuple(p)); ok &= time or p[1] > 2
print('для пространственных осей средняя строка падает быстрее второй степени:', bool(ok))
