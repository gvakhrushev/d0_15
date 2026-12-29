"""К B52. Запись, у которой на каждом уровне свои дыры, а предел есть пыль. Начальный момент: g = psi^4 delta, строка энергии c = -Lap_h(psi)/(2 pi).
Уровень j: шаг h, дыры на расстоянии a = K h, масса sigma(x) a^3, дыра стоит в середине ячейки сетки."""
import numpy as np
sig = lambda r2: np.where(r2 < .25, np.maximum(1-4*r2, 0)**4, 0.)
rr = np.linspace(0, .5, 200001); Q = np.concatenate([[0], np.cumsum((sig(rr**2)*rr**2)[1:]+(sig(rr**2)*rr**2)[:-1])/2])*(rr[1])
Mout = 4*np.pi*Q[-1]; dp = np.zeros_like(rr); dp[1:] = 2*np.pi*Q[1:]/rr[1:]**2                 # -psi0'
tail = np.concatenate([np.cumsum(((dp[1:]+dp[:-1])/2)[::-1])[::-1], [0]])*rr[1]; PSI0 = 1+Mout/(2*.5)+tail
def psi0(x): return np.interp(np.sqrt((x**2).sum(-1)), rr, PSI0)
def grad0(x): r = np.sqrt((x**2).sum(-1)); return -np.interp(r, rr, dp)[..., None]*x/np.maximum(r, 1e-12)[..., None]
def holes(h, K):
    a = K*h; m = int(.5/a)+2; g = (np.arange(-m, m)+.5)*a; X = np.stack(np.meshgrid(g, g, g, indexing='ij'), -1).reshape(-1, 3)
    s = sig((X**2).sum(1)); X = X[s > 0]; return X, s[s > 0]*a**3
def psi(x, H, grad=False):
    X, m = H; out = np.empty(x.shape if grad else len(x))
    for i in range(0, len(x), 400):
        d = x[i:i+400, None]-X[None]; r2 = (d**2).sum(-1)
        out[i:i+400] = -(d*(m/2/r2**1.5)[..., None]).sum(1) if grad else 1+(m/2/np.sqrt(r2)).sum(1)
    return out
E = np.vstack([np.zeros((1, 3)), np.eye(3), -np.eye(3)])
def row(x, h, H):
    p = psi((x[:, None]+h*E[None]).reshape(-1, 3), H).reshape(-1, 7); return -(p[:, 1:].sum(1)-6*p[:, 0])/h**2/(2*np.pi)
if __name__ == '__main__':
    rng = np.random.default_rng(0); ok = True
    print('А. Буквы при K = 5: расхождения / h и расхождение связи (градиента). Узлы, в том числе вплотную к дырам')
    print('  h     дыр   |psi-пыль|/h  |grad psi-grad пыль|  хранение |psi_j+1-psi_j|/h'); T = []; hs = [1/32, 1/64, 1/128, 1/256]
    for j, h in enumerate(hs):
        H = holes(h, 5); x = np.round(rng.uniform(-.27, .27, (800, 3))/h)*h
        x[:200] = np.round(((lambda Z: Z[rng.integers(0, len(Z), 200)])(H[0][(H[0]**2).sum(1) < .2]))/h+.25)*h
        p = psi(x, H); st = abs(p-psi(x, holes(h/2, 5))).max()/h
        T.append((abs(p-psi0(x)).max()/h, np.sqrt(((psi(x, H, True)-grad0(x))**2).sum(1)).max(), st))
        print(f'1/{round(1/h):<4d}{len(H[0]):7d}   {T[-1][0]:.3f}        {T[-1][1]:.3f}                {st:.3f}', flush=True)
    T = np.array(T); ok &= bool(np.all(T[-1] < .3*T[0]))
    print('Б. Строка энергии по кубикам K^3 ячеек вокруг дыр, h = 1/256:  K, доля ячеек с |c| > 0.2, наибольшая |c|, среднее c / плотность пыли'); B = []
    for K in (5, 9, 13, 17):
        h = 1/256; H = holes(h, K); inner = np.where((H[0]**2).sum(1) < .06)[0]
        k = (np.arange(K)-(K-1)/2)*h; c = np.stack(np.meshgrid(k, k, k, indexing='ij'), -1).reshape(-1, 3); R, S0 = [], []
        for i in rng.choice(inner, min(len(inner), 8), replace=False):
            R.append(row(H[0][i]+c+h/2, h, H)); S0.append(H[1][i]/(K*h)**3)
        R = np.array(R); B.append(((abs(R) > .2).mean(), abs(R).max(), R.mean()/np.mean(S0))); print('%3d  %.3f  %.0f  %.2f' % (K, *B[-1]), flush=True)
    B = np.array(B); ok &= bool(np.all(np.diff(B[:, 0]) < 0) and np.all(np.diff(B[:, 1]) > 0) and np.all(abs(B[:, 2]-1) < .1))
    print('все ожидания выполнены:', ok)
