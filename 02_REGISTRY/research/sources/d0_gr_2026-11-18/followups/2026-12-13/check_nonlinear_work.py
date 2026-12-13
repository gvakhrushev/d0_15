"""Finite controls for IH1–101. No inference of physical selection or GR closure."""
from collections import Counter
from itertools import product
from math import asin, sin, sqrt
from pathlib import Path
from runpy import run_path

import numpy as np


def need(value, where):
    if not value:
        raise ArithmeticError(where)


def near(actual, expected, where):
    need(np.allclose(actual, expected, atol=3e-11, rtol=3e-11), where)


def mm(x, *rest):
    # Fixed contraction order also for small matrices on Accelerate.
    for y in rest:
        sig = {1: "j", 2: "ij"}[x.ndim]+","+{1: "j", 2: "jk"}[y.ndim]
        x = np.einsum(sig, x, y, optimize=False)
        need(np.isfinite(x).all(), "finite product")
    return x


def tensor(*items):
    out = np.array([1.])
    for item in items:
        out = np.kron(out, item)
    return out


p = (sqrt(5) - 1) / 2
a, theta = sqrt(p), asin(p)
v = np.array([a, p])
eye = np.eye(2)
X = eye[::-1]
Y = np.array([[0, -1j], [1j, 0]])
Z = np.diag([1., -1.])
G = np.array([[a, -p], [p, a]])
L = tensor(eye, (-1j * Y).real)
S = np.block([[np.eye(4), np.zeros((4, 4))], [np.zeros((4, 4)), L]])
m = eye / 2
rng = np.random.default_rng(334)
base = Path(__file__).resolve().parents[1]


def one(matrix, wire, n):
    return tensor(*(matrix if i == wire else eye for i in range(n)))


def cx(c, t, n):
    return sum(mm(one(np.diag(eye[j]), c, n), one(X if j else eye, t, n)) for j in (0, 1))


def random_array(shape):
    return rng.normal(size=shape) + 1j * rng.normal(size=shape)


def density(n):
    u = random_array((n, n))
    h = mm(u, u.conj().T)
    return h / h.trace()


def pure(z):
    return np.outer(z, z.conj())


def marg(r, keep, dims):
    order = list(keep) + [i for i in range(len(dims)) if i not in keep]
    d = int(np.prod([dims[i] for i in keep]))
    u = r.reshape(tuple(dims)*2).transpose(order + [i+len(dims) for i in order])
    return np.einsum('ijlj->il', u.reshape(d, len(r)//d, d, len(r)//d))


def nonlinear(d):
    return (np.cos(2.7*d[0, 0].real) + d[0, -1].imag**3
            + (mm(d, d)).trace().real**2 + d[0, -1].real)


def controls():
    C, rev = cx(0, 1, 2), cx(1, 0, 2)

    def pot(d):
        return sum(nonlinear(marg(d, [k], [2, 2])) for k in range(2))

    def charge(d):
        return pot(mm(C, d, C)) - pot(d)

    def f(r):
        dz = (r + mm(Z, r, Z)) / 2
        dx = (r + mm(X, r, X)) / 2
        left = -charge(tensor(r, m)) - charge(tensor(m, dz))
        right = -charge(tensor(m, r)) - charge(tensor(dx, m))
        near(left, right, "IH10 both exchanges")
        return left

    near(mm(C, rev, C), mm(rev, C, rev), "IH9")
    for _ in range(8):
        r = density(4)
        near(f(marg(r, [0], [2, 2])), nonlinear(marg(r, [0], [2, 2]))
             - nonlinear(m), "common potential recovered")
        h = tensor(r, m, m)
        w, l, k = cx(0, 1, 4), cx(0, 2, 4), cx(3, 1, 4)
        near(mm(w, l, k), mm(k, l, w), "IH8 words")
        reduced = marg(mm(k, l, h, l, k), [0, 1], [2]*4)
        near(mm(C, reduced, C), reduced, "IH8 dephased state")
        out = mm(C, r, C)
        near(charge(r), sum(f(marg(out, [j], [2, 2])) - f(marg(r, [j], [2, 2]))
                            for j in range(2)), "IH8 reconstructed")


def spin():
    for sigma in (np.eye(4)/4, density(4), pure(np.array([1, -1j, 0, 0])/sqrt(2))):
        b = (mm(-1j * L, sigma)).trace().real
        z = random_array(8)
        z /= np.linalg.norm(z)
        h = np.vstack([x.real * np.eye(4) + x.imag * L for x in z])
        near(mm(h.conj().T, h), np.eye(4), "IH2")
        r = mm(h, sigma, h.conj().T)
        near(marg(r, [0], [8, 4]), pure(z).real+1j*b*pure(z).imag, "IH3")
        d = marg(r, [1], [8, 4])
        lp, lm = (np.eye(4)-1j*L)/2, (np.eye(4)+1j*L)/2
        cross = mm(z, z) * mm(lp, sigma, lm)
        near(d, mm(lp, sigma, lp) + mm(lm, sigma, lm) + cross + cross.conj().T, "IH23")
        q = marg(r, [0, 2], [2, 4, 4])
        u, w = q[:4, :4], q[4:, 4:]

        def flip(y):
            return mm(L, y, L.T)

        def even(y):
            return (y+flip(y))/2

        def cost(y, t):
            return nonlinear(y+flip(t))-nonlinear(y+t)

        near(even(u), u.trace()*even(sigma), "IH4")
        after = marg(mm(S, q, S.T), [1], [2, 4])
        near(after, u + flip(w), "S blocks")
        near(cost(u, w) + cost(after/2, after/2),
             cost(d/2, d/2) + cost(even(u), even(w)), "IH11")
        near(cost(u, w), cost(d/2, d/2)-cost(after/2, after/2), "IH12")


def rotations():
    r = density(2)
    gi = one(G, 0, 3)
    ij, ki, ji, kj = (cx(*pair, 3) for pair in ((0, 1), (2, 0), (1, 0), (2, 1)))
    M = mm(ij, ki)
    op = mm(M, gi, M.T)
    near(op, a*np.eye(8)-1j*p*tensor(Y, X, Z), "IH13 generator")
    near(mm(gi, op), mm(op, gi), "IH13 commute")
    red = marg(mm(op, tensor(r, m, m), op.T), [0], [2]*3)
    for axis, factor in ((X, p**3), (Y, 1.), (Z, p**3)):
        near((mm(red, axis)).trace(), factor*(mm(r, axis)).trace(), "IH14")
    A = np.eye(8)
    for u in [np.eye(8), ji, ki, mm(ji, ki)]:
        A = mm(u, gi, u.T, A)
    gj = one(G, 1, 3)
    B = mm(gj, kj, gj.T, kj)
    near(mm(A, B), mm(B, A), "IH15 commute")
    near((A-np.eye(8))[:, [1, 2, 3, 5, 6, 7]], 0., "IH15 support")
    near(A[np.ix_([0, 4], [0, 4])], np.linalg.matrix_power(G, 4), "IH15 angle")
    vals = [.2, .35, .2]
    r = sum(tensor(pure(np.array([1., 1j])/sqrt(2)), pure(np.eye(4)[i+1]))*w
            for i, w in enumerate(vals))
    r += (1-sum(vals))*tensor(m, pure(np.eye(4)[1]))
    args = [(mm(r, tensor(Y, j, k))).trace().real for j, k in product((eye, Z), repeat=2)]
    near(sum(args), 0., "IH16 linear remainder")
    need(abs(sum(t**3 for t in args)) > .01, "IH17 rejects cubic")
    need(abs(sin(3*theta)**2-p**2) > .1 and abs(sin(3*theta)**2+p**2-1) > .1,
         "different future under G^2 and transpose")
    run_path(str(base/"2026-12-12/check_early_work.py"))["verify"]()


def transpose_pair():
    swap = mm(cx(0, 1, 2), cx(1, 0, 2), cx(0, 1, 2))
    phase = np.diag([1, 1j])
    gates = {"s": one(phase, 0, 2), "c": cx(0, 1, 2), "d": cx(1, 0, 2),
             "g": one(G, 0, 2), "h": one(G, 1, 2)}
    z = "ss"
    t = "cdc" + z + "cdc"
    near(mm(swap, gates["s"], gates["s"], swap), one(Z, 1, 2), "port routing")
    macros = {"u": "gg"+z+z, "U": z+"gg"+z, "v": "hh"+t+t, "V": t+"hh"+t,
              "c": "c", "d": "d", "s": "s"}

    def compile_word(word):
        raw = "".join(macros[x] for x in word)
        u = np.eye(4)
        for g in raw:
            u = mm(gates[g], u)
        return raw, u

    r, u = compile_word("scuvdUsv")
    s, w = compile_word("VsudVUcs")
    need(Counter(r) == Counter(s), "IH21 addresses and duration")
    near(u.T, w, "IH21 WORK transpose")
    need(np.linalg.norm(w-u.conj().T) > .1, "not the physical adjoint")
    e = tensor(v, v)
    near(mm(e, u, e), mm(e, w, e), "IH22")
    proj0 = pure(e)
    proj1 = tensor(eye, pure(v))-proj0
    proj2 = np.eye(4)-proj1-proj0
    for x in (.663, .999, .9-.42j):
        d = x**len(r)*(proj2+x*proj1+x**2*proj0)
        for one_u, one_w in [(u, w), (u.conj(), w.conj())]:
            near(np.linalg.det(np.eye(4)-mm(one_u, d)),
                 np.linalg.det(np.eye(4)-mm(one_w, d)), "IH28")
    report = run_path(str(base/"2026-11-19/metric/check_heat_history.py"))["main"]()
    need(report["status"] == "PASS" and report["total_modes"] == 4675,
         "IH29 exact growing-clock witness before tensoring passive Spin")


def cycles():
    # Work in the real v, v_perp basis at the boundaries of each exchange.
    A = [(0, 1), (1, 0), (0, 1)]
    B = [(1, 2), (2, 1), (1, 2)]
    for count in (0, 1, 7):
        tail = [(0, 1)]*(2*count)
        words = (A+A+B+B+tail, A+B+A+B+tail)
        need(Counter(words[0]) == Counter(words[1]), "IH30 address inventory")
        age = len(words[0])
        lifetimes = [age+3-max((i+1 for i, b in enumerate(x) if b), default=0)
                     for x in product((0, 1), repeat=3)]
        for index, word in enumerate(words):
            u = np.eye(8)
            for c, t in word:
                u = mm(cx(c, t, 3), u)
            near(mm(u, tensor(v, v, v)), tensor(v, v, v), "IH30 every initialized input")
            frame = tensor(G, G, G)
            near(mm(frame.T, u, frame), u, "birth basis")
            perm = np.argmax(u, axis=0).tolist()
            seen, lengths = set(), []
            for i in range(8):
                if i in seen:
                    continue
                total = 0
                while i not in seen:
                    seen.add(i)
                    total += lifetimes[i]
                    i = perm[i]
                lengths.append(total)
            need(len(lengths) == (8, 4)[index], "IH31 cycle count")
            need(sum(lengths) == 7+8*age, "all stage dimensions")
            for x in (.91, .98+.2j):
                near(np.linalg.det(np.eye(8)-mm(u, np.diag([x**j for j in lifetimes]))),
                     np.prod([1-x**j for j in lengths]), "IH31 determinant")
            need(lengths.count(age) == (4, 1)[index], "IH34 shortest return")


def continuations():
    h = run_path(str(base/"2026-11-19/metric/check_heat_history.py"))
    e = h["kron"](h["V"], h["V"])
    gates = {"A": h["G0"], "C": h["CX"], "D": [h["eye"](4)[i] for i in (0, 3, 2, 1)]}
    intervals = []
    for word, expected in zip(("DAC", "CDA", "CAD"),
                              ((12, 72, -19, -116), (0, 0, 1, 0), (-20, -96, 33, 156))):
        need(Counter(word) == Counter(gates.keys()), "IH44 exact inventory")
        col = e
        for letter in word:
            col = h["mul"](gates[letter], col)
        value = h["mul"](h["transpose"](e), col)[0][0]**2
        need(value.c == expected, "IH45 exact squared compression")
        intervals.append(h["algebraic_bounds"](value))
    for (lo, hi), floor in zip(intervals, (499, 618, 720)):
        need(floor < 1000*lo <= 1000*hi < floor+1, "IH45 enclosure")
    zeta = 2.**-20
    rs = np.array([float(lo) for lo, _ in intervals])
    for c in (.025, .4, .93):
        ratios = rs*(1-zeta+zeta*p*c)/(p*(1-zeta+zeta*rs*c))
        low, high = 1-ratios[0], ratios[2]-1
        rho = min(low, high)
        need(rho > .16 and low+high > .32, "IH48")
        # Independent nonscalar old tangent plus all 42 field components.
        x = random_array((42, 4, 4))
        x = x + x.conj().transpose(0, 2, 1)
        dj = []
        for r in rs:
            resolvent = np.linalg.inv((1-zeta+zeta*r*c)*np.eye(4))
            dj.append(-zeta*r*np.einsum("ij,kji->k", resolvent, x).real)
        j = dj[1]
        near(np.array(dj)/zeta, ratios[:, None]*j/zeta, "IH47 nonscalar tangent")
        probe = j/np.linalg.norm(j)
        # Cancelling the centre exactly forces a strict order inversion.
        early = -j
        minus, plus = mm(early+dj[0], probe), mm(early+dj[2], probe)
        tau = min(-minus, plus)
        need(tau > 0, "IH51 cannot be inferred from common work")
        near(tau/np.linalg.norm(j), rho, "IH52 sharp inversion lower bound")
        near((plus-minus)/np.linalg.norm(j), low+high, "IH61 inclusion gap")
        # Different unknown common derivatives, including a large transverse term.
        for b in (early, 2*j, rng.normal(size=42)):
            for _ in range(20):
                v1 = rng.normal(size=42)
                v1 /= np.linalg.norm(v1)
                x1, x0, x2 = [mm(b+row, v1) for row in dj]
                margin = max(0., min(-x1, x2), min(x1, -x2))
                need(rho*abs(mm(j, v1)) <= abs(x0)+margin+1.e-14, "IH52")
    for t in (.1, .001):
        # Test at a zero with two nonparallel responses including leakage.
        b = t*np.array([[1., .1, .2], [.1, 1., -.15]])
        q = b + t*np.array([[.04, .05, 0.], [0., .06, .01]])
        q *= np.array([[2.], [-4.]])
        centre = t*np.array([.2, 1., -.7])
        w = max(np.linalg.norm(row-centre) for row in q)
        m0, n0, d0, L0 = .875, .125, .125, 1.1
        angle = (n0+d0)/(m0-d0)
        scale = (L0+d0)/(m0-d0)
        for i in range(2):
            need(abs(q[i, 1-i]) <= angle*abs(q[i, i]), "IH57 cross")
            need(np.linalg.norm(q[i]) <= scale*abs(q[i, i]), "IH57 full norm")
        need(np.linalg.norm(centre) <= (1+2*scale/(1-angle))*w, "IH58")


def protected_records():
    from itertools import combinations
    # A clean parity address is prepared by the actual inverse on a born bit.
    # Wires 0,1 are the two heads. Test every column including the dirty bit.
    u = mm(cx(1, 2, 3), cx(0, 2, 3), one(mm(Z, G, Z), 2, 3))
    near(mm(u.T, u), np.eye(8), "IH64 all columns")
    for i, j in product(range(2), repeat=2):
        for k, inp in enumerate((v, G[:, 1])):
            near(mm(u, tensor(eye[i], eye[j], inp)), tensor(eye[i], eye[j], eye[i ^ j ^ k]),
                 "IH64 filled and complementary input")
    # Direct enumeration on seven vertices, subject only to the degree test.
    # Zero duplicates follows from distance >=3 at degree 2.
    edges = list(combinations(range(7), 2))
    shapes = Counter()
    for choice in combinations(edges, 7):
        if any(x != 2 for x in np.bincount(np.ravel(choice), minlength=7)):
            continue
        reached = {0}
        for _ in range(7):
            for i, j in choice:
                if i in reached or j in reached:
                    reached.update((i, j))
        shapes[len(reached)] += 1
    need(shapes == {7: 360, 3: 45, 4: 60}, "IH74 cycle census")

    def records(shape):
        n = sum(shape)
        bits = np.array(list(product((0, 1), repeat=n)))
        start, checks = 0, []
        for length in shape:
            sub = bits[:, start:start+length]
            checks.append(sub ^ np.roll(sub, 1, axis=1))
            start += length
        checks = np.hstack(checks)
        need(np.min(bits[1:].sum(1)+checks[1:].sum(1)) == 3, "IH64 distance")
        # Passive masses from LC2 and v, independent of the active blank.
        mu = np.prod(np.where(bits, p**3, p), 1)*np.prod(np.where(checks, p**2, p), 1)
        need(mu.sum() < 1, "IH65 invalid passive sectors retained")
        near(mu, p**(2*n+2*bits.sum(1)+checks.sum(1)), "IH65")
        return bits, checks, mu

    def compression(data, settings):
        labels, _, mu = data
        root = np.sqrt(mu*np.prod(np.where(labels, settings, 1-settings), axis=1))
        # Score of each actual Bernoulli branch, no replacement by the diagonal.
        scores = (labels-settings)/(settings*(1-settings))
        return root.sum(), -np.sum(root[:, None]*scores, axis=0)/root.sum()

    eye7 = np.eye(7)
    full, split = records([7]), records([3, 4])
    for q in (p*p, .405, .4997, .5):
        qs = np.full(7, q)
        whole, _ = compression(full, qs)
        c, row = compression(split, qs)
        x = p*sqrt(q/(1-q))
        d = sqrt((1-x)**2 + 4*p*x)
        hi = (1+x+d)/2
        r = (1+x-d)/(2*hi)
        c0 = (p*sqrt(1-q)*hi)**7
        near(c, c0*(1+r**3)*(1+r**4), "IH67 triangle and square")
        near(whole, c0*(1+r**7), "IH67 heptagon")
        near(row, [row[0]]*3+[row[3]]*4, "IH68 orbit")
        diff = (1-x)/(q*(1-q)*d)*r**3*(1-r)/((1+r**3)*(1+r**4))
        near(row[3]-row[0], diff, "IH68 independent derivatives")
        need(diff > .0005, "IH68 uniform gap")
        for j in range(7):
            step = 2.e-5*eye7[j]
            fd = (compression(split, qs-step)[0]-compression(split, qs+step)[0])/(step[j]*c)
            need(abs(row[j]-fd) < 1.e-7, "IH66 actual finite difference")
        z = 2.**-20
        w = 4*z*c*c/(1-z+z*c*c)
        jgap = 4*(np.log1p(z*(c*c-1))-np.log1p(z*(whole*whole-1)))
        near(jgap/w, 4*np.log1p(z*(c*c-whole*whole)/(1-z+z*whole*whole))/w, "IH75")
        need(jgap > 0, "IH74 preferred graph")
        for extra in (-row[0], -row[3], -row.mean(), -100., 0.):
            coefs = row+extra
            total = np.abs(coefs).sum()
            need(total >= 3*diff-1.e-13, "IH70 joint minimum signal")
            near(mm(coefs/total, np.sign(coefs)), 1., "IH72")
        # A zero average is compatible with a nonzero response on every graph.
        active = []
        for small in combinations(range(7), 3):
            active.append([row[0] if i in small else row[3] for i in range(7)])
        active = np.array(active)-row.mean()
        near(active.mean(0), np.zeros(7), "IH76 convex hull")
        test = np.array([1., 1., 1., -1., -1., -1., 0.])
        early = rng.normal(size=7)
        slopes = mm(active+early, test)
        near(slopes.max()-slopes.min(), 6*diff, "IH77 arbitrary common work")


def tariff_menu():
    from fractions import Fraction
    ell = -np.log(p)
    # Multiple interacting charges on one, two and three old/new labels.
    n, menus, beta = 3, 2, .4
    probs = np.linspace(.39, .46, 4*menus)
    h = probs[1]-probs[0]
    grid = np.array(list(product(probs, repeat=n)))
    labels = np.array(list(product((0, 1), repeat=n)))
    masses = np.prod(np.where(labels, grid[:, None, :], 1-grid[:, None, :]), axis=2)
    score = (labels-grid[:, None, :])/(grid[:, None, :]*(1-grid[:, None, :]))
    u = np.log(grid/(1-grid))/ell
    near(masses.sum(1), 1., "IH78 full law")
    poor = np.zeros(len(grid), dtype=bool)
    for target in (.4, .45):
        tariff = -np.log(target/(1-target))/ell * labels.sum(1)
        tariff += rng.normal(size=len(labels))*.02
        row = u+np.einsum("ab,abc,b->ac", masses, score, tariff)
        for axis in range(n):
            diffs = np.diff(row[:, axis].reshape((4*menus,)*n), axis=axis)
            need(diffs.min() >= 4*h/ell-1.e-12, "IH78 separate convexity")
        small = np.sum(np.abs(row) < beta*4*h/ell, 1)
        poor |= (small >= n/2)
        need(np.all(np.sum(np.abs(row[small < n/2]), 1) >= n*beta*2*h/ell), "IH80 joint")
    need(0 < poor.mean() <= 2*menus/len(probs), "IH79 common good settings")
    # Verify the equal-duration preparation on both columns. The input table
    # is a test fixture, not a numerical replay of the seven geometric banks.
    for l in (-4, -2, 1, 3):
        word = mm(np.linalg.matrix_power(G, 7+l), Z, np.linalg.matrix_power(G, 7-l), Z)
        near(word, np.linalg.matrix_power(G, 2*l), "IH83 equal counts")
    # Exact hostile example of IH86–90. Units are chosen so b=1 and
    # a=0 after subtracting the common linear term from the two tables.
    half = Fraction(1, 40)
    centre = Fraction(17, 40)
    for dim in (2, 3, 5):
        outcomes = list(product((0, 1), repeat=dim))

        def component(r):
            out = half
            for y in r:
                out *= (y-centre)/half
            return out

        tab = [component(r) for r in outcomes]
        bound = 1/(2*half)**(dim-1)
        need(max(tab)-min(tab) >= bound, "IH88 necessary spread")
        alternating = sum(x*(-1)**(dim-sum(r)) for r, x in zip(outcomes, tab))
        need(half**(dim-1)*alternating == 1, "IH90 parity coefficient")
        for signs in product((-1, 1), repeat=dim):
            qs = [centre+half*s for s in signs]
            val, grad = 0, [0]*dim
            for r, x in zip(outcomes, tab):
                w = x
                for y, q in zip(r, qs):
                    w *= q if y else 1-q
                val += w
                for i, (y, q) in enumerate(zip(r, qs)):
                    grad[i] += w*(y-q)/(q*(1-q))
            eps = (-1)**signs.count(-1)
            need(eps*val == half, "IH87 strict minimizer")
            need(all(s == eps*d for s, d in zip(signs, grad)), "IH89 all directions")


def late_name():
    """Test the extension on one coherent cut, then average over the full record."""
    cnot = cx(0, 1, 2)
    sn = mm(cnot, one(G, 1, 2), cnot)
    for w, tail in enumerate((mm(G, v), eye[0])):
        near(mm(sn, tensor(eye[w], v)), tensor(eye[w], tail), "SN1 before IH91")
    for power in (1, 7, 19):
        step = one(np.linalg.matrix_power(G, power), 1, 2)
        compiled = mm(cnot, step, cnot, step)
        expected = np.zeros((4, 4))
        expected[:2, :2] = np.linalg.matrix_power(G, 2*power)
        expected[2:, 2:] = eye
        near(compiled, expected, "IH91 all columns")

    pi = np.array([p, p*p])
    d = np.array([a, p*a])
    delta = p**2.5
    near(d[0]-d[1], delta, "IH92 difference")
    bar = mm(pi, d)
    passive = tensor(*([v]*5))
    bits = np.array(list(product(range(2), repeat=5)))
    tags = [tensor(eye[0], v, eye[0]), tensor(eye[1], eye[0], eye[1])]

    def joint(x):
        return pi[:, None]*np.stack([1-x, x], axis=1)

    def overlap(x):
        state = sum(sqrt(pi[w])*tensor(tags[w], sqrt(1-u)*tensor(eye[0], v)
                                       + sqrt(u)*tensor(eye[1], eye[0]))
                    for w, u in enumerate(x))
        near(mm(state, state), 1., "IH92 full norm")
        prob = joint(x)
        for w, r in product(range(2), repeat=2):
            mask = ((bits[:, 0] == w) & (bits[:, 2] == w) & (bits[:, 3] == r)
                    & (bits[:, 1]*w == 0) & (bits[:, 4]*r == 0))
            mu = pi[w]**2*p**w*(p**3 if r else p)
            near(np.sum(passive[mask]**2), mu, "IH92 passive mass")
            near(np.sum(state[mask]**2), prob[w, r], "IH92 actual probability")
            near(mm(passive[mask], state[mask]), sqrt(mu*prob[w, r]), "IH92 saturation")
        c = mm(passive, state)
        near(c, mm(pi*d, a*(np.sqrt(1-x)+p*np.sqrt(x))), "IH92 common return")
        return c

    zeta, kappa, step = 2.**-20, .73, 1.e-5
    direction = np.array([pi[1], -pi[0]])
    for q in (p*p+.0001, .414, .49):
        x = np.array([q, q])
        c = overlap(x)
        ell = .5*a*(1/sqrt(1-q)-p/sqrt(q))*bar/c
        left, right = x-step*direction, x+step*direction
        near(joint(left).sum(0), joint(right).sum(0), "IH96 common answer law")
        cn, cp = overlap(left), overlap(right)
        for n in (1, 3):
            t = zeta*kappa**2*c**(2*n)
            weight = 4*t/(1-zeta+t)
            scale = 2*weight*ell/bar
            # Divide by the small feedback weight before differencing.
            def diff_j(u):
                return -4*np.log1p((weight/4)*((u/c)**(2*n)-1))/weight

            measured = (diff_j(cp)-diff_j(cn))/(2*step)
            predicted = n*scale/weight*pi.prod()*delta
            need(abs(measured-predicted) < 2.e-9 and measured > 0, "IH93 contrast")
            for charge in (0., -d[0], -d[1], .3, -.5*(d[0]+d[1])):
                s = n*np.abs(pi*(d+charge)).sum()
                need(s+1.e-14 >= n*pi[1]*delta, "IH95 arbitrary common slope")
            fee = scale*np.array([[d[0], 0.], [d[0], delta]])
            near(pi*(d+(fee[:, 1]-fee[:, 0])/scale), 0., "IH96 both rows cancel")
            need(np.all(fee >= 0), "IH96 nonnegative fees")
            law = tensor(*([joint(x).ravel()]*n))
            h = -np.log(law)/(-np.log(p))
            table = rng.random(4**n)
            for i in range(n):
                def prob(u):
                    return tensor(*(joint(u if j == i else x).ravel() for j in range(n)))

                tangent = pi.prod()*np.array([-1., 1., 1., -1.])
                dprob = tensor(*(tangent if j == i else joint(x).ravel() for j in range(n)))
                near((prob(right)-prob(left))/(2*step), dprob, "IH96 probability tangent")
                near(mm(dprob, h), 0., "IH96 joint entropy")
                means = np.array([mm(table, tensor(*(np.eye(4)[b] if j == i
                                  else joint(x).ravel() for j in range(n))))
                                  for b in range(4)])
                contrast = means[1]-means[0]-means[3]+means[2]
                near(mm(dprob, table), pi.prod()*contrast, "IH96 full interaction")
            # Hidden continuations preserve visible weights but can alter mean price.
            hidden = np.stack((.1+.5*table, .9-.5*table), axis=1)
            ratio = .31
            price = np.log(ratio*hidden)/np.log(p)
            near((p**price).sum(1), ratio, "retained visible law")
            near((price*hidden).sum(1), np.log(ratio)/np.log(p)
                 + (hidden*np.log(hidden)).sum(1)/np.log(p), "conditional entropy")


def separate_prices():
    """Two equally frequent names have different passive weights."""
    pi = mm(cx(0, 1, 2), tensor(v, v))**2
    near(pi, [p**2, p**3, p**4, p**3], "IH97 CX")
    symbols = [tensor(eye[0], v, eye[0]), tensor(eye[1], eye[0], eye[1])]
    passive = tensor(*([v]*6))
    columns = np.array([tensor(u, w) for u in symbols for w in symbols])
    near(mm(columns, columns.T), np.eye(4), "IH97 name sectors")
    mu = mm(columns, passive)**2
    near(mu, [p**4, p**7, p**7, p**10], "IH97 passive sectors")
    d = np.sqrt(mu/pi)
    near(d, [p, p**2, p**1.5, p**3.5], "IH97 overlaps")
    bar = mm(pi, d)
    swap = np.array([0., 1., 0., -1.])
    b = mm(swap, pi*d)
    near(b, p**5*(1-p**1.5), "IH97 gap")
    need(b > 0., "IH97 strict sign")
    log_phi = -np.log(p)

    def law(x):
        return (pi[:, None]*np.stack([1-x, x], axis=1)).ravel()

    for q in (.4, .45, .49):
        x = np.full(4, q)
        n = 3
        t = .0001
        plus = tensor(*([law(x+t*swap)]*n))
        minus = tensor(*([law(x-t*swap)]*n))
        near(np.sort(plus), np.sort(minus), "IH98 full record permutation")
        mass = tensor(*([law(x)]*n))
        need(mass.argmax() == 0 and (mass == mass[0]).sum() == 1, "unique minimum")
        h = np.log((1-q)/q)/log_phi
        m = 1/((1-q)*log_phi)
        for mode, slope in (("mean", h), ("min", m)):
            grad = []
            for i, j in product(range(n), range(4)):
                tangent = tensor(*(tensor(np.eye(4)[j]*pi[j], [-1., 1.])
                                   if k == i else law(x) for k in range(n)))
                grad.append(-mm(tangent, np.log(mass)+1)/log_phi if mode == "mean"
                            else -tangent[0]/(mass[0]*log_phi))
            g = np.array(grad).reshape(n, 4)
            near(g.sum(), n*slope, "IH98 uniform field")
            near(mm(g, swap), np.zeros(n), "IH98 price symmetry")
            for coef in (-10., -slope/bar, -slope/(b+bar), 0., 1., 10.):
                rows = g + coef*pi*d
                norm = np.abs(rows).sum()
                near(mm(rows, swap).sum(), n*coef*b, "IH99 extraction")
                near(rows.sum()-bar/b*mm(rows, swap).sum(), n*slope, "IH99 elimination")
                bound = max(abs(coef)*b, abs(coef*bar+slope))
                need(norm/n+1.e-13 >= bound >= b*slope/(b+bar)-1.e-13, "IH99 bound")
                field = rng.normal(size=42)
                lifted = np.sign(rows)[:, :, None]*field
                near((rows[:, :, None]*lifted).sum((0, 1))/norm, field, "IH100 lift")
                if coef == -slope/bar:
                    near(rows.sum(), 0., "common-input collapse")
                    need(norm > .01, "independent inputs survive")


def kernel_distance():
    """Primal and dual witnesses for IH101 on the independent-input cube."""
    for j in (np.zeros(9), np.array([1., -2., 0., .5]), rng.normal(size=42)):
        n = rng.normal(size=len(j))
        # The convex piecewise linear function attains a minimum at a breakpoint.
        candidates = [0.] + [v/u for v, u in zip(n, j) if u != 0.]
        coef = min(candidates, key=lambda c: np.abs(n-c*j).sum())
        rem = n-coef*j
        trial = np.sign(rem)
        touched = np.abs(rem) < 1.e-13
        trial[touched] = 0.
        budget = np.abs(j[touched]).sum()
        if budget:
            trial[touched] = -mm(trial, j)*np.sign(j[touched])/budget
        need(np.max(np.abs(trial)) <= 1.+1.e-12, "IH101 admissible unit cube")
        near(mm(trial, j), 0., "IH101 kernel")
        near(mm(trial, n), np.abs(rem).sum(), "IH101 norm attained")


def response():
    zeta = 2.**-20
    eta = (1-zeta)*p**4
    for q in (p*p+.0001, .41247, .5):
        state = sqrt(1-q)*tensor(eye[0], v)+sqrt(q)*tensor(eye[1], eye[0])
        head = marg(pure(state), [0], [2, 2])
        tail = marg(pure(state), [1], [2, 2])
        near(head, [[1-q, a*sqrt(q*(1-q))], [a*sqrt(q*(1-q)), q]], "IH36 head")
        near(tail, (1-q)*pure(v)+q*pure(eye[0]), "IH36 tail")
        need(tail[1, 1] < p*p < head[1, 1], "IH38 slope support")
        f = a*(sqrt(1-q)+p*sqrt(q))
        ell = .5*a*(1/sqrt(1-q)-p/sqrt(q))/f
        for kappa in (1., .027):
            for n in (1, 12, 1000):
                def coeff(size):
                    x = zeta*kappa**2*f**(2*size)
                    return 8*ell*x/(1-zeta+x)

                c, d = coeff(n), coeff(n+1)
                need(c > d > 0 and 1-d/c >= eta, "IH41 relative gap")
                for b in (0., -c, -d, -(c+d)/2, 5*c, -5*c):
                    need(max(abs(c+b), abs(d+b))/c >= eta/2, "IH41 cancellation")
    continuations()
    protected_records()
    tariff_menu()
    late_name()
    separate_prices()
    kernel_distance()
    print("IH1–101 controls passed. Physical selection and GR remain open.")


if __name__ == "__main__":
    controls()
    spin()
    rotations()
    transpose_pair()
    cycles()
    response()
