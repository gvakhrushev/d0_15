#!/usr/bin/env python3
"""Массы состояний 0 и 2 из двух расчётов. Данные run*.txt.gz получены программой mass.c. Нужен numpy. Запуск: python3 -B check.py"""
import glob, gzip, os
import numpy as np
D = os.path.dirname(os.path.abspath(__file__))
def masses(m, n):
    M = m[:n]; C = m[n:].reshape(2, n, n, 5).copy(); C[0] -= np.outer(M, M)[:, :, None]; o = []
    for q in (0, 1):
        A = (C[q]+C[q].transpose(1, 0, 2))/2; w, v = np.linalg.eigh(A[:, :, 0]); k = w > 1e-3*w[-1]; W = v[:, k]/np.sqrt(w[k])
        z = W@np.linalg.eigh(W.T@A[:, :, 1]@W)[1][:, -1]; c = np.einsum('a,abt,b->t', z, A, z); o.append([np.log(c[i]/c[i+1]) for i in range(3)])
    return np.array([o[0][1], o[1][1], o[1][1]/o[0][1], o[0][2], o[1][2], o[1][2]/o[0][2]])
R = {}
print('расчёт и сетка | шаги 1-2: масса 0, масса 2, отношение | шаги 2-3: то же')
for run, n in ((1, 4), (2, 6)):
    for f in sorted(glob.glob(os.path.join(D, f'run{run}_*.gz'))):
        a = np.array([[float(x) for x in l.split()] for l in gzip.open(f, 'rt')]); B = np.array([x.mean(0) for x in np.array_split(a, 50)]); v = masses(B.mean(0), n)
        e = np.array([masses(np.delete(B, i, 0).mean(0), n) for i in range(50)]).std(0)*7; t = os.path.basename(f)[5:-7]; R[run, t] = v, e
        print(run, t, '|', ' '.join('%.3f+-%.3f' % x for x in zip(v[:3], e)), '|', ' '.join('%.3f+-%.3f' % x for x in zip(v[3:], e[3:])))
for run in (1, 2):
    for j, name in ((2, 'шаги 1-2'), (5, 'шаги 2-3')):
        (a, x), (b, y) = R[run, 'L12_b2.4'], R[run, 'L16_b2.5']; print(f'расчёт {run}, {name}: расхождение отношений при двух весах {abs(a[j]-b[j])/np.hypot(x[j], y[j]):.1f} ошибки')
