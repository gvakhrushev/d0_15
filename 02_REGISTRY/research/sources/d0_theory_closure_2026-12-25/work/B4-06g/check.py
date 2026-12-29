#!/usr/bin/env python3
"""Сила связи поля единичных кватернионов двумя путями. Нужен numpy и компилятор C (cc). Запуск: python3 -B check.py
data.txt получен программой gauge.c, около 40 минут на девяти ядрах. Здесь она запускается заново только для L = 4."""
import math, os, subprocess, tempfile
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); C = (.25, .35); D = {}
for line in open(os.path.join(here, 'data.txt'), encoding='utf-8').read().split('\n')[1:]:
    if line.startswith('#'): L, b, n = line[1:].split(); cur = D[int(L), float(b)] = []
    elif line: cur.append([float(v) for v in line.split()])
D = {k: np.array(v) for k, v in D.items()}
def tree(L, c):
    """Ведущий порядок t^2 E / g^2 на той же решётке: 9/2 от каждой ненулевой волны и 3 от постоянных полей."""
    t = (c*L)**2/8; q = np.exp(-8*t*np.sin(np.pi*np.arange(L)/L)**2).sum(); return t*t/L**4*(4.5*(q**4-1)+3)
def g2(L, b, c): return D[L, b][:, 1+c]/tree(L, C[c])
def steps():
    print('1) путь 1: вес beta новой ячейки; путь 2: отклик g2 записи того же размера. delta = сколько прибавить к весу при делении шага пополам'); rng = np.random.default_rng(0)
    for lo, hi in ((1.9, 3.3), (5.7, 6.7)):
        for L in (4, 6, 8):
            K = np.array([b for l, b in sorted(D) if l == 2*L and lo < b < hi])
            for b in [b for l, b in sorted(D) if l == L and lo < b < hi and b not in (2.36, 2.44)]:
                r = []
                for c in (0, 1):
                    if len(K) < 2: continue
                    Y = np.array([(1/g2(2*L, k, c)).mean() for k in K]); E = np.array([(1/g2(2*L, k, c)).std()/5 for k in K]); x = 1/g2(L, b, c); y, e = x.mean(), x.std()/5
                    if not Y[0] < y < Y[-1]: continue
                    g = np.linspace(K[0]-.05, K[-1]+.05, 4000); o = [g[np.argmin(abs(np.polyval(np.polyfit(K, Y+E*rng.normal(size=len(K)), min(3, len(K)-1)), g)-y-e*rng.normal()))]-b for _ in range(200)]
                    r.append(f'c = {C[c]}: g2 = {1/y:6.3f}, delta = {np.mean(o):.3f} +- {np.std(o):.3f}')
                if r: print(f'   {L}^4 -> {2*L}^4, beta = {b}:', '; '.join(r))
    print(f'   известная формула при слабой связи: {11*math.log(2)/(3*math.pi**2):.4f}')
def local():
    print('2) местное чтение после сглаживания (c = 0.35): разброс от места к месту и связь соседей на расстоянии r')
    for L, b in ((8, 2.6), (8, 3.0), (16, 2.6), (16, 2.8)):
        a = D[L, b]; t = (.35*L)**2/8; s = a[:, 2].mean()/(4*t*t); k = a[:, 6:]; m = k.mean(0)
        print(f'   {L}^4, beta = {b}: разброс/среднее = {math.sqrt(m[0])/s:.2f}, связь', ' '.join(f'{v/m[0]:.3f}' for v in m[1:]), f'(ошибка на половине размера {k[:, -1].std()/5/m[0]:.3f})')
def response():
    print('3) отклик старого чтения на вес равен минус сумме связей с невернувшимися именами по всем местам')
    for c in (0, 1):
        x, y = D[4, 2.36][:, 1+c], D[4, 2.44][:, 1+c]; a = D[4, 2.4]; f = lambda m: m[1+c]*m[3]-m[4+c]; jk = [f(np.delete(a, i, 0).mean(0)) for i in range(25)]
        print(f'   c = {C[c]}: разность по весу {(y.mean()-x.mean())/.08:.5f} +- {math.hypot(x.std(), y.std())/5/.08:.5f}, сумма связей {f(a.mean(0)):.5f} +- {np.std(jk)*24**.5:.5f}')
def rerun():
    with tempfile.TemporaryDirectory() as d:
        exe = os.path.join(d, 'gauge'); subprocess.run(['cc', '-O3', '-ffast-math', '-o', exe, os.path.join(here, 'gauge.c'), '-lm'], check=True)
        o = subprocess.run([exe, '4', '2.4', '4000', '4', '11', '.25', '.35'], capture_output=True, text=True, check=True).stdout; a = np.array([[float(v) for v in l.split()] for l in o.strip().split('\n')])
    x = a[:, 1].reshape(25, -1).mean(1)/tree(4, .25); y = g2(4, 2.4, 0); print(f'4) новый запуск 4^4, beta = 2.4, другое зерно: g2 = {x.mean():.3f} +- {x.std()/5:.3f}, в data.txt {y.mean():.3f} +- {y.std()/5:.3f}')
if __name__ == '__main__': steps(); local(); response(); rerun()
