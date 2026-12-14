"""Finite checks for IJ1–92. No admission of the price, task or GR limit."""
from itertools import product
from math import acosh, ceil, cos, cosh, exp, isclose, log, pi, prod, sin, sinh, sqrt, tanh

import numpy as np


def need(value, what):
    if not value:
        raise ArithmeticError(what)


def close(x, y, what, tol=2e-9):
    need(isclose(x, y, rel_tol=tol, abs_tol=tol), (what, x, y))


phi = (1 + sqrt(5)) / 2
ell = log(phi)
p = 1 / phi


def golden(x):
    return log(x) / ell


def entropy(x):
    return -x * golden(x) - (1 - x) * golden(1 - x)


def overlap(a, b):
    return float(np.vdot(a, b).real)


def unit(a):
    return a / sqrt(overlap(a, a))


def binary(u):
    return np.array([sqrt(1 - u), sqrt(u)])


def side_checks():
    rng = np.random.default_rng(82731)
    s, t = binary(.18), binary(.74)
    a, b = s, t
    # Same address layer as IJ12. Only the effect is needed for the Gram test.
    prob = np.array([p**2 + .05, p**2 + .09])
    for r in (0, 1):
        w = np.sqrt(prob if r else 1 - prob)
        a, b = unit(s * w), unit(t * w)
        h = overlap(a, b)
        need(1 > h >= p * overlap(s, t), "IJ12")
        need(abs(a[1]**2 - b[1]**2) > .4, "SAM readout is informative")
        for theta in (.23, .67):
            v = np.cos(theta) * s + np.sin(theta) * t
            cross = (overlap(v*w, v*w) - np.cos(theta)**2 * overlap(s*w, s*w)
                     - np.sin(theta)**2 * overlap(t*w, t*w)) / np.sin(2*theta)
            close(cross, overlap(s*w, t*w), "polarization")
        # A single retained projector is insufficient. The other self test fails.
        need(1 - h*h > .2 and h**4 + (1 - h*h)**2 < .95, "one question")
        for intensity in (0., 1.e-4, .01, .2, .6, 1.):
            # Joint weak pointer, followed by each of the two possible tests.
            op = np.sqrt(np.array([[1 + intensity, 1 - intensity],
                                   [1 - intensity, 1 + intensity]]) / 2)
            aa, bb = op*a, op*b
            P, Q = (np.sum(v*v, axis=1) for v in (aa, bb))
            M = np.sum(aa*bb, axis=1)
            close(sum(M), h, "IJ2")
            eta, delta = 0., 0.
            for v, u, target in ((aa, bb, a), (bb, aa, b)):
                self_p = sum(overlap(row, target)**2 for row in v)
                other = sum(overlap(row, target)**2 for row in u)
                eta, delta = max(eta, 1-self_p), max(delta, other-h*h)
            bound = (sqrt(delta + 2*h*sqrt(eta)) + sqrt(eta))/h
            need(sum(abs(P-Q))/2 <= bound + 1.e-12, "IJ8")
            if not intensity:
                need(max(abs(M-h*P)) < 1.e-14 and max(abs(P-Q)) < 1.e-14, "IJ4")
            else:
                need(eta > 0, "lost second question")
        # Distinct incoming memories. Test IJ9–10 on a common isometry.
        for _ in range(18):
            c, e = binary(rng.uniform(.2, .7)), binary(rng.uniform(.2, .7))
            angle = rng.uniform(.005, .21)
            rot = np.array([[cos(angle), -np.sin(angle)], [np.sin(angle), cos(angle)]])
            def joint(fresh, old):
                v = np.outer(fresh, old)
                v[1] = np.einsum("ij,j->i", rot, v[1])
                return v
            U, V = joint(a, c), joint(b, e)
            close(overlap(U, V), h*overlap(c, e), "IJ9")
            u = np.einsum("i,ij->j", a, U)
            v = np.einsum("i,ij->j", b, V)
            eta = max(1-overlap(u, u), 1-overlap(v, v), 0.)
            f_out = np.linalg.svd(np.einsum("ij,kj->ik", U, V), compute_uv=False).sum()
            need(f_out + (2*sqrt(eta)+eta)/h + eta >= overlap(c, e)-1.e-12, "IJ10")
    # Distinct arrangements, no mixed words allowed. Keeping only the first
    # block and exchanging the names for the second fakes the two tables.
    close(overlap(a, b)**2, overlap(b, a)**2, "swapped questions")
    need(h**2 > h**4, "joint question detects the substitution")


def law(x, y):
    rows = []
    for i, j in product((0, 1), repeat=2):
        pr = (x if i else 1-x)*(y if j else 1-y)
        rows.append((i-j, pr, (i-x)/(x*(1-x)), i+j+2))
    return rows


def exact_tree(x, y, m, cap, calibrated=False, rare=False):
    """Full enumeration with fixed support, including the horizon and clock."""
    rows = law(x, y)
    # A second conditional refinement is a genuine extra recorded outcome.
    def transitions(depth, state):
        for step, prob, score, length in rows:
            a = .0003 if rare and step == 1 else .25 if state < 0 else .43
            for coin in (0, 1):
                mass = prob*(a if coin else 1-a)
                j = -golden(mass)
                cost = 2*j if calibrated else length + .1*coin + .05*depth*x
                yield state+step, mass, score, j, cost, (.05*depth if not calibrated else -2*score/ell)

    def visit(depth, state):
        if depth == cap or abs(state) == m:
            # (mass, C, J, Z, derivative C, sum I, T)
            return 0., [(1., 0., 0., 0., 0., 0., depth)], np.zeros(4)
        edges = [(row, visit(depth+1, row[0])) for row in transitions(depth, state)]
        potential = sum(pr*(2*j-cost+child[0])
                        for (_, pr, _, j, cost, _), child in edges)
        gain_mean = h_mean = 0.
        leaves, terms = [], np.zeros(4)
        for (_, pr, score, j, cost, dc), (future, children, contrib) in edges:
            gain = cost-j+potential-future
            gain_mean += pr*gain
            h_mean += pr*j
            terms += pr*(contrib + np.array([(gain-j)*score, (gain-j)**2,
                                              max(-gain, 0), score**2]))
            for P, C, J, Z, dC, I, T in children:
                leaves.append((pr*P, C+cost, J+j, Z+score, dC+dc, I+gain, T))
        close(gain_mean, h_mean, "GAIN")
        return potential, leaves, terms

    f, leaves, (cov, vi, negative, vz) = visit(0, 0)
    close(sum(r[0] for r in leaves), 1., "complete support")
    close(-golden(sum(phi**(I-C) for _, C, _, _, _, I, _ in leaves)), -f,
          "absolute leaf mass")
    H = direct = dH = dCmean = net = var = 0.
    for P, C, J, Z, dC, I, _ in leaves:
        close(-golden(P), J, "chain")
        close(C-I, J-f, "BORN")
        H += P*J
        net += P*(C-I)
        direct += P*dC
        dH += P*J*Z
        dCmean += P*(dC+C*Z)
        var += P*(C-2*J+f)**2
    close(vi, var, "IJ27")
    close(net, H-f, "IJ25")
    close(dCmean-2*dH, direct+cov, "IJ31")
    need(abs(cov) <= sqrt(vi*vz)+1.e-11, "IJ32")
    need(abs(cov) <= 2*(H+negative)/min(x, 1-x)+1.e-11, "IJ41")
    return -f, net, direct+cov, direct+cov+dH, negative


def bellman_checks():
    x, y, dx = .489, .409, 2.e-6
    for calibrated, rare in product((True, False), repeat=2):
        def calc(u):
            return exact_tree(u, y, 2, 4, calibrated, rare)
        center, hi, lo = calc(x), calc(x+dx), calc(x-dx)
        for i in (0, 1):
            close((hi[i]-lo[i])/(2*dx), center[i+2], "IJ31 or IJ34", 3.e-7)
        if calibrated:
            close(center[2], 0., "zero absolute source")
            need(abs(center[3]) > .01, "nonzero mean source")
        else:
            need(center[4] > 0, "negative gain")


def walk_checks():
    # Independently solve the exit equations for times, number of visits,
    # Bellman gains and first derivatives. No sample paths or random stopping.
    eps = .17
    A = log((1-eps)/eps)
    s = .46
    ratios = []
    for m in (4, 8, 16, 32, 64):
        lam = A/m
        y = s
        x = y*exp(lam)/(1-y+y*exp(lam))
        d = x-y
        a, b = x*(1-y), (1-x)*y
        size = 2*m-1
        start = m-1
        rows = law(x, y)
        swapped = law(y, x)
        close(sum(v[1]**2/w[1] for v, w in zip(rows, swapped)),
              (1+d*d/(x*(1-x)))*(1+d*d/(y*(1-y))), "IJ15")
        rho = 1-a-b+2*sqrt(a*b)*cos(pi/(2*m))
        g = np.array([exp(-lam*j/2)*cos(pi*j/(2*m)) for j in range(-m+1, m)])
        trans = np.zeros((size, size))
        win = np.zeros(size)
        for i in range(size):
            for step, pr, score, length in rows:
                if 0 <= i+step < size:
                    trans[i, i+step] += pr
                elif i+step < 0:
                    win[i] += pr
        need(np.max(abs(np.einsum("ij,j->i", trans, g)-rho*g)) < 1.e-12,
             "IJ22 killed walk")
        G = np.eye(size)-trans
        visits = np.linalg.solve(G.T, np.eye(size)[start])
        times = np.linalg.solve(G, np.ones(size))
        risk = np.linalg.solve(G, win)
        N = sum(visits)
        close(N, m*tanh(m*lam/2)/d, "mean exit")
        close(risk[start], eps, "two errors")
        H = entropy(x)+entropy(y)
        k = 2+x+y
        need(2*H > k, "literal work gap")
        f = (2*H-k)*times
        dt = dr = vi = neg = cov = 0.
        for i in range(size):
            for step, pr, score, length in rows:
                j = i+step
                alive = 0 <= j < size
                w = visits[i]*pr
                dt += w*score*(times[j] if alive else 0.)
                dr += w*score*(risk[j] if alive else float(j < 0))
                surprise = -golden(pr)
                gain = length-surprise+f[i]-(f[j] if alive else 0.)
                vi += w*(gain-surprise)**2
                neg += w*max(-gain, 0.)
                cov += w*score*(gain-surprise)
        close(d*dt/N, -1+d*m/(x*(1-x)*sinh(m*lam)), "IJ44")
        close(cov, (k-2*H)*dt+N*(1-2*golden((1-x)/x)), "IJ31 on exit")
        need(vi > 0 and neg > 0, "required signed gain")
        # Symmetry under interchanging the two positions gives the same
        # derivative in the other order for this common change of x.
        upper = (m+1)*tanh((m+1)*lam/2)/d
        slope = (upper-N)/(1/(1+exp((m+1)*lam))-eps)
        leading = d*(dt-slope*dr)/(2*N)
        ratios.append((m, d*neg/N, vi/N**2, leading))
        need(abs(cov) <= 2*(N*H+neg)/min(x, 1-x)+1.e-9, "IJ41 on exit")
    need(abs(ratios[-1][3]+1) < .025, "IJ35 scale")
    need(min(v[1] for v in ratios[-3:]) > .01 and
         min(v[2] for v in ratios[-3:]) > .01, "IJ29 and IJ46 scales")
    for row in ratios:
        print("m=%d  d*Dminus/N=%.6f  VI/N^2=%.6f  adjusted=%.6f" % row)


def ensemble_checks():
    # Independently enumerate the two hidden orders on the SAME stopped support.
    # The common stopping rule uses a hard ceiling as well as both exits.
    x, y, m, cap = .55, .39, 2, 6

    def law_pair(u):
        a, b = law(u, y), law(y, u)
        def recurse(depth, pos, plus, minus, zplus, zminus):
            if abs(pos) == m or depth == cap:
                yield plus, minus, pos, zplus, zminus
                return
            for i, (step, prob, score, _) in enumerate(a):
                second_bit = i % 2
                yield from recurse(depth+1, pos+step, plus*prob, minus*b[i][1],
                                   zplus+score, zminus+(second_bit-u)/(u*(1-u)))
        return list(recurse(0, 0, 1., 1., 0., 0.))

    def extra_entropy(u):
        return sum((a*golden(2*a/(a+b))+b*golden(2*b/(a+b)))/2
                   for a, b, _, _, _ in law_pair(u))

    lam = log(x*(1-y)/(y*(1-x)))
    D = Vplus = Vminus = coupling = shortfall = low = 0.
    exit_common = 0.
    for a, b, pos, za, zb in law_pair(x):
        close(log(a/b), lam*pos, "IJ47")
        U, V = -golden(a), -golden(b)
        w = -golden((a+b)/2)
        shortfall += a*abs(U-w)+b*abs(V-w)
        low += min(a, b)*abs(U-V)
        if abs(pos) == m:
            exit_common += min(a, b)
        D += (a*za*(w-U)+b*zb*(w-V))/2
        Vplus += a*za**2
        Vminus += b*zb**2
        coupling += a*(za/ell)**2
    need(shortfall >= low-1.e-12 and low >= exit_common*m*lam/ell-1.e-12 and low > .1,
         "IJ48 overlap term cannot be calibrated away")
    close(coupling, Vplus/ell**2, "IJ49")
    dx = 1.e-6
    close((extra_entropy(x+dx)-extra_entropy(x-dx))/(2*dx), D, "IJ50", 2.e-7)
    need(abs(D) <= sqrt(log(2)**2+2)*(sqrt(Vplus)+sqrt(Vminus))/(2*ell), "IJ51")


def return_masses(x, y):
    return [sqrt(prob*p**(2+2*(length-2))) for _, prob, _, length in law(x, y)]


def calibration(m, x, y):
    w0, v, u, w1 = return_masses(x, y)
    tau = acosh((1-w0-w1)/(2*sqrt(u*v)))
    lam = log(x*(1-y)/(y*(1-x)))
    return cosh(m*lam/4)/cosh(m*tau), tau


def operator_checks():
    # Full active words, passive sectors and a common finite ceiling.
    x, y, m, n = .47, .41, 2, 5
    weights = return_masses(x, y)
    def enumerate_words(x, y):
        w = return_masses(x, y)
        def rec(steps, state):
            if abs(state) == m or steps == n:
                return 1.
            return sum(weight*rec(steps+1, inc+state)
                       for weight, inc in zip(w, (0, -1, 1, 0)))
        return rec(0, 0)
    D = sum(weights)
    L = enumerate_words(x, y)
    close(L, enumerate_words(y, x), "exchange")
    need(0 < L-calibration(m, x, y)[0] < D**n, "IJ59 ceiling")
    need(D <= 1-p**4, "honest passive branches")
    head = sqrt(p*p*p)+sqrt(p**2*p**5)
    close(head, p*sqrt(p)+p**3*sqrt(p), "name copy")
    for h in (weights[0], weights[-1]):
        flag = p**4
        total = sum(pr*weight*(1 if early and weight == h else L)
                    for early, pr in ((True, flag), (False, 1-flag))
                    for weight in weights)
        close(total, flag*h+(D-flag*h)*L, "IJ73 both continuations")

    # Independently solve the discounted exit problem.
    q, A = .412, log(4)
    target = (3*q-1)/(2*q*(1-q)*sqrt(1-2*q+5*q*q))
    for m in (4, 12, 32, 64, 128):
        x, y = q, q/(q+(1-q)*exp(A/m))
        L, tau = calibration(m, x, y)
        w0, v, u, w1 = return_masses(x, y)
        size = 2*m-1
        G = np.eye(size)*(1-w0-w1)-np.eye(size, k=1)*u-np.eye(size, k=-1)*v
        rhs = np.zeros(size)
        rhs[0], rhs[-1] = v, u
        values = np.linalg.solve(G, rhs)
        weighted_time = np.linalg.solve(G, values)[m-1]/values[m-1]
        close(values[m-1]/L, 1., "IJ59 exit")
        close(weighted_time, m*tanh(m*tau)/(2*sqrt(u*v)*sinh(tau)), "IJ60")
        dx = 5.e-7
        flag = p**ceil(2*golden(m))
        def ln_mass(t, which):
            W, _ = calibration(m, x+t, y+t)
            if which is None:
                return log(W)
            masses = return_masses(x+t, y+t)
            h = masses[which]
            return log(flag*h+(sum(masses)-flag*h)*W)
        def response(which):
            return (ln_mass(-dx, which)-ln_mass(dx, which))/(2*dx)
        common = response(None)/m
        if m == 128:
            close(common, target, "IJ62 common scale", .015)
            passive = (1-p**4)**(2*(1000+1))
            for which in (0, 3):
                # L_infinity is a lower bound at every finite horizon.
                bound = head*exp(ln_mass(0, which))
                need(bound**2 > passive, "IJ92 forbids passive preservation")
                V = np.array([1., 0.])
                B = np.array([bound, sqrt(1-bound**2)])
                close(overlap(B, V)**2/bound**2, 1., "IJ91 sharp at zero miss")
            close(response(0), 1/(1-q), "IJ74 early 00", .025)
            close(response(3), -1/q, "IJ74 early 11", .025)
            print("Operator calibration at m=128, common and two early signs",
                  *(round(a, 5) for a in (common, response(0), response(3))))

    eps = .21
    A = log((1-eps)/eps)
    x, y = .475, .425
    d = x-y
    lam = log(x*(1-y)/(y*(1-x)))
    m = ceil(A/lam)+1
    N = m*tanh(m*lam/2)/d
    e = 1/(1+exp(m*lam))
    r = (eps-e)/(.5-e)
    def F(a):
        return (1-2*a)*log((1-a)/a)
    derivative = -2*A-(1-2*eps)/(eps*(1-eps))
    e0 = 1/(1+exp(A/2))
    gap = F(e0)-F(eps)-derivative*(e0-eps)
    need(gap > 0 and r*gap <= lam*d*(1-r)*N-F(eps)+1.e-12, "IJ53")
    theta = np.arcsin(p)
    def rot(k):
        return np.array([[cos(k*theta), -sin(k*theta)], [sin(k*theta), cos(k*theta)]])
    X = np.array([[0., 1.], [1., 0.]])
    for flip in (-1, 1):
        for w in (0, 1):
            cx = X if w else np.eye(2)
            actual = np.einsum("ij,jk,kl,ln->in", cx, rot(flip*5), cx, rot(13))
            need(np.max(abs(actual-rot(13+flip*5*(-1)**w))) < 1.e-12, "IJ68")


def grouped_checks():
    # All 256 active words, one name and independent prefix variations.
    M = 8
    def trial(x, y, kind):
        groups = {}
        words = list(product((0, 1), repeat=M))
        freq = [x, y]*(M//2)
        P, mu = {}, {}
        for word in words:
            P[word] = prod(t if bit else 1-t for bit, t in zip(word, freq))
            mu[word] = p**(M+2*sum(word))
            key = ((sum(word[::2]), sum(word[1::2])) if kind == 0 else
                   sum(word) if kind == 1 else (sum(word)//3, word[:2]))
            groups.setdefault(key, []).append(word)
        fine = sum(sqrt(P[i]*mu[i]) for i in words)
        total, Q, osc = 0., {}, 0.
        for group in groups.values():
            pg = sum(P[i] for i in group)
            mg = sum(mu[i] for i in group)
            total += sqrt(pg*mg)
            logs = [log(P[i]/mu[i]) for i in group]
            osc = max(osc, max(logs)-min(logs))
            for i in group:
                Q[i] = P[i]*sqrt(mg/pg)
        Q = {i: q/total for i, q in Q.items()}
        R = {i: sqrt(P[i]*mu[i])/fine for i in words}
        kl = sum(Q[i]*log(Q[i]/R[i]) for i in words)
        need(kl <= osc/2+1.e-12 and -1.e-12 < log(total/fine) <= osc/2+1.e-12,
             "IJ80 full support")
        gap = gap2 = norm = 0.
        for level, t in enumerate(freq):
            tilted = sqrt(p**3*t)/(sqrt(p*(1-t))+sqrt(p**3*t))
            for pre in product((0, 1), repeat=level):
                cells = [i for i in words if i[:level] == pre]
                mass = sum(Q[i] for i in cells)
                cond = sum(Q[i] for i in cells if i[level])/mass
                row = mass*(t-cond)/(2*t*(1-t))
                fine_row = sum(R[i]*(t-i[level]) for i in cells)/(2*t*(1-t))
                if kind == 0 or (kind == 1 and x == y):
                    close(row, fine_row, "IJ76 all prefix derivatives")
                gap += mass*abs(cond-tilted)
                gap2 += mass*(cond-tilted)**2
                norm += abs(row)
        need(2*gap2 <= kl+1.e-11 and gap**2 <= M*osc/4+1.e-11, "IJ86")
        # Imperfect aligned scalar recoveries, including the direct derivative.
        def retained(t):
            return sum(Q[i]*(.5+t)*(1+.25*i[-1]) for i in words)
        fraction = retained(0)
        tilted_Q = {i: Q[i]*.5*(1+.25*i[-1])/fraction for i in words}
        kl2 = sum(tilted_Q[i]*log(tilted_Q[i]/R[i]) for i in words)
        need(kl2 <= osc/2-log(fraction)+1.e-12, "IJ88")
        z, step, rank = .13, 2.e-6, 4
        alpha = rank*z*(total*fraction)**2/(1-z+z*(total*fraction)**2)
        def feedback(t):
            return -rank*log(1-z+z*(total*retained(t))**2)
        close((feedback(step)-feedback(-step))/(2*step), -4*alpha, "IJ89", 2.e-7)
        if kind == 0 or (kind == 1 and x == y):
            close(total, fine, "sharp joint counter")
        else:
            need(total > fine+1.e-9 and norm > 0, "loss in a coarse counter")
    for kind in range(3):
        trial(.47, .405, kind)
        trial(.47, .47, kind)
    x, y = .47, .405
    marginal = sum(sign*weight/row[1] for sign, weight, row in
                   zip((1, -1, -1, 1), return_masses(x, y), law(x, y)))/2
    close(marginal, prod(sqrt(p/(1-t))-sqrt(p**3/t) for t in (x, y))/2, "IJ77")
    need(marginal > 0, "marginals must fail")


if __name__ == "__main__":
    side_checks()
    bellman_checks()
    walk_checks()
    ensemble_checks()
    operator_checks()
    grouped_checks()
    print("Retained tests, paid trees, clock and source controls passed.")
