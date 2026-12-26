#!/usr/bin/env python3
"""Вопрос о двух именах на стыке: сколько у него показаний и какие знаки. Нужен numpy. Запуск: python3 -B check.py"""
import itertools
import numpy as np
def corner():
    """Чтение имени на стыке и ограничение двумя именами: переносы между a и b в группе порядка |G|."""
    def gen(gs):
        n = len(gs[0]); G = {tuple(range(n))}; F = list(G)
        while F:
            F = [y for y in {tuple(g[i] for i in x) for x in F for g in gs} if y not in G]; G |= set(F)
        return sorted(G)
    groups = {'S3': [(1, 0, 2), (1, 2, 0)], 'D5': [(1, 2, 3, 4, 0), (0, 4, 3, 2, 1)], 'A4': [(1, 2, 0, 3), (1, 0, 3, 2)],
              'Q8': [(2, 3, 1, 0, 6, 7, 5, 4), (4, 5, 7, 6, 1, 0, 2, 3)]}
    for name, gs in groups.items():
        G = gen(gs); q = len(G); num = {g: i for i, g in enumerate(G)}; ok = 0
        L = [np.array([[int(num[tuple(g[i] for i in x)] == r) for x in G] for r in range(q)]) for g in G]     # действие имени на регистр
        for a, b in itertools.combinations(range(q), 2):
            P = np.zeros((q, q), int); P[a, a] = 1; Q = np.zeros((q, q), int); Q[b, b] = 1
            W = [X@g@Y for g in L for X in (P, Q) for Y in (P, Q)]; W = [np.array(w).reshape(q, q) for w in {tuple(w.ravel()) for w in W} if any(w)]
            B = np.array([[np.trace(u@v) for v in W] for u in W]); ev = np.linalg.eigvalsh(B.astype(float)); ok += (len(W), (ev > .5).sum(), (ev < -.5).sum()) == (4, 3, 1)
        print(f'   {name}: имён {q}, пар {q*(q-1)//2}, из них с четырьмя показаниями и знаками (3, 1): {ok}')
if __name__ == '__main__': corner()
