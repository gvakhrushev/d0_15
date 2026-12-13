"""Small independent checks for §7ia. Run with python3 -B or python3 -OB.

The analytical proofs, the full H.1 writer and physical assumptions are
separate. No field equations or acceptance decisions are inputs here.
"""
import math
import sys
from collections import defaultdict
from itertools import product
from pathlib import Path

import sympy as sp

sys.path.insert(0, str(Path(__file__).resolve().parents[3] /
                       "d0_native_execution_domain_2026-10-24"))
import native_execution as ne  # noqa: E402


def need(statement, label):
    if not statement:
        raise ArithmeticError(label)


def close(x, y, label):
    need(math.isclose(x, y, rel_tol=2e-11, abs_tol=2e-12), label)


def strings(n):
    return product((0, 1), repeat=n)


def paths():
    # Name bits 0,1. A small nonconstant Gray block, event 2, head 3,
    # tail 4. Use the actual routed reverse, also for a non-port target.
    g = lambda i: ne.Gate("G", (i,))
    cx = lambda i, j: ne.Gate("CX", (i, j))
    si = ne.Gate("SourceI", (3, 5, 6))
    fw = (g(2), g(2), cx(0, 2), g(2), g(2), cx(1, 2), cx(0, 2), cx(1, 2))
    word = lambda gates: ne.Execution(
        7, (0, 1, 2, 3, 4), (), gates, ne.G_CX_SOURCE_I, 3, (5, 6), (3, 4))
    limits = dict(max_qubits=7, max_expanded_stages=100)
    back = ne.inverse_word(word(fw), **limits)
    swap = (cx(2, 3), cx(3, 2), cx(2, 3))
    gates = fw + (cx(2, 3),) + swap + (si, si) + swap + back + (
        cx(3, 4), g(4), cx(3, 4))
    ne.validate_execution(word(gates), **limits)
    need(ne.L_I**2 == -sp.eye(4), "opaque Spin")
    a, p = ne.A, ne.P
    need(ne.G_LOCAL == sp.Matrix([[a, -p], [p, a]]), "actual G")
    need(ne.SOURCE_I_LOCAL == sp.diag(sp.eye(4), ne.L_I), "actual SourceI")
    n = 3 + sum(t.op == "G" for t in gates)
    # Work in Q(a), a^4 + a^2 - 1 = 0. Track L_i exponents modulo 4.
    field = ne.GOLDEN_FIELD
    powers = [field.from_sympy(a)**k for k in range(2*n + 1)]
    data = defaultdict(lambda: defaultdict(lambda: field.zero))
    diagonal = defaultdict(lambda: field.zero)
    for bits in strings(n):
        row, phases = None, []
        for w in strings(2):
            x, k, phase = list(w+bits[:3]), 3, 0
            for t in gates:
                j = t.wires[0]
                if t.op == "G":
                    phase += 2*x[j]*bits[k]
                    x[j] ^= bits[k]
                    k += 1
                elif t.op == "CX":
                    x[t.wires[1]] ^= x[j]
                else:
                    need(t == si, "unexpanded operation")
                    phase += x[j]
            need(tuple(x[:2]) == w and k == n, "name and inventory")
            if row is None:
                row = tuple(x[2:])
            need(tuple(x[2:]) == row and phase % 2 == 0, "IA2 address and Spin")
            phases.append((phase//2) % 2)
        need(sum(phases) % 2 == 0, "IA2 affine sign")
        mask = (phases[2] ^ phases[0], phases[1] ^ phases[0])
        amp = (-1)**phases[0]*powers[n+sum(bits)]
        data[row][mask] += amp
        diagonal[row] += amp*amp
    need(sum(diagonal.values(), field.zero) == field.one, "path norm")
    need(any(row[1:] == (1, 1) and diag != field.zero
             for row, diag in diagonal.items()), "hidden dark paths")
    coeff = defaultdict(lambda: field.zero)
    for row, vals in data.items():
        if row[1:] == (1, 0):
            for x, v in vals.items():
                for y, u in vals.items():
                    coeff[tuple(i ^ j for i, j in zip(x, y))] += u*v
    def sign(w, m):
        return (-1)**sum(i*j for i, j in zip(w, m))
    def mass(w, head, tail):
        return sum((sum((sign(w, m)*v for m, v in vals.items()), field.zero)**2
                    for row, vals in data.items() if row[1:] == (head, tail)), field.zero)
    for w in strings(2):
        col = ne.G_LOCAL**(5-4*w[0]) * sp.Matrix([1, 0])
        q = field.from_sympy(p**2 + p**3 * col[1]**2)
        need(mass(w, 1, 1) == field.zero, "dark after interference")
        need(mass(w, 1, 0) == q, "NPS2 original formula")
        need(sum((sign(w, m)*v for m, v in coeff.items()), field.zero) == q,
             "IA3 complete pairs")
        # Verify the actual reverse on each projected output, retaining
        # every work coordinate and sign. Treat the name as a supplied column.
        psi = {row: sum((sign(w, m)*v for m, v in vals.items()), field.zero)
               for row, vals in data.items()}
        reverse = ne.inverse_word(word(gates), max_qubits=7, max_expanded_stages=500)
        inverse_birth = ne.inverse_word(word((g(2), g(3), g(4))),
                                        max_qubits=7, max_expanded_stages=500)
        for head in (None, 0, 1):
            vec = {(w+row, 0): v for row, v in psi.items()
                   if head is None or row[1] == head}
            m0 = field.one if head is None else (q if head else field.one-q)
            for gate in reverse+inverse_birth:
                out = defaultdict(lambda: field.zero)
                j = gate.wires[0]
                for (x, phase), v in vec.items():
                    if gate.op == "G":
                        out[x, phase] += powers[1]*v
                        y = list(x)
                        y[j] ^= 1
                        out[tuple(y), phase] += (-1)**x[j]*powers[2]*v
                    elif gate.op == "CX":
                        y = list(x)
                        y[gate.wires[1]] ^= x[j]
                        out[tuple(y), phase] += v
                    else:
                        need(gate == si, "reverse SourceI")
                        out[x, (phase+x[j]) % 4] += v
                vec = {key: v for key, v in out.items() if v}
            amps = defaultdict(lambda: field.zero)
            for (x, phase), v in vec.items():
                need(phase % 2 == 0 and x[:2] == w, "IA89 returned Spin and name")
                amps[x[2:]] += (-1)**(phase//2)*v
            need(amps[0, 0, 0] == m0, "IA89 acceptance on original column")
            bad = sum((v*v for row, v in amps.items() if any(row)), field.zero)
            need(bad == m0*(field.one-m0), "IA89 support loss")
            if head is not None:
                need(bad != field.zero, "IA89 nonzero one-wire witness")
    print("IA89 exact reverse: coherent input and both projections on every name")
    diff = mass((0, 1), 1, 0) - mass((1, 0), 1, 0)
    cross = sum((2*sign((0, 1), m)*v for m, v in coeff.items()
                 if m[0] != m[1]), field.zero)
    need(diff == cross and cross != field.zero, "IA4 nonzero")
    need(sp.Poly(sp.Symbol("x")**3 - 2, sp.Symbol("x")).is_irreducible,
         "IA10 degree")
    print("IA2–5 exact:", 2**n, "paths per name, four names, dark 11 and nonzero contrast")


p0 = (math.sqrt(5)-1)/2
ell = -math.log(p0)


def entropy(probs):
    return -sum(u*math.log(u) for u in probs if u)/ell


def binary(q):
    return entropy((1-q, q))


def calibration():
    b, r = p0**.25, 1.04
    w = (r**-2-b*b)/(1-b*b)
    need(0 < w < 1, "IA7 mixture")
    close(w*r*r+(1-w)*(b*r)**2, 1, "IA7 norm")
    close(1-r*(w+(1-w)*b), (r-1)*(1-b*r)/((1+b)*r), "IA7 sharp")
    law = (.13, .22, .65)
    shifted = (law[2], law[0], law[1])
    price = [3-.6*math.log(x)/ell for x in law]
    delta = sum((y-x)*s for x, y, s in zip(law, shifted, price))
    kl = lambda u, v: sum(x*math.log(x/y)/ell for x, y in zip(u, v))
    close(delta, .6*kl(shifted, law), "IA12 KL direction")
    need(abs(delta-.6*kl(law, shifted)) > .01, "asymmetric control")
    # A tied pair with a central difference of zero across the switch.
    t = 1e-5
    for u, v in [(1., 1.), (.4, .6), (.37, .92), (.400001, .6)]:
        value = lambda q: -math.log(max(u*(1-q), v*q))/ell
        drop = max(0, *[(value(.4)-value(.4+s*t))/t for s in [-1, 1]])
        need(1/(p0*ell) <= drop <= 1/(p0**2*ell), "IA16 across switch")
    q = .4
    lam = 1 - math.log((1-q)/q)/ell
    need(0 < lam < 1, "false stationary tariff")
    close(1-lam-math.log((1-q)/q)/ell, 0, "IA31 cancellation")


def chronology():
    # Repeated q, nearly coincident q, and a separate parameter.
    qs = (.395, .395, .39501, .428)
    prior = (.13, .22, .22, .43)
    n = 9
    def logprob(k, length, q):
        return k*math.log(q)+(length-k)*math.log1p(-q)
    def posterior(k, length):
        v = [m*math.exp(logprob(k, length, q)) for m, q in zip(prior, qs)]
        return [x/sum(v) for x in v]
    for i, q in enumerate(qs):
        info = tail = divergence = relative = tvsum = mart = 0.
        for row in strings(n):
            mass = math.exp(logprob(sum(row), n, q))
            for k, result in enumerate(row):
                lam = posterior(sum(row[:k]), k)
                pred = sum(f*x for f, x in zip(lam, qs))
                # One admissible, deliberately asymmetric assignment of gain.
                charge = binary(pred)/pred if result else 0.
                info += mass*charge
                mart += mass*(charge + math.log(pred if result else 1-pred)/ell)
                tvsum += mass*abs(q-pred)
                divergence += mass*(q*math.log(q/pred)
                                    +(1-q)*math.log((1-q)/(1-pred)))
            post = posterior(sum(row), n)
            relative += mass*math.log(post[i]/prior[i])
            tail += mass*entropy(post)
            for j, x in enumerate(post):
                if x > post[i]:
                    continue
                # Suffix prices at exact saturation with zero early charge.
                costs = [-.5*math.log(z)/ell+entropy(post) for z in post]
                low = .5*math.log(post[i]/x)/ell - entropy(post)/post[i]
                need(costs[j]-costs[i] >= low-1e-12, "IA19")
        ki = -math.log(prior[i])
        close(divergence, relative, "IA21 chain")
        need(divergence < ki, "IA21 cap")
        close(info-n*binary(q), mart+relative/ell, "IA22 bias")
        d = math.log(2)/ell/(p0*p0)-2*math.log(p0)/ell
        need(abs(info-n*binary(q)) <= ki/ell+d*math.sqrt(n*ki/2), "IA22")
        need(tail*prior[i] <= math.log(len(qs))/ell, "IA23")
        tv_bound = 0.
        for j, r in enumerate(qs):
            if q == r:
                continue
            # Avoid cancellation in 1-A.
            loss = ((math.sqrt(q)-math.sqrt(r))**2+
                    (math.sqrt(1-q)-math.sqrt(1-r))**2)/2
            tv_bound += .5*math.sqrt(prior[j]/prior[i])*abs(q-r)/loss
        need(tvsum <= tv_bound and tvsum <= math.sqrt(n*ki/2), "IA25")
    print("IA7, IA12, IA16, IA19, IA21–25: sharp bound, KL, cusp and all chronological leaves")


def controller():
    for d in range(1, 6):
        n = 2**d
        keys = list(product(range(n), range(n), (0, 1)))
        def bit(x, y, s):
            return s ^ (bin(x & y).count("1") % 2)
        mat = sp.Matrix(n, 2*n, lambda x, j: (-1)**bit(int(x), int(j)//2, int(j)%2))
        need(mat*mat.T == 2*n*sp.eye(n), "IA30 character matrix")
        for q in (.39, .43):
            probs = [(q if bit(*k) else 1-q)/n**2 for k in keys]
            close(sum(probs), 1, "IA29 mass")
            close(entropy(probs), 2*d*math.log(2)/ell+binary(q), "IA29 entropy")
            close(sum(z*s for (_, _, s), z in zip(keys, probs)), .5+(q-.5)/n, "printing")
            # Transmit the low c bits of x, then allow optimal use of y,s.
            for c in range(d+1):
                disc = sum(abs(sum(int(mat[x, y]) for x in range(t, n, 2**c)))
                           for t in range(2**c) for y in range(2*n))/n**2
                need(disc <= 2*math.sqrt(2**c/n)+1e-12, "IA30 protocol bound")
                if c == d:
                    close(disc, 2, "full archive exposes exact sign")
    q0, q1 = sp.symbols("q0 q1")
    avg = sum((2+i+j+7*i*j)*(q0 if i else 1-q0)*(q1 if j else 1-q1)
              for i, j in strings(2))
    need(sp.expand(avg.diff(q0)-1-7*q1) == 0, "IA31 correlated charge")
    need(sp.expand(avg.diff(q1)-1-7*q0) == 0, "IA31 other occurrence")
    # Distinct independent internal rows and on-diagonal common right lift.
    eye = sp.eye(42)
    extra = sp.ones(42, 1)
    maps = (eye.row_join(extra), eye.row_join(-3*extra))
    lift = eye.col_join(sp.zeros(1, 42))
    price = (sp.Rational(2, 9), sp.Rational(1, 17))
    gain = (sp.Rational(1, 31), sp.Rational(1, 47))
    weights = [b*g for b, g in zip(price, gain)]
    avg_map = (weights[0]*maps[0]+weights[1]*maps[1])/sum(weights)
    need(avg_map*lift == eye and avg_map[:, -1] != sp.zeros(42, 1),
         "IA33 lift and retained internal component")
    print("IA28–33: controller memory through five bits, full disclosure, independent slots")


def encoder():
    from itertools import permutations
    from fractions import Fraction
    a, p = ne.A, ne.P
    g = ne.G_LOCAL
    x = sp.Matrix([[0, 1], [1, 0]])
    z = sp.diag(1, -1)
    eye = sp.eye(2)
    zero = sp.zeros(2)
    p0, p1 = sp.diag(1, 1, 0, 0), sp.diag(0, 0, 1, 1)
    cx = sp.diag(eye, x)
    v = sp.Matrix([a, p])
    equal = lambda m, n: all(sp.simplify(t) == 0 for t in m-n)
    need(equal(g*x*v, sp.Matrix([0, 1])), "IA35")
    need(equal(g*v, sp.Matrix([p**3, 2*a*p])), "retained tail")
    need(equal(p0*cx, p0), "IA36 zero")
    for t in (sp.diag(1, 0), sp.diag(0, 1)):
        test = sp.diag(t, t)
        need(equal(test*cx*p1, p1*test*cx), "IA36 exact channel")
    need(equal(g**2*z*g*z, g) and equal(z*g*z, g.T), "opposite preparation")
    # Minimum assignment of arbitrary slots, with cross-coupled availability.
    fees = ((5, 2, 8, 2), (3, 2, 1, 7), (2, 9, 4, 7), (8, 1, 1, 3))
    value = {}
    for row in strings(4):
        active = [j for j, r in enumerate(row) if r]
        value[row] = min(sum(fees[j][k] for j, k in zip(active, pos))
                         for pos in permutations(range(4), len(active)))
    qs = [Fraction(i, 100) for i in (39, 40, 41, 42)]
    w = lambda row: math.prod(q if b else 1-q for q, b in zip(qs, row))
    mu = sum(w(row)*value[row] for row in strings(4))
    var = sum(w(row)*(value[row]-mu)**2 for row in strings(4))
    bound = Fraction(0)
    for j, q in enumerate(qs):
        h = Fraction(0)
        for row in strings(4):
            if row[j]:
                other = row[:j]+(0,)+row[j+1:]
                diff = value[row]-value[other]
                need(diff >= 1, "IA37 delete slot")
                h += w(row)*diff/q
        cov = sum(w(row)*(row[j]-q)*value[row] for row in strings(4))
        need(cov == q*(1-q)*h, "IA38 covariance")
        bound += q*(1-q)*h*h
    need(bound <= var, "IA38 projection")
    target = sp.diag(g, g.T)
    need(equal(cx*sp.diag(g, g)*cx, target), "IA40")
    need(equal(target, a*sp.eye(4)+p*sp.kronecker_product(z, x*z)), "IA41")
    # Native primitive search with a real port and Spin. Work with one
    # exact column block per head and optional common sign, exhaust <=3.
    ops = (ne.Gate("G", (0,)), ne.Gate("G", (1,)), ne.Gate("CX", (0, 1)),
           ne.Gate("CX", (1, 0)), ne.Gate("SourceI", (1, 2, 3)))
    exec0 = ne.Execution(4, (1,), (), ops, ne.G_CX_SOURCE_I, 1, (2, 3))
    from sympy.polys.matrices import DomainMatrix
    exact = lambda mat: DomainMatrix.from_Matrix(sp.Matrix(mat)).convert_to(ne.GOLDEN_FIELD)
    matrices = [exact(ne.gate_matrix(exec0, op)) for op in ops]
    start = exact(sp.kronecker_product(eye, v, sp.Matrix([1, 0, 0, 0])))
    wanted = exact(sp.kronecker_product(target, sp.eye(4)))*start
    outcomes = {w: (wanted*exact(sp.diag(*w))).to_sparse().to_dok()
                for w in product((-1, 1), repeat=2)}
    hits = []
    for length in range(4):
        for indices in product(range(len(ops)), repeat=length):
            prod = start
            for index in indices:
                prod = matrices[index]*prod
            if prod.to_sparse().to_dok() in outcomes.values():
                hits.append(indices)
    need(hits == [(2, 1, 2)], "IA42 minimal native words")
    # GF(4) uses basis 1,a, encoded 1,2. Addition is XOR.
    def mul(u, v):
        if not u or not v:
            return 0
        return 1+((u-1)+(v-1)) % 3
    need(mul(2, 2) == 3 and mul(3, 3) == 2 and mul(2, 3) == 1, "IA43")
    need((mul(2, 2) ^ mul(3, 3), mul(2, 3) ^ mul(3, 2)) == (1, 0), "tail reduction")
    # Enumerate oriented simple cycles, including chronological ordering.
    for count in range(3, 7):
        for order in permutations(range(count)):
            for dirs in strings(count):
                edges = [(j, (j+1) % count)[::(-1 if dirs[j] else 1)] for j in order]
                if not any(i == 0 for i, j in edges):
                    continue
                bits = [1]+[0]*(count-1)
                for i, j in edges:
                    bits[j] ^= bits[i]
                need(bits != [1]+[0]*(count-1), "IA45 simple cycle")
    qhat = sp.Symbol("Q", real=True)
    q = p**2+p**3*qhat
    need(sp.simplify(sp.expand(q*(1-q)-p**3-p**6*qhat*(1-qhat))) == 0, "IA46 det")
    # Exact tensor Gram inequality on a nonorthogonal pair of bank systems.
    def gram(y):
        t = p**2+p**3*y
        return sp.Matrix([[1-t, a*p], [a*p, t]])
    b, c = gram(sp.Rational(1, 10)), gram(sp.Rational(1, 25))
    error = sp.Matrix([1, -2, 1, 0])
    lhs = (error.T*sp.kronecker_product(b, c)*error)[0]
    need(sp.simplify(lhs-b.det()*c.det()*error.dot(error)) > 0, "IA47")
    t = sp.Symbol("t")
    need(sp.minpoly(a, t) == t**4+t**2-1, "IA48 degree")
    print("IA35–48 exact controls: registered maps, deletion, single pair, cycles 3–6, Gram")


def joint_action():
    # The entire conditional entropy on one outcome in turn.
    for u in [1e-120, 1e-30, .01, .399, .5, .91, 1-1e-12]:
        law = [u, 1-u]
        for charged in (0, 1):
            xs = [(entropy(law)*ell/w if j == charged else 0)+math.log(w)
                  for j, w in enumerate(law)]
            close(sum(w*x for w, x in zip(law, xs)), 0, "IA49")
            need(max(xs) <= 1+1e-9, "IA49 upper")
            for theta in (-.5, -.1, .1, .5):
                mgf = sum(w*math.exp(theta*x) for w, x in zip(law, xs))
                need(math.log(mgf) <= 3*theta**2+1e-12, "IA49 exponent")

    def mass(row, qs):
        return math.prod(q if x else 1-q for x, q in zip(row, qs))

    def cost(row):
        return n+sum(row)+lam*(row[0]*row[1]+row[2]*row[3])

    def mean(qs):
        return sum(cost(r)*mass(r, qs) for r in rows)-sum(map(binary, qs))

    q, lam, n = .409, .7, 4
    b = 1+lam*q-math.log((1-q)/q)/ell
    rows = list(strings(n))
    for r in rows:
        noise = [lam*(r[j ^ 1]-q)/(n*b) for j in range(n)]
        need(sum(map(abs, noise)) >= lam*q/b-1e-12, "IA55 independent")
        close(sum(noise), lam*(sum(r)/n-q)/b, "IA55 diagonal")
    plus, minus = (q+.01, q, q, q), (q-.01, q, q, q)
    loss, tv = 0., 0.
    for x, y in product(rows, repeat=2):
        m, mt = mass(x, plus)*mass(y, minus), mass(x, minus)*mass(y, plus)
        tv += abs(m-mt)/2
        loss += m*min(abs((cost(x)-cost(y))/(.02*n*b)-1/n), 2/n)
    close(tv, .02, "IA56 swap")
    need(loss >= (1-tv)/n-1e-12, "IA56 truncated error")

    step = [.005, .009, .011, .007]
    slope = [1+lam*q-(binary(q+h)-binary(q-h))/(2*h) for h in step]
    beta, pi, total = 2*p0**2, p0**3, 0.
    for address in strings(n):
        inc = [h*(1-2*x) for x, h in zip(address, step)]
        plus, minus = [[q+s*d for d in inc] for s in (1, -1)]
        close((mean(plus)-mean(minus))/2, sum(a*d for a, d in zip(slope, inc)),
              "IA57 pairs")
        cubic = (math.prod(plus[:3])-math.prod(minus[:3]))/2
        close(cubic-q*q*sum(inc[:3]), math.prod(inc[:3]), "IA57 triple")
        joint, by_side = {}, {}
        for side in strings(2):
            for j in range(n):
                parity = address[j] ^ side[0]
                for y in (0, 1):
                    need(((y ^ address[j]) ^ side[0]) == y ^ parity, "IA59 CX")
                close((q-step[j] if parity else q+step[j]),
                      (minus if side[0] else plus)[j], "IA59 parity")
            qs = minus if side[0] else plus
            for row in rows:
                prob = mass(row, qs)
                joint[row+side] = prob*mass(side, [p0*p0]*2)
                by_side[side, row] = prob
        close(sum(joint.values()), 1, "IA59 sum")
        total += mass(address, [p0*p0]*n)*sum(joint.values())
        for side in ((0, 1), (1, 0)):
            close(sum(joint[r+side] for r in rows), pi, "IA59 side")
            true = [by_side[side, r] for r in rows]
            # Coefficients inside the operator bounds, not a heat simulator.
            k = [math.exp(-beta*((sum(r)+sum(address)) % 3)) for r in rows]
            weighted = [w*u for w, u in zip(k, true)]
            tilt = [v/sum(weighted) for v in weighted]
            d = sum(v*math.log(v/u) for v, u in zip(tilt, true))
            need(-1e-12 <= d <= 2*beta, "IA53")
            prices = []
            for row, prob in zip(rows, true):
                gains = mart = 0.
                key = row+side
                for j, result in enumerate(key):
                    pair = [sum(m for x, m in joint.items()
                                if x[:j+1] == key[:j]+(s,)) for s in (0, 1)]
                    law = [a/sum(pair) for a in pair]
                    u = law[result]
                    gain = entropy(law)/u if result else 0
                    gains += gain
                    mart += ell*gain+math.log(u)
                price = cost(row)-gains
                close(price, cost(row)+math.log(pi*prob)/ell-mart/ell, "IA51, IA59")
                prices.append(price)
            near = [j for j, s in enumerate(prices) if s <= min(prices)+.1]
            prob = sum(tilt[j] for j in near)
            dnear = sum(tilt[j]/prob*math.log(tilt[j]/prob/true[j]) for j in near)
            need(dnear <= 2*beta-math.log(prob)+1e-12, "IA61–62")
    close(total, 1, "IA59 all addresses retained")
    print("IA49–62 controls: GAIN, independent norm, sign cube, "
          "1024 joint probabilities, thermal bound and near minima")


def rare_history():
    # Conditional GAIN with nonconstant h, all cylinder doublings.
    p = 2/(1+math.sqrt(5))
    ell = -math.log(p)
    log = lambda x: math.log(x)/ell
    bound = lambda x: (1+x)*math.log1p(1/x)/ell
    m = 4
    words, names = list(strings(m)), list(strings(2))
    mass = {}
    for i in names:
        probs = [p**(1+((j+i[0]+i[1]) % 2)) for j in range(m)]
        for r in words:
            mass[i, r] = p**(2+sum(i))*math.prod(
                q if b else 1-q for q, b in zip(probs, r))
    close(sum(mass.values()), 1, "IA64 normalization")
    h = {x: (x[1][-1]-.5)/2 for x in mass}
    mean = sum(h[x]*mass[x] for x in h)
    h = {x: val-mean for x, val in h.items()}
    close(sum(h[x]*mass[x] for x in h), 0, "IA64 nonconstant defect")

    def gain(group):
        a = sum(mass[x] for x in group)
        return -log(a)+sum(mass[x]*h[x] for x in group)/a

    for y in mass:
        i, r = y
        group = {y}
        for d in (1, 2, 4, None):
            bigger = (set(mass) if d is None else
                      {(i, s) for s in words if s[:m-d] == r[:m-d]})
            a = sum(mass[x] for x in group)
            avg = sum(mass[x]*h[x] for x in group)/a
            for x in bigger-group:
                b = mass[x]
                need(a/b >= (p if d == 1 else 1)-1e-12, "IA67 ratio")
                increment = gain(group)-gain(group | {x})
                need(increment >= -1e-12, "IA66 nonnegative")
                close(increment, b/(a+b)*(bound(a/b)-h[x]+avg), "IA66")
                close(a*increment+b*(gain({x})-gain(group | {x})),
                      -a*log(a/(a+b))-b*log(b/(a+b)), "conditional GAIN")
            group = bigger
        need(max(h.values())-h[y] <= bound(p)+3*bound(1), "IA67")
    need(64*abs(log(p)) > bound(p)+7*bound(1), "IA67 entropy counterexample")
    for alpha in (0, .37, 1):
        for u in (.5, .01, 1.e-30, 1.e-100):
            sr, sc = -log(u), -math.log1p(-u)/ell
            entropy = u*sr+(1-u)*sc
            jr, jc = [alpha*s+(1-alpha)*entropy for s in (sr, sc)]
            close((1-u)*jc+u*jr, entropy, "IA75")
            need(abs((1-u)*jc-(1-alpha)*entropy) <= 3*u, "IA76")
            need(max(abs(jr-alpha*sr), abs(jc-alpha*sc)) <= 3, "IA77")
    for u in (.01, p*p, .41, .5):
        h = -u*log(u)-(1-u)*log(1-u)
        close(sum(p**(-log(x)) for x in (u, 1-u)), 1., "IA88")
        need(2*p**h > 1 if u < .5 else abs(2*p**h-1) < 1e-12,
             "IA88 entropy-only counterexample")
    # Read the two name bits after the full R.
    for r in words:
        den = sum(mass[i, r] for i in names)
        for i in names:
            a = sum(mass[j, r] for j in names if j[0] == i[0])
            close(-log(a/den)-log(mass[i, r]/a),
                  -log(mass[i, r]/den), "IA78")
    print("IA64–80 controls: all doubling transitions, both information laws")


def active_minimum():
    # Coupled work, exact ties, two implementations and every sign pair.
    p = (math.sqrt(5)-1)/2
    ell = -math.log(p)
    log = lambda x: math.log(x)/ell
    q = (.41, .43, .45, .48)
    m = len(q)
    rows = list(strings(m))
    signs = list(product((-1, 1), repeat=m))
    t = .005

    def ll(r, x):
        return sum(log(z if b else 1-z) for b, z in zip(r, x))

    def cost(a, r):
        return 10-ll(r, q)+.03*(r[0]*r[3]+(r[1] != r[2])+(r[0] != a))

    work = {r: min(cost(a, r) for a in (0, 1)) for r in rows}
    winners = [r for r in rows if abs(work[r]+ll(r, q)-10) < 1e-12]
    need(len(winners) > 1, "switching fixture")
    low, high = 1/(p*ell), 1/(p*p*ell)
    noise = .0001

    def price(x):
        ref = min(work[r]+ll(r, x) for r in rows)
        value = min(cost(a, r)+ll(r, x)+noise*math.sin(a+sum(r)+sum(x))
                    for a in (0, 1) for r in rows)
        need(abs(value-ref) <= noise+1e-12, "IA82")
        return value

    for d in ((1., -.5, 0., .7), (-.4, .6, -.3, 1.)):
        step = lambda s: tuple(x+t*u*y for x, u, y in zip(q, s, d))
        remainder = sum((t*y)**2 for y in d)/(2*p**4*ell)
        drop = price(q)-min(price(step(s)) for s in signs)
        need(t*low*sum(map(abs, d))-remainder-2*noise <= drop <=
             t*high*sum(map(abs, d))+remainder+2*noise, "IA73")
        for r in winners:
            b = [(u-x)/(ell*x*(1-x)) for u, x in zip(r, q)]
            need(all(low <= abs(x) <= high for x in b), "IA70")
            eps = [-1 if x*y > 0 else 1 for x, y in zip(b, d)]
            for s in signs:
                first = step([u if u == e else 0 for u, e in zip(s, eps)])
                second = step([e if u != e else 0 for u, e in zip(s, eps)])
                target = t*sum(u*x*y for u, x, y in zip(s, b, d))
                need(abs(price(first)-price(second)-target) <=
                     2*noise+2*remainder+1e-12, "IA74")
            gains = (1, 2, .5, 3)
            total = sum(abs(x)*y for x, y in zip(b, gains))
            close(sum(x*y*math.copysign(1, x) for x, y in zip(b, gains))/total,
                  1, "IA83 signed lift")
    for x in q:
        penalty = log((1-x-t)/(x-t))
        f = lambda u: min(log(1-u), penalty+log(u))
        close(f(x+t), f(x-t), "false symmetric zero")
        need(f(x) > f(x+t), "true one-sided descent")
        for gap, target in ((0, 1), (1, 0)):
            need(int(gap+log(x) < log(1-x)) == target, "IA69 sign")
    print("IA69–85 controls: coupled costs, ties, full sign variations, "
          "competing implementations and signed lift")


if __name__ == "__main__":
    paths()
    calibration()
    chronology()
    controller()
    encoder()
    joint_action()
    rare_history()
    active_minimum()
