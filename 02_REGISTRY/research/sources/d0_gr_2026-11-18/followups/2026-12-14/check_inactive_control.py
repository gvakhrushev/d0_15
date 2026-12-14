"""IR1–55. Addressed words, physical code and signed mass estimates.

Small explicit isometries check the reduction, not the physical identification
of the primary price with the return determinant.
"""
from collections import Counter
from fractions import Fraction as F
from itertools import product
from math import atan2, cos, exp, factorial, log, log1p, prod, sin, sqrt, tanh
from pathlib import Path

import numpy as np

from check_input_response import G, J, R0, Z0, a, close, need, p, prior, v

need(prior.blob(Path(__file__).with_name("check_input_response.py")) ==
     "a0cf1a1cc1887b8ce074cb3ad6f6df3427f947cc", "pinned IQ input")
native = prior.native
U, V = (a+p)/2, (a-p)/2
N = 35922
GN = np.linalg.matrix_power(G, N)
angle = atan2(GN[1, 0], GN[0, 0])
need(.00005894 < angle < .00005896, "SW5 positive residual")
u = 2*p*a
lam = p/(a+p)


def rot(t):
    return cos(t)*np.eye(2)+sin(t)*J


def word(s, j, other, report, n):
    # Fixed port 0, x=1, y=2, r=3, l=4, Spin 5:6, old 7.
    def cx(x, y):
        return native.Gate("CX", (x, y))

    def g(x):
        return native.Gate("G", (x,))

    src = native.Gate("SourceI", (0, 5, 6))
    swap = [cx(1, 0), cx(0, 1), cx(1, 0)]
    ia4 = swap + 2*[src]+(n//2)*[g(0)]+2*[src]+swap
    aa, bb = (cx(3, 1), cx(3, 2)) if report else (cx(4, 1), cx(3, 1))

    def wrap(bits, core):
        left = [z for b in bits for z in (aa, bb if b else aa)]
        right = [z for b in bits for z in (aa if b else bb, bb)]
        return left+core+right

    return tuple(wrap(s+(j,), (n//2)*[g(1)])+wrap(s+(other,), ia4))


def exercise():
    close(G, np.array(native.G_LOCAL.tolist(), float), "native G")
    li = np.array(native.L_I.tolist(), float)
    close(li@li, -np.eye(4), "source spin")
    close(GN, rot(angle), "rotation")
    for report, m, n in ((False, 0, N), (True, 0, N), (True, 3, 6)):
        base = Counter(word((0,)*m, 0, 0, report, n))
        tracks = {}
        bits = np.arange(128)
        for setting in product(range(2), repeat=m+2):
            s, j, k = setting[:-2], setting[-2], setting[-1]
            seq = word(s, j, k, report, n)
            spec = native.Execution(8, (), (7,), seq, native.G_CX_SOURCE_I,
                                    0, (5, 6))
            native.validate_execution(spec, max_qubits=8,
                                      max_expanded_stages=n+10+8*(m+1))
            need(len(seq) == n+10+8*(m+1) and Counter(seq) == base, "IR2–3,11,17")
            need(sum(z.op == "G" for z in seq) == n, "G count")
            mat = np.eye(128)
            unchanged = []
            h = 0
            while h < len(seq):
                gate = seq[h]
                z = gate.wires
                if gate.op == "G":
                    start = h
                    while h+1 < len(seq) and seq[h+1] == gate:
                        h += 1
                    w = h-start+1
                    b = 1 << z[0]
                    pairs = bits[(bits & b) == 0]
                    rows = np.stack([pairs, pairs+b])
                    mat[rows] = np.einsum("ij,jkl->ikl", np.linalg.matrix_power(G, w),
                                          mat[rows])
                    unchanged.append((gate, w))
                elif gate.op == "CX":
                    control, target = z
                    mat = mat[bits ^ (((bits >> control) & 1) << target)]
                    if control in (3, 4):
                        held = bits[((bits >> 3) & 1) ==
                                    (0 if report else ((bits >> 4) & 1))]
                        changed = held ^ (((held >> control) & 1) << target)
                        unchanged.append(tuple(changed))
                    else:
                        unchanged.append(gate)
                else:
                    rows = bits[bits < 32][1::2]+np.arange(4)[:, None]*32
                    mat[rows] = np.einsum("ij,jkl->ikl", li, mat[rows])
                    unchanged.append(gate)
                h += 1
            need(tracks.setdefault("trace", unchanged) == unchanged, "held paths")
            for l, r in product(range(2), repeat=2):
                mask = bits[(((bits >> 3) & 3) == (2*l+r)) & ((bits & 2) == 0)]
                power = n*(k-j)*(-1)**sum(s)*(r if report else l^r)
                rows = np.stack([mask, mask+2])
                target = np.einsum("ij,jkl->ikl", np.linalg.matrix_power(G, power),
                                   np.eye(128)[rows])
                close(mat[rows], target, "all columns including dirty y and Spin")
    print("IR2–3,11,17 stages", N+18, "all local columns and held transitions")


def switched():
    probs = np.array([[[.02, .09], [.19, .025]], [[.03, .135], [.25, .43]]])
    out = []
    for sign in (-1, 1):
        ans = 0.
        for l, r in product(range(2), repeat=2):
            xx = rot(sign*angle*(l^r))@v
            ans += (v[l]*v[r])**2 * (xx**2 @ probs[:, l, r])
        out.append(ans)
    gap = probs[1]-probs[0]
    cond = (gap[0, 1]+gap[1, 0])/2
    close(out[1]-out[0], 2*p**3*u*sin(2*angle)*cond, "IR8 conditional")
    need(abs(cond-v**2@gap@(v**2)) > .03, "wrong conditioning rejected")
    t = np.array([[.2, .11], [.11, .5]])
    e = 2*p**3
    b = 1-2*R0*.08
    h = (1-Z0)*np.eye(2)+Z0*p*b*b*t
    gain = 4*p*R0*b*np.trace(np.linalg.solve(h, t))
    dv = -4*p*R0*b*e*u*cond*t
    ref = np.linalg.eigvalsh(t)
    rows = -4*p*R0*b*ref*u*cond*e/(1-Z0+Z0*p*b*b*ref)
    close(-sum(rows), gain*e*u*cond, "IR9–10 eigenmodes")
    close(sum(rows), np.trace(np.linalg.solve(h, dv)), "old Gram")
    print("IR8–10 conditional gap", cond, "gain / z", gain)



def nps():
    # Explicit NPS2 from two controlled real rotations, sign and encoding.
    # Axes (SAM x, e, head, tail). Keep the unused and failure sectors.
    qs = np.array([.026, .147])
    bank = np.zeros((4, 4))
    for i, z in enumerate(qs):
        block = np.array([[sqrt(1-z), -sqrt(z)], [sqrt(z), sqrt(1-z)]])
        bank[2*i:2*i+2, 2*i:2*i+2] = block@G.T
    prepared = np.kron(v, v)
    out = (bank@prepared).reshape(2, 2)
    before = np.empty((2, 2, 2, 2))
    for x, e in product(range(2), repeat=2):
        before[x, e] = (-1)**e*out[x, e]*np.outer(v[::-1] if e else v, v)
    back = (bank.T@before.reshape(4, 4)).reshape((2,)*4)
    idle = np.outer(prepared, prepared).reshape((2,)*4)
    prob = v**2@qs
    dx = qs[1]-qs[0]
    b = 1-2*R0*prob
    old = np.array([[.7, -.31, .2], [.2, .16, .6]])
    tau = np.linalg.eigvalsh(old.T@old)
    mass = 1-Z0+Z0*p*b*b*tau
    gain = 4*p*R0*b*sum(tau/mass)   # units of z
    obs = p*p+p**3*prob

    def encode(y):
        z = np.empty_like(y)
        for r in (0, 1):
            z[:, :, r] = y[:, :, r]@(G.T if r == 0 else G)
        return z

    base = encode(back)
    tight = np.array([1-obs, obs, 0.])
    slopes = []
    for label, weight, coeff, sign in [
        ("head", lam, p, -1), ("tail", u*lam, 2*a*p*p, 1),
        ("ordinary", 1., a+p, 0)]:
        d = np.einsum("ij,jklm->iklm", -J, base)
        if label == "head":
            d[:, :, 0, :] = 0
        if label == "tail":
            d[:, :, :, 0] = 0
        slope = -sum(2*a*b*tau/mass)*np.vdot(idle, d)
        slopes.append(slope)
        close(slope, gain*u*dx*weight/2, "IR13,27 actual derivative")
        for t in (angle, .28):
            raw = []
            formula = []
            for sig in (1, -1):
                rz = rot(-sig*t)
                y = back.copy()
                if label == "tail":
                    y = encode(y)
                    y[:, :, :, 1] = np.einsum("ij,jkl->ikl", rz, y[:, :, :, 1])
                    close(y[:, :, 1, 0], base[:, :, 1, 0], "unchanged 10")
                else:
                    for r in ((1,) if label == "head" else (0, 1)):
                        y[:, :, r] = np.einsum("ij,jkl->ikl", rz, y[:, :, r])
                    y = encode(y)
                    if label == "head":
                        close(y[:, :, 0], base[:, :, 0], "unchanged 0")
                parts = [np.sum(y[:, :, 0]**2), np.sum(y[:, :, 1, 0]**2),
                         np.sum(y[:, :, 1, 1]**2)]
                close(parts, tight, "NPS2 printed law, all outputs")
                raw.append(np.vdot(idle, y)/a)
                if label == "ordinary":
                    formula.append(cos(t)*b-sig*R0*u*dx*sin(t))
                else:
                    formula.append(b+coeff*((cos(t)-1)*(U*(1-2*prob)+sign*V)
                                            -sig*U*u*dx*sin(t)))
            close(raw, formula, "IR14,27 finite compression")
            diff = [sum(log1p(Z0*p*z*(cold*cold-1)/(1-Z0+Z0*p*z))/Z0 for z in tau)
                    for cold in raw]
            need(diff[1]-diff[0] > 0, "exact sign of secant")
            if t == angle:
                close((diff[1]-diff[0])/(2*t), slope, "small angle", 1e-9)
    close(slopes[0]+slopes[1]/(2*p*p), slopes[2], "IR28,30 recombination")
    need(abs(slopes[0]/slopes[2]-obs) > .01, "frequencies are not the weights")
    print("IR12–16,26–30 head, tail, ordinary derivatives / z", *slopes)
    print("ratios to ordinary", lam, u*lam, "printed Pr(10)", obs)


def cancellation():
    # Keep a product profile whose signed conditional contrast vanishes.
    gap = np.array([[.01, -.02], [.02, .125]])
    close(gap[0, 1]+gap[1, 0], 0., "conditional zero")
    need(v**2@gap@(v**2) > .02, "nonzero ordinary input")
    # Full H.1 first derivative surrogate on all 42 directions. Using only
    # an affine table makes the conditional expectations available exactly.
    dx = np.linspace(-.001, .002, 42)
    pair = u*dx
    one, tail = lam*pair/2, u*lam*pair/2
    close(2*(one+tail/(2*p*p)), pair, "IR16,28 full vector")
    need(np.linalg.norm(pair) > .004, "zero rows alone would pass first comparison")
    close(np.linalg.norm(np.zeros(42)-pair/2), np.linalg.norm(pair)/2, "IR30")
    print("IR15,16,30 conditional zero and nonzero affine 42-vector")


def parity():
    # A signed coherent pair, with distinct interference terms. No log taken
    # before summing the vector in each sector.
    m = 6
    masks = list(product(range(2), repeat=m))
    pairs = [(b, c) for b in range(3) for c in range(b+1)]

    def f(b, l, s):
        return F(2+(s+1)*(l+b+1), 4+l+2*b)

    weights = []
    for l, (b, c) in enumerate(pairs):
        tab = [f(b, l, s)*f(c, l, s) for s in (0, 1)]
        weights.append([z/sum(tab) for z in tab[::-1]])
    zero = F(0)
    grid = []
    for s in masks:
        mu = prod(x[i] for x, i in zip(weights, s))
        val = [prod(f(b, l, i) for l, i in enumerate(s)) for b in range(3)]
        mass0 = (val[0]+val[2]-val[1])**2+val[1]**2
        mass1 = (val[1]+val[0])**2+val[2]**2
        zero += (-1)**sum(s)*mu*(mass1-mass0)
        grid.append((-1)**sum(s)*(mass1-mass0)/(mass1+mass0))
    need(zero == 0 and min(grid) < 0 < max(grid), "IR20–22 exact signed test")

    rho = F(1, 3)
    for m in (1, 3, 6):
        masks = list(product(range(2), repeat=m))
        for s in masks:
            mm = []
            for j in (0, 1):
                terms = [prod(1+rho*(-1)**(x+y) for x, y in zip(s, z))
                         for z in masks if sum(z) % 2 == j]
                mm.append(sum(terms)/len(terms))
                need(mm[-1] == 1+(-1)**(j+sum(s))*rho**m, "IR25")
            need(abs(mm[1]-mm[0])/sum(mm) == rho**m, "IR24 sharp")
            close(tanh(abs(log(mm[1]/mm[0]))/2), float(rho**m), "IR19")
    # Adjacent factors, maximum degree 2. Bound every single-bit log change.
    tab = {s: prod(2+int(i == j) for i, j in zip(s, s[1:])) *
           prod(3+i for i in s) for s in masks}
    max_log = max(abs(log(val/tab[s[:k]+(1-s[k],)+s[k+1:]]))
                  for s, val in tab.items() for k in range(m))
    contrast = abs(sum((-1)**sum(k)*y for k, y in tab.items()))/sum(tab.values())
    need(contrast <= tanh(max_log/2)**2, "IR24 interactions")
    print("IR17–25 signed products, sharp mixtures and interactions")


def full_price():
    # Test the log signal, first with a coherent varying path price, then
    # with a rate of delivery that depends on the sign.
    w = np.array([1., -.45+.27j])
    nodes, weights = np.polynomial.legendre.leggauss(32)
    ratios = []
    quadrature = []
    for rates in (np.array([.14, -.18]), np.array([-.12, .07])):
        def sample(x):
            return w*np.exp(rates*x)
        y = sample(1.)
        ratios.append(np.vdot(y, y).real)
        tot = 0.
        for x, b in zip(nodes, weights):
            y = sample((x+1)/2)
            tot += b*np.vdot(y, y*rates).real/np.vdot(y, y).real
        quadrature.append(tot)
    close(log(ratios[0]/ratios[1]), quadrature[0]-quadrature[1], "IR7")
    probs = [.60, .61]
    totals = np.array(ratios)/probs
    close(log(totals[0]/totals[1]), log(ratios[0]/ratios[1])-log(probs[0]/probs[1]),
          "IR4–5 unconditional masses")
    need(abs(log(probs[0]/probs[1])) <= 2*.005/.60, "IR6")
    beta = 2*p*p
    chi = beta/22
    for L in (3, 7, 22):
        tail = sum(chi**i/factorial(i) for i in range(L, 50))
        need(tail <= exp(chi)*chi**L/factorial(L), "IR31")
    print("IR4–7 coherent integral, variable delivery, heat bound IR31")



def bounds():
    from math import isqrt
    # Rational outward brackets for p, sqrt(p) and nine doublings.
    scale = 2**128
    floor = isqrt(5*scale*scale)
    pl, ph = (F(floor+i-scale, 2*scale) for i in (0, 1))
    al, ah = (F(isqrt(x.numerator*scale**2//x.denominator)+i, scale)
              for i, x in enumerate((pl, ph)))
    need(al**2 < pl < ph < ah**2, "p and a brackets")
    lo, hi = pl**2, ph**2
    for _ in range(9):
        vals = [4*x*(1-x) for x in (lo, hi)]
        top = F(1) if lo <= F(1, 2) <= hi else max(vals)
        lo = F(min(vals)*scale//1, scale)
        hi = -F((-top*scale)//1, scale)
    need(F(".93793") < lo < hi < F(".93794"), "literal kappa9")
    qmax = F(".1939")
    need(6*hi*ph**7+F(1, 20000) < qmax, "IR35")
    x, y, rad = F(".51387"), F(".34575"), F(".1362")
    need(al-(ah+ph)*qmax > x and pl-(ah+ph)*qmax > y and
         qmax*(ah+ph)/2 < rad, "IR35 band")
    r, s = F(".96"), F(".93")
    for h, z in ((x, r), (y, s)):
        need(h*h > z*z*(h*h+rad*rad), "relative norms")
    A, D = al*pl**3, 2*al*pl**2
    A1, D1 = ah*ph**3, 2*ah*ph**2
    need(A1 < F(".186") and pl > D1 > A1, "order of weights")
    lower = (A-D1+pl)*x-ph*(ah-pl)
    need(lower > F(".00044") and A*x-(ph-D)*ah > F(".08") and
         (A1-D)*x-pl*y < F("-.4"), "IR37")
    need((A-D1+pl)*(al-(ah+ph)*6*ph**7)-ph*(ah-pl) < 0 and
         (A1-D+ph)*(ah-(al+pl)*6*pl**7)-pl*(al-ph) < 0,
         "wrong visibility breaks the bound")
    need(min(A-D1+s*pl, A+r*D-ph, A, r*D+s*pl-A1) > F(".14"),
         "IR36 lower bound")
    need(D1/x+ph/y < 3 and (ah+ph)*3 < min(16*F(".28"), 45*F(".094")),
         "IR38–39")
    rlo, rhi = F(".672"), F(".787")
    need(y/(ah-(al+pl)*qmax) > rlo and ah < rhi, "IR42")
    need(x/ah*(al-ph*rhi/rlo) > F(".04") and
         x/ah*(A-D1+pl*rlo/rhi) > F(".07"), "IR43")
    need((al-ph)*x > F(".00044") and (D-A1)*x > F(".00044"), "IR43 gap")
    need(al*r-ph > F(".13") and ah/x+ph/y < F("3.32") and
         (ah+ph)*F("3.32") < 2*F(".13")*18, "IR45")
    need(F(".028")*(ah+ph) < F(".04") and
         ah**2/x+ph**2/y < F("2.31") < F(".13")*18, "IR51 uniform constants")
    print("IR35–45 outward rational bounds, |C| >", float(lower),
          "0.93793 < kappa9 < 0.93794")


def residue():
    # GF(4) with t^2=t+1. Values use the polynomial basis (1,t).
    def mul(r, s):
        z = r*(s & 1) ^ ((r << 1) if s & 2 else 0)
        return z ^ (7 if z & 4 else 0)

    aa, pp = 2, mul(2, 2)
    need(mul(pp, pp) ^ pp == 1, "root equation")
    for n in (2, 4, 16, 512):
        for r, s in product(range(4), repeat=2):
            x, y = r, s
            for _ in range(n):
                x, y = mul(aa, x)^mul(pp, y), mul(pp, x)^mul(aa, y)
            need((r, s) == (x, y), "even powers reduce to identity")
    need(mul(pp, mul(pp, pp)) == 1 and mul(aa, aa)^mul(pp, pp) == 1, "IR33")
    print("IR33 even multiplexer and nonzero compression in GF(4)")


def completions():
    rng = np.random.default_rng(410334)
    xs = np.kron(v, np.kron(v, v))
    addr = np.array(list(product(range(2), repeat=3)))
    A, D, E = a*p**3, 2*a*p*p, p
    for qs in (np.full(8, .193899), np.linspace(0, .193899, 8),
               rng.uniform(.01, .19, 8)):
        mu = xs**2@qs
        var = xs**2@((qs-mu)**2)
        fs = np.array([a, p])[:, None]-(a+p)*qs
        ys = fs*xs
        m = fs@xs**2
        norms = np.linalg.norm(ys, axis=1)
        close(norms**2, m*m+(a+p)**2*var, "IR34 norms")
        z = rng.normal(size=len(xs))
        z -= (xs@z)*xs
        z /= np.linalg.norm(z)
        dq = rng.normal(size=len(xs))
        for free, i, j in product((False, True), (-1, 1), (-1, 1)):
            u0, u1 = i*ys[0]/norms[0], j*ys[1]/norms[1]
            uc = ys[0]/norms[0] if free else xs
            cold = A*(uc@ys[0])+D*(u0@ys[0])+E*(u1@ys[1])
            B = np.array([(A if free else 0)+i*D, j*E])
            offset = 0 if free else A
            L = offset+B@(m/norms)
            M = sum(B/norms)
            Lf = 2*L-offset
            close(cold, offset*m[0]+B@norms, "IR34,41 compression")
            need(abs(cold) > .00044 and cold*L > 0 and cold*Lf > 0, "stationary signs")
            for f, du in ((fs[0], u0), (fs[1], u1)):
                y = f*xs
                close(y-(y@du)*du, np.zeros_like(xs), "sphere equations")
            df = A*(uc@(fs[0]*z))+D*(u0@(fs[0]*z))+E*(u1@(fs[1]*z))
            db = -(a+p)*(A*uc+D*u0+E*u1)@(dq*xs)
            close(-db/((a+p)*L), xs**2@dq-(a+p)*M/L*(xs**2@((qs-mu)*dq)),
                  "IR38,45 bank")
            close(-2*df/((a+p)*Lf), 2*(xs*z)@(qs-(a+p)*M/Lf*(qs-mu)**2),
                  "IR39,45 actual preparation")
            if free:
                W = (B/norms)@fs
                need(min(abs(W)) > .04 and min(cold*W) > 0, "IR43 sign on each address")
                close(db, -(a+p)*(xs**2@(W*dq)), "IR44")
                close(Lf, 2*L, "same gains")
                val = -((B/norms)@(fs**2))/(2*(a+p)*L)
                close(-df/((a+p)*L), 2*val@(xs*z), "IR49–50")
                need(min(W/L) > .028 and max(W/L) < 18, "IR51 monotonicity")
                def gradient(h):
                    return 2*xs*(h-xs**2@h)
                def norm(h):
                    return np.linalg.norm(gradient(h))
                close(norm(qs), 2*sqrt(var), "IR52")
                need(.028*norm(qs) <= norm(val)+1.e-14 and
                     norm(val) <= 18*norm(qs)+1.e-14, "IR52 two directions")
                need(norm(val-qs) <= 18*np.ptp(qs)*norm(qs)+1.e-14, "IR53")
                y = u1+1.e-5*z
                y /= np.linalg.norm(y)
                kappa = np.linalg.norm(ys[1]-(y@ys[1])*y)/norms[1]
                need(abs(E*(y-u1)@ys[1]) <= (a+p)*sqrt(2)*kappa+1.e-14 and
                     abs(E*(y-u1)@(fs[1]*z)) <= (a+p)*sqrt(2)*kappa+1.e-14,
                     "IR46–48 tangent lift")
    for j in range(3):
        z = np.kron(np.kron(J@v if j == 0 else v, J@v if j == 1 else v),
                    J@v if j == 2 else v)
        close(2*(xs*z)@(addr-p*p), u*np.eye(3)[j], "IR40 simultaneous lift")
    # A pure two-coordinate interaction is invisible to each single
    # rotation at the product centre. The full tangent sphere detects it.
    x = np.kron(v, v)
    f = np.kron(np.array([-p*p, p]), np.array([-p*p, p]))
    qs = .13+.03*f
    close([2*(x*z)@qs for z in (np.kron(J@v, v), np.kron(v, J@v))],
          [0., 0.], "IR52 accidental zero on the field slice")
    need(np.linalg.norm(2*(qs-x**2@qs)*x) > .01, "IR52 extra preparation equation")
    close(qs[0]+qs[3]-qs[1]-qs[2], .03, "IG4 mixed difference")
    print("IR32–55 sphere signs, nonuniform and constant banks, independent lifts")


if __name__ == "__main__":
    exercise()
    switched()
    nps()
    cancellation()
    parity()
    full_price()
    bounds()
    residue()
    completions()
    print("No physical price or GR closure inferred.")
