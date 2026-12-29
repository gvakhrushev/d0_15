"""К B53. Плоская область, K = y = 0. Отклик счёта на букву связи omega_t, разложенный по классам петель (плоскость r, четверть s,u).
Счёт линейно по omega: sum_x sum_{r != t} su c^{rt}(x) [обход]/h^2, c^{rt}(x)[X] = det e b^r X eta b^t, e = dX."""
import itertools, numpy as np
eta = np.diag([1., -1, -1, -1]); rng = np.random.default_rng(3)
G = [np.outer(np.eye(4)[i], np.eye(4)[j])@eta-np.outer(np.eye(4)[j], np.eye(4)[i])@eta for i in range(4) for j in range(i)]
Q2 = rng.normal(size=(4, 4, 4)); Q2 += Q2.transpose(0, 2, 1); Q3 = rng.normal(size=(4, 4, 4, 4)); Q3 = sum(Q3.transpose((0,)+tuple(1+i for i in p)) for p in itertools.permutations(range(3)))/6
def e(x, curved): return np.eye(4)+(curved*(.15*np.einsum('mrs,s->mr', Q2, x)+.1*np.einsum('mrst,s,t->mr', Q3, x, x)))
def c(x, r, t, curved):
    E = e(x, curved); b = np.linalg.inv(E); return np.linalg.det(E)*np.array([b[r]@X@eta@b[t]-b[t]@X@eta@b[r] for X in G])
def split(h, t, curved):
    """вклад каждого класса (r, s, u) в производную по omega_t на ребре (0, +t)"""
    I = np.eye(4)*h; out = {}
    for r in range(4):
        if r == t: continue
        for s in (1, -1):
            for u in (1, -1):
                z = np.zeros(4)
                # ребро t: дальнее (после шага s r) входит с +u, ближнее с -u; начало x так, чтобы середина была t/2
                st = z if u == 1 else z+I[t]
                out[r, s, u] = s*u*(u*c(st-s*I[r], r, t, curved)-u*c(st, r, t, curved))/h
    return out
def by(sp, key):
    d = {}
    for k, v in sp.items(): d[key(k)] = d.get(key(k), 0)+v
    return max(abs(v).max() for v in d.values())
if __name__ == '__main__':
    keys = {'ничего': lambda k: 0, 'четверть (s,u)': lambda k: k[1:], 'обход su': lambda k: k[1]*k[2], 'плоскость r': lambda k: k[0], 'плоскость и четверть': lambda k: k}
    T = {}
    print('помнят | прямые имена | кривые имена, h = 1/16, 1/64, 1/256 | отношение соседних'); 
    for n, k in keys.items():
        a = max(by(split(1/64, t, 0), k) for t in range(4)); v = [max(by(split(h, t, 1), k) for t in range(4)) for h in (1/16, 1/64, 1/256)]
        T[n] = v; print(f'{n:22s} {a:.0e}  ', ' '.join(f'{x:.1e}' for x in v), f'  {v[1]/v[2]:.1f}')
    sub = []
    for t in range(4):
        sp = split(1/256, t, 1); R = [r for r in range(4) if r != t]
        for m in (1, 2):
            for C in itertools.combinations(R, m): sub.append(abs(sum(v for k, v in sp.items() if k[0] in C)).max())
    print('наименьший отклик по неполным наборам плоскостей, h = 1/256: %.2f' % min(sub))
    ok = T['ничего'][2] < 1e-3 and T['четверть (s,u)'][2] < .05 and 3.5 < T['четверть (s,u)'][1]/T['четверть (s,u)'][2] < 4.5 and T['плоскость r'][2] > .3 and min(sub) > .1
    print('все ожидания выполнены:', bool(ok))
