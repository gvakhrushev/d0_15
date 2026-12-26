"""Линейный счёт. Чередующийся поворот старшего уровня, ось 3: какой наименьший остаток строк на размах, если продолжить его на L мелких уровней."""
import os, sys, itertools
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'B20')); from linear import *
def tree(S, k, L):
    """матрицы (строки всех уровней, старшие буквы) от мелких букв частоты k и её частей"""
    if L == 0: return S.raw(np.array(k)), np.eye(28, dtype=complex)
    R, C = [], []
    for n in itertools.product((0, 1), repeat=4):
        q = np.array(k)/2+np.pi*np.array(n); r, c = tree(S, q, L-1); R.append(r); C.append(D(q)[:, None]*c)
    C = np.concatenate(C, 1); m = sum(r.shape[0] for r in R); B = np.zeros((m, C.shape[1]), complex); i = j = 0
    for r in R: B[i:i+r.shape[0], j:j+r.shape[1]] = r; i += r.shape[0]; j += r.shape[1]
    return np.concatenate([S.raw(np.array(k))@C, B]), C
def cost(S, k, L):
    """наименьший остаток при единичной старшей букве K_3: через дополнение Шура по мелким уровням"""
    # рекурсивно: Q(k) = наименьшая сумма квадратов строк уровней 0..L при данных старших буквах
    M = S.raw(np.array(k)); Q0 = M.conj().T@M
    if L == 0: return Q0
    G = np.zeros((28, 28), complex)
    for n in itertools.product((0, 1), repeat=4):
        q = np.array(k)/2+np.pi*np.array(n); Q = cost(S, q, L-1); d = D(q); u, V = np.linalg.eigh(Q); G += (d[:, None]*V)@np.diag(1/(np.maximum(u, 0)+1e-13))@(d[:, None]*V).conj().T
    return Q0+np.linalg.inv(G)
if __name__ == '__main__':
    print('репер | мелких уровней | наименьший остаток на единицу размаха K вдоль своей оси, для шести плоскостей поворота')
    for fr in range(6):
        S = Sym(I4 if fr == 0 else random_e(np.random.default_rng(100+fr), .25))
        for ax in (0, 3):
            for L in (1, 2, 3):
                k = [0.]*4; k[ax] = np.pi; Q = cost(S, k, L); i = list(range(6*ax, 6*ax+6)); o = [j for j in range(28) if j not in i]
                A = Q[np.ix_(i, i)]-Q[np.ix_(i, o)]@np.linalg.pinv(Q[np.ix_(o, o)], rcond=1e-10)@Q[np.ix_(o, i)]
                print(fr, '| ось', ax, '|', L, '|', np.round(np.sqrt(np.maximum(np.linalg.eigvalsh((A+A.conj().T)/2), 0)), 5), flush=True)
