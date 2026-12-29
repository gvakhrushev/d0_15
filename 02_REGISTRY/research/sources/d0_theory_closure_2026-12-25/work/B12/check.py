#!/usr/bin/env python3
"""Все проверки B12 подряд, около пяти минут. Нужны numpy и scipy. Запуск: python3 -B check.py"""
import os, subprocess, sys
D = os.path.dirname(os.path.abspath(__file__))
for f, t in (('chain2.py', '1) плоский репер: сколько посторонних волн продолжается на 0, 1, 2, 3 записи и их энергия'), ('full16.py', '2) то же со всеми 16 половинами; сверка точных соотношений для (a,a,b,b)'), ('grow.py', '3) семейство (a,a,b,b): энергия против суммы квадратов на L записях'),
             ('rel1.py', '4) косой репер, световая ось (1,1,1,1): соотношение одиночной волны'), ('sim1.py', '5) та же ось: цепь с нулевой энергией на каждой записи, Y^2 по уровням'), ('tree3.py', '6) полный счёт на трёх записях: косой и плоский репер')):
    print(t, flush=True); r = subprocess.run([sys.executable, '-B', os.path.join(D, f)], cwd=D, capture_output=True, text=True); print(r.stdout.replace('np.float64', ''), r.stderr[-600:] if r.returncode else '', flush=True)
