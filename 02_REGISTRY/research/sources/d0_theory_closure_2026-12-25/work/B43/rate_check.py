"""К B43. 1) Плоская запись e = dX, K = y = 0, X = x + сумма v h_i^2 eps_i cos(2 pi q x / h_i): строки малы при всех заменах шагов, а разделённая разность e растёт как сумма eps_i.
2) Норма L^p суммы волн с размахом eps_i против корня из суммы квадратов. 3) Плоская волна L'' = -b'^2 L: граница суммы квадратов из самого уравнения."""
import os, sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', d) for d in ('B14', 'B31', 'B41', 'B42')]; from recode_check import *
V = np.array([[.3, -.2, .1, .25], [.1, .3, -.25, .15], [-.2, .15, .3, .1]])/10; Q = np.array([[.31, .17, -.23, 0], [-.13, .29, .19, 0], [.21, -.11, .13, 0]])   # окно rows() постоянно по оси 3
def flat(eps, n, J):
    def e(x):   # x в шагах уровня J
        o = np.broadcast_to(I4, (len(x), 4, 4)).copy()
        for i in range(1, n+1): a = i % 3; o -= 2*np.pi*2.**-i*eps(i)*np.sin(2*np.pi*(x@Q[a])*2.**(i-J))[:, None, None]*np.outer(V[a], Q[a])
        return o
    return e
if __name__ == '__main__':
    ok = True
    for nm, eps in (('1/i', lambda i: 1/i), ('i^-1/2', lambda i: i**-.5), ('2^-i/2', lambda i: 2**(-i/2))):
        R = []
        for J in (4, 8, 16, 24):
            r = np.array([rows(A, flat(eps, J+6, J), None, [0]*4, 2.**-J)[:4] for A in AS]).max(0); d = abs(flat(eps, J+6, J)(np.array([[1, 0, 0, 0.]]))-flat(eps, J+6, J)(np.zeros((1, 4)))).max()*2.**J; R.append((r[1], r[2], d)); print(f'eps_i = {nm}, уровень {J}: строки e {r[0]:.0e}, Phi {r[3]:.0e}, y {r[1]:.1e}, связь {r[2]:.1e}; связь/eps_J {r[2]/eps(J):.3f}; |De|/h в нуле {d:.3f}; сумма eps {sum(eps(i) for i in range(1, J+1)):.1f}', flush=True)
        R = np.array(R); ok &= (R[:, 1]/np.array([eps(J) for J in (4, 8, 16, 24)])).max() < .2 and (R[-1, 2] > 1.7*R[0, 2] if nm != '2^-i/2' else abs(R[-1, 2]/R[-2, 2]-1) < .02)
    x = np.random.default_rng(0).random(200000)
    for nm, eps in (('1/i', lambda i: 1/i), ('i^-1/2', lambda i: i**-.5)):
        s = 0; o = []
        for i in range(1, 45):
            s = s+eps(i)*np.cos(2*np.pi*((2**i*x) % 1))
            if i in (11, 22, 44): o.append((np.mean(s**2)**.5, np.mean(s**6)**(1/6), abs(s).max(), sum(eps(k)**2 for k in range(1, i+1))**.5))
        print(f'сумма волн, eps_i = {nm}, 11, 22, 44 волны: L2, L6, корень из суммы квадратов: '+'; '.join(f'{a:.2f} {b:.2f} {d:.2f}' for a, b, c, d in o))
    # плоская волна L'' = -b'^2 L: сумма phi^2 b'^2 не больше суммы phi'^2, phi = sin(pi u/l) до обращения L в нуль
    for n in (4, 8, 12):
        c = 2.; u = np.linspace(0, 3, 1200001); du = u[1]; bp = sum(c*i**-.5*np.cos(2**i*u+i) for i in range(1, n+1)); L, Lp, z = 1., 0., None
        for t in range(len(u)):
            Lp -= bp[t]**2*L*du; L += Lp*du
            if L <= 0: z = t; break
        l = u[z]; f = np.sin(np.pi*u[:z]/l); A = (f**2*bp[:z]**2).sum()*du; B = np.pi**2/2/l; ok &= A <= B
        print(f'плоская волна, {n} масштабов: L > 0 на длине {l:.3f}; сумма phi^2 b^2 = {A:.2f} не больше {B:.2f}')
    print('все ожидания выполнены:', bool(ok))
