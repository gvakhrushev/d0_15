"""К B42. Запас посылки (И) из B4-09/RECODE_BOUND_RU.md в трудных местах: около точек из 0 и pi, около светового конуса, у разных метрик, спуском из худших точек.
Меряем седьмое снизу сингулярное число полусуммы и наименьшее полуразности. Матрица Грама из symbol_check.py, снята с B14/lat.py."""
import itertools
import sys

import numpy as np

from symbol_check import ETA, I4, Sys, bases, dist, letters


def checked_low(system, waves):
    values = system.low(waves)
    if not all(np.isfinite(v).all() for v in values):
        raise ValueError("Неконечное сингулярное число в расчёте B42")
    return values


def fixed(S_, k, n0=50):
    r = [checked_low(S_, k[i:i+n0]) for i in range(0, len(k), n0)]
    return [np.concatenate(v) for v in zip(*r)]



def axis_case(changes):
    """Replay the low margin from the second frame of the combined run."""
    system = Sys(I4, changes, False)
    wave = np.array([0., 0., 2*np.pi/3, 0.])
    gram_value = checked_low(system, wave[None, :])[1][0]
    # Stack the original 45-column operators before squaring any singular value.
    blocks = []
    for change, offsets, matrices in system.D:
        phase = np.exp(-1j * ((wave @ change) @ offsets.T))
        operator = np.tensordot(phase, matrices, 1)
        blocks.append(operator @ letters(change, wave, False))
    stacked = np.vstack(blocks)
    if stacked.shape != (49 * 45, 45) or not np.isfinite(stacked).all():
        raise ValueError("Неверный размер или состав матрицы B42")
    direct = np.linalg.svd(stacked, compute_uv=False)[-7]
    if not np.isfinite(direct):
        raise ValueError("Неконечное сингулярное число в прямом разложении")
    print(f"обычные оси, k = (0, 0, 2π/3, 0), {len(changes)} замен")
    print(f"седьмое снизу число полусуммы через матрицу Грама {gram_value:.6g}, "
          f"на исходных строках {direct:.6g}")
    return min(gram_value, direct) > 1e-2


if __name__ == '__main__':
    d = 4; rng = np.random.default_rng(5); al = bases(d); L = [al[0]]+[al[i] for i in rng.permutation(np.arange(1, len(al)))[:48]]; ok = True
    fr = {'случайный 3': I4+.2*np.random.default_rng(3).normal(size=(4, 4)), 'обычные оси': I4, 'буст 1,5 вдоль 1': np.array([[np.cosh(1.5), np.sinh(1.5), 0, 0], [np.sinh(1.5), np.cosh(1.5), 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]])@np.diag([1, 1, 1.2, .8]), 'растянутый': np.diag([1, 3., 1, .4])+.1*np.random.default_rng(8).normal(size=(4, 4)), 'световые оси': np.array([[1, 1, 0, 0], [1, -1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1.]])/np.array([2**.5, 2**.5, 1, 1])}
    if sys.argv[1:] == ['--axis-case']:
        passed = axis_case(L)
        print('запас не нулевой:', bool(passed))
        raise SystemExit(0 if passed else 1)
    requested = sys.argv[1:]
    unknown = sorted(set(requested) - fr.keys())
    if unknown:
        raise SystemExit("Неизвестные реперы: " + ", ".join(unknown))
    if len(set(requested)) != len(requested):
        raise SystemExit("Укажите каждый репер один раз")
    for nm, E in fr.items():
        if requested and nm not in requested:
            continue
        S_ = Sys(E, L, False); g = np.linalg.inv(E.T@ETA@E); u = rng.normal(size=(40, 4)); u /= np.linalg.norm(u, axis=1)[:, None]; Z = np.array(list(itertools.product((0, 1), repeat=4)))*np.pi
        out = []
        for t in (.5, .25): a = fixed(S_, np.concatenate([z+t*u[:4] for z in Z[1:]])); b = fixed(S_, t*u); out.append(f'на {t} от точек с pi {a[1].min():.2f} и {a[2].min():.2f}, от нуля {b[1].min():.3f} и {b[2].min():.2f}')
        v = rng.normal(size=(40, 4)); N = []
        for a, b in zip(v[:20], v[20:]):
            A_, B_, C_ = b@g@b, 2*a@g@b, a@g@a; D = B_*B_-4*A_*C_
            if D > 0: x = a+(-B_+D**.5)/2/A_*b; N.append(x/np.linalg.norm(x))
        N = np.array(N); c = [fixed(S_, t*N) for t in (.5, 1., 2.)]; out.append('световой конус, |k| = 0,5; 1; 2: '+'; '.join(f'{x[1].min():.2f}' for x in c))
        x = np.concatenate([np.array(list(itertools.product(range(4), repeat=4)))[rng.permutation(256)[:70]]*np.pi/2, rng.uniform(-np.pi, np.pi, (90, 4)), rng.choice([0, np.pi, np.pi/2, 2*np.pi/3], (60, 4))]); x = x[dist(x) > .6]; q = fixed(S_, x); w = np.concatenate([x[np.argsort(q[1])[:8]], x[np.argsort(q[2])[:8]]]); f = np.concatenate([np.sort(q[1])[:8], np.sort(q[2])[:8]]); st = .3
        for _ in range(22):
            y = w+st*rng.normal(size=w.shape); r = checked_low(S_, y); n = np.where(np.arange(16) < 8, r[1], r[2]); m = (n < f) & (dist(y) > .6); w[m] = y[m]; f[m] = n[m]; st *= .85
        ok &= f.min() > 1e-2; print(f'{nm}: худшее при |sin k| > 0,6 на {len(x)} волнах {q[1].min():.2f} и {q[2].min():.2f}, после спуска {f[:8].min():.2f} и {f[8:].min():.2f}; '+'; '.join(out), flush=True)
    print('запас не нулевой:', bool(ok))
    if not ok:
        raise SystemExit(1)
