"""IN1–43. Exact shortest words and signed gaps, plus small integration tests.

No sampling. The dense checks complement the interval and rational bounds.
Run with python3 -B in a checkout containing the A90 follow-up.
"""
import sys
from fractions import Fraction as F
from itertools import combinations, permutations, product
from math import exp, factorial, log, log1p, prod, sqrt
from pathlib import Path

import numpy as np
import sympy as sp

from check_common_reader import close, mul, need, power, proj

BASE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE / "2026-12-12"))
from check_a90_transfer import I, angle, bounds, prior

for name, blob in [
    ("check_paired.py", "4cdbbaa0eb18e736b07e9a8d7d2e7020c7250f32"),
    ("check_a90_transfer.py", "98baef9f4458e7e0166135277f613ae3158c9354"),
]:
    need(prior.blob(BASE / "2026-12-12" / name) == blob, name)
p = (sqrt(5)-1)/2
beta = 2*p*p
native = prior.native


def reader():
    rows = np.array([[1., 1., 0.], [0., 1., -1.], [0., 0., 1.],
                     [1., -1., 1.], [-1., 0., 1.]])
    det, at = max((abs(np.linalg.det(rows[list(t)])), t)
                  for t in combinations(range(len(rows)), 3))
    basis = rows[list(at)]
    need(det > 0 and np.max(abs(mul(rows, np.linalg.inv(basis)))) < 1.000001,
         "maximum determinant basis")
    tree = [(1., 0)]
    for n in range(1, 101):
        need(min(tree)[0] >= p*p/n-1e-14 and
             max(d for w, d in tree) <= 1+log(n)/log(1/p), "IN4")
        if n == 3:
            weights = np.array([a for a, _ in tree])
            for v in product(range(-2, 3), repeat=3):
                full = np.max(abs(mul(rows, v)))
                part = np.sum(weights*abs(mul(basis, v)))
                need(p*p*full/n-1e-12 <= part <= full+1e-12, "tagged TV")
        mass, depth = max(tree)
        tree.remove((mass, depth))
        tree.extend((mass*x, depth+1) for x in (p, p*p))


def overlap(l, u, h):
    return min(exp(h)*u, exp(-h)*l)+min(exp(h)*(1-u), exp(-h)*(1-l))


def envelope():
    for l, u in combinations((0., .04, .2, .43, .6, .88, 1.), 2):
        opt = max(sqrt(l/u), sqrt((1-u)/(1-l)))
        pts = [0.]
        if l:
            pts.append(log(l/u)/2)
        if u < 1:
            pts.append(log((1-l)/(1-u))/2)
        close(max(overlap(l, u, h) for h in pts), opt, "IN9")
        need(opt <= exp(-(u-l)/2), "TV bound")
    data = [(.24, .55, .1), (.17, .72, -.4), (.59, .88, .35), (.43, .51, -.15)]
    points = list(product((-1, 1), repeat=len(data)))
    records = list(product((0, 1), repeat=len(data)))
    weights = np.zeros((len(points), len(records), 3))
    for i, s in enumerate(points):
        mass = exp(sum(d[2]*si for d, si in zip(data, s)))
        for j, y in enumerate(records):
            q = [d[int(si == 1)] for d, si in zip(data, s)]
            cond = np.array([1+(i+j) % 7, 1+(i*j) % 5, (i+2*j) % 3])
            weights[i, j] = mass*prod(x if r else 1-x for x, r in zip(q, y))*cond/cond.sum()
        close(weights[i].sum(), mass, "full corner mass")
    bound = prod(overlap(*d) for d in data)
    close(weights.sum(axis=2).min(axis=0).sum(), bound, "IN7–8")
    fine = weights.min(axis=0)
    need(fine.sum() < bound, "hidden refinements")
    centre = fine/2
    centre[0, 2] += 1-centre.sum()
    good = (weights >= centre).all(axis=0)
    close(centre[good].sum(), fine.sum()/2, "one jointly surviving set")
    q = weights[[0, -1]].sum(axis=2)
    need(np.min(q, axis=0).sum() <= np.sqrt(q.prod(axis=0)).sum(), "IN11")
    need(np.min(q, axis=0).sum() > bound, "two corners do not give IN8")


def a90():
    phi_inv = (I(5).sqrt()-1)/2
    b = 2*phi_inv**3*F(11, 16)
    eta = phi_inv**3*F(5, 256)
    c = (1099527356400+824647876594*phi_inv)*2/68720525311/eta
    energy = 2*(4*phi_inv*angle(448, phi_inv))**2
    gd = phi_inv**3*5497642024880/65536/(1 << 51)*angle(158 << 20, phi_inv)/32
    for j, curvature in enumerate((F(16, 25), F(-12, 25))):
        mu = b+eta*energy*(j+1)
        l0, l1 = [curvature+c*(m-b) for m in (0, 1)]
        need(0 < mu.lo < mu.hi < 1 and l0.hi < 0 < l1.lo, "opposite sectors")
        need(0 < gd.lo and max((-2*gd*l0).hi, (2*gd*l1).hi) < F("1e-7"),
             "switch before 1e-6")
        s = (1-mu)*l0+mu*l1
        kept = gd*(mu*l1-(1-mu)*l0)
        merged = gd*s
        bounds("AA row", s, ("0.968661107837", "0.177322215674")[j],
               ("0.968661107839", "0.177322215676")[j])
        bounds("kept", kept, ("3.17596828e-8", "3.17633063e-8")[j],
               ("3.17596830e-8", "3.17633065e-8")[j])
        bounds("merged", merged, ("6.90781196e-12", "1.26453773e-12")[j],
               ("6.90781198e-12", "1.26453775e-12")[j])
        need((kept/merged).lo > (4500, 25000)[j], "IN13")
        zero0, zero1 = -c*mu, c*(1-mu)
        zero = gd*((1-mu)*zero0+mu*zero1)
        need(zero.lo <= 0 <= zero.hi and zero.hi-zero.lo < F("1e-50") and
             (2*gd*c*mu*(1-mu)).lo > F("3e-8"), "IN14 family")
        print("AA", j, "s, TV/alpha kept and merged",
              *(format(float(t.lo), ".12g") for t in (s, kept, merged)))


def kr(*args):
    out = 1
    for x in args:
        out = np.kron(out, x)
    return out


def permutation(ops):
    word = tuple(native.Gate("CX", t) for t in ops)
    native.validate_execution(native.Execution(3, (), (), word),
                              max_qubits=3, max_expanded_stages=3)
    images = []
    for x in range(8):
        for i, j in ops:
            x ^= ((x >> (2-i)) & 1) << (2-j)
        images.append(x)
    return sp.eye(8)[:, images]


def shortest():
    x = sp.Symbol("a")
    red = lambda v: sp.rem(sp.expand(v), x**4+x**2-1, x)
    v = sp.Matrix([x, x*x])
    g = sp.Matrix([[x, -x*x], [x*x, x]])
    need(g.subs(x, native.A).equals(native.G_LOCAL), "G orientation")
    b = sp.kronecker_product(v, v, v)
    target = sp.Matrix([x**k for k in (3, 5, 6, 4, 5, 5, 4, 4)])
    q = sp.kronecker_product(sp.eye(4), sp.eye(2)-v*v.T)
    a = ((I(5).sqrt()-1)/2).sqrt()
    gap = 1-a**2-a**3
    need(gap.hi < F("-.103") and (-2*a**2*gap).lo > F(".127"), "IN33 gap")
    need((-12*a**3-17*a**2+8*a+11-4*a**6).lo > 0, "IN28")
    words = []
    for sign, gates in [(1, [(2, 0), (1, 2), (0, 1)]),
                        (-1, [(0, 2), (2, 1), (1, 0)])]:
        W = permutation(gates)
        need((W*b-target).applyfunc(red).is_zero_matrix, "IN27")
        need(W.trace() == 1 and red((q*W).trace()-1+x*x+x**3) == 0, "IN32")
        even = 4*x*x-2
        middle = 11-17*x*x
        last = -12*x**3-17*x**2+8*x+11
        traces = []
        for k in (-1, 0, 2):
            U = sp.kronecker_product(*[g if i == k else sp.eye(2)
                                      for i in range(3)])*W
            state = U*b
            for i in range(3):
                value = sum(y*y for t, y in enumerate(state) if t & (4 >> i))
                need(red(value-(last if i == k else middle if i == 1 else even)) == 0,
                     "IN27–28 one-bit law")
            if k != -1:
                need(any(float(red(y).subs(x, sqrt(p))) < -.01 for y in state),
                     "both signs")
                need(red(U.trace()-x-(1 if k == 0 else -1)*sign*x*x) == 0,
                     "single G trace")
                need(red((b.T*state)[0]+4*x**3+6*x*x-3*x-4) == 0, "same return")
                traces.append((q*U).trace())
        need(red(traces[0]-traces[1]-sign*x*x) == 0, "last birth detail")
        words.append(np.array(W.tolist(), dtype=float))
    r = F(35, 1000)
    need(16*(r/4)/(1-r/4) < F(".142"), "IN35 one triple")
    for m, gap_bound in [(2, ".081"), (42, ".0045")]:
        u = r/(3*m+1)
        need((16*u+2*(8*u**3)**m)/(1-u) < F(gap_bound), "IN35")
    return words


def feedback():
    c = np.array([[.28, -.3, .31], [0., -.42, .11], [.35, .13, .4]])
    g = mul(c.T, c)
    r = len(c)
    identity = np.eye(r)
    anti = np.zeros([r]*r)
    for t in permutations(range(r)):
        rev = sum(t[i] > t[j] for i, j in combinations(range(r), 2))
        anti[t] = (-1)**rev/sqrt(factorial(r))
    anti = anti.ravel()
    z = .44
    answer = 0.
    for mask in product((0, 1), repeat=r):
        weight = z**sum(mask)*(1-z)**(r-sum(mask))
        accept = mul(kr(*[g if b else identity for b in mask]), anti)
        answer += weight*np.dot(anti, accept)
    direct = np.linalg.det((1-z)*identity+z*g)
    close(answer, direct, "IN22 nonscalar return")
    need(abs(direct-(1-z+z*np.trace(g)/r)**r) > 1e-4, "scalar replacement")
    # Include the scalar HP1 parameter as well as the nonscalar test.
    for r, z, success in ((r, z, direct), (4, 2.**-20, (1-.7*2.**-20)**4)):
        a = [132/425, 1-(1-z)**r]
        u = [.37, (1-success)/a[1]]
        for h in (1/beta, 1.):
            c = [h, 1]
            lam = [v*t/(1-t) for v, t in zip(c, a)]
            total = sum(lam)
            if r == 4:
                need(2*total < 1.2, "HP1 calibration")
            exact = h*log1p(-a[0]*u[0])-log(success)
            for m in (1, 3, 15, 100):
                q = .5
                for i in range(2):
                    for n in range(1, m+1):
                        geom = (1-a[i])*a[i]**(n-1)
                        q += (2*i-1)*lam[i]/total*geom*u[i]**n/n/2
                estimate = total*(2*q-1)
                error = sum(v*t**(m+1)/(1-t)/(m+1) for v, t in zip(c, a))
                need(0 <= q <= 1 and abs(estimate-exact) <= error+3e-14, "IN25")
            close(estimate, exact, "IN24 including common normalizer")
            close(h*log(425*29)+estimate-(h*log(425*17)+estimate),
                  h*log(29/17), "different paid layouts")


def scene():
    groups = np.repeat([0, 1, 2], [9, 11, 13])
    adjacency = np.array(groups[:, None] != groups[None, :], dtype=float)
    d = adjacency.sum(axis=1)+2.
    need(adjacency.sum() == 718 and set(d) == {22, 24, 26}, "G12 scene")
    return adjacency, d


def scene_walk():
    adjacency, d = scene()
    b = adjacency/np.sqrt(np.outer(d, d))
    phi = np.array([.37, 1.23, -2.83, 2.61])
    cos = np.cos(phi)
    delta = np.eye(33)-b-2*cos[:, None, None]*np.diag(1/d)
    exact = np.exp(-beta*np.linalg.eigvalsh(delta)).sum()/delta.shape[0]
    state = {0: np.eye(33)}
    spatial = adjacency/d[:, None]
    walk = 0.
    for n in range(21):
        term = sum(np.trace(w)*np.cos(k*phi).mean() for k, w in state.items())
        walk += exp(-beta)*beta**n/factorial(n)*term
        close(sum(state.values()).sum(axis=1), 1, "unconditional walk")
        nxt = {}
        for k, w in state.items():
            nxt[k] = nxt.get(k, 0)+mul(w, spatial)
            for j in (k-1, k+1):
                nxt[j] = nxt.get(j, 0)+w/d
        state = nxt
    close(walk, exact, "IN21 independent scene read")
    close(132/425*(1-walk/33)/2, 1-(359+2*exact)/425, "all 425D")


def clock(gates, births, prefix=()):
    # Stage j is the input of its operation. None denotes one real birth.
    v = np.array([sqrt(p), p])
    ops = list(prefix)+[None]*births+gates
    dims, shifts, passive = [], [], []
    d = 1
    for g in ops:
        dims.append(d)
        if g is None:
            embed = np.kron(np.eye(d), v[:, None])
            passive.append(embed)
            shifts.append(embed)
            d *= 2
        else:
            passive.append(np.eye(d))
            shifts.append(g)
    idx = np.cumsum([0]+dims)
    D = idx[-1]
    T = np.zeros((D, D))
    adj = np.eye(d)
    for j in reversed(range(len(ops))):
        a = slice(idx[j], idx[j+1])
        if j < len(ops)-1:
            T[idx[j+1]:idx[j+2], a] = shifts[j]
        gap = np.eye(dims[j])
        if j > 0:
            gap -= mul(passive[j-1], passive[j-1].T)
        T[a, -d:] = mul(mul(gap, adj), ops[-1])
        if j:
            adj = mul(passive[j-1].T, adj)
    close(mul(T.T, T), np.eye(D), "G4–6 growing clock")
    return T


def growing(words):
    # Independent literal stage assembly. Verify both full winds and the
    # result of a different prefix with the same recent births and suffix.
    g = np.array(native.G_LOCAL.tolist(), dtype=float)
    for W, sign, pairs in zip(words, (1, -1), ([(2, 0), (1, 2), (0, 1)],
                                               [(0, 2), (2, 1), (1, 0)])):
        cx = [np.array(permutation([pair]).tolist(), dtype=float) for pair in pairs]
        close(mul(cx[2], mul(cx[1], cx[0])), W, "time order")
        clocks = []
        for i in (0, 2):
            move = kr(*[g if j == i else np.eye(2) for j in range(3)])
            T = clock(cx+[move], 3)
            need(len(T) == 39, "IN30")
            for j in range(1, 4):
                close(np.trace(power(T, j)), 0, "no early winding")
            clocks.append(T)
        close(sum(t*np.trace(power(T, 4))/4 for T, t in zip(clocks, (1, -1))),
              sign*p, "IN33 from growing stages")
    # Vary one old G. Last birth directly precedes final action.
    tail = [kr(np.eye(2), g)]
    def moment(t, n):
        r = np.array([[np.cos(t), -np.sin(t)], [np.sin(t), np.cos(t)]])
        u = clock(tail, 1, prefix=(None, r))
        return np.trace(power(u, n))/len(u)
    for n in (1, 2):
        close(moment(.51, n), moment(-1.35, n), "IN39 short returns")
    need(abs(moment(.51, 1)) > .01 and abs(moment(.51, 3)-moment(-1.35, 3)) > .01,
         "nonzero common short term and real first long difference")
    chi = beta/22
    # Direct full heat differential, compare both clocks to their common short sum.
    adjacency, d = scene()
    def heat(t):
        r = np.array([[np.cos(t), -np.sin(t)], [np.sin(t), np.cos(t)]])
        u = clock(tail, 1, prefix=(None, r))
        spec = np.linalg.eigvalsh(u+u.T)
        b = adjacency/np.sqrt(np.outer(d, d))
        delta = np.eye(33)-b-spec[:, None, None]*np.diag(1/d)
        return log(359*len(u)+2*np.exp(-beta*np.linalg.eigvalsh(delta)).sum())/beta
    eps = 1e-4
    deriv = [(heat(t+eps)-heat(t-eps))/(2*eps) for t in (.51, -1.35)]
    t2 = 132*exp(chi)*chi**3/6
    u2 = 132*exp(chi)*chi**3/2
    E2 = (u2/359+132*chi*exp(chi)*t2/(359*(359-t2)))/beta
    need(1e-10 < abs(deriv[0]-deriv[1]) < 4*E2/9, "IN38–39 old variations")


def intervention(words):
    v = np.array([sqrt(p), p])
    g = np.array(native.G_LOCAL.tolist(), dtype=float)
    c = p-p*p
    tilted = 1-8*p**3
    gap = (c-tilted)*c**2/2
    need(gap > .03 and p*p > .38, "IN42/43 gaps")
    masks = ((np.arange(8)[:, None] >> np.arange(2, -1, -1)) & 1).astype(float)
    observed = []
    for W in words:
        # Read the mod-2 map from images of the three weight-one states.
        action = mul(W.T, masks)[[4, 2, 1]].T
        w = action.sum(axis=1)
        close(w, [2, 3, 2], "row weights")
        table = []
        for i in range(3):
            before = kr(*[mul(g, v) if i == j else v for j in range(3)])
            signs = mul((1-2*masks).T, mul(W, before)**2)
            expected = np.where(action[:, i], tilted*c**(w-1), c**w)
            close(signs, expected, "IN42 single intervention")
            table.append(signs)
        observed.append(table[0][0])
    need(abs(observed[0]-observed[1])/2 > .13, "first input and first address")

    gates = tuple([native.Gate("G", (i,)) for i in range(4)]
                  + [native.Gate("CX", w) for w in permutations(range(4), 2)]
                  + [native.Gate("SourceI", (0, 4, 5))])
    exec_spec = native.Execution(6, (), (), gates, native.G_CX_SOURCE_I, 0, (4, 5))
    # Keep every Spin column, compare effects on the whole protected input.
    mats = {g: np.array(native.gate_matrix(exec_spec, g).tolist(), dtype=float)
            for g in gates}
    for left, right in combinations(gates, 2):
        rotated = left.op == "G"
        target = left.wires[-1]
        source = None if rotated else left.wires[0]
        state = kr(*[v if i == source else [1, 0] for i in range(4)])
        input_map = kr(state[:, None], np.eye(4))
        for gate, rate in ((left, p*p), (right, 0)):
            output = mul(mats[gate], input_map)
            hits = output[((np.arange(64) >> (5-target)) & 1) == 1]
            close(mul(hits.T, hits), rate*np.eye(4), "IN43 protected effect")


if __name__ == "__main__":
    reader()
    envelope()
    a90()
    feedback()
    scene_walk()
    words = shortest()
    growing(words)
    intervention(words)
    print("Verified IN: common tests, history bound, full clock and shortest words")
    print("No identification with the compulsory physical price. GR_closed=false")
