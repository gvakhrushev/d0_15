"""Finite controls for II1–33. No physical selection or GR acceptance inferred."""
from itertools import product
from math import comb, exp, isclose, log, sqrt
from random import Random

import numpy as np


def need(condition, message):
    if not condition:
        raise ArithmeticError(message)


def near(x, y, message, tol=3e-10):
    need(isclose(x, y, rel_tol=tol, abs_tol=tol), (message, x, y))


phi = (sqrt(5) + 1) / 2
ell = log(phi)
p = 1 / phi
a = p**2
x = a
for _ in range(9):
    x = 4 * x * (1 - x)
q = a + 4 * p**10 * x


def info(t):
    return -(t * log(t) + (1 - t) * log(1 - t))


def div(t):
    return (1 - t) * log((1 - t) / p) + t * log(t / p**3)


def slope(t):
    return log(t / ((1 - t) * a))


D, Dp = div(q), slope(q)


def coarse():
    rng = np.random.default_rng(101)
    m = 8
    words = np.array(list(product((0., 1.), repeat=m)))
    pars = np.linspace(a, 0.487, m)

    def law(t):
        return np.prod(np.where(words, t, 1 - t), axis=1)

    prob = law(pars)
    score = (words - pars) / (pars * (1 - pars))
    matrices = [np.eye(len(words)), np.eye(m + 1)[words.sum(1).astype(int)],
                rng.dirichlet(np.ones(13), len(words))]
    for K in matrices:
        masses = np.einsum('i,ij->j', prob, K)
        post = prob[:, None] * K / masses
        rates = np.einsum('ij,ik->jk', post, words)
        B = (pars - rates) / (pars * (1 - pars))
        S = np.abs(B).sum(1)
        err = np.minimum(rates, 1 - rates).sum(1)
        need(np.max(np.abs(B + np.einsum('ij,ik->jk', post, score))) < 1e-11, "II3")
        need(np.all(S**2 <= m * (-np.log(masses)) / (2 * p**6) + 1e-10), "II4")
        kl = np.sum(post * np.log(np.maximum(1e-150, K / masses)), axis=0)
        need(np.sum(masses * S**2) <= m * np.sum(masses * kl) / (2 * p**6) + 1e-10, "II5")
        need(-log(masses.max()) <= log(K.shape[1]) + 1e-14, "II6")
        need(np.all(S >= 4 * (a * m - err) - 1e-10), "II7")
        need(np.all(-np.log(masses) >= 2 * np.maximum(0, a*m-err)**2 / m - 1e-10), "II7 mass")
        u = rng.uniform(-1., 1., m)
        dt = 1e-6
        fd = (np.log(np.einsum('i,ij->j', law(pars - dt*u), K)) - np.log(np.einsum('i,ij->j', law(pars + dt*u), K))) / (2*dt)
        need(np.max(np.abs(fd - np.sum(B*u, axis=1))) < 1e-7, "fixed K differential")
    # For a binomial reading use an exact central mode.
    m, k = 50, 21
    mass = [comb(m, i)*(k/m)**i*(1-k/m)**(m-i) for i in range(m+1)]
    need(mass.index(max(mass)) == k and mass[k] > 1/(m+1), "coarse mode")
    need((1-k/m)**m < 1e-10 and 1/(1-k/m) > 1, "rare fine mode")
    near(k/(k/m) - (m-k)/(1-k/m), 0, "zero modal class derivative")


# Strict comparisons in Z[phi], represented by two integers.
def passes(n, k, m):
    # phi^(n+2k-m) >= (n+1) binomial(n,k).
    power = n + 2*k - m
    if power < 0:
        return False
    i, j = 1, 0
    for _ in range(power):
        i, j = j, i+j
    bound = 2*((n+1)*comb(n, k)-i)-j
    return bound <= 0 or 5*j*j >= bound*bound


def tree(m):
    # Exact integer multiplicities of ongoing histories of each type.
    L = m*ell
    row, n = [1], 0
    leaves = []
    active_visits = passive_visits = passive_invalid = 0.
    while any(row):
        need(n < 60*(1+m), "deterministic stopping bound")
        nxt = [0]*(n+2)
        for k, count in enumerate(row):
            if not count:
                continue
            if passes(n, k, m):
                leaves.append((n, k, count))
            else:
                active_visits += count*q**k*(1-q)**(n-k)
                passive_visits += count*p**(n+2*k)
                passive_invalid += count*p**(n+2*k+4)
                nxt[k] += count
                nxt[k+1] += count
        n, row = n+1, nxt
    need(len({i for i, _, _ in leaves}) > 1, "genuine variable duration")
    prob = total = dtotal = length = dlength = net = dnet = 0.
    passive = weight = overlap = 0.
    score_sum = 0.
    for n, k, count in leaves:
        P = count*q**k*(1-q)**(n-k)
        O = count*p**(n+2*k)
        W = count/((n+1)*comb(n, k))
        X = log(P/O)
        score = (k-n*q)/(q*(1-q))
        Y = n+k+(k*log(q)+(n-k)*log(1-q))/ell
        near(X, (Y+k)*ell, "actual 11 mass")
        need(L-1e-11 <= log(W/O) <= L+3*ell+1e-11, "first crossing")
        need(X < L+3*ell+log(n+1)+1e-10, "overshoot")
        prob += P
        passive += O
        weight += W
        length += n*P
        dlength += n*P*score
        net += Y*P
        dnet += Y*P*score
        total += X*P
        dtotal += (X-L)*P*score
        score_sum += P*score
        overlap += sqrt(P*O)
    near(prob, 1., "all active mass")
    near(passive+passive_invalid, 1., "including passive 11")
    near(weight, 1., "prefix code")
    near(score_sum, 0., "centered score")
    near(length, active_visits, "occupations")
    near(total, D*length, "II9")
    near(dtotal, D*dlength+Dp*length, "II15")
    near(net, length*(1+q-info(q)/ell), "II19")
    near(dnet, (1+q-info(q)/ell)/D*dtotal + log(p/(1-q))/D*length, "II20-21")
    need(total >= L-1e-10 and passive <= exp(-L)*(1+1e-10), "II10")
    need(passive_visits <= 1/p**4+1e-10, "passive mean")
    need(overlap**2 <= passive*(1+1e-10), "II22, zero active error")
    return length, passive_visits, dtotal/length, dnet/length



def independent_nodes():
    # Distinguish every prefix, even if its (length, count) is shared.
    m = 2
    rng = Random(1519)
    U, leaves, costs = {}, [], {}

    def make(s, k):
        if passes(len(s), k, m):
            leaves.append(s)
            costs[s] = 1.25*len(s) + k + (k % 3)
            return
        U[s] = rng.uniform(-1., 1.)
        make(s+"0", k)
        make(s+"1", k+1)

    make("", 0)

    def freq(s):
        return q**s.count("1")*(1-q)**s.count("0")

    C, N, dX, dW = {}, {}, {}, {}
    for b in leaves:
        C[b] = costs[b] + log(freq(b))/ell
        N[b] = len(b)
    for v in reversed(list(U)):
        right, left = v+"1", v+"0"
        C[v] = q*C[right]+(1-q)*C[left]
        N[v] = q*N[right]+(1-q)*N[left]
        dX[v] = freq(v)*(D*(N[right]-N[left])+Dp)
        dW[v] = freq(v)*(C[right]-C[left])
    X = dict.fromkeys(U, 0.)
    W = dict.fromkeys(U, 0.)
    for b in leaves:
        z = log(freq(b)/p**(len(b)+2*b.count("1"))) - m*ell
        for i, digit in enumerate(b):
            v = b[:i]
            mass_score = freq(b)*(int(digit)-q)/(q*(1-q))
            X[v] += z*mass_score
            W[v] += C[b]*mass_score
    near(sum(abs(X[v]-dX[v]) for v in U), 0, "II15 all node rows")
    near(sum(abs(W[v]-dW[v]) for v in U), 0, "all node work rows")

    def physical(t):
        def walk(s, mass):
            if s in costs:
                return mass*(costs[s]+log(mass)/ell)
            r = q+t*U[s]
            return walk(s+"0", mass*(1-r)) + walk(s+"1", mass*r)
        return walk("", 1.)

    dt = 1e-5
    near(sum(dW[v]*U[v] for v in U), (physical(dt)-physical(-dt))/(2*dt),
         "all-node centered difference", 1e-7)
    return len(U)


def memory():
    # Two states with rows (1-x,x) and (y,1-y).
    def chain(t, tables, prices):
        (x0, y0), (x1, y1) = tables
        x, y = x0+t*(x1-x0), y0+t*(y1-y0)
        nu = (y/(x+y), x/(x+y))
        c = [r+t*(s-r) for r, s in prices]
        C = sum(v*j for v, j in zip(nu, c))
        w = (C-c[0])/x
        near(c[1]-y*w, C, "II24")
        delta = (prices[0][1]-prices[0][0]+(x1-x0)*w,
                 prices[1][1]-prices[1][0]-(y1-y0)*w)
        B = []
        for d in delta:
            b = d-2-(C-1-2*t)*slope(t)/div(t)
            near(b, d-log((1-t)/t)/ell-(C-info(t)/ell)*slope(t)/div(t), "II25")
            B.append(b)
        return C, sum(z*b for z, b in zip(nu, B)), B

    toggle = ((1., 1.), (1., 1.))
    P = ((.5, .2), (.75, .35))
    for tables, costs in ((toggle, ((1, 4), (1, 2))),
                          (P, ((2, 3), (4, 7))), (P, ((.5, 2.25), (1.2, 3.35)))):
        _, common, rows = chain(q, tables, costs)

        def price(t):
            return (chain(t, tables, costs)[0]-info(t)/ell)/div(t)

        dt = 1.e-6
        near(common, D*(price(q+dt)-price(q-dt))/(2*dt), "II26", 1.e-7)
        if tables == toggle:
            near(common, 0, "shared cancellation")
            need(rows == [1, -1], "independent survival")
        elif costs[0][0] < 1:
            near(sum(abs(b) for b in rows), 0, "II28 boundary potential")
        else:
            need(common < 0, "negative active tariff")
    near(ell*(1+2*q)-info(q), D, "II19 full price")
    need(0 < log(p/(1-q)) < Dp, "II21 sign reversal")


def tail():
    c = sqrt(p)
    v = np.array([c, p])
    G = np.array([[c, -p], [p, c]])
    near(np.linalg.norm(np.einsum('ij,j->i', G.T, v)-[1, 0]), 0., "active 10")
    u = np.einsum('ij,j->i', G, v)
    near(sum(v*u)**2, p, "zero tail overlap")
    near(sum(G[:, 1]*u)**2, a, "zero witness")
    near(sum(G[:, 1]*v), 0, "passive false alarm")
    active = [(1-q)*p, (1-q)*a, q, 0]
    passive = [p, 0, p**3, p**4]
    near(sum(active), 1, "II34 active")
    near(sum(passive), 1, "II34 passive")
    R = 1-(1-q)*a
    for n in range(1, 13):
        lower = sum(comb(n, k)*(1-q)**k*q**(n-k)*sum(v*u)**(2*k) for k in range(n+1))
        near(lower, R**n, "II35 support bound")
        near((active[0]+active[2])**n, lower, "attainment")
        near((passive[0]+passive[2])**n, (1-p**4)**n, "passive tail")
    near(1-2*p**2-p**3, 0., "HQ5 real witness")
    need((sqrt(p*(1-q))+sqrt(p**3*q))**2 <= 1-p**4, "II18")
    r, z = 4, 2.**-20
    eps = .013
    overlap = 2*sqrt(eps*(1-eps))
    gap = r*log(1+z*overlap**2/(1-z))
    need(0 < gap < 4*r*z*eps/(1-z), "II22")
    need(2*r*z*overlap/(1-z+z*overlap**2) <= 4*r*z*sqrt(eps)/(1-z), "II22 dJ")

    def finite(t, m, tariff, zero):
        f = tariff*t+zero*(1-t)-(info(t)+(1-t)*info(a))/ell
        return f*(1-(1-a*(1-t))**m)/(a*(1-t))

    def derivative(m, tariff, zero):
        dt = 1.e-5
        return (finite(q+dt, m, tariff, zero)-finite(q-dt, m, tariff, zero))/(2*dt)

    for tariff in (2., -log(q)/ell, 1.7):
        target = (tariff+log(q)/ell)/(a*(1-q)**2)
        for zero in (1., 78.):
            near(derivative(256, tariff, zero), target, "II38 with timeout", 3e-8)
            need(abs(derivative(128, tariff, zero)-target) <
                 abs(derivative(12, tariff, zero)-target), "II40")
    need(derivative(256, 2, 1) > 0 > derivative(256, 1.7, 1), "II39 economy")
    # Growing cost of the ordered zero sequence and an extra fee for a
    # repeated 10. Neither the time nor the price is frozen at the centre.
    from functools import lru_cache

    @lru_cache(None)
    def value(n, k, yes):
        if not n:
            return 0.
        return (q*(2+int(yes)+value(n-1, k, True)) +
                (1-q)*(k+1+p*value(n-1, k+1, yes)) -
                (info(q)+(1-q)*info(a))/ell)

    lo = (2+log(q)/ell)/(1-q)
    for k in (0, 4, 9):
        for seen in (False, True):
            ten = 2+int(seen)+value(159, k, True)
            zero = k+1+p*value(159, k+1, seen)
            b = ten-zero-(log((1-q)/q)-info(a))/ell
            need(b >= lo-1e-10, "II38 insertion with growing memory")
            if seen:
                near(b, lo+1/(1-q), "known additional tariff")
    return 1/(a*(1-q)), (2+log(q)/ell)/(a*(1-q)**2)


def paired():
    from math import ceil, expm1, sinh, tanh

    A = log(9.)
    K = 1 - A/sinh(A)
    eps = .1
    for gap in (.02, .008, .003, .001, .0002):
        x, y = q+gap/2, q-gap/2
        lam = log(x*(1-y)/(y*(1-x)))
        m = ceil(A/lam)
        up, down = x*(1-y), (1-x)*y
        hit = lambda j: -expm1(-lam*(j+m))/(-expm1(-2*lam*m))
        g = lambda j: (m*(2*hit(j)-1)-j)/gap
        N = g(0)
        near(1-hit(0), 1/(1+exp(m*lam)), "actual error")
        need(1-hit(0) <= eps, "fixed accuracy")
        need(N >= A*tanh(A/2)/(gap*lam)-1e-8, "KL lower bound")
        near(N, m*tanh(m*lam/2)/gap, "II42")
        for j in range(-m+1, m):
            near(up*(g(j+1)-g(j))+down*(g(j-1)-g(j)), -1., "II46 mean", 2e-8)
            near(up*(hit(j+1)-hit(j))+down*(hit(j-1)-hit(j)), 0., "II46 exit")
        dx = -1 + gap*m/(x*(1-x)*sinh(m*lam))
        dy = 1 - gap*m/(y*(1-y)*sinh(m*lam))

        def fixed(t, s):
            return m*tanh(m*log(t*(1-s)/(s*(1-t)))/2)/(t-s)

        h = 1.e-5*gap
        near((fixed(x+h, y)-fixed(x-h, y))*gap/(2*h*N), dx, "II43 x", 1e-6)
        near((fixed(x, y+h)-fixed(x, y-h))*gap/(2*h*N), dy, "II43 y", 1e-6)
        if gap == .02:
            # Occupation measure computed via an independent forward recursion.
            pos = np.arange(-m+1, m)
            state = np.zeros(len(pos))
            state[m-1] = 1.
            visits = np.zeros_like(state)
            for _ in range(100000):
                visits += state
                tmp = state*(1-up-down)
                tmp[1:] += up*state[:-1]
                tmp[:-1] += down*state[1:]
                state = tmp
                if sum(state) < 1.e-13:
                    break
            near(sum(visits), N, "full time including equal observations")
            vx = np.array([(1-y)*(g(j+1)-g(j))-y*(g(j-1)-g(j)) for j in pos])
            vy = np.array([(1-x)*(g(j-1)-g(j))-x*(g(j+1)-g(j)) for j in pos])
            near(sum(vx*visits)*gap/N, dx, "lift x")
            near(sum(vy*visits)*gap/N, dy, "lift y")
            need(sum((abs(vx)+abs(vy))*visits)*gap/N >= abs(dx)+abs(dy)-1e-10,
                 "independent norm")
            # A genuine near-minimizer with a paid mandatory last neutral pair.
            near((sum(visits)+1)/N, 1+1/N, "one more round")
        price = 1/(A*eps*(1-eps))
        bonus = price*gap*m*hit(0)*(1-hit(0))/(x*(1-x))
        need(dx < 0 < dx+bonus, "verdict price changes orientation")
    near(dx, -K, "II51 x", .002)
    near(dy, K, "II51 y", .002)
    near(dx+dy, 0, "equal sensitivity loss", .002)
    near(dx+2*dy, K, "unequal preparation gain", .003)
    print(f"paired d={gap} x={dx:.8f} y={dy:.8f} joint={dx+dy:.8f} scaled={dx+2*dy:.8f}")


def optimum():
    from math import floor, tanh
    eps = .1
    A = log((1-eps)/eps)

    def F(e):
        return (1-2*e)*log((1-e)/e)

    def solve(x, y, check=False):
        lam = log(x*(1-y)/(y*(1-x)))
        k = floor(A/lam)

        def error(j):
            return 1/(1+exp(j*lam))

        hi, lo = error(k), error(k+1)
        th = (hi-eps)/(hi-lo)
        near(th*lo + (1-th)*hi, eps, "two binding limits")
        need(-1e-10 <= th <= 1+1e-10, "valid mixing weight")
        J = th*F(lo) + (1-th)*F(hi)
        N = J/(lam*(x-y))
        if check:
            near(N, (k*(1-th)*tanh(k*lam/2)+(k+1)*th*tanh((k+1)*lam/2))/(x-y),
                 "II55-56 attainable optimum")
            need(-1.e-12 <= J-F(eps) <= lam**2, "II59 interpolation gap")
            for j in range(2*k+10):
                e = error(j)
                need(F(e) >= J+(e-eps)*(F(hi)-F(lo))/(hi-lo)-1.e-10,
                     "supporting chord over all tested exit levels")
        return N

    for gap in (.03, .005, .0002):
        x, y = q+gap/2, q-gap/2
        N = solve(x, y, True)
        h = gap*1.e-7
        dx = (solve(x+h, y)-solve(x-h, y))*gap/(2*h*N)
        dy = (solve(x, y+h)-solve(x, y-h))*gap/(2*h*N)
    near(dx, -2, "II60 reselected x", .003)
    near(dy, 2, "II60 reselected y", .003)
    print(f"reoptimized d={gap} x={dx:.8f} y={dy:.8f}")
    # Exactly on a boundary, test both one-sided derivatives.
    for k in (50, 500, 5000):
        y = q
        x = y*exp(A/k)/(1-y+y*exp(A/k))
        N = solve(x, y, True)
        for direction in (-1, 1):
            h = direction*(x-y)*1.e-6
            slope_one = (solve(x+h, y)-N)*(x-y)/(h*N)
            near(slope_one, -2, "II60 one-sided at a knot", 2/k)


def access():
    def kl(x, y):
        return x*log(x/y)+(1-x)*log((1-x)/(1-y))

    def joint(w, Q):
        return [z*r for z, t in zip((1-w, w), Q) for r in (1-t, t)]

    def jeff(P, Q):
        return sum((l-r)*log(l/r) for l, r in zip(P, Q))

    # Same table, all evidence is already present in the address.
    for width in (.03, .003, .0003):
        Q = (q, q+width)
        left, right = joint(.6, Q), joint(.4, Q)
        near(jeff(left, right), kl(.6, .4)+kl(.4, .6), "II61 sufficient address")
        near(sum(left[1::2])-sum(right[1::2]), .2*width, "II62 frequency loss")
    # Same address distribution. Compare conditional divergence with
    # variance of the table differences, including a negative control.
    for scale in (.0003, .00003):
        for width in (scale, scale*scale):
            Q = (q+scale, q+scale+width)
            R = (q, q+2*width)
            P1, P2 = joint(a, Q), joint(a, R)
            l, r = sum(P1[1::2]), sum(P2[1::2])
            more = jeff(P1, P2) - kl(l, r) - kl(r, l)
            base = sum(w*(kl(t, u)+kl(u, t)) for w, t, u in zip((p, a), Q, R))
            near(jeff(P1, P2), base, "II64", 1e-13)
            ratio = more/(l-r)**2
            if width == scale:
                need(ratio > .5, "II65 non-negligible side channel")
            else:
                need(abs(ratio) < .001, "II66 small side channel")


def constrained():
    from math import floor, tanh, expm1
    eps = .1
    A = log((1-eps)/eps)
    for gap in (.02, .005, .001, .0002):
        x, y = q+gap/2, q-gap/2
        lam = log(x*(1-y)/(y*(1-x)))
        k = floor(A/lam)

        def boundary(j):
            return j*tanh(j*lam/2)/gap, 1/(1+exp(j*lam))

        N0, e0 = boundary(k)
        N1, e1 = boundary(k+1)
        theta = (e0-eps)/(e0-e1)
        B = (N1-N0)/(e1-e0)
        need(B < 0 and 0 < theta < 1, "interior optimum")
        alpha = min(theta, 1-theta)/2
        raw = alpha*(N1-N0)
        risk = alpha*(e1-e0)
        need(raw > 0 > risk, "II67 raw dependence")
        near(raw-B*risk, 0, "II69 nuisance removed")

        # Vary x only at the first pair, then use the exact continuation law.
        # The probability derivative of that first pair sums to zero.
        dN = dR = endpoint = 0.
        for m, mix in ((k, 1-theta), (k+1, theta)):
            e = boundary(m)[1]
            fp = -2*log((1-e)/e)-(1-2*e)/(e*(1-e))
            for j, prob, delta in ((1, x*(1-y), 1-y), (-1, y*(1-x), -y),
                                   (0, 1-x-y+2*x*y, 2*y-1)):
                hit = -expm1(-(j+m)*lam)/(-expm1(-2*m*lam))
                wait = (m*(2*hit-1)-j)/gap
                dN += mix*delta*wait
                dR += mix*delta*(1-hit)
                # Min posterior dp for sign +/- at the last level.
                de = -e*(1-e)*j/(x*(1-x))
                endpoint += mix*prob*(fp-lam*gap*B)*de*(2*hit-1)
        dkl = lam+gap/(x*(1-x))
        near(lam*gap*(dN-B*dR), -dkl+endpoint, "II73 single-prefix equation", 1e-10)
        scaled = gap*(dN-B*dR)/2
    near(scaled, -1, "II75 local control at first node", .003)
    print(f"constrained first-pair response={scaled:.8f}, target=-1")


def main():
    coarse()
    paired()
    optimum()
    access()
    constrained()
    count = independent_nodes()
    for m in (5, 16, 32, 64):
        act, pas, dX, dnet = tree(m)
        print(f"m={m} E_act={act:.8f} E_pas={pas:.8f} dX/N={dX:.8f} dparsed/N={dnet:.8f}")
    memory()
    length, response = tail()
    print(f"II controls OK. {count} independent active nodes, "
          f"tail E_act={length:.9f}, parsed response={response:.9f}. GR_closed=false")


if __name__ == "__main__":
    main()
