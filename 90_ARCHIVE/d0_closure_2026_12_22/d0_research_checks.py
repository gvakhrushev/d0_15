#!/usr/bin/env python3
"""Independent D0 research checks. Python >=3.10, SymPy >=1.12.
python3 -B d0_research_checks.py
All tensor identities, counts and integrations use rational arithmetic.
Float output is used only for display. No external files or network required.
"""
from functools import lru_cache
from itertools import product, combinations
from math import factorial as fact, comb
import sympy as sp

Q, M = sp.Rational, sp.Matrix
I = sp.eye(4)
g = sp.diag(1, -1, -1, -1)
O = sp.zeros(4)
t, x, y, z = sp.symbols("t x y z", real=True)
X = M([t, x, y, z])
e0 = I[:, 0]
indices = list(combinations(range(4), 2)) + [(i, i) for i in range(4)]


def check(ok, label):
    if not ok:
        raise ArithmeticError(str(label))


def B(h):
    """Rotation-free boost. h is the unit direction times tanh(rapidity/2)."""
    h = M(h)
    a = h.dot(h)
    u = (1+a)/(1-a)
    v = 2*h/(1-a)
    L = M([[u, *v]]).col_join(v.row_join(sp.eye(3) + v*v.T/(1+u)))
    check(L.T*g*L == g, "boost")
    return L


def boosts():
    b = [sp.eye(4)]
    for i in range(3):
        for s in (1, -1):
            b.append(B(sp.eye(3)[:, i]*Q(s, 3)))
    for i, j in combinations(range(3), 2):
        b.append(B((sp.eye(3)[:, i]+sp.eye(3)[:, j])/4))
    return b


LSET = boosts()
HOLD = [B(v) for v in [(Q(1, 5), Q(-1, 5), Q(1, 5)),
                         (Q(-1, 6), Q(2, 6), Q(1, 6)),
                         (Q(2, 7), 0, Q(-1, 7))]]


def contracted(A, u):
    return u.dot(A*u)


def frame(bs):
    return M([[(1 if i == j else 2)*L[i, 0]*L[j, 0] for i, j in indices] for L in bs])


T = frame(LSET)
invT = T.inv()


def reconstruct(vals):
    a = invT*M(vals)
    P = sp.zeros(4)
    for k, (i, j) in enumerate(indices):
        P[i, j] = P[j, i] = a[k]
    return P


def einstein(P):
    return P/3 - Q(5, 42)*(g*P).trace()*g


def probe_tensors():
    print("10 directions, rank:", T.rank(), "det:", T.det(),
          "||T^-1||_inf:", max(sum(abs(v) for v in row) for row in invT.tolist()))
    check(T.rank() == 10, "rank")
    for i, j in indices:
        R = sp.zeros(4)
        R[i, j] = R[j, i] = 1
        P = 3*R + (g*R).trace()*g
        recovered = reconstruct([contracted(P, L[:, 0]) for L in LSET])
        check(recovered == P and einstein(recovered) == R-(g*R).trace()*g/2, "basis tensor")
    print("all ten symmetric basis tensors: OK")
    # Spatial lapse at the origin N=1+H_ij*x^i*x^j/2.
    for i, j in [(i, j) for i, j in indices if min(i, j) > 0]:
        A = sp.zeros(3)
        A[i-1, j-1] = A[j-1, i-1] = Q(1, 8)
        H = A - sp.eye(3)*A.trace()/2
        R = sp.diag(H.trace(), -H)
        G = R-(g*R).trace()*g/2
        check(G == sp.diag(0, -A), "lapse")
        vals = [3*contracted(R, L[:, 0]) + (g*R).trace() for L in LSET]
        check(einstein(reconstruct(vals)) == G, "spatial reconstruction")
    print("six spatial lapse basis defects invisible to G00: recovered from synthetic tensor inputs")


@lru_cache(None)
def moment(a, b, c, d):
    """E[t^a x^b y^c z^d], uniform flat diamond |t|+r<1/2 in 1+3."""
    if any(n % 2 for n in (a, b, c, d)):
        return sp.S.Zero
    m = b+c+d
    sphere = sp.prod(sp.factorial2(n-1) for n in (b, c, d))/sp.factorial2(m+1)
    # integrals over time ±, solid angle, r^(m+2)dr. Volume pi/24.
    return (Q(192, m+3)*sphere*Q(1, 2)**(a+m+4)
            *Q(fact(a)*fact(m+3), fact(a+m+4)))


def avg(poly):
    return sum(c*moment(*abc) for abc, c in sp.Poly(poly, t, x, y, z).terms())


CT, CS = moment(2, 0, 0, 0), moment(0, 2, 0, 0)
q = e0/2
mid = (q+X)/2
v = q-X
d2 = contracted(g, v)
future = d2**2    # volume fraction of I(X,q)
past = contracted(g, q+X)**2
# Conditional second moment of Y uniform in I(X,q), by a boost.
YY = mid*mid.T + (CT+CS)*v*v.T - CS*d2*g


@lru_cache(None)
def integrate(d_tuple, h_tuple):
    """Exact flat and ordered moments for w(T X)=1+T*d.X+T^2 X^t H X.
    Integrate over pairs X prec Y in the flat unit diamond. The inner
    interval I(X,q) handles the inequality exactly, no curvature input.
    """
    d = M(d_tuple)
    H = M(4, 4, h_tuple)
    a, b = d.dot(X), contracted(H, X)
    c, e = d.dot(mid), (H*YY).trace()
    # Coefficients odd in T vanish after (X,Y)->(-Y,-X).
    return avg(b), avg(future*(b+e+a*c)), avg(future*b*e)


def coefficients(L, d, H):
    return integrate(tuple(L.T*d), tuple(L.T*H*L))


def P_from_pair(coef, size):
    b, k2, k4 = coef
    # Compute P=T^(-2)*(315/2)*(1-20*f) with cancellation removed.
    return Q(315, 2)*(2*b-20*k2+size**2*(b*b-20*k4))/(1+size**2*b)**2


def geometry(d, H):
    # g_phys = exp(2s)*g, s = log(w)/4. At 0, w=1.
    ds = d/4
    dd = (2*H-d*d.T)/4
    R = -2*dd - (g*dd).trace()*g + 2*(ds*ds.T - contracted(g, ds)*g)
    return R, R - (g*R).trace()*g/2


def test_metric(name, d, H):
    R, G = geometry(d, H)
    P = 3*R + (g*R).trace()*g
    all_bs = LSET + HOLD
    coeffs = [coefficients(L, d, H) for L in all_bs]
    values0 = [P_from_pair(v, 0) for v in coeffs]
    check(values0 == [contracted(P, L[:, 0]) for L in all_bs], ("analytic limit", name))
    check(einstein(reconstruct(values0[:10])) == G, ("tensor limit", name))
    print(name, "G at centre:", G.tolist())
    print("coordinate duration, max |G_est-G|, max independent direction error")
    for a in (4, 8, 16, 32, 64):
        size = Q(1, a)
        vals = [P_from_pair(v, size) for v in coeffs]
        Pe = reconstruct(vals[:10])
        err = max(abs(v) for v in (einstein(Pe)-G))
        hold = max(abs(contracted(Pe, L[:, 0])-v) for L, v in zip(HOLD, vals[10:]))
        print("1/%d %.9g %.9g" % (a, float(err), float(hold)))
    return G


def flat_variance():
    check(moment(0, 0, 0, 0) == 1 and avg(future) == Q(1, 20), "flat normalization")
    z1 = avg(((future+past)/2)**2)-Q(1, 400)
    z2 = Q(1, 40)-Q(1, 400)
    print("flat time/spatial moments:", CT, CS, "chi2 =", avg(future))
    print("iid flat projections zeta1,zeta2:", z1, z2)
    print("lim N*Var(f) =", 4*z1)
    for n in (10**4, 10**6, 10**8):
        var = (4*(n-2)*z1+2*z2)/(n*(n-1))
        print("N =", n, "SD[direction estimate], T=1/4: %.6f" % float(3150*sp.sqrt(var)*16))


def contact():
    # The 4-slot protocol from the deadline example. AA and BB are invalid
    # and stay put. Old words x,y form the common contact iff y=Pi^j x.
    F = list(product(range(4), repeat=2))
    def act(i, x):
        a, b = F[x]
        if a not in (1, 2) or b not in (1, 2):
            return x
        if i < 2:
            a = 3-a
        elif a == 2:
            b = 3-b
        return F.index((a, b))

    def make_pi(route):
        succ = dict(zip(route, route[1:]+route[:1]))
        def go(v):
            out = [None]*4
            for i, a in enumerate(v):
                out[succ[i]] = act(i, a)
            return tuple(out)
        return go
    P, R = [make_pi(t) for t in ((0, 1, 2, 3), (0, 2, 1, 3))]
    n = 16**4
    a = b = hamming = 0
    for v in product(range(16), repeat=4):
        p, r = P(v), R(v)
        a += int(p == P(p))
        b += int(r == R(r))
        hamming += (p != r)
    check((a,b,hamming) == (16,12,65280), "clock")
    print("two clocks: K =", a,b, "different successors =", hamming)
    print("fraction for independent uniform x,y:", Q(2*hamming,n*n))
    print("fraction changing on pairs (x,Pi0 x):", Q(hamming,n))
    # Exactly enumerate the restricted affine sign trials.
    for m in range(1, 5):
        tot = 0
        for signs in product((-1, 1), repeat=2*m):
            D = sum(signs[:m])-sum(signs[m:])
            q0, q1 = int(D >= 1), int(D >= -1)
            tot += q0 != q1
        check(tot == comb(2*m, m), "swap count")
    print("swapped threshold cases m=1..4: OK")


def scalar_checks():
    """Second-order flat-diamond moment integration with the physical midpoint.
    Result checked against the covariant wave operator, including mixed terms.
    """
    def estimate(d, gradient, ordinary_hess, L):
        # w=1+d.x+... is volume density. grad log(Omega)=d/4.
        u = L[:, 0]
        C = L*sp.diag(CT, CS, CS, CS)*L.T
        w = d/4
        raw = (C*ordinary_hess).trace()/2 + gradient.dot(C*d)
        # Coordinate-symmetric endpoints ±Tu/2 have geodesic midpoint
        # X_mid=T^2 Gamma(u,u)/8 + o(T^2), not generally zero.
        correction = gradient.dot(2*u*w.dot(u)-g*w)/8
        return raw-correction, raw, contracted(C, gradient)

    def wave(d, gr, hess):
        sample = [estimate(d, gr, hess, L) for L in LSET]
        out = [-24*(g*reconstruct(col)).trace() for col in list(zip(*sample))[:2]]
        expected = (g*hess).trace()+gr.dot(g*d)/2
        check(sp.simplify(out[0]-expected) == 0, "box identity")
        return out

    # Mixed linear and quadratic data. Test every independent derivative.
    for i, j in indices:
        hess = sp.zeros(4)
        hess[i, j] = hess[j, i] = 1
        for a,b in product(range(4), repeat=2):
            wave(I[:, a], I[:, b], hess)
    print("160 mixed gradient/Hessian tests: OK")
    d = Q(4,3)*e0
    c = sp.sqrt(2)/3
    Z = sp.zeros(4, 1)
    # At t=1 in FLRW, conformal coordinate s: log t=(3/2)log(1+2s/3).
    grad = [Z, c*e0]
    b2, raw2 = wave(d, grad[1], -Q(2,3)*c*e0*e0.T)
    for label, hess0, expected in (("line", O, 0), ("circle", -c*e0*e0.T, -Q(2,9))):
        b1, _ = wave(d, grad[0], hess0)
        radial = sp.simplify(c*b1)
        check(radial == expected and b2 == 0, "scalar branches")
        measurements = [sum(estimate(d, gr, O, L)[2] for gr in grad) for L in LSET]
        D = reconstruct(measurements)
        J = 20*D - 8*(g*D).trace()*g
        check(J == Q(2,9)*e0*e0.T, "gradient estimate")
        rhs = 60*D-6*(g*D).trace()*g
        check(rhs == I/3, "Einstein source")
        print(label, "metric source = I/3, radial =", radial, "uncentred Box2 =", raw2)
    check(sp.simplify(raw2-2*c) == 0, "midpoint negative control")


def order_fraction(rel):
    n = len(rel)
    check(n > 1, "too few events")
    return Q(sum(len(s) for s in rel), n*(n-1))


def chain_and_mask():
    # A unique-successor interval has all comparable pairs.
    rel = [set(range(i+1, 21)) for i in range(21)]
    check(order_fraction(rel) == Q(1,2), "chain")
    print("unbranched interval f =", order_fraction(rel), "flat 4D target = 1/20")
    # Independent old bit r in a uniform reversible masking example.
    for tau in (0, 1):
        outcomes = [(r ^ tau, r) for r in (0, 1)]
        check(sorted(x for x, _ in outcomes) == [0,1], "early marginal")
        check(all((x ^ r) == tau for x, r in outcomes), "late decoding")
    print("uniform old bit: no early information, perfect late readout")
    # Prefix signature: cartesian two choices of reference and trial.
    # On a saturated D, Q0 and Q1 coincide; R0 and R1 never do.
    def signatures(data):
        return len(set(tuple(row) for row in data))
    check(signatures([[int(2 >= 1)], [int(2 >= -1)]]) == 1, "threshold")
    check(signatures([[0], [1]]) == 2, "contact")
    # Classical joint distribution: all pure joints are delta functions.
    check(all(sum(1 for i in range(2) if any(i == x and j == y for j in range(2))) == 1
              for x, y in product(range(2), repeat=2)), "classical pure marginals")


def checks():
    contact()
    probe_tensors()
    flat_variance()
    test_metric("flat", sp.zeros(4, 1), O)
    G1 = test_metric("FLRW or inhomogeneous sampling", Q(4,3)*e0, Q(4,9)*e0*e0.T)
    check(G1 == sp.eye(4)/3, "FLRW")
    test_metric("quadratic off-diagonal", sp.zeros(4, 1),
                M([[2,1,-1,2],[1,1,1,0],[-1,1,0,-1],[2,0,-1,-1]])/8)
    scalar_checks()
    chain_and_mask()


def causal_counts(n, edges):
    """Count strict pairs and triples in a DAG. Only interior events.
    Input edges can be covers or full strict order. No automatic decision
    about whether those edges describe physically executable influences.
    Cost of bit set closure can be quadratic in n; intended for small audits.
    """
    from collections import deque
    if n < 3:
        raise ValueError("use at least three interior events")
    adj = [set() for _ in range(n)]
    indeg = [0]*n
    for i, j in edges:
        if not (isinstance(i, int) and isinstance(j, int) and 0 <= i < n and 0 <= j < n and i != j):
            raise ValueError("invalid edge")
        if j not in adj[i]:
            adj[i].add(j)
            indeg[j] += 1
    queue = deque(i for i, d in enumerate(indeg) if not d)
    topo = []
    while queue:
        i = queue.popleft()
        topo.append(i)
        for j in adj[i]:
            indeg[j] -= 1
            if indeg[j] == 0:
                queue.append(j)
    if len(topo) != n:
        raise ValueError("cyclic order: unroll the clock first")
    up = [0]*n
    down = [0]*n
    for i in reversed(topo):
        for j in adj[i]:
            up[i] |= (1 << j) | up[j]
    for i in topo:
        for j in adj[i]:
            down[j] |= (1 << i) | down[i]
    pairs = sum(a.bit_count() for a in up)
    triples = sum(a.bit_count()*b.bit_count() for a,b in zip(up,down))
    return Q(pairs, n*(n-1)), Q(triples, n*(n-1)*(n-2))


def read_interval(sample):
    """One diamond. Fields: duration, centre=[Phi0,Phi15],
    events=[[Phi0,Phi15],...], edges=[[earlier,later], ...].
    Numbers can be rational strings. All event identifiers are zero-based.
    """
    f = lambda n: Q(str(n))
    tau = f(sample['duration'])
    if tau <= 0:
        raise ValueError("positive proper duration required")
    pts = sample["events"]
    n = len(pts)
    pair, triple = causal_counts(n, sample["edges"])
    centre = list(map(f, sample["centre"]))
    if len(centre) != 2 or any(len(row) != 2 for row in pts):
        raise ValueError("two field values required")
    diff = [[f(a)-b for a,b in zip(row,centre)] for row in pts]
    means = [sum(row[i] for row in diff)/(n*tau**2) for i in (0,1)]
    var = sum(a*a+b*b for a,b in diff)/(n*tau**2)
    return pair, triple, Q(315, 2)*(1-20*pair)/tau**2, var, *means


def trace7(b):
    # b(u) is the same quadratic form applied to the standard directions.
    return Q(28, 3)*b[0] - Q(8, 9)*sum(b[1:7])


def balance(p, d):
    td = trace7(d)
    return [v - 180*w + 108*td for v,w in zip(p,d)]


def direct_tests():
    base = LSET + HOLD
    def eval13(A):
        return [contracted(A,L[:,0]) for L in base]
    J = M([[2,1,-1,0],[1,1,0,0],[-1,0,1,0],[0,0,0,0]])
    D = J/20-(g*J).trace()*g/30
    for i, j in indices:
        residual = sp.zeros(4)
        residual[i, j] = residual[j, i] = 1
        check(trace7(eval13(residual)) == (g*residual).trace(), "trace7")
        for scale in [0, Q(1,64), 1]:
            R = 3*J + scale*residual
            P = 3*R + (g*R).trace()*g
            b = balance(eval13(P),eval13(D))
            check(any(b[:10]) == bool(scale), "vanishing balance test")
            check(b == eval13(scale*(3*residual+(g*residual).trace()*g)), "balance values")
            check(einstein(reconstruct(b[:10])) == scale*(residual-(g*residual).trace()*g/2),
                  "balance inversion")
    print("trace on 7 directions and direct balance on 10 tensor defects x 3 scales: OK")


def from_intervals(samples):
    if len(samples) not in (10, 13):
        raise ValueError("10 basis samples followed by 0 or 3 control samples")
    if any([Q(str(x)) for x in s["centre"]] != [Q(str(x)) for x in samples[0]["centre"]] for s in samples):
        raise ValueError("all intervals must share a common centre")
    stats = [read_interval(s) for s in samples]
    mats = [reconstruct([r[k] for r in stats[:10]]) for k in range(2, 6)]
    P,D,A0,A15 = mats
    direct = balance([r[2] for r in stats], [r[3] for r in stats])
    print("max |balance/tau^2| (first 10) =", float(max(map(abs,direct[:10]))))
    if len(direct)>10:
        print("max |balance/tau^2| (3 controls) =", float(max(map(abs,direct[10:]))))
    approx = einstein(P)
    rhs = 60*D-6*(g*D).trace()*g
    print("DIAGNOSTIC ONLY. Check sampling, dimension, centring, clocks and noise first.")
    print("pair and triple fractions:", [(str(r[0]),str(r[1])) for r in stats])
    check(einstein(reconstruct(direct[:10])) == approx-rhs, "direct and reconstructed")
    print("G =", approx.evalf(8).tolist())
    print("matter =", rhs.evalf(8).tolist())
    print("E =", (approx-rhs).evalf(8).tolist())
    print("wave residuals =", [float(-24*(g*A).trace()) for A in (A0,A15)])
    if len(stats) == 13:
        print("max control discrepancies (P,D,A0,A15) =", [
            float(max(abs(contracted(A, L[:,0])-r[k+2]) for L,r in zip(HOLD,stats[10:])))
            for k,A in enumerate(mats)])
    return stats


def dag_tests():
    from math import comb
    for n in (3, 10, 50):
        line = [(i, i+1) for i in range(n-1)]
        check(causal_counts(n, line+line[:1]) == (Q(1,2), Q(1,6)), "path")
        check(causal_counts(n, []) == (0, 0), "antichain")
    try:
        causal_counts(3, [(0,1),(1,2),(2,0)])
    except ValueError:
        pass
    else:
        raise ArithmeticError("cycle not rejected")
    n = 100
    edges = [(i, i+1) for i in range(10*n) if i % n != n-1]
    f2, f3 = causal_counts(10*n, edges)
    for k,f in [(2,f2),(3,f3)]:
        check(f == Q(10*comb(n,k), fact(k)*comb(10*n,k)), "ten chains")
    # count all triples independently on a small nontrivial partial order
    links = [(0,1),(0,2),(1,3),(2,3),(3,4)]
    check(causal_counts(5,links) == (Q(9,20),Q(7,60)), "fork and merge")
    trial = dict(duration="1/2", centre=[0,0], events=[[0,1]]*5, edges=links)
    check(read_interval(trial)[3:] == (4,0,4), "field inputs")
    print("DAG tests including fork/merge and cycle rejection: OK")
    print("10 disjoint chains of length 100, f2,f3 =", float(f2),float(f3))


def cli():
    import argparse, json
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", help="JSON file with a samples array; see read_interval")
    parser.add_argument("--directions",action="store_true",help="list the required orthonormal-frame directions")
    args = parser.parse_args()
    if args.directions:
        for i,L in enumerate(LSET+HOLD):
            print(i, "fit" if i < 10 else "test", [str(x) for x in L[:,0]])
    elif args.input:
        with open(args.input, encoding="utf-8") as f:
            from_intervals(json.load(f,parse_float=str)["samples"])
    else:
        checks()
        dag_tests()
        direct_tests()


if __name__ == "__main__":
    cli()
