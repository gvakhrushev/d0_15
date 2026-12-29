"""К FOUR_THEOREM_RU.md, раздел 3. Ядро строк, когда одна или две составляющие частоты равны pi, остальные общие; наименьшие сингулярные числа рядом, делённые на расстояние r; какие буквы в добавочном ядре."""
import numpy as np
from four_chain import Lin, REP, PI
rg = np.random.default_rng(8); A = Lin(REP[0]()); u = rg.uniform(.4, 2.6, 4) * rg.choice([-1, 1], 4)
for nm in ('abcd', 'abcp', 'pbcd', 'apcp', 'abc0', '0bcp', '0b0p'):
    k = np.array([PI if c == 'p' else 0. if c == '0' else x for c, x in zip(nm, u)]); U, s, w = np.linalg.svd(A.mat(k[None])[0]); m = int((s < 1e-8 * s[0]).sum()); out = f'{nm}: ядро {m}'
    if m > 9:
        N = w[45 - m:]; parts = [np.linalg.matrix_rank(N[:, a:b], 1e-6) for a, b in ((0, 16), (16, 17), (17, 41), (41, 45))]; out += f'; ранги букв e, Phi, K, y в ядре: {parts}'
        for r in (.1, .01, .001): d = rg.normal(size=4); d /= np.linalg.norm(d); s = np.linalg.svd(A.mat((k + r * d)[None])[0], compute_uv=0); out += f'; r = {r}: {(s[45 - m:36] / r).round(3)}'
    print(out, flush=True)
