#!/usr/bin/env python3
"""Exact independent checks for the single-interval formulas in Book 07."""
from pathlib import Path
import sys

import sympy as sp

from interval import audit, contrast, directions, infer, kinetic, read, recover
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "90_ARCHIVE/d0_closure_2026_12_22"))
import d0_research_checks as study
from d0_research_checks import M, Q, avg, check, contracted, e0, future, g, past, t, x


def graphs():
    for n in (3, 5, 8):
        chain = [(i, i+1) for i in range(n-1)]
        sample = {"duration": "1/2", "events": [[i, 2*i] for i in range(n)], "edges": chain}
        row = read(sample)
        check((row["f2"], row["f3"]) == (Q(1, 2), Q(1, 6)), "one path")
        shifted = dict(sample, events=[[i+7, 2*i-3] for i in range(n)])
        check(read(shifted) == row, "constant field offsets")
        check(read(dict(sample, edges=chain+[(0, 1), (0, n-1)])) == row, "strict order")
    for n in (10, 100):
        sample = {"duration": 1, "events": [[0, 0]]*(10*n),
                  "edges": [(i, i+1) for i in range(10*n) if (i+1) % n]}
        row = read(sample)
        check((row["f2"], row["f3"]) == study.causal_counts(10*n, sample["edges"]),
              "the two DAG programs disagree")
        check(row["f3"] > Q(1, 2100) and row["f2"] < Q(1, 20), "ten chains")
    fork = {"duration": "1/2", "events": [[2, i] for i in range(5)],
            "edges": [(0, 1), (0, 2), (1, 3), (2, 3), (3, 4)]}
    row = read(fork)
    check((row["f2"], row["f3"]) == (Q(9, 20), Q(7, 60)), "fork and merge")
    for n in (1, 9, 10, 13):
        check(len(audit([fork]*n)["intervals"]) == n, "sample layout")
    check(row["J_per_field"][0] == {"J_uu": 0, "tr_J": 0}, "constant sector")
    inputs = [dict(fork, centre=[0, 1], direction=v) for v in directions()]
    valid = audit(inputs)
    check(valid["E"] == audit(inputs[1:10])["E"], "same reconstruction")
    for changed in ([dict(inputs[0], centre=[0, 2]), *inputs[1:]],
                    [fork, *inputs[1:]], inputs[::-1], inputs[:8]):
        try:
            audit(changed)
        except ValueError:
            continue
        raise ArithmeticError("inconsistent probes")
    for change in (dict(duration=0), dict(edges=[]), dict(edges=[(0, 1), (1, 0)]),
                   dict(edges=[(0, 5)]), dict(events=[[1]]*5)):
        try:
            read(dict(fork, **change))
        except ValueError:
            continue
        raise ArithmeticError(change)
    print("Strict orders, rejected data, four input layouts, constant shifts verified.")


def weights():
    # Use covectors, with null and equal cases. A spacelike difference may
    # be undetectable at rest even if a tilted measurement resolves it.
    zero = sp.zeros(4, 1)
    k, l = M([1, 1, 0, 0]), M([1, -1, 0, 0])
    r, L = -Q(7, 9), Q(11, 6)
    for a, b in [(k, k), (k, -k), (k, l), (k, 2*l), (k, zero), (e0, zero), (zero, zero)]:
        seen = []
        for u in map(M, directions()[:10]):
            def field(v):
                z, h = v.dot(u)**2, contracted(g, v)
                f = kinetic(z/20 - h/30, (25*z-8*h)/420)
                check(f == {"J_uu": z, "tr_J": h}, "separate kinetic terms")
                return f
            X = contrast(field(a), field(b))
            j = a*a.T - b*b.T
            E = L*g + 3*r*(j-(g*j).trace()*g/2)
            lam = (g*E).trace()/4
            seen.append(bool(X["U_uu"]))
            if seen[-1]:
                value = (contracted(E, u) - lam)/X["U_uu"]
                check(value == r and lam + 3*value*X["tr_DJ"]/4 == L, "weight or volume")
        check(any(seen) == (a != b and a != -b), "degenerate weights")
        if a == k and b == l:
            check(not seen[0] and any(seen[1:]), "directional degeneracy")
    print("Opposite changes of the matter weights distinguished from a volume error.")


def moments():
    rows = []
    for w, mass in [(1, 1), ((future+past)/2, Q(1, 20)), (future*past, Q(1, 2100))]:
        check(avg(w) == mass and avg(w*t) == 0, "mass or first moment")
        rows.append((avg(w*t**2)/mass, avg(w*x**2)/mass))
    check(rows == [(Q(1, 60), Q(1, 30)), (Q(17, 420), Q(2, 105)), (Q(1, 84), Q(1, 63))],
          "time and one spatial moment")
    check(avg(t*(past-future)) == Q(1, 60), "directed field difference")
    print("Point, endpoint, middle moments:", rows)
    return rows


def tensors(weights):
    probes = list(map(M, directions()))
    check(probes == [L[:, 0] for L in study.LSET + study.HOLD], "boost convention")
    J = M([[2, 1, -1, 0], [1, 1, 0, 0], [-1, 0, 1, 0], [0, 0, 0, 0]])
    for i, j in study.indices:
        h = sp.zeros(4)
        h[i, j] = h[j, i] = 1
        out = []
        for u in probes:
            ric = 3*J + h
            a, b = (g*ric).trace(), contracted(ric, u)
            d2, d3 = (2*a + 6*b)/315, (4*a + 14*b)/315
            def sample(A, k):
                c, e = weights[k]
                return (c+e)*contracted(A, u) - e*(g*A).trace()
            means = [[sample(h, k)/2 + 17, -sample(h, k)] for k in range(3)]
            r = infer(d2, d3, sample(J, 0), sample(J, 1), means, contracted(J, u)/3600)
            E = h-g*(g*h).trace()/2
            check(r["R"] == a and r["Ric_uu"] == b, "Ricci reconstruction")
            check(r["lambda"] == (g*E).trace()/4 and r["E_uu"] == contracted(E, u), "metric")
            check(r["balance"] == 3*r["S_uu"] - 7*r["lambda"] == r["balance_by_drift"],
                  "two independent balances")
            check(r["wave"] == [(g*h).trace(), -2*(g*h).trace()], "two scalar traces")
            out.append(r)
        check(M(recover(out[1:10])) == E, "tensor recovery with no rest direction")
    print("All ten symmetric generators recovered from nine boosts including one trace.")


def three_chains():
    # Integrate the volume weights of both subintervals at fixed middle X.
    # Keep the mixed linear terms that come from all three volume factors.
    X, tip = study.X, study.q
    for d, H in [(M([1, -2, 1, 3])/3, sp.diag(2, 1, -1, -1)/4),
                 (sp.zeros(4, 1), M([[2,1,-1,2],[1,1,1,0],[-1,1,0,-1],[2,0,-1,-1]])/8)]:
        ric, _ = study.geometry(d, H)
        for L in study.LSET + study.HOLD:
            z, A = L.T*d, L.T*H*L
            def side(p):
                m, v = (X+p)/2, X-p
                S = m*m.T + v*v.T/20 - contracted(g, v)*g/30
                return z.dot(m), (A*S).trace()
            l, a = side(-tip)
            r, b = side(tip)
            v = contracted(A, X)
            total = avg(past*future*(v+a+b+z.dot(X)*(l+r)+l*r))
            d3 = 3*avg(v) - 2100*total
            check(d3 == (4*(g*ric).trace()+14*contracted(ric, L[:, 0]))/315, "triple sign")
    print("Three-chain curvature coefficients from 26 conformal integrations verified.")


def homogeneous(report=True):
    # Integrate actual quadratic density and field profiles. They share
    # the two-jets of the named FLRW examples at conformal time zero.
    # The finite width T is coordinate time, with proper time T + O(T^3).
    z, T = sp.symbols("radius_squared duration")
    c = sp.sqrt(2)/3
    samples = {}
    profiles = {
        "line": (Q(1, 3), (0, c), (0, 0)),
        "circle": (Q(1, 3), (0, c), (-c, 0)),
        "radiation": (Q(1, 2), (0, 0), (0, 0)),
        "extra": (Q(3, 4), (-Q(1, 2),)*2, (0, 0)),
    }

    def moments_of(w):
        # E[t^a |x|^(2b)] = (2b+1) E[t^a x_1^(2b)] by rotation invariance.
        terms = sp.Poly(w, t, z, T).terms()
        return [sum(k*(2*b+1)*study.moment(a+i, 2*b, 0, 0)*T**d
                    for (a, b, d), k in terms) for i in range(5)]

    def integral(mom, poly):
        return sum(k*mom[i] for (i,), k in sp.Poly(poly, t).terms())

    for name, (p, velocity, accel) in profiles.items():
        if name in ("line", "circle"):
            rotation = M([[3, -4], [4, 3]])/5
            velocity, accel = (rotation*M(q) for q in (velocity, accel))
        d, b = 4*p, 2*p*(5*p-1)
        w = 1+d*T*t+b*(T*t)**2
        def side(s):
            m, diff = (t+s/2)/2, t-s/2
            size = diff**2 - z
            return size**2*(1+d*T*m+b*T**2*(m*m+diff**2/20-size/30))
        left, right = side(-sp.S.One), side(sp.S.One)
        kernels = list(map(moments_of, [w, w*(left+right)/2, w*left*right, w*(left-right)]))
        # Phi as a quadratic polynomial in conformal time, constant term cancelled.
        phi = [v*T*t + (a-(1-p)*v)*(T*t)**2/2 for v, a in zip(velocity, accel)]
        terms = [(m[0], [integral(m, f) for f in phi], integral(m, sum(f*f for f in phi)))
                 for m in kernels]
        E = 3*p*p - Q(3, 2)*sum(v*v for v in velocity)
        pressure = 2*p-3*p*p-Q(3, 2)*sum(v*v for v in velocity)
        lam = (E-3*pressure)/4
        box = [a+(3*p-1)*v for v, a in zip(velocity, accel)]
        previous = None
        for n in (8, 16, 32, 64, 128, 256):
            def at(f):
                return sp.sympify(f).subs(T, Q(1, n))
            mass = [at(m) for m, _, _ in terms[:3]]
            d2 = n*n*(1-20*mass[1]/mass[0]**2)
            d3 = n*n*(1-2100*mass[2]/mass[0]**3)
            mu = [[at(f)/mass[i] for f in row[1]] for i, row in enumerate(terms[:3])]
            var = [n*n*(at(terms[i][2])/mass[i] - sum(v*v for v in mu[i])) for i in (0, 1)]
            drift2 = n*n*sum(at(x)**2 for x in terms[3][1])/mass[0]**4
            row = infer(d2, d3, *var, [[n*n*y for y in v] for v in mu], drift2)
            samples[name, n] = row
            B = 3*E - 10*lam
            errors = [row["E_uu"]-E, row["lambda"]-lam, row["balance"]-B,
                      row["balance_by_drift"]-B, *(a-b for a,b in zip(row["wave"], box))]
            err = max(abs(e) for e in errors)
            check(err*n*n < 200 and (previous is None or 3*err <= previous), (name, n, err))
            previous = err
        if report:
            print(name, "E_uu, lambda, wave, balance", E, lam, box, B,
                  "max error at 1/256", f"{float(err):.6g}")
    return samples


if __name__ == "__main__":
    graphs()
    weights()
    tensors(moments())
    three_chains()
    homogeneous()
