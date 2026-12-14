"""Checks for IO1–60. Run with python3 -B check_physical_handoff.py.

Compare whole native columns in Q(a), direct chronological clocks, and the
rational bounds on thermal tails. No finite-precision subtraction of two
nearly equal logarithms is used to determine a winding sign.
"""
from collections import Counter
from fractions import Fraction as F
from itertools import product
from math import cos, exp, factorial, log, sin, sqrt
from pathlib import Path

import numpy as np
import sympy as sp

from check_absolute_comparison import beta, clock, kr, native, prior, scene
from check_common_reader import CX, G, Z, a, close, mul, need, p, power, proj, v


for path, sha in [
    ("check_absolute_comparison.py", "308ad521895c646ccadfebb86785201e239f0d0c"),
    ("check_common_reader.py", "89b6b2261dfe45ed684ac1dbe30a5ffa02eafa63"),
]:
    need(prior.blob(Path(__file__).with_name(path)) == sha, path)


def full_heat(T):
    adj, d = scene()
    b = adj/np.sqrt(np.outer(d, d))
    c = np.diag(1/d)
    w = np.linalg.eigvalsh(T+T.T)
    delta = np.eye(33)-b-w[:, None, None]*c
    return 359*len(T)+2*np.exp(-beta*np.linalg.eigvalsh(delta)).sum()


def product_time(gates):
    res = np.eye(len(gates[0]))
    for g in gates:
        res = mul(g, res)
    return res


def direct_compression(ops):
    x = y = np.ones(1)
    for g in ops:
        if g is None:
            x, y = np.kron(x, v), np.kron(y, v)
        else:
            x = mul(g, x)
    return x, mul(y[:, None].T, x)


def slide():
    # Independent clock assembly including extra births before and after U.
    for b in (2, 4):
        U = G if b == 2 else CX
        old = [None, G] + ([None] if b == 4 else [])
        for tail in ([kr(np.eye(b), G)],
                     [kr(np.eye(b), G), None, kr(np.eye(b), CX)]):
            early = old+[None, kr(U, np.eye(2))]+tail
            late = old+[U, None]+tail
            A, B = [clock([g[-1]], 0, g[:-1]) for g in (early, late)]
            need(len(A)-len(B) == b, "IO3 widths")
            for x, y in zip(direct_compression(early), direct_compression(late)):
                close(x, y, "IO3 complete root return")
            # Embed late clock at middle input exactly as in IO5.
            mid = sum(2**sum(t is None for t in old[:i])
                      for i in range(len(old)+1))
            start = mid+b
            incl = np.zeros((len(A), len(B)))
            incl[:mid, :mid] = np.eye(mid)
            incl[mid:mid+2*b, mid:start] = kr(np.eye(b), v[:, None])
            incl[mid+2*b:, start:] = np.eye(len(B)-start)
            lift = mul(incl, mul(B, incl.T))+np.eye(len(A))-mul(incl, incl.T)
            close(mul(lift.T, lift), np.eye(len(A)), "unitary with added identity")
            need(np.linalg.matrix_rank(A-lift, tol=1.e-11) <= 4*b, "IO5")
            ze, zl = full_heat(A), full_heat(B)
            need(320*b < ze-zl < 464*b and
                 320*b/(425*len(A)) < log(ze/zl) < 464*b/(359*len(B)), "IO4")


def rot(t):
    return np.array([[cos(t), -sin(t)], [sin(t), cos(t)]])


def last_birth():
    E = product_time([CX, kr(np.eye(2), G), CX])
    j0, j1 = [kr(np.eye(2), w[:, None]) for w in (v, np.array([-p, a]))]
    close(mul(j1.T, mul(E, j0)), p*Z, "IO9")
    for j in (j0, j1):
        close(mul(j.T, mul(E, j)), a*np.eye(2), "both sectors")
    vals = {}
    for x, y in product((.19, -.21), (.51, .72)):
        W = mul(j0, mul(rot(x), j0.T))+mul(j1, mul(rot(y), j1.T))
        gates = [W, CX, kr(np.eye(2), G), CX]
        V = product_time(gates)
        close(mul(j1.T, mul(V, j1)), a*rot(y), "IO11 hidden")
        close(mul(V, j0), mul(E, mul(j0, rot(x))), "IO11 active")
        T = clock(gates, 1, [None]+[G]*10)
        # First older birth has age 10 + 1 + 4 = 15.
        for n in range(1, 15):
            l = n//4
            target = 8*a**l*cos(l*y) if n % 4 == 0 else 0.
            close(np.trace(power(T, n)), target, "IO8 actual moments")
        vals[x, y] = direct_compression([None]+[G]*10+[None]+gates)[1]
    for x in (.19, -.21):
        close(vals[x, .51], vals[x, .72], "root independent of hidden angle")
    need(abs(vals[.19, .51][0]-vals[-.21, .51][0]) > .01, "visible root angle")
    for x in (.2, -.8):
        T = clock([CX, kr(np.eye(2), G), CX], 1, [None]+[rot(x)]*9)
        for n in range(1, 13):
            close(np.trace(power(T, n)), 6*a**(n//3) if n % 3 == 0 else 0.,
                  "IO9 literal 3-call E")
    # A single prepared column left fixed need not fix all K derivatives.
    dif = np.zeros((8, 8))
    dif[4:6, 4:6] = np.array([[-p, -a], [a, -p]])
    J = kr(np.eye(4), np.array([[-p], [a]]))
    close(mul(dif, kr([1., 0.], v, v)), np.zeros(8), "one unchanged bank state")
    close(np.trace(mul(J.T, mul(dif, J))), -p, "unseen first variation")


def exec_for(n, port, seq, blanks=()):
    return native.Execution(n, blanks, (), tuple(seq), native.G_CX_SOURCE_I,
                            port, (n-2, n-1))


def letter(name, *wires):
    return native.Gate(name, wires)


def signed(port, n, s):
    src = letter("SourceI", port, n-2, n-1)
    g = letter("G", port)
    return [src]*4+[g] if s == 1 else [src]*2+[g]+[src]*2


def literal_switch():
    # y, t, Spin. t is not the SourceI port. Its inverse is routed.
    t, y = 1, 0
    gt = letter("G", t)
    inv = list(native.inverse_word(exec_for(4, y, [gt]), max_qubits=4,
                                   max_expanded_stages=30))
    cx = letter("CX", t, y)
    counts = []
    V = sp.Matrix([native.A, native.P])
    P = V*V.T
    for s, u in product((-1, 1), repeat=2):
        seq = inv+signed(y, 4, s)+[cx]+signed(y, 4, u)+[cx, gt]
        counts.append(Counter(seq))
        letter_word = native.word_matrix(exec_for(4, y, seq, (t,)))
        def pos(k):
            return (native.G_LOCAL if k >= 0 else native.G_LOCAL.T)**abs(k)
        desired = (sp.kronecker_product(pos(s+u), P, sp.eye(4)) +
                   sp.kronecker_product(pos(s-u), sp.eye(2)-P, sp.eye(4)))
        need(native.exact_matrix_equal(letter_word, desired), "IO13 all columns")
    need(len(inv) == 11 and all(item == counts[0] for item in counts), "routed calls")
    print("IO13 exact, 4 sign pairs, 16 columns per word,", sum(counts[0].values()),
          "calls, full Spin and identical inventory")


def prices():
    # x,y,r,t,Spin. Gate matrices from the full native checker.
    x, y, r, t = range(4)
    E = [letter("CX", r, t), letter("G", t), letter("CX", r, t)]
    def local(Gate):
        return np.array(native.gate_matrix(exec_for(6, y, (Gate,)), Gate).tolist(),
                        dtype=float)
    j0, j1 = [kr(np.eye(8), w[:, None], np.eye(4)) for w in (v, np.array([-p, a]))]
    inventories = []
    result = {}
    for s in (-1, 1):
        flat = []
        for i, j in ((x, y), (y, x)):
            seq = [letter("G", i), letter("G", j)]+signed(y, 6, s)+E
            inventories.append(Counter(seq))
            gates = [local(g) for g in seq]
            flat.append(mul(product_time(gates), j0))
            F1 = product_time(gates[1:])
            result[s, i] = np.trace(mul(j1.T, mul(F1, j1)))/32
        close(*flat, "IO14 all old columns")
        close(result[s, x]-result[s, y], -s*a*p*p, "IO15")
    need(all(x == inventories[0] for x in inventories), "IO14 same inventory")
    print("IO15 first winding contrasts",
          *(round(result[s, x]-result[s, y], 10) for s in (-1, 1)))


def memory_family():
    need(4*p**3 > p > p*p, "IO21 one command per address")
    # Dense actual growing clocks at k=2, compress before taking the first trace.
    k = 2
    rows = np.zeros((k, k))
    for i, j in product(range(k), repeat=2):
        def single(x, d):
            return kr(*[G if m == x else np.eye(2) for m in range(d)])
        # Register order x1,x2,r,t.
        c = kr(np.eye(4), CX)
        ops = [None]*3+[single(1-i, 3), None]
        tail = [single(i, 4), single(j, 4), c, single(3, 4), c]
        T = clock(tail, 0, ops)
        rows[i, j] = np.trace(power(T, 5))/(5*8)
        close(rows[i, j], a*(2*p-1 if i == j else p), "IO22 first trace")
    P = np.eye(k)-np.ones((k, k))/k
    close(mul(P, mul(rows, P)), -a*p*p*P, "IO25 two-address contrast")
    for k in (2, 3, 4, 5):
        powers = {}
        for i, j in product(range(k), repeat=2):
            # Compress each endpoint on t, keeping r and all k other columns.
            b = 2**(k+1)
            c = kr(np.eye(2**k), CX)
            gates = [single(i, k+2), single(j, k+2), c, single(k+1, k+2), c]
            J = kr(np.eye(b), np.array([[-p], [a]]))
            K = mul(J.T, mul(product_time(gates), J))
            for l in range(1, 4):
                powers.setdefault(l, np.zeros((k, k)))[i, j] = np.trace(power(K, l))/b
        P = np.eye(k)-np.ones((k, k))/k
        for l, row in powers.items():
            c = power(G, l)[0, 0]
            goal = a**l*(c*c*np.ones((k, k))-(1-c*c)*np.eye(k))
            close(row, goal, "IO22")
            close(mul(P, mul(row, P)), -a**l*(1-c*c)*P, "all directions IO25")
    # Uniform bounds for all k. Use exp(x) <= 1+x+x^2/(2*(1-x/3)).
    u = F(35, 1000)
    e = 1+u+u*u/2/(1-u/3)
    need(beta/22 < float(u) and 1056*u*e < 39, "IO4")
    need(F(618, 1000)**2+F(618, 1000) < 1 and
         F(618, 1000)**5 > F(3, 10)**2, "ap^2 > 0.30")
    need(4*(e-1) < F(143, 1000), "IO16 full signed tail")
    need(F(8*450, 4*350)*F(10, 3)*2*e*(u/5)**2 < F(2, 1000), "IO24")
    need(F(3, 2)*u/5 < 1, "IO24 worst k is two")
    need(359-132*(e-1) > 350 and 425+132*(e-1) < 450, "IO23")
    print("IO24 uniform relative operator error below 0.002 for every k >= 2")


def transfer():
    # Full normalization of the same return. Both signs of the old row matter.
    z, R = 2**-20, .5+a*p
    Q = np.array([.10, .16, .19])
    g = np.array([.1, .03, .02])
    offset = np.array([.001, -.003, .002])
    f = np.array([.01, -.004, -.003])
    old, do = .81, .043
    om = np.array([.968661107838, .177322215675])
    for j in range(2):
        q = g*(om[j]+offset)
        b = 1-2*R*Q
        L = np.prod(p*b*b)
        w = 4*z*L*old/(1-z+z*L*old)
        gain = 4*R*w*sum(g/b)
        need(gain >= 16*R*z*old*min(p*b*b)**3*max(g), "IO33")
        def J(t):
            lam = np.prod(p*(b-2*R*t*q)**2)*exp(t*sum(f))
            return -4*np.log1p(-z+z*lam*(old+t*do))
        step = 1.e-4
        dJ = (J(step)-J(-step))/(2*step)
        dx = -w*(sum(f)+do/old)
        err = sum(g/b*offset)/sum(g/b)
        close((dJ-dx)/gain, om[j]+err, "IO29-31", 5.e-9)
    # Correctly oriented held sector and a shared preparation.
    theta = .4
    active = np.array([.31, -.13])
    hidden = np.array([.09, .41])
    def action(u, v):
        return sin(u)+cos(v)
    for u, w in zip(active, hidden):
        both = cos(theta)*u-sin(theta)*w
        close(both, cos(theta)*u+(-sin(theta)*w), "IO12")
        eps = 1.e-5
        close((action(theta+eps*u, theta+eps*w)-action(theta-eps*u, theta-eps*w))
              /(2*eps), both, "IO12 independent probes")
    for L in range(1, 23):
        chi = beta/22
        series = sum(n*chi**n/factorial(n) for n in range(L, L+40))
        need(series <= exp(chi)*chi**L/factorial(L-1)*(1+1.e-14), "IO26")


def calibration():
    # Row and column costs cancel. The absolute first row does not.
    x = np.array([-.03, .03])
    y = np.array([-.2, .7])
    price = x[:, None]*y[None, :]+x[:, None]*3+y[None, :]**2
    ell = -log(p)
    mass = np.exp(-ell*price)*np.array([1.75, .29])[None, :]
    law = mass/(1+mass.sum(axis=1, keepdims=True))
    logratio = log((law[1, 1]*law[0, 0])/(law[0, 1]*law[1, 0]))
    close(-logratio/(ell*(x[1]-x[0])), y[1]-y[0], "IO48")
    need(abs(logratio)/2*np.min(law) <= np.max(abs(law[1]-law[0])), "IO44")
    # A nonabsorbing class survives forever. Check pole removal at 1.
    t = sp.Symbol("s")
    T = sp.diag(1, sp.Rational(3, 4))
    q = (sp.Matrix([[0, sp.Rational(1, 8)]])*(sp.eye(2)-t*T).inv()*
         sp.Matrix([sp.Rational(1, 3), sp.Rational(2, 3)]))[0]
    need(sp.limit(q, t, 1) == sp.Rational(1, 3), "IO47 nontermination")
    def soft(x):
        return -log(np.sum(np.exp(-2*x)))/2
    for u in (np.array([.3, -.5, .01]), np.array([1., 1., 1.])):
        delta = np.array([-.1, .35, -.01])
        for cost in (min, max, np.mean, soft):
            need(min(delta)-1.e-14 <= cost(u+delta)-cost(u) <= max(delta)+1.e-14,
                 "IO38 including a switch")
    for t in (.03, .005):
        n = 4
        # Exact public angle grid for an independent sector with 4 sign pairs.
        theta = np.arccos(a)
        grid = np.sort((np.arange(-n, n+1, 2)*2*theta) % (2*np.pi))
        radius = np.max(np.diff(np.append(grid, grid[0]+2*np.pi)))/2
        y = min(grid, key=cos)
        need(abs((cos(y+t)-cos(y-t))/(2*t)) <= radius+t/2, "IO39")
    s = np.array([.968661107838, .177322215675])
    b = np.array([.1, -.03])
    def defect(z):
        return s[0]*z[1]-s[1]*z[0]
    for u in product((-1., 1.), repeat=2):
        need(abs(defect(b+.003*np.array(u))) <= abs(defect(b))+.003*sum(s)+1e-14,
             "IO41")


def output_readout():
    # Real r and t. A and A* act on e. Two SourceI calls make Z on e.
    # Keep the full internal Spin multiplicity in the switch above.
    # Here each visit to SourceI acts on the +i eigenspace of L_I.
    # The conjugate eigenspace has the conjugate moments. A=I with two
    # SourceI letters gives a literal fixture. Real rotations in other
    # fixtures probe the all-column formula, without a compiler claim.
    S = np.diag([1., 1j])
    encoder = [kr(np.eye(2), CX), kr(np.eye(4), G), kr(np.eye(2), CX)]
    g = encoder[-1]
    # The dense clock builder here uses a real reduction instead:
    # use the endpoint involution as a single stage in a reduced fixture.
    # Literal clocks with both SourceI calls are exercised separately below.
    def check_path(A, early, literal=False):
        bank = [kr(A, np.eye(2)), CX, kr(Z, np.eye(2)), kr(A.T, np.eye(2))]
        if literal:
            bank[2:3] = [kr(S, np.eye(2))]*2
        if early:
            ops = [None]*3+[kr(B, np.eye(2)) for B in bank]+encoder
        else:
            ops = [None]*2+bank+[None]+encoder
        L = len(ops)-2
        # Full clock (including passive complement) on complex Spin sectors.
        x0 = kr(v, v, v)
        ps = mul(product_time([kr(B, np.eye(2)) for B in bank]+encoder), x0)
        W = mul(A.T, mul(Z, A))
        c = np.real(mul(v[None, :], mul(W, v))[0])
        T = locals_clock(ops)
        result = []
        for b in (0, 1):
            out = ps.reshape(2, 2, 2).copy()
            out[:, 1-b, :] = 0.
            if b:
                close(out[:, 1, 1], np.zeros(2), "11 absent on prepared state")
            p_b = np.linalg.norm(out)**2
            close(p_b, (1+(-1)**b*p**3*c)/2, "IO50")
            vec = np.zeros(len(T), dtype=complex)
            vec[-8:] = mul(g.T, out.ravel())/sqrt(p_b)
            state = vec.copy()
            for n in range(1, L+1):
                state = mul(T, state)
                moment = np.vdot(vec, state)
                if n < L:
                    close(moment, 0, "IO51 short returns")
            cb = (c+(-1)**b*p**3)/(1+(-1)**b*p**3*c)
            h = (p*p, p)[b]
            expected = a/2*(h+a*p+(h-a*p)*cb)
            close(moment, expected, "IO52 pointer contribution")
            result.append(moment.real)
        if c >= 0:
            need(result[1]-result[0] > .08, "IO52 gap")
        if not early:
            close(np.trace(power(T, 3)).real, 3*4*a, "IO9 large trace on unused columns")
        return result

    def locals_clock(ops):
        if all(x is None or np.isrealobj(x) for x in ops):
            return clock([ops[-1]], 0, ops[:-1])
        # The two phase letters multiply each e=1 column by i.
        real = [np.eye(len(x)) if x is not None and np.iscomplexobj(x) else x
                for x in ops]
        T = clock([real[-1]], 0, real[:-1]).astype(complex)
        start, d = 0, 1
        for x in ops:
            if x is not None and np.iscomplexobj(x):
                T[:, start:start+d] *= np.diag(x)[None, :]
            start += d
            if x is None:
                d *= 2
        close(mul(T.conj().T, T), np.eye(len(T)), "all birth complements")
        return T

    for A in (np.eye(2), G.T, G, rot(-.25), rot(.11)):
        both = [check_path(A, s, literal) for s in (False, True) for literal in (False, True)]
        for r in both[1:]:
            close(r, both[0], "same pointer response at different ages")
    # One-sided rational enclosures apply on the full 0 <= c <= 1 interval.
    pl, ph, al, ah = (F(i, 1000) for i in (618, 619, 786, 787))
    need(pl+pl**2 < 1 < ph+ph**2 and al**2 < pl and ah**2 > ph, "p, a")
    need(al/2*pl**3*(1-ph+al*pl) > F(80, 1000), "IO52 uniform")
    u = F(35, 1000)
    need(ph**2/11 < u and 2*u/(2-u) < F(36, 1000), "IO53")
    print("IO51-54 both schedules, pointer sign positive on the full interval")


def deadlines():
    for d in range(61):
        def earliest(t, s, speed_cost=1):
            return min(max(t+speed_cost*j, s+speed_cost*(d-j))
                       for j in range(d+1))
        for t, s in product(range(9), repeat=2):
            need(earliest(t, s) == max(t, s, (d+t+s+1)//2), "IO58")
        need(earliest(0, 0)+earliest(0, 1) == d+1, "IO60")
        if d > 0:
            need(earliest(0, 0, 2) > earliest(0, 0), "slower edges")
    # Early guess independent of late bit. After arrival answer is exact.
    for mass in (F(1, 8), F(1, 2), F(7, 8)):
        for guess in (F(0), F(1, 2), F(2, 3), F(1)):
            eps = mass*max(guess, 1-guess)
            need(mass <= 2*eps and (mass == 2*eps) == (guess == F(1, 2)), "IO59")


if __name__ == "__main__":
    slide()
    last_birth()
    literal_switch()
    prices()
    memory_family()
    transfer()
    calibration()
    output_readout()
    deadlines()
    print("IO checks complete. Physical selection and unrestricted GR remain open.")
