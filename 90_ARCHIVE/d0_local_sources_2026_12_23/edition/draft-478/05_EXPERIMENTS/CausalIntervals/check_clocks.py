#!/usr/bin/env python3
"""Two squared durations per event. See Book 07 §07.55."""
from functools import lru_cache
from math import isqrt

from mpmath import mp
import sympy as sp

from check_interval import M, Q, avg, check, contracted, g, study, t, x
from check_price import ORIGIN, clock, issued_base, signed
from interval import audit, clock_response, clock_rows, directions, recover


def inputs():
    # A four-row quadrature for the flat moments. No synthetic chronology.
    tips = [["9/20", "1/20"], ["1/20", "9/20"], ["1/20"]*2, ["1/8"]*2]
    weights = [15, 15, 10, 32]
    sample = {"events": [[1, 2]]*4, "tips2": tips, "volumes": weights}
    flat = audit([sample])["intervals"][0]
    check(flat["scale2"] == 1 and flat["x"] == flat["y"] == 0, "flat quadrature")
    check(flat["E_uu"] == flat["lambda"] == 0 and flat["wave"] == [0, 0], "flat fields")
    f = dict(sample, events=[[v, 1] for v in ("1/5", "-1/5", 0, 0)])
    direct = audit([f])["intervals"][0]
    check((direct["E_uu"], direct["lambda"], direct["wave"]) == (-Q(3, 2), Q(3, 4), [0, 0]),
          "linear field")
    twice = dict(f, tips2=[[2*Q(a), 2*Q(b)] for a, b in tips])
    scaled = audit([twice])["intervals"][0]
    check(2*scaled["E_uu"] == direct["E_uu"] and scaled["scale2"] == 2, "time unit")
    shift = dict(f, events=[[Q(a)+11, b-12] for a, b in f["events"]],
                 tips2=[v[::-1] for v in tips], volumes=[7*w for w in weights])
    check(audit([shift])["intervals"][0] == direct, "offset, reversal and volume units")
    curved = dict(f, events=[[Q(a)**2, b] for a, b in f["events"]])
    check(audit([curved])["intervals"][0]["wave"] == [2, 0], "quadratic field")
    for k in (1, 9, 10, 13):
        check(len(audit([sample]*k)["intervals"]) == k, "clock layout")
    both = dict(sample, edges=[[0, 2], [2, 1]], duration=1)
    del both["volumes"]
    check(len(audit([both])["clock_minus_order"]) == 1, "matched readings")
    for bad in (dict(volumes=[1]), dict(volumes=[1, 1, 0, 2]), dict(tips2=tips[:3]),
                dict(tips2=[[0, 0]]*4), dict(tips2=[[-1, 1]]*4), dict(edges=[])):
        try:
            audit([dict(f, **bad)])
        except ValueError:
            continue
        raise ArithmeticError(bad)


def normal_coordinates():
    a = contracted(g, study.X+study.q)
    b = contracted(g, study.X-study.q)
    r2 = t*t-contracted(g, study.X)
    raw = [sp.S.One, a, a*a, a*b]
    z, u = sp.symbols("R Ruu")
    coeff = []
    for k, f in enumerate(raw):
        base = avg(f)
        time = avg(f*(t+Q(1, 2))**2)/base
        space = avg(f*r2)/(3*base)
        density = (space*z-(time+space)*u)/6
        if k < 3:
            # Shift of the future null surface in normal coordinates at the past tip.
            surface = Q(16, 3)*sp.integrate((Q(1, 2)-t)**3*(2*t)**k, (t, 0, Q(1, 2)))
        else:
            # The product vanishes on the boundary, the second duration changes inside.
            surface = avg(a*r2)/9
        coeff.append(density+surface*u/base)
    check([avg(f) for f in raw] == [1, Q(1, 6), Q(1, 20), Q(1, 60)], "flat moments")
    check(coeff[0] == z/180+u/30, "small volume")
    check([v-coeff[0] for v in coeff[1:]] ==
          [-z/720, -z/420-u/630, -z/504+u/420], "two clock moments")
    w = (a+b)/2
    check(avg(w*t*t) == avg(w*x*x) == Q(1, 240), "wave weight")
    effect = -9000*(a*a+b*b)-10800*a*b+6480*(a+b)-1080
    check(avg(effect) == 0 and avg(effect**2) == Q(712800, 7), "flat clock noise")
    print("Tip measurements, boundary correction and flat variance verified exactly.")


def tensors():
    J = M([[2, 1, -1, 0], [1, 1, 0, 0], [-1, 0, 1, 0], [0, 0, 0, 0]])
    for i, j in study.indices:
        h = sp.zeros(4)
        h[i, j] = h[j, i] = 1
        Ric = h+3*J
        E = h-g*(g*h).trace()/2
        out = []
        for v in map(M, directions()):
            R, U = (g*Ric).trace(), contracted(Ric, v)
            def moments(H):
                a, z = contracted(H, v), (g*H).trace()
                return a/20-z/30, a/20-z/40
            shifts = [[r/2+8, -r] for r in moments(h)]
            row = clock_response((4*U-R)/2520, (R+3*U)/1260, 1, *moments(J), shifts)
            check(row["R"] == R and row["Ric_uu"] == U, "Ricci projections")
            check(row["E_uu"] == contracted(E, v), "energy")
            check(row["lambda"] == (g*E).trace()/4, "trace")
            check(row["wave"] == [(g*h).trace(), -2*(g*h).trace()], "scalar equations")
            out.append(row)
        check(M(recover(out[1:10])) == E, "ten components")
    print("Ten generators on thirteen directions and both scalar equations verified.")


def conformal(d, H):
    # Independent coordinates, fixed straight null cones. Density
    # 1 + e*d.X + e²*H[X,X], metric sqrt(density) times Minkowski.
    # Keep coefficients through e², including the actual tip separation.
    D, Z = d.dot(study.X), contracted(H, study.X)

    def side(tip):
        m, v = (study.X+tip)/2, study.X-tip
        l = contracted(g, v)
        a = d.dot(m)/2
        b = (contracted(H, m)/2 - d.dot(m)**2/8 + contracted(H, v)/24
             - d.dot(v)**2/96 - l*contracted(g, d)/192)
        return l, l*a, l*b

    def integrate(u, v, w):
        return avg(u), avg(v+D*u), avg(w+v*D+Z*u)-avg(u)*avg(Z)

    a, b, c = side(-study.q)
    x, y, z = side(study.q)
    rows = [integrate((a+x)/2, (b+y)/2, (c+z)/2),
            integrate((a*a+x*x)/2, a*b+x*y, (b*b+y*y)/2+a*c+x*z),
            integrate(a*x, a*y+b*x, a*z+b*y+c*x)]
    width = H[0, 0]/24 - d[0]**2/96 - contracted(g, d)/192
    actual = [(v, l, q-j*width*v) for j, (v, l, q) in zip([1, 2, 2], rows)]
    ric, _ = study.geometry(d, H)
    R, U = (g*ric).trace(), ric[0, 0]
    expected = [(Q(1, 6), 0, -R/4320), (Q(1, 20), 0, -R/8400-U/12600),
                (Q(1, 60), 0, -R/30240+U/25200)]
    check(actual == expected and (width == 0 or rows != expected), "conformal metric")


@lru_cache(None)
def unit_rule(order, digits):
    # Keep distinct cached nodes if the working precision changes.
    z, w = mp.gauss_quadrature(order, "legendre")
    return tuple(((a+1)/2, b/2) for a, b in zip(z, w))


def expanding(kind, m, order=8, volume=True):
    """Geodesics in conformal time with tips at cosmic times 1 ± 1/(2m)."""
    p = {"line": mp.mpf(1)/3, "circle": mp.mpf(1)/3, "extra": mp.mpf(3)/4,
         "radiation": mp.mpf(1)/2}[kind]
    rule = unit_rule(order, mp.dps)
    lo, hi = [mp.expm1((1-p)*mp.log1p(mp.mpf(s)/(2*m)))/(1-p) for s in (-1, 1)]
    half = (hi-lo)/2

    def cosmic(eta):
        return mp.log1p((1-p)*eta)/(1-p)

    def fields(t):
        if kind == "extra":
            return (-t/2, -t/2)
        if kind == "radiation":
            return (0, 0)
        x, y = (mp.cos(t), mp.sin(t)) if kind == "circle" else (1, t)
        return mp.sqrt(2)/15*(3*x-4*y), mp.sqrt(2)/15*(4*x+3*y)

    def side(t, tip):
        dt = abs(t-tip)
        return dt, [(mp.exp(2*p*cosmic(tip+z*(t-tip))), w) for z, w in rule]

    def squared(r, dt, path):
        # v = P / sqrt(1+P²) stays bounded even near the cone.
        v = beta = r/dt
        for _ in range(9):
            nodes = [(1/mp.sqrt(a+(1-a)*v*v), a, w) for a, w in path]
            miss = v*sum(w*h for h, a, w in nodes)-beta
            if abs(miss) < mp.sqrt(mp.eps):
                check(0 <= v < 1, "timelike geodesic")
                return dt**2*(1-v*v)*sum(w*a*h for h, a, w in nodes)**2
            v -= miss/sum(w*a*h**3 for h, a, w in nodes)
        raise ArithmeticError("the geodesic did not hit the event")

    def points():
        for start, step in ((lo, half), (hi, -half)):
            for z, w0 in rule:
                t = start+step*z
                log_t = cosmic(t)
                phi = fields(log_t)
                dv = w0*z**3*(mp.exp(4*p*log_t) if volume else 1)
                paths = [side(t, u) for u in (lo, hi)]
                for y, w1 in rule:
                    yield phi, [squared(half*z*y, *path) for path in paths], dv*w1*y*y

    return clock_rows(points())


def from_record(base, n, width, order=8, bend=True, volume=True):
    """Homogeneous flat spatial sections, proper time coordinate at the centre.

    Read a and both log fields from the same issued grid as the 74 probes.
    Use linear interpolation in time and the spherical quadrature of Book 07.
    """
    width = mp.mpf(width)

    def node(j):
        row = base((2*j, 0, 0, 0))
        check(row[0] == n**6 and row[5] == row[10] == row[15], "homogeneous coframe")
        return row[5], row[64], row[65]

    def sample(t):
        left = int(mp.floor(t*n))
        ratio = t*n-left
        return tuple((a+ratio*(b-a))/n**6 for a, b in zip(node(left), node(left+1)))

    speed = (node(1)[0]-node(-1)[0])/mp.mpf(2*n**5) if bend else 0
    q = (speed*sample(mp.mpf(0))[0])**2/12
    lo, hi = -width/2, width/2

    def side(t, tip):
        step = (t-tip)**2
        avg = (sample(t)[0]**2+4*sample((t+tip)/2)[0]**2+sample(tip)[0]**2)/6
        return step, avg-speed**2*step/3

    def radius2(t, tip):
        dt2, p = side(t, tip)
        return 2*dt2/(p+mp.sqrt(p*p+4*q*dt2))

    left, right = lo, hi
    for _ in range(mp.prec//2):
        mid = (left+right)/2
        if radius2(mid, lo) < radius2(mid, hi):
            left = mid
        else:
            right = mid

    rule = unit_rule(order, mp.dps)

    def points():
        for start, end, tip in [(lo, mid, lo), (mid, hi, hi)]:
            for z, w0 in rule:
                t = start+(end-start)*z
                radius = mp.sqrt(radius2(t, tip))
                a, u, v = sample(t)
                fields = mp.log(u), mp.log(v)
                sides = [side(t, e) for e in (lo, hi)]
                for y, w1 in rule:
                    r2 = (radius*y)**2
                    clock = [dt2-r2*(p+q*r2) for dt2, p in sides]
                    yield fields, clock, w0*w1*(end-start)*r2*radius*(a**3 if volume else 1)

    return clock_rows(points())


def comparison():
    mp.dps = 100
    marks = clock.literal_retention()
    count = 0
    for name in ("extra", "circle", "radiation", "line"):
        previous = None
        for m in (8, 16, 32, 64, 128, 256):
            n = m**4
            base = issued_base(name, n)
            grid = from_record(base, n, 1/m)
            direct = expanding(name, m)
            rows = list(signed(marks, base, n, n**12*isqrt(n)))
            check(len(rows) == 74 and all(len(r) == 2 for r in rows), "all signs")
            count += 148
            errors = []
            for obs in (grid, direct):
                # Only the four homogeneous profiles have this isotropic reduction.
                pred = [-obs["E_uu"]] + [0]*73
                for i in (5, 10, 15):
                    pred[i] = (obs["E_uu"]-4*obs["lambda"])/3
                for i, ell in enumerate(base(ORIGIN)[64:66]):
                    pred[16+i] = 3*obs["wave"][i]*n**6/ell
                errors.extend(abs(x-pred[i]) for i, row in enumerate(rows) for x in row)
            error = max(errors)
            check(error*m*m < 1 and (previous is None or 3*error < previous), (name, m, error))
            previous = error

        check(error < Q(26, 10**7), "last mesh compared with the price")
        with mp.workdps(135):
            fine = from_record(issued_base(name, n), n, 1/m, order=14)
            for a, b in ((grid, fine), (direct, expanding(name, m, order=14))):
                gaps = [abs(a[k]-b[k]) for k in ("E_uu", "lambda", "R", "Ric_uu")]
                gaps.extend(abs(v-w) for v, w in zip(a["wave"], b["wave"]))
                check(max(gaps) < Q(2, 10**14), "last mesh quadrature and precision")
        print(name, "m", m, "E from record, geodesics, price, max error:",
              *[f"{float(v):.10g}" for v in
                (grid["E_uu"], direct["E_uu"], -sum(rows[0])/2, error)])
        if name == "extra":
            bad = [from_record(base, n, 1/m, bend=False), from_record(base, n, 1/m, volume=False),
                   expanding(name, m, volume=False)]
            print("Omit bending, metric volume in cosmic time or in conformal time:",
                  *[f"{float(r['E_uu']):.9g}" for r in bad])
            check(all(r["E_uu"] < -2 for r in bad), "wrong clocks or volume")
            for obs in (grid, direct):
                check(abs(obs["E_uu"]-Q(15, 16)) < 4e-6 and
                      all(abs(w+Q(5, 8)) < 2e-6 for w in obs["wave"]), "extra branch")
    print(count, "one-sided readings on the same grid compared with both clock calculations.")


if __name__ == "__main__":
    inputs()
    normal_coordinates()
    tensors()
    for d, H in [(M([1, -2, 1, 3])/3, sp.diag(2, 1, -1, -1)/4),
                 (sp.zeros(4, 1), M([[2, 1, -1, 2], [1, 1, 1, 0], [-1, 1, 0, -1], [2, 0, -1, -1]])/8)]:
        for L in (sp.eye(4), study.LSET[7]):
            conformal(L.T*d, L.T*H*L)
    print("Clock moments match in normal and conformal coordinates.")
    comparison()
