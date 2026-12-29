#!/usr/bin/env python3
"""Пути по сцене, задержки, полная цена и буква y для трёх и более имён. Нужен numpy. Запуск: python3 -B clock.py"""
import itertools, math, random
import numpy as np
from device import letter, mul, inv, missing, sgn

def walks(word, L):
    """Пути длины L из o в o по K(9,11,13), которые дают ровно это слово подписанных встреч. Вершины: o, восемь ±q_r, зоны B (11) и C (13)."""
    size = {'B': 11, 'C': 13}; st = {('o', None, 0): 1}                # место, зона перед встречей, прочитано букв
    for _ in range(L):
        new = {}
        def add(k, v): new[k] = new.get(k, 0) + v
        for (v, z, i), c in st.items():
            if v == 'o':
                for y in 'BC': add((y, None, i), c * size[y])
            elif v in ('B', 'C'):
                add(('o', None, i), c); add(('C' if v == 'B' else 'B', None, i), c * size['C' if v == 'B' else 'B'])
                for r in range(4):
                    for s in (1, -1): add((('q', r, s), v, i), c)
            else:
                _, r, s = v
                for y in 'BC':
                    if y == z: add((y, None, i), c * size[y])         # поворот в ту же зону ничего не пишет
                    elif i < len(word) and word[i] == (r, s if z == 'B' else -s): add((y, None, i + 1), c * size[y])
        st = new
    return st.get(('o', None, len(word)), 0)

def delays(l, E, rng):
    """Два списка по l мест, случайная обратимая программа. Прямой и обратный проход; считаем выходы, впервые задержанные после открытого входа."""
    g = [rng.permutation(E) for _ in range(l)]; gi = [np.argsort(p) for p in g]; lists = list(itertools.product(range(E), repeat=l)); cnt = 0
    fwd = lambda A: tuple(int(g[(i - 1) % l][A[(i - 1) % l]]) for i in range(l)); back = lambda A: tuple(int(gi[i][A[(i + 1) % l]]) for i in range(l))
    full = np.arange(E)
    for p in g: full = p[full]
    K = int((full == np.arange(E)).sum())
    for A in lists:
        for B in lists:
            a = A
            for k in range(2 * l):
                nxt = fwd(a) if k < l else back(a); open_now = k in (0, l) or a == B; open_next = k + 1 in (l, 2 * l) or nxt == B
                cnt += open_now and not open_next; a = nxt
            assert a == A
    n = E**l; return cnt, 2 * (n * n - n) + (2 * l - 4) * (n - K), K

def fixed_points(N, L, rng):
    """Неподвижные записи программы (заявка, z, b, вопрос, адрес) против (Ск26) с 2N+1 вопросом."""
    cut = [rng.integers(0, L + 1, (N, N)) for _ in range(2)]; cut[1][0] = cut[0][0]; names = [None] + [letter(r, s) for r in range(N) for s in (0, 1)]; out = []
    for tau in (0, 1):
        fix = 0; wrong = 0; addr = 0
        for ax in itertools.product(range(N), repeat=N):
            for k in itertools.product(range(L), repeat=N):
                for active in (0, 1):
                    addr += 1
                    for lam in (0, 1):
                        x = [letter(ax[j], 0 if k[j] < cut[lam][ax[j], j] else 1) for j in range(N)]; f = missing(x[:-1], N - 1, N); d = x[-1] if active else None
                        if lam == tau: wrong += 2 * (d != f)
                        for z, b, c in itertools.product((0, 1), (0, 1), names): fix += (z ^ tau ^ lam, b ^ (c == d) ^ (c == f)) == (z, b)
        out.append(fix - 4 * ((2 * N + 1) * addr - wrong))
    return out

if __name__ == '__main__':
    rng = np.random.default_rng(7); random.seed(7)
    print('1) пути по K(9,11,13): слово из k встреч, число путей при наименьшей длине 2k+2, короче нет')
    for k in (2, 4, 6, 8):
        vals = set(); short = 0
        for _ in range(12): w = [(rng.integers(4), rng.choice((1, -1))) for _ in range(k)]; vals.add(walks(w, 2 * k + 2)); short += sum(walks(w, L) for L in range(2 * k + 2))
        print(f'   k = {k}: путей {sorted(vals)}, по формуле 143^(k/2)*24 = {143**(k//2)*24}, более коротких {short}')
    print('   одна встреча различает 8 подписанных ролей; нужно 2N =', {s: 2 * s * s for s in (2, 3, 4)}, '; две встречи дают', 8**2)
    print('2) задержки двух проходов против 2(n^2-n) + (2l-4)(n-K):', [delays(l, E, rng) for l, E in ((2, 3), (3, 3), (4, 2), (4, 3), (5, 2), (6, 2))])
    print('3) неподвижные записи программы против (Ск26) с 2N+1 вопросом, расхождение:', {(N, L): fixed_points(N, L, rng) for N, L in ((2, 3), (3, 2))})
    print('4) буква y: (N-2) P_S = 2 e_SS^-T (e^T P)_S для всех пар; ранг системы на P = e^-T dPhi')
    for q in (3, 4):
        ax = list(itertools.product(range(q), repeat=2)); N = q * q; pairs = [[i for i, (a, b) in enumerate(ax) if {a, b} <= set(S)] for S in itertools.combinations(range(q), 2)]
        def system(e): return np.concatenate([(N - 2) * np.eye(N)[S] - 2 * np.linalg.solve(e[np.ix_(S, S)].T, e[:, S].T) for S in pairs])
        gen = {np.linalg.matrix_rank(system(np.eye(N) + s * rng.normal(size=(N, N)))) for s in (0, .1, .5, 1, 5) for _ in range(40)}
        # e = 1 + c J, P = (1,...,1): внутри столбца 1 + 4c, вне (N-4)c; нужно (N-4)(1+4c) = 2(N-4)c
        c = -.5; e = np.eye(N) + c; print(f'   имён {q}: ранги на 200 случайных e: {gen}, нужно {N}; исключительный e = 1 - J/2: ранг {np.linalg.matrix_rank(system(e))}, невязка на P = 1: {abs(system(e) @ np.ones(N)).max():.0e}')
        bad = tot = 0
        for _ in range(300):
            e = np.eye(N) + rng.uniform(0, .6) * rng.normal(size=(N, N)); o = [[i for i in range(N) if i not in S] for S in pairs]
            m = max(abs(np.linalg.solve(e[np.ix_(S, S)].T, e[np.ix_(O, S)].T)).sum(1).max() for S, O in zip(pairs, o))
            if m < (N - 4) / 2: tot += 1; bad += np.linalg.matrix_rank(system(e)) < N
        print(f'      граница max-нормы (N-4)/2: случаев под ней {tot}, нарушений {bad}')
