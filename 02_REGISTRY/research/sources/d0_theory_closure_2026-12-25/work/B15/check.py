#!/usr/bin/env python3
"""Все проверки B15, около пяти минут на шести процессах. Нужны numpy и scipy. Запуск: python3 -B check.py"""
import os, subprocess, sys
D = os.path.dirname(os.path.abspath(__file__)); env = dict(os.environ, OMP_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1', VECLIB_MAXIMUM_THREADS='1', PYTHONWARNINGS='ignore')
for t, f in (('1) точные решения, которые поворачивают старое ребро', 'big.py'), ('2) волны всех строк и сколько измельчений они выдерживают (p есть pi, x случайная частота)', 'two.py'), ('3) порог по трём уровням', 'thr3.py')):
    print(t, flush=True); r = subprocess.run([sys.executable, '-B', os.path.join(D, f)], cwd=D, env=env, capture_output=True, text=True); print(r.stdout, r.stderr[-500:] if r.returncode else '', flush=True)
