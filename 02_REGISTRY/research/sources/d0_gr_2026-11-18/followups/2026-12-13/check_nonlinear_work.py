"""Finite controls for IH1–62. No inference of physical selection or GR closure."""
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
    print("IH1–62 controls passed. Physical selection and GR remain open.")


if __name__ == "__main__":
    controls()
    spin()
    rotations()
    transpose_pair()
    cycles()
    response()
