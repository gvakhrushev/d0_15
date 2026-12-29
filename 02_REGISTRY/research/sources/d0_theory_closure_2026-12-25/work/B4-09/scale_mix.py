"""К HALF_RU.md, раздел 3. Невидимые волны двух масштабов: короткая (частота не меняется) с размахом a и длинная с размахом b, её частота уменьшается вдвое.
Средняя строка репера, часть, зависящая от обеих: ожидается a^2 b^2 k^2 (k частота длинной), а не a^2 b^2. Ещё: одна длинная волна, ожидается b^4 k^2."""
import sys, time
import numpy as np
from four_chain import REP
from mean_source import C4
r = int(sys.argv[1]) if len(sys.argv) > 1 else 0; t0 = time.time(); g = np.random.default_rng(6); vh, vl, vm = [g.normal(size=45) + 1j * g.normal(size=45) for _ in range(3)]; q = (1, 2, 4, 7); T = 2e-3; res = []
def wave(s, L):
    c = np.zeros((s.n, 45), complex)
    for m, v in L: w = s.N[m] @ (s.N[m].conj().T @ v); c[m] += w; c[-m] += w.conj()
    return c / abs(np.fft.ifft(c, axis=0).real * s.n).max()
for n in (20, 40, 80):
    s = C4(REP[r](), q, n); h, l, l2 = wave(s, [(3 * n // 10, vh)]), wave(s, [(1, vl), (2, vm)]), wave(s, [(1, vl)])
    A = T * np.array([h + l, h, l, h + 2 * l, 2 * l]); c, R = s.solve(A, 8); E = R[:, 0, :16].real; mix = abs(E[0] - E[1] - E[2]).max() / T**4; mix2 = abs(E[3] - E[1] - E[4]).max() / T**4; one = abs(E[2]).max() / T**4; res.append((mix, one))
    print(f'репер {r}, период {n}, ядро {s.N[1].shape[1]}, {s.N[3 * n // 10].shape[1]}: смешанная часть / t^4 = {mix:.4g} (длинная вдвое сильнее: {mix2:.4g}), одна длинная / t^4 = {one:.4g}, {time.time() - t0:.0f} с', flush=True)
x = np.array(res); print('показатели по k:', np.log2(x[:-1] / x[1:]).round(2).tolist())
