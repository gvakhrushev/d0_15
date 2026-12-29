"""К LINE_GROWTH_TASK_RU.md. Постоянный репер, u, v линейны. Обычная волна и знакопеременная (-1)^x0 g(отражённая линия):
обе решают строку с малой невязкой; отношение (интеграл по u от max по v X-^2)/(max по v интеграла X-^2) у второй растёт как 1/ширина."""
import sys
import numpy as np
S = lambda q, r, d: np.roll(q, -d, r); D = lambda q, r: (S(q, r, 1) - S(q, r, -1)) / 2; I = (slice(3, -3),) * 2
def run(n, w, alt):
    h = 1 / n; x = np.stack(np.meshgrid(*[np.arange(-n, n + 1)] * 2, indexing='ij'), -1); dv, du = h * np.array([1., .5]), h * np.array([.4, -1.1])
    c = np.array([-du[0], du[1]]) if alt else du; P = lambda e: x[..., 0] * e[0] + x[..., 1] * e[1]; y = P(c); g = np.sqrt(w) * np.tanh(y / w); be = g * ((-1.)**x[..., 0] if alt else 1); vol = dv[0] * du[1] - dv[1] * du[0]
    Xm = -(dv[1] * D(be, 0) - dv[0] * D(be, 1)) / vol; Xp = (du[1] * D(be, 0) - du[0] * D(be, 1)) / vol
    row = dv[1] * D(Xp, 0) - dv[0] * D(Xp, 1) - du[1] * D(Xm, 0) + du[0] * D(Xm, 1); u, v = P(du)[I], P(dv)[I]; q = Xm[I]**2; ok = (abs(u) < .4) & (abs(v) < .4); bw = 3 * h
    iu, iv = np.floor((u[ok] + .4) / bw).astype(int), np.floor((v[ok] + .4) / bw).astype(int); m = iu.max() + 1, iv.max() + 1; T = np.zeros(m); N = np.zeros(m); np.add.at(T, (iu, iv), q[ok]); np.add.at(N, (iu, iv), 1); T = T / np.maximum(N, 1)
    return abs(row[I]).max() / h**2, abs(be).max(), T.sum(0).max() * bw, T.max(1).sum() * bw
print('вид, ширина: невязка строки/h^2, размах beta, наибольшая энергия на линии v, интеграл по u от наибольшего по v'); res = {}
for alt in (0, 1):
    for w, n in ((.1, 300), (.05, 600), (.025, 1200)): r = run(n, w, alt); res[alt, w] = r; print('знакопеременная' if alt else 'обычная', w, ' '.join(f'{q:.3g}' for q in r))
ok = res[1, .025][3] > 3 * res[1, .1][3] and res[0, .025][3] < 1.3 * res[0, .1][3] and res[1, .025][2] < 1.3 * res[1, .1][2]; print('все ожидания выполнены:', bool(ok)); sys.exit(0 if ok else 1)
