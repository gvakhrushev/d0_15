"""К B36. 1: точная плоская запись, где дрожание размаха 2^(-m/2) включается по чётности числа единиц в двоичной записи уже хранимой буквы. Строки и старые буквы.
2: (В): 45 строк полусуммы на буквах K, y при неизменных e, Phi обратимы вдали от компоненты pi. 29 строк полуразности (без строки e, она у мерок общая) нет.
3: у любой частоты цепь уточнений доходит до частоты без компоненты pi не больше чем за столько шагов, сколько активных осей."""
import os, sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', d) for d in ('B14', 'B31')]; from lat import *
from margin_check import Full
from fractions import Fraction as Fr
def letters(J, on=lambda f, m: bin(f.numerator).count('1') & 1):
    """f в узлах уровня J на [0, 1): середина отрезка уровня m получает добавку, если внутреннее правило on по букве левого конца даёт 1."""
    f = [Fr(1)]; hist = [f]; sw = []
    for m in range(1, J+1):
        g = []; c = Fr(1, 2**((m+1)//2+4)); s = []
        for i, a in enumerate(f): b = f[(i+1) % len(f)]; t = on(a, m) if m > 1 else 1; s.append((float(a), t)); g += [a, (a+b)/2+t*c]
        f = g; hist.append(f); sw.append(s)
    return f, hist, sw
if __name__ == '__main__':
    ok = True; rng = np.random.default_rng(1); f, hist, sw = letters(12); print('1. правило по цифрам старой буквы')
    for j in (4, 6, 8, 10, 12):
        g = hist[j]; d = max(abs(g[i]-g[i-1]) for i in range(len(g))); s = sorted(sw[j-1]); near = min((s[i+1][0]-s[i][0] for i in range(len(s)-1) if s[i][1] != s[i+1][1]), default=np.nan); v4 = np.mean([float(g[i]-g[i-1])**4 for i in range(len(g))])*4.**j; print(f'   уровень {j}: наибольшая разность / sqrt(h) = {float(d)*2**(j/2):.3f}, среднее четвёртых степеней / h^2 = {v4:.1e}, включено {sum(t for _, t in s)} из {len(s)}, ближайшие буквы с разным узором {near:.1e}')
    ok &= all(hist[j][::2] == hist[j-1] for j in range(1, 13)); a = np.array([float(x) for x in hist[4]]); b = np.array([float(x) for x in hist[3]]); E = np.roll(I4+.2*rng.normal(size=(4, 4)), -1, axis=1); G = Torus((16, 8, 4, 1)); c = rng.normal(size=4)*.1+1; e = np.broadcast_to(E, (G.N, 4, 4)).copy()
    for r, h in ((0, a), (1, b), (2, c)): e[:, :, r] *= h[G.X[:, r]][:, None]
    r = G.grad(e, np.zeros(G.N), np.zeros((G.N, 4)), np.zeros((G.N, 4, 6))); top = max(abs(x).max() for x in r[1:]); print(f'   все строки двух мерок: не больше {top:.0e}'); e[5, 0, 0] += .01; bad = G.grad(e, np.zeros(G.N), np.zeros((G.N, 4)), np.zeros((G.N, 4, 6))); print(f'   контроль, испорчена одна буква: {max(abs(x).max() for x in bad[1:]):.1e}'); ok &= top < 1e-14
    print('2. наименьшее сингулярное число на буквах K, y, поиск минимума при |k_i| <= pi - 0,5'); from scipy.optimize import minimize; C = np.pi-.5
    for nm, time, act in (('три пространственные', 0, 3), ('время и две', 1, 3), ('четыре', 1, 4)):
        for seed in (3, 6, 8):
            q = np.random.default_rng(seed); E = I4+.2*q.normal(size=(4, 4)); F = Full(E if time else np.roll(E, -1, axis=1)); out = []
            for lo in (0, 16):
                g = lambda k: np.linalg.svd(F(np.r_[C*np.tanh(k), np.zeros(4-act)])[lo:, 17:], compute_uv=False)[-1]; R = q.normal(size=(1000, act))*1.2; v = [g(k) for k in R]; out.append(min(minimize(g, R[i], method='Nelder-Mead', options=dict(xatol=1e-8, fatol=1e-13, maxiter=1200)).fun for i in np.argsort(v)[:10]))
            print(f'   {nm}, репер {seed}: 45 строк полусуммы {out[0]:.1e}, 29 строк полуразности {out[1]:.0e}', flush=True); ok &= out[0] > 1e-3 and out[1] < 1e-9
    def depth(k): return 0 if '1' not in k else 1+max(depth(''.join(x)) for x in itertools.product(*[{'0': '01', '1': 'x', 'x': 'x'}[t] for t in k]))   # 0: нуль, 1: pi, x: прочее
    D = {n: max(depth(''.join(k)) for k in itertools.product('01x', repeat=n)) for n in (3, 4)}; print('3. наибольшая глубина цепи:', D); ok &= D == {3: 3, 4: 4}; print('все ожидания выполнены:', ok)
