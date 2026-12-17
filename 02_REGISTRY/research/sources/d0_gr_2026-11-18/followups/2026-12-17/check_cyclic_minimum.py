"""Finite unitary controls for D0_GR_CYCLIC_MINIMUM_RU.md.
Small clock with ideal b gate. The independent field test uses the project
two-cell chart and original benchmark. No large field compiler is invoked.
"""
from itertools import product
import numpy as np
from mpmath import mp
import check_blind_comparison as bc
from check_blind_comparison import need


def mul(x, *args):
    for y in args:
        x = np.einsum("ij,jk->ik", x, y)
        need(np.isfinite(x).all(), "finite matrix")
    return x


def clock(q):
    p = (5**.5-1)/2
    g = np.array([[p**.5, -p], [p, p**.5]])
    flip = np.array([[0., 1.], [1., 0.]])
    b = np.array([[(1-q)**.5, -q**.5], [q**.5, (1-q)**.5]])
    words = list(product(range(2), repeat=5))  # a,h,c,b,f
    d = len(words)
    eye = np.eye(d)

    def close(x, y, why):
        need(np.allclose(x, y, rtol=0., atol=3.e-12), why)

    def gate(bit, row):
        u = np.zeros_like(eye)
        for j, w in enumerate(words):
            for k in range(2):
                v = w[:bit]+(k,)+w[bit+1:]
                u[words.index(v), j] = row(w)[k, w[bit]]
        close(mul(u.T, u), eye, "unused columns")
        return u
    ga, gh, gc, gf = (gate(i, lambda w: g) for i in (0, 1, 2, 4))
    cx = gate(0, lambda w: flip if w[1] else np.eye(2))
    gb = gate(3, lambda w: b if not w[0] else (flip if w[2] else np.eye(2)))
    forward = [ga, cx, ga, cx, gh, gc, gb, gf]
    pairs = list(product(range(2), repeat=4))
    pairs.append(pairs.pop(pairs.index((1, 1, 0, 0))))
    def ix(j, s):
        pre = pairs[j % len(pairs)]
        return words.index(pre+((sum(pre)+s) % 2,))
    mix = [np.zeros_like(eye) for _ in range(3)]
    for j in range(len(pairs)):
        ids = [ix(j, s) for s in range(2)]
        mix[0][np.ix_(ids, ids)] = g
        mix[1][np.ix_(ids, ids)] = g.T if j else g
        for s in range(2):
            mix[2][ix(j+1, s), ix(j, s)] = 1
    u = forward+[l.T for l in reversed(forward)]+mix
    root, incoming = eye[:, :1], eye[:, [ix(-1, 0)]]
    v = [eye]
    for l in u:
        v.append(mul(l, v[-1]))
    mon = v[-1]
    close(mul(mon.T, root), incoming, "true preimage")
    close(mul(mon.T, mon), eye, "full monodromy")
    powers = [root]
    for _ in range(1, d):
        powers.append(mul(mon, powers[-1]))
    frame = np.hstack(powers)
    close(np.linalg.eigvalsh(mul(frame.T, frame)), [1-p**3]*(d//2)+[1+p**3]*(d//2),
          "all archive modes")
    def basis(pred):
        return eye[:, [i for i, w in enumerate(words) if pred(*w)]]
    def split(ctrl):
        return basis(lambda a, h, c, y, f: not f and
                     (c == y or (not a and ctrl)))
    e = [eye[:, :0] for _ in u]
    for i in range(5):
        e[i] = mul(v[i], root)
    e[5] = basis(lambda a, h, c, y, f: not (c or y or f))
    e[6] = basis(lambda a, h, c, y, f: not (y or f))
    e[7] = split(False)
    close(np.sort(np.abs(mul(e[5].T, v[5], root)).ravel()),
          np.sort([p**3*p**.5, p**4, 2*p*p, 2*p*p**1.5]), "four actual addresses")
    close(mul(e[5].T, v[5], incoming), [[0], [0], [-p], [p**.5]], "two control labels")

    def saturate(live):
        out = live.copy()
        for i in range(8, 16):
            out[i] = mul(u[i-1], out[i-1])
        block = mul(u[15], out[15])
        close(mul(block, block.T, incoming), incoming, "contains recycled direction")
        for i in range(16, len(u)):
            out[i] = mul(v[i], incoming)
        return out

    def spectrum(cuts):
        vals = []
        for i, t in enumerate(cuts):
            nxt = cuts[(i+1) % len(u)]
            k = mul(eye-mul(nxt, nxt.conj().T), u[i], t)
            vals.extend(np.linalg.eigvalsh(mul(k.conj().T, k)))
        return np.sort(np.array(vals))[::-1]
    a = np.repeat([q, 1-q], 2)
    target = np.sort(np.r_[np.ones(7), a])[::-1]

    def check(cuts, ref, why):
        eig = spectrum(cuts)
        close(eig, np.pad(ref, (0, len(eig)-len(ref))), why)
    check(e, np.r_[1, target], "all exits")
    check(saturate(e), target, "attain the global minimum")
    full = e.copy()
    full[7] = split(True)
    check(saturate(full), np.ones(11), "same root, zero source")
    hostile = [eye for _ in u]
    hostile[10] = eye[:, 9:]
    check(hostile, np.ones(9), "same trace, no root-rank condition")
    rng = np.random.default_rng(1307)
    for trial in range(48):
        cuts = e.copy()
        for i in range(1, len(u)):
            if i not in (6, 7) and rng.uniform() < .7:
                continue
            extra = int(rng.integers(0, d-e[i].shape[1]+1))
            w = rng.normal(size=(d, extra))+1j*rng.normal(size=(d, extra))
            cuts[i] = np.linalg.qr(np.hstack([e[i], w]))[0]
        vals = spectrum(cuts)
        need(np.min(vals[:len(target)]-target) > -1.e-11, "global spectral order")
    print("32 columns x 19 stages, q =", q,
          "minimal trace 9, unrestricted trace twin, 48 complex extensions")


def stationarity():
    # Direct derivatives in the two planes of rotation at each end.
    # Use a visible value of z as well as the paid z.
    rng = np.random.default_rng(1051)
    for z in (2.**-20, .3):
        for r, s in [(3, 2), (2, 4), (4, 4)]:
            a = np.linalg.qr(rng.standard_normal((7, r)))[0]
            b = np.linalg.qr(rng.standard_normal((7, s)))[0]
            def energy(a, b):
                f = np.eye(a.shape[1])-mul(a.T, b, b.T, a)
                return -np.log1p(-z*np.linalg.eigvalsh(f)).sum()
            def grad(a, b):
                f = np.eye(a.shape[1])-mul(a.T, b, b.T, a)
                x = -2*z*mul(np.eye(7)-mul(a, a.T), b, b.T, a,
                             np.linalg.inv(np.eye(a.shape[1])-z*f))
                rho = np.linalg.eigvalsh(f)
                actual = np.sum(x*x)
                pred = 4*np.sum(rho*(1-rho)*(z/(1-z*rho))**2)
                need(abs(actual-pred) < 1.e-12*z**2, "gradient spectrum")
                direction = x/z
                step = 1.e-5
                ap, am = (np.linalg.qr(a+sign*step*direction)[0] for sign in (1, -1))
                diff = (energy(ap, b)-energy(am, b))/(2*step)
                need(abs(diff-actual/z) < 2.e-8*z, "real Grassmann variation")
                return actual
            need(abs(grad(a, b)-grad(b, a)) < 2.e-12*z**2, "gradient at both ends")
    # Small leakage alone is insufficient. This rotating hidden input has
    # a nonzero equation even though the trace test has coarse slack.
    angle = .02
    need(0 < np.sin(angle)**2 < 1/257 and abs(np.sin(2*angle)) > .03,
         "nonstationary near-minimum")
    print("12 real rotations, unequal ranks, nonstationary small excess")


def inequalities():
    # Exact rational bounds for the sharp case, using the project's Q(p).
    from fractions import Fraction as R
    p = bc.P
    need((bc.K(R(8, 3), R(0))*p**9-bc.K(R(1, 32), R(0))).sign() > 0,
         "uniform lower bound on the blind output")
    need((bc.K(R(1, 256), R(0))-p**12).sign() > 0, "old labels")
    z = R(1, 2**20)
    u, a, beta = R(31, 32), R(3, 4), R(1, 256)
    # Divide the proof by j(1), upper bound C/j(1) by 1/(1-z).
    gap = (1-u)*(1-a)-(beta+z)/(1-z)
    need(gap > R(1, 257), "strict separation")
    for k, l, d in product(range(13), repeat=3):
        margin = max(k, l)-u*k+d-(min(d, a*d+l)+beta*d)/(1-z)
        need(margin >= gap*d and (margin > 0 or k == l == d == 0),
             "rank accounting, including pre-terminal extras")
    # Word probabilities on the predecessor, no sampling.
    for seed in (0, 1):
        probabilities = [p**(12+sum(abs(v-seed) for v in w))
                         for w in product(range(2), repeat=12)]
        need(sum(probabilities) == bc.ONE, "all archive labels")
        need(all((p**12-x).sign() >= 0 for x in probabilities), "largest block")
    print("sharp margin / j(1) >=", float(gap), "2197 triples, 2 x 4096 labels")


def response():
    truth, c10, c01, alpha = bc.benchmark()
    mp.dps = 650
    t = list(map(bc.real, truth))
    x, y, a, p, c = map(bc.real, [c10, c01, alpha, bc.P, bc.mass])
    scale, z, r = mp.mpf(2)**-1525, mp.mpf(2)**-20, 4
    g = 4*p**6*a*x*scale
    h, rho = bc.h, bc.rho

    def law(nodes):
        out = [0]*4
        for j in range(2):
            u, v, _ = bc.moments(nodes, j)
            for i, (s, b) in enumerate(bc.X):
                out[i] += h**4*rho*(1+s*scale*u/rho)*(1+b*scale*v/rho)/4
        return out

    def read(pi, m, w):
        return c*sum(pi[i]*m[i]+2*(bc.branch("trial", m[i], w[i])+
                     bc.branch("standard", t[i], w[i])) for i in range(4))

    point = [mp.mpf(i % 7-3)/10000 for i in range(42)]
    fields = lambda pt: bc.chart.fields(pt, h, bc.base)
    pi = law(fields(point))
    w = [mp.mpf(".5")-v/4 for v in pi]
    q = read(pi, t, w)
    k = z*z*(1-2*q)/((1-z*q)*(1-z+z*q))
    gain = r*k*c*g
    need(gain > 0 and mp.mpf(1)/32 < q < mp.mpf(1)/4, "paired gain")
    def price(qv, carry):
        # Constant heat as diagnostic. Compare both absolute price choices.
        return 1000-r*((2-carry)*mp.log(1-z)+mp.log(1-z*qv)+mp.log(1-z+z*qv))
    for i, sign in product(range(8), (-1, 1)):
        knobs = t+w
        knobs[i] += sign*mp.mpf(".01")
        need(abs(read(pi, knobs[:4], knobs[4:])-q) < mp.mpf("1e-630"),
             "individual reader/auditor line")
    dt = mp.mpf("1e-40")
    worst = mp.mpf(0)
    for i in range(42):
        trial = point.copy()
        trial[i] += 1j*dt
        ref = mp.im(bc.det_action(fields(trial), 1, y/x))/dt
        need(abs(ref) > mp.mpf("1e-60"), "active geometric component")
        ends = []
        for sign in (1, -1):
            trial = point.copy()
            trial[i] += sign*dt
            ends.append(read(law(fields(trial)), t, w))
        for carry in (0, 1):
            slope = (price(ends[0], carry)-price(ends[1], carry))/(2*dt*gain)
            worst = max(worst, abs(slope/ref+1))
    need(worst < mp.mpf("1e-55"), "wrong sign or gain in full real log differences")
    print("16+24+2 real slopes x 2, 8 free rows, q", mp.nstr(q, 12),
          "gain per field address", mp.nstr(gain, 12), "max error", mp.nstr(worst, 6))


if __name__ == "__main__":
    for value in (.04, .11, .21):
        clock(value)
    inequalities()
    stationarity()
    response()
    print("GR_closed=false")
