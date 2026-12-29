# -*- coding: utf-8 -*-
"""К TWO_COORD_THEOREM_RU.md. low: оценка медленных волн одним уровнем через строки и две добавки; slow: медленная добавка от
произведения дрожащих имён на связь и y гасится; phi: алгебра роста Phi; three: одна проба при трёх координатах."""
import itertools, sys
import numpy as np
import sympy as sp
from rows import site_rows
from review_b9 import ETA, PR
from two_scales import unpack, matrix
from levels import plane, sector
from closed import closed
def low():
    """Одна оценка для всех |k| < 1: строки репера и Phi с весом 1/|k|, строки связи и y с весом 1, добавлены T/|k| и
    M = (C0 - C1)(s1^2 dG00 - s0^2 dG11)/(2|k|), dG от поворота рамки не зависит."""
    G = np.array([[1.3, .35], [.35, .8]]); out = []; dead = 0; lead = 0
    for n in (0, 2, 4, 6, 8):
        r = []
        for d in [(1.3 * np.cos(t), 1.3 * np.sin(t)) for t in np.linspace(0, np.pi, 13)] + [(1.3, 1.31), (1.3, .01)]:
            k = np.array(d) / 2**n; s = np.sin(k); C = np.cos(k / 2)**2; m = np.linalg.norm(k); W = np.r_[np.full(7, 1 / m), np.ones(8)]; X = np.zeros((2, 15), complex)
            X[0, [0, 3, 6]] = s[0] * s[1] * (C[0] - C[1]) / m; v = (C[0] - C[1]) / m
            X[1, [0, 2]] = v * s[1]**2 * G[0]; X[1, [1, 3]] = -v * s[0]**2 * G[1]; A = np.vstack([W[:, None] * closed(G, k), X]) * W
            O = np.zeros((10, 15), complex); O[:6, 9:] = np.eye(6); O[6:9, 4:7] = m * np.eye(3); O[9, 8] = np.sin(k[0] / 2); O[9, 7] = -np.sin(k[1] / 2); O = O * W
            U, S, V = np.linalg.svd(A); q = sum(S > 1e-8); dead = max(dead, np.linalg.norm(O @ V[q:].conj().T, 2)); r.append(np.linalg.norm(O @ V[:q].conj().T / S[:q], 2))
        out.append(max(r))
    k = np.array([.8, -.5]) * 1e-3; M = closed(G, k); s = np.sin(k); C = np.cos(k / 2)**2; R = s[0] * (C[1] * (M[10] + M[12]) / 2 - 2 * M[14]) - s[1] * (C[0] * (M[9] + M[11]) / 2 - 2 * M[13])
    z = np.array([-s[1], s[0]]); v = np.zeros(15, complex); v[13:15] = z; v[11:13] = -z / 4; v[9:11] = z / 4; lead = (R @ v) / (z @ G @ z)
    print('low: наибольшее отношение (связь, y, |k|h, |k|Phi, поток) к строкам и двум добавкам при |k| = 1,3 / 2^n, n = 0, 2, 4, 6, 8: ' + ' '.join('%.1f' % v for v in out) + f'; на ядре {dead:.0e}; множитель при s_perp G z в (2): {lead.real:.4f}')
    return max(out) < 1e3 and dead < 1e-5 and abs(abs(lead) - 3 / 8) < 1e-3
class Two:
    def __init__(s, E, ws): s.E = E; s.w = [(k, unpack(v), d) for k, v, d in ws]
    def f(s, p, k): return np.exp(1j * (p @ k))
    def e(s, p): return s.E + sum(d * (s.f(p, k)[..., None, None] * (s.E @ u[0])).real for k, u, d in s.w)
    def phi(s, p, a): return sum(d * (s.f(p, k) * u[1]).real for k, u, d in s.w)
    def y(s, p, a): return sum(d * (s.f(p, k)[..., None] * u[3]).real for k, u, d in s.w)
    def K(s, p, r, a): return sum(d * (s.f(p, k)[..., None, None] * u[2][np.broadcast_to(r, p.shape[:-1])]).real for k, u, d in s.w)
def bilinear(E, k1, v1, k2, v2, d=1e-3):
    x = np.zeros((1, 4)); S = 0; P = 2 * np.pi * np.arange(4) / 4; vec = lambda r: np.r_[np.diag(E.T @ r[0][0])[2:], r[2][0]]
    for f1, f2 in itertools.product(P, P):
        R = sum(a * b * vec(site_rows(Two(E, [(k1, np.exp(1j * f1) * v1, a * d), (k2, np.exp(1j * f2) * v2, b * d)]), x, 1., ETA)) for a in (1, -1) for b in (1, -1)); S = S + R * np.exp(-1j * (f1 + f2))
    return S / 32 / d**2
def slow():
    rng = np.random.default_rng(6); E = plane(-1.3, -.35, -.8); I = sector(1); r = {q: 0 for q in (0, .1, .01)}; far = 0
    for l in ((1, -1), (1, 0)):
        k1 = rng.uniform(.4, 2.7) * np.array([*l, 0, 0.]); v1 = np.zeros(45); v1[[0, 1, 4, 5]] = np.outer(rng.normal(size=2), l).ravel(); u = np.r_[rng.normal(size=2), 0, 0]; u /= np.linalg.norm(u)
        for j in range(7, 15):
            v2 = np.zeros(45); v2[I[j]] = 1
            for q in r: r[q] = max(r[q], abs(bilinear(E, k1, v1, -k1 + q * u, v2)).max())
            far = max(far, abs(bilinear(E, k1, v1, k1, v2)).max())
    print(f'slow: имена на связь и y, строки растяжений и Phi при медленной частоте 0; 0,01; 0,1: {r[0]:.0e} {r[.01]:.1e} {r[.1]:.1e}; при быстрой {far:.1e}'); return r[0] < 1e-9 and r[.01] < .15 * r[.1]
def phi():
    x, y = sp.symbols('x y'); rho = lambda x, y: (sp.Rational(4, 5) * (x + y) + 2 * x * y - 4) / (8 * x * y)
    a = sp.simplify(rho(x, -y) + rho(-x, y) - sp.Rational(1, 2) - 1 / (x * y)) == 0; b = sp.simplify(sum(rho(p * x, q * y) for p in (1, -1) for q in (1, -1)) - 1) == 0
    # ось k1 = 0: части (n0, n1), a11 = phi (2 + C1)/(C0 - C1), a10 = a11 s0/s1; три соотношения
    f = sp.symbols('f00 f10 f01 f11'); X = [x, -x, x, -x]; C1 = [1, 1, 0, 0]; al = [f[i] * (2 + C1[i]) / ((1 + X[i]) / 2 - C1[i]) for i in range(4)]; A = sp.Integer(3) / (x**2 - 1); sg = [1, -1, -1, 1]
    S = sp.solve([sum(al) - A, sum(q * v for q, v in zip(sg, al)) - x * A, sum(f) - 1], f[1:], dict=True)[0]; c = sp.simplify(S[f[2]] + S[f[3]] - sp.Rational(3, 10)) == 0
    q = sp.expand(sp.simplify(f[0]**2 + sum(S[v]**2 for v in f[1:]))); m = q.subs(f[0], sp.solve(sp.diff(q, f[0]), f[0])[0]); print('phi: доли на паре с xy < 0 дают 1/2 + 1/(xy):', a and b, '; на оси две части около pi несут вместе 3/10:', c, '; наименьшая сумма квадратов', sp.simplify(m)); return a and b and c and sp.simplify(m - sp.Rational(29, 100)) == 0
def three():
    rng = np.random.default_rng(2); E = np.eye(4) + .2 * rng.normal(size=(4, 4)); from near_line import family; import near_line; near_line.SG = -1.
    ms = list(itertools.product((0, 1), repeat=3)); ok = True
    def amp(R, T, k): U, s, V = np.linalg.svd(np.vstack([R, 1e-10 * np.eye(R.shape[1])]), full_matrices=False); Q = np.linalg.qr(family(E, k)[17:, :6])[0]; X = (T @ (V.conj().T / s))[17:]; return np.linalg.norm(X - Q @ (Q.conj().T @ X), 2)
    for nm, f in (('|k0| = |k1|, k2 = 0', lambda d: (1.3, 1.3 + d, 1.4 * d)), ('|k0| = |k1| = |k2|', lambda d: (1.3, 1.3 + d, -1.3 + 2 * d))):
        o = []
        for d in (.03, .003):
            k = np.r_[f(d), 0]; T, B = [], []
            for m in ms:
                q = k / 2 + np.pi * np.r_[m, 0]; v = np.ones(45); v[41:] = 2
                for r in range(4): v[17 + 6 * r:23 + 6 * r] = 2 * np.cos(q[r] / 2) * ((-1)**m[r] if r < 3 else 1)
                T.append(np.diag(v)); B.append(matrix(E, q))
            T = np.hstack(T); M = matrix(E, k); R = np.zeros((405, 360), complex); R[:45] = M @ T
            for i in range(8): R[45 * i + 45:45 * i + 90, 45 * i:45 * i + 45] = B[i]
            o.append((amp(M, np.eye(45), k), amp(R, T, k)))
        ok &= o[1][0] > 5 * o[0][0] and o[1][1] < 2 * o[0][1]
        print(f'three: {nm}, расстояние 0,03 и 0,003: один уровень {o[0][0]:.3g} {o[1][0]:.3g}; два уровня {o[0][1]:.3g} {o[1][1]:.3g}', flush=True)
    return ok
if __name__ == '__main__':
    r = [low(), slow(), phi(), three()]; print('все ожидания выполнены:', all(r)); sys.exit(0 if all(r) else 1)
