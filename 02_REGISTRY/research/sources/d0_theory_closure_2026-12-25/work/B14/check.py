#!/usr/bin/env python3
"""Все проверки B14, около четырёх минут на восьми процессах. Нужны numpy и scipy. Запуск: python3 -B check.py"""
import os, subprocess, sys
D = os.path.dirname(os.path.abspath(__file__)); env = dict(os.environ, OMP_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1', VECLIB_MAXIMUM_THREADS='1')
for t, *c in (('1) счёт и градиент', 'lat.py'), ('2) пила вдоль своей оси, точные строки', 'saw.py'), ('3) волны из одного y', 'gap.py'), ('4) поворот на старом ребре у найденных точных решений', 'tower.py', '1,1,1,1', '48'),
              ('', 'tower.py', '2,1,1,1', '48'), ('', 'tower.py', '2,2,1,1', '40'), ('', 'tower.py', '4,1,1,1', '40'), ('', 'tower.py', '2,2,2,1', '24'), ('', 'tower.py', '4,2,1,1', '24')):
    if t: print(t, flush=True)
    r = subprocess.run([sys.executable, '-B', os.path.join(D, c[0])]+c[1:], cwd=D, env=env, capture_output=True, text=True); print(r.stdout, r.stderr[-500:] if r.returncode else '', flush=True)
