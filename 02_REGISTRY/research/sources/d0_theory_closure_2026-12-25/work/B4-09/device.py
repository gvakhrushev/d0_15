#!/usr/bin/env python3
"""Прибор для любого числа направлений N: регистр имён, точный счёт, передача в срок. Нужен numpy. Запуск: python3 -B device.py"""
import itertools, math, random
from fractions import Fraction
import numpy as np

# Имя: (знак, набор направлений). Две разные буквы при обмене меняют знак, повтор буквы даёт центральную смену (как K_r^2 = -1 в (Кв7)).
def mul(a, b):
    s, x = a; t, y = b; k = 0; z = x >> 1
    while z: k += bin(z & y).count('1'); z >>= 1                     # перестановки букв b через буквы a
    return (s ^ t ^ ((k + bin(x & y).count('1')) & 1), x ^ y)
def inv(a): return next(c for c in ((0, a[1]), (1, a[1])) if mul(a, c) == (0, 0))
def letter(r, s=0): return (s, 1 << r)
def prod(xs):
    p = (0, 0)
    for x in xs: p = mul(p, x)
    return p
def sgn(p):
    p = list(p); s = 1
    for i in range(len(p)):
        while p[i] != i: j = p[i]; p[i], p[j] = p[j], p[i]; s = -s
    return s

def order_table(N):
    """(Ск19) на всех началах: обмен виден только при i из {r,t}; буквы r и t дают противоположные знаки, обмен r и t тоже."""
    bad = 0; starts = [(s, x) for s in (0, 1) for x in range(1 << N)]
    for r, t in itertools.permutations(range(N), 2):
        J = {}
        for i in range(N):
            v = {(mul(prod([letter(r), letter(t), letter(i)]), g), mul(prod([letter(i), letter(r), letter(t)]), g)) for g in starts}
            same = {a == b for a, b in v}; opp = {a == (b[0] ^ 1, b[1]) for a, b in v}
            if i in (r, t): bad += opp != {True}; J[i] = prod([letter(r), letter(t), letter(i)])
            else: bad += same != {True}
        bad += (J[r][1], J[t][1]) != (1 << t, 1 << r) or J[r][0] == J[t][0]
        bad += prod([letter(t), letter(r), letter(t)])[0] == J[t][0]
    return bad

def missing(surv, slot, N):
    """Имя d, при котором упорядоченное произведение всех N показаний равно полному имени. None, если какой-то обмен сохранившихся не виден."""
    if len({x[1] for x in surv}) < N - 1: return None
    omega = (0, (1 << N) - 1); return mul(inv(prod(surv[:slot])), mul(omega, inv(prod(surv[slot:]))))

def full_count(N, L, rng):
    """Полный перебор: таблица порогов даёт знак на каждой оси каждого столбца. Возвращает расхождения с общей формулой."""
    cut = rng.integers(0, L + 1, (N, N)); lam = 2 * cut - L; det = round(np.linalg.det(lam)); bad = 0
    for slot in range(N):
        eq = 0; fix = 0; wrong = 0
        for ax in itertools.product(range(N), repeat=N):
            for k in itertools.product(range(L), repeat=N):
                x = [letter(ax[j], 0 if k[j] < cut[ax[j], j] else 1) for j in range(N)]
                f = missing(x[:slot] + x[slot + 1:], slot, N); eq += x[slot] == f; fix += f is None; wrong += 2 * (x[slot] != f)
        F = math.factorial(N) * L**N
        bad += 2 * eq != F + det; bad += wrong != 2 * N**N * L**N - F - det; bad += fix != N * (N**(N - 1) - math.factorial(N)) * L**N
    return bad, det

def transfer(S0, S1, L, g):
    """Одна группа: места u*g + r, два списка верных ответов. Возвращает число ошибок ранней квитанции на внутренних отметках и обратимость."""
    n = L * g; lists = []
    y = [[i for i in range(n) if S[i]] for S in (S0, S1)]; no = [[i for i in range(n) if not S[i]] for S in (S0, S1)]
    A = [len(v) for v in y]; m = min(A); q = min(map(len, no)); common = [(y[0][i], y[1][i]) for i in range(m)] + [(no[0][i], no[1][i]) for i in range(q)]
    rest = [(a, b) for a, b in zip(y[0][m:] + no[0][q:], y[1][m:] + no[1][q:])]; order = common + rest
    err = 0; rev = len({a for a, _ in order}) == len({b for _, b in order}) == n
    for place, pair in enumerate(order):
        u = place // g
        for m_ in (0, 1):
            b = m_ ^ (1 - S0[pair[0]]) if u < L - 1 else m_
            for s, S in enumerate((S0, S1)):
                b2 = b ^ (1 - S[pair[s]])
                if u < L - 1: err += b2 != m_
    return err, rev, A

def real_group(N, cuts, L):
    """Группа c = f: все сохранившиеся показания с разными осями, потерянное на своей оси. Список ответов d = f для одной версии."""
    out = []
    for u in range(L):
        for p in itertools.permutations(range(N)):
            for k in itertools.product(range(L), repeat=N - 1):
                kk = list(k) + [u]; x = [letter(p[j], 0 if kk[j] < cuts[p[j], j] else 1) for j in range(N)]
                out.append(x[-1] == missing(x[:-1], N - 1, N))
    return out

if __name__ == '__main__':
    print('1) порядок двух встреч на регистре из 2^(N+1) имён, нарушений (Ск19):', {N: order_table(N) for N in (2, 3, 4, 5, 9)})
    rng = np.random.default_rng(1); print('2) полный перебор адресов против (N! L^N + det)/2 и двух других чисел')
    for N, L, times in ((2, 4, 6), (3, 3, 4), (4, 2, 3)):
        r = [full_count(N, L, rng) for _ in range(times)]; print(f'   N = {N}, L = {L}: расхождений {sum(b for b, _ in r)}, определители {[d for _, d in r]}')
    print('   числа контракта при N = 4: 2*4^4 - 4! =', 2 * 4**4 - 24, ', 4(4^3 - 4!) =', 4 * (4**3 - 24), ', 4! =', 24)
    random.seed(2); bad = 0
    for _ in range(100000):
        N = random.choice((9, 16)); p = list(range(N)); random.shuffle(p); s = [random.getrandbits(1) for _ in p]
        bad += prod([letter(a, b) for a, b in zip(p, s)]) != ((sgn(p) < 0) ^ (sum(s) & 1), (1 << N) - 1)
    print('   N = 9 и 16, 100000 случайных адресов: знак имени против знака перестановки, расхождений', bad)
    print('3) передача в срок на настоящих группах: ошибки против 2(|a0 - a1| - G)+ , обратимость')
    bad = tot = 0; seen = set()
    for N, L, times in ((2, 6, 40), (3, 4, 30), (4, 2, 6)):
        for _ in range(times):
            c0 = rng.integers(0, L + 1, (N, N)); c1 = c0.copy()
            for _ in range(rng.integers(1, 4)): c1[rng.integers(N), rng.integers(N)] = rng.integers(0, L + 1)
            S0, S1 = real_group(N, c0, L), real_group(N, c1, L); G = len(S0) // L; err, rev, A = transfer(S0, S1, L, G)
            want = 2 * max(abs(A[0] - A[1]) - G, 0); tot += 1; bad += err != want or not rev; seen.add(err == 0)
            d = [round(np.linalg.det(2 * c - L)) for c in (c0, c1)]; bad += 2 * (A[0] - A[1]) != d[0] - d[1]
    print(f'   опытов {tot}, нарушений {bad}, встретились оба исхода: {seen == {True, False}}')
    print('4) переименование имён и чётность: перестановка двух имён на s^2 направлениях')
    for s in (2, 3, 4, 5):
        ix = list(itertools.product(range(s), repeat=2)); sw = lambda a: {0: 1, 1: 0}.get(a, a)
        print(f'   s = {s}: знак {sgn([ix.index((sw(a), sw(b))) for a, b in ix]):+d}, обращение направлений {sgn([ix.index((b, a)) for a, b in ix]):+d}')
    print('5) порог |d| <= c_N N_D n^8/T, c_N = N(N-1) N! 8^(N-1)/2, из размеров групп')
    for N in (4, 9, 16):
        G = Fraction(2 * 4 * N * (N - 1) * 2 * math.factorial(N) * 16**(N - 1), 2**(N + 1))      # мерки, порядки со знаками, две утраты, доля начал; T^(N-1), q D2 N_D вынесены
        c = G * 2 * 2**(N + 1) / (2**N * 32); print(f'   N = {N}: c_N = {c}, по формуле {N*(N-1)*math.factorial(N)*8**(N-1)//2}')
