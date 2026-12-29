"""К B46. Малый шаг букв из сравнений при всех заменах шагов: проверка равенств. Репер, мерка, y, повороты любые, непрерывность не предполагается."""
import os, sys, itertools
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', d) for d in ('B14', 'B31', 'B41', 'B42')]; from loop_check import *
from prop3_check import Net, O4
inv = np.linalg.inv; rng = np.random.default_rng(46)
def field(sd, s=.4):   # свой репер и своя мерка в каждом узле
    d = {}; g = np.random.default_rng(sd)
    def th(q):
        k = tuple(int(v) for v in q)
        if k not in d: d[k] = np.exp(.5*g.normal())*(I4+s*g.normal(size=(4, 4)))
        return d[k]
    return th
def pairS(th, x, t, w, P, Ut, Pp, U):   # вклад петель (w, t) и (t, w) из угла x
    p, r, q = x+t, x+w, x+t+w; H = P@Ut@inv(Pp)@inv(U); A = th(x)@w+P@(th(r)@w)+P@(th(r)@t)+P@Ut@(th(q)@t); B = th(x)@t+U@(th(p)@t)+U@(th(p)@w)+U@Pp@(th(q)@w); return A+inv(H)@A-B-H@B
def circ(th, x, v, u):   # центральный обход в рамке K = 0
    f = lambda z, a: th(z)@a; D = lambda g, a: (lambda z: g(z+a)-g(z-a)); M = lambda g, a: (lambda z: (g(z+a)+2*g(z)+g(z-a))/4)
    return D(M(lambda z: f(z, u), u), v)(x)-D(M(lambda z: f(z, v), v), u)(x)
def unimod(vs): return abs(round(np.linalg.det(np.array(vs).T))) == 1
if __name__ == '__main__':
    ok = True
    # 1. обход клетки при переменных e и Phi
    m = 0
    for sd in range(12):
        N = Net(sd, .5); th = field(sd); a, b = [(0, 1), (2, 3), (1, 3)][sd % 3]; t = [[a], [b], [a, b], [(a+1) % 4]][sd % 4]; tail = [[], [0], [3, 2], [1]][(sd//2) % 4]; x = np.zeros(4, int); vt = sum(O4[i] for i in t); p = x+vt; U = N.path(x, t); s = 0; w = O4[a]+O4[b]+sum((O4[i] for i in tail), np.zeros(4, int))+vt
        for h, h2 in (([a, b], [b, a]), ([b, a], [a, b])): P = N.path(x, t+h+tail); Ut = N.path(x+w, t); o = pairS(th, x, vt, w, P, Ut, N.path(p, h+tail+t), U); n = pairS(th, x, vt, w, P, Ut, N.path(p, h2+tail+t), U); s = s+n-o
        F = N.path(p, [a, b])@inv(N.path(p, [b, a])); r = U@(F+inv(F)-2*I4)@(inv(U)@(th(x)@(w-vt))-th(p)@(w-vt)-2*th(p)@vt); m = max(m, abs(s-r).max()/abs(n-o).max())
    print(f'1. обход клетки, репер и мерка свои в каждом узле: расхождение {m:.0e}'); ok &= m < 1e-8
    # 2. строка y счёта: петли с переменными e, Phi и K против pairS, и рамка K = 0 против circ
    G = Torus((5,)*4); X = G.X-2; m = 0
    for sd in range(3):
        th = field(100+sd); f = rng.normal(size=G.N)*.4; e = np.array([th(x) for x in X])*np.exp(-f)[:, None, None]; g = G.grad(e, f, np.zeros((G.N, 4)), np.zeros((G.N, 4, 6)))[3]; i = np.where(~X.any(1))[0][0]; B = inv(e[i]); d = np.linalg.det(e[i]); S_ = {(r, t): circ(th, np.zeros(4, int), O4[r], O4[t])*np.exp(-f[i]) for r in range(4) for t in range(4) if r != t}
        q = sum(B[t]*(B[r]@S_[r, t]) for r, t in S_); c = g[i]@q/(q@q); m = max(m, abs(g[i]-c*q).max()/abs(g[i]).max()); k = c/d
    print(f'2. строка y при K = 0 против свёртки центральных обходов: расхождение {m:.0e}, множитель/det e {k:.4f}'); ok &= m < 1e-9
    # 3. алгебра: Q_{v,u} на коротких векторах, строка y во всех базисах; ожидаем 20 = билинейные без следа
    V = [np.array(v) for v in itertools.product((-1, 0, 1), repeat=4) if any(v) and next(c for c in v if c) > 0 and sum(map(abs, v)) <= 3]; pr = {}; 
    for i, j in itertools.combinations(range(len(V)), 2):
        W = np.array([V[i], V[j]]); g = np.gcd.reduce([abs(round(np.linalg.det(W[:, c]))) for c in map(list, itertools.combinations(range(4), 2))])
        if g == 1: pr[i, j] = len(pr)
    R = []; L = list(itertools.combinations(range(len(V)), 4)); rng.shuffle(L)
    for q in L:
        if not unimod([V[i] for i in q]): continue
        Bd = inv(np.array([V[i] for i in q]).T)
        for a in range(4):
            r = np.zeros(4*len(pr)); u = q[a]
            for c in range(4):
                if c != a: k = (q[c], u); sg = 1; k, sg = (k, 1) if k in pr else (k[::-1], -1); r[4*pr[k]:4*pr[k]+4] += sg*Bd[c]
            R.append(r)
        if len(R) > 24*len(pr): break
    R = np.array(R); s = np.linalg.svd(R, compute_uv=False); nul = R.shape[1]-int((s > 1e-9*s[0]).sum()); print(f'3. векторов {len(V)}, пар {len(pr)}, строк {len(R)}: размерность решений {nul}, билинейных без следа 20'); ok &= nul == 20
    # 4. билинейность обхода на волне z: остаётся ли что-нибудь вне точек +-1
    def lin(z):
        o = []; Z = lambda v: np.prod(z**v); c = lambda v, u: np.array([(Z(v)-1/Z(v))*(Z(u)+2+1/Z(u))/4*u-(Z(u)-1/Z(u))*(Z(v)+2+1/Z(v))/4*v])
        for a, b_ in itertools.permutations(range(4), 2):
            for n in range(-3, 4): o.append(c(O4[a]+n*O4[b_], O4[b_])-c(O4[a], O4[b_])-n*0)
        return np.concatenate(o)
    def lin2(z):   # разность третьего порядка по n убирает всё билинейное
        Z = lambda v: np.prod(z**v.astype(float)); c = lambda v, u: (Z(v)-1/Z(v))*(Z(u)+2+1/Z(u))/4*u-(Z(u)-1/Z(u))*(Z(v)+2+1/Z(v))/4*v; o = []
        for a, b_ in itertools.permutations(range(4), 2):
            f = [c(O4[a]+n*O4[b_], O4[b_]) for n in range(-3, 4)]; o += list(np.diff(np.array(f), 2, axis=0))
        return np.array(o)
    w = []
    for i in range(400):
        k = np.pi*rng.integers(0, 12, 4)/6 if i % 2 else rng.uniform(-np.pi, np.pi, 4); z = np.exp(1j*k)*(1 if i % 4 < 2 else np.exp(.3*rng.normal(size=4)))
        D = np.sqrt((abs(z-1/z)**2).sum())
        if D > .3: w.append(np.linalg.svd(lin2(z), compute_uv=False)[-1]/D)
    print(f'4. билинейность на {len(w)} волнах, в том числе растущих: наименьшее число / расстояние до чётности {min(w):.3f}'); ok &= min(w) > .01
    print('все ожидания выполнены:', bool(ok))
