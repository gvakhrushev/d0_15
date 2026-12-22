#!/usr/bin/env python3
"""Reconstruct curvature from geodesic chords and compare the original bills."""
from fractions import Fraction as F
from functools import lru_cache
from math import isqrt

from mpmath import mp

from check_interval import check
from check_price import ORIGIN, clock, issued_base, signed
from geodesics import CORE, G, LINKS, M, PLANES, Q, V, W, diag, operator, read, zeros

LEVELS = (256, 1024, 4096, 16384, 65536, 262144)


def calibrated():
    check(sum((w*v*v.T for w, v in zip(W, V)), zeros(4)) == G, "inverse metric")
    check(all(v.dot(G*v) == 1 and v[0] > 0 for v in V), "future unit tangents")
    check(operator().det() == 2**54*3**5*11**3, "20 chords and Bianchi")
    r = Q(1, 256)
    gradient = M([[1, -2], [-3, 4], [0, 2], [1, 1]])/7
    h = diag(1, 2, -3, 4)

    def profile(v, t):
        return M([11, -3])+t*gradient.T*v+t*t*v.dot(h*v)*M([1, -2])/2

    def sample(a, b):
        # Simple two-form. Compute Ricci independently before forming chords.
        f = M([a[i]*b[j]-b[i]*a[j] for i, j in PLANES])
        ric = (a.dot(G*a)*b*b.T+b.dot(G*b)*a*a.T-a.dot(G*b)*(a*b.T+b*a.T))
        m = ric-3*gradient*gradient.T
        e = m-G*(G*m).trace()/2
        fields = [[profile(v, t) for t in (-r, -r/2, r/2, r)] for v in V[:5]]
        chords = {}
        for i, j in LINKS:
            k = (a.dot(V[i])*b.dot(V[j])-a.dot(V[j])*b.dot(V[i]))**2
            chords[i, j] = [2*t*t*(1+V[i].dot(G*V[j]))-t**4*k/3 for t in (r, r/2)]
        small = read(r, {p: chords[p] for p in CORE}, fields)
        got = read(r, chords, fields)
        check(all(got[key] == value for key, value in small.items()), "five directions")
        check(got["gram_error"] == got["last_error"] == 0, "calibration")
        check(got["Riemann"] == f*f.T and got["Ricci"] == ric, "curvature")
        check(got["dPhi"] == gradient and got["wave"] == (G*h).trace()*M([1, -2]), "matter")
        check(got["E"] == e and got["E_uu"] == e[0, 0] and
              4*got["lambda"] == (G*e).trace(), "full tensor, energy and trace")
        return [*(f*f.T)]

    eye = [G[:, i] for i in range(4)]
    vectors = eye+[eye[i]+eye[j] for i, j in PLANES]
    check(M([sample(a, b) for i, a in enumerate(vectors) for b in vectors[i+1:]]).rank() == 20,
          "the examples span the algebraic curvatures")

    # Corrupt every flat squared time at fourth order. Even the leading
    # Gram data and the unused chord miss this constant-curvature shift.
    fields = [[[0, 0]]*4]*5
    biased = {}
    for i, j in LINKS:
        g = V[i].dot(G*V[j])
        biased[i, j] = [2*t*t*(1+g)+t**4*(g*g-1)/3 for t in (r, r/2)]
    got = read(r, biased, fields)
    check(got["gram_error"] == got["last_error"] == 0 and got["E"] == -3*G, "clock bias")
    outside = biased.pop(LINKS[-1])
    fit = read(r, biased, fields)
    biased[LINKS[-1]] = [outside[0]+r**4, outside[1]]
    wrong = read(r, biased, fields)
    check(wrong["E"] == fit["E"] and wrong["last_error"] == -4, "unused chord")
    print("All algebraic curvatures, two fields and both clock controls verified.")


def wave_times(base, n):
    """Read the transverse quadratic part from nine issued coframes.

    In ds²=2 du dv + 2 f du² - |dz|², translate z and shear v to put
    f=z^T H z / 2. Diagonalize H only to evaluate the exact geodesics.
    """
    def f(x, y):
        a = base((0, 0, 2*x, 2*y))
        check(a[0]-a[4] == n**6 and a[1] == a[5] == a[10] == a[15] == n**6,
              "null coframe")
        return mp.mpf(a[0]+a[4])/(2*n**6)

    xx = (f(1, 0)-2*f(0, 0)+f(-1, 0))*n**2
    yy = (f(0, 1)-2*f(0, 0)+f(0, -1))*n**2
    xy = (f(1, 1)+f(-1, -1)-f(1, -1)-f(-1, 1))*n**2/4
    H = mp.matrix([[xx, xy], [xy, yy]])
    grad = mp.matrix([f(1, 0)-f(-1, 0), f(0, 1)-f(0, -1)])*(n//2)
    eig, basis = mp.eigsy(H)
    z0 = basis.T*mp.lu_solve(H, grad)
    axes = [mp.sqrt(abs(x)) for x in eig]

    def cs(k, t):
        a = axes[k]
        if eig[k] > 0:
            return mp.cos(a*t), mp.sin(a*t)/a
        return mp.cosh(a*t), mp.sinh(a*t)/a

    @lru_cache(None)
    def point(i, steps):
        v = list(map(int, V[i]))
        alpha, beta = v[0]-v[1], basis.T*mp.matrix(v[2:])
        t = mp.mpf(steps)/n
        u = alpha*t
        z, dv = [], t
        for k in (0, 1):
            c, s = cs(k, u)
            z.append(c*z0[k]+s*beta[k]/alpha)
            speed = c*beta[k]-alpha*eig[k]*s*z0[k]
            dv += z[k]*speed-z0[k]*beta[k]
        return u, dv/(2*alpha), z

    def duration(i, j, steps):
        u0, v0, a = point(i, -steps)
        u1, v1, b = point(j, steps)
        du = u1-u0
        value = 2*du*(v1-v0)
        for k in (0, 1):
            c, s = cs(k, du)
            value -= du*(c*(a[k]**2+b[k]**2)-2*a[k]*b[k])/s
        return value

    def fields(i, steps):
        shift = steps*int(V[i][0]-V[i][1])
        row = base((2*shift, 0, 0, 0))
        return [mp.log(mp.mpf(t)/n**6) for t in row[64:66]]

    check(max(abs(duration(i, i, 2)-mp.mpf(16)/n**2) for i in range(7)) < mp.eps*10**8,
          "same-line proper times")
    chords = {(i, j): [duration(i, j, k) for k in (2, 1)] for i, j in LINKS}
    values = [[fields(i, k) for k in (-2, -1, 1, 2)] for i in range(5)]
    return read(F(2, n), chords, values)


def prices(base, n, marks, result):
    centre = base(ORIGIN)
    e = M(4, 4, centre[:16])/n**6
    volume = abs(e.det())
    coframe = -volume*result["E"]*G*e.inv().T
    waves = [3*volume*q*n**6/l for q, l in zip(result["wave"], centre[64:66])]
    target = [*coframe, *waves, *([0]*56)]
    rows = list(signed(marks, base, n, n**12*isqrt(n)))
    check(len(rows) == len(target) == 74 and all(len(row) == 2 for row in rows), "74 both signs")
    errors = [abs(x-y) for row, y in zip(rows, target) for x in row]
    return rows, max(errors)


def test_errors(m, name, got, error, last):
    # Bounds for these data only. They do not define a physical tolerance.
    check(got["gram_error"]*m**4 < 10_000, "directions")
    check(abs(got["last_error"])*m**2 < 200_000, "held-out chord")
    check(abs(got["E_uu"]-got["E"][0, 0])*m*m < 100, "direct and full projections")
    check(error*m*m < 10_000, (name, m, float(error)))
    if m == last:
        check(error < Q(14, 10**8), "last mesh against price")
        print(name, "E_uu, Ric_uu, R_0203, max error:",
              *[f"{float(x):.11g}" for x in
                (got["E_uu"], got["Ric_uu"], got["Riemann"][1, 2], error)])


def compare(marks):
    mp.dps = 90
    slopes = (F(1, 5), -F(1, 7))
    charge = 3*sum(q*q for q in slopes)
    for m in LEVELS:
        n = 4*m
        same = {}
        for name, base in [
            ("vacuum", clock.mixed_wave(n, n//256-1, -n//256, centres=True)),
            ("defect", clock.mixed_wave(n, n//256-1, -n//256, 1, centres=True)),
            ("two", clock.material_wave(n, slopes, (0, 0, 0))),
            ("removed", clock.material_wave(n, slopes, (0, 0, 0), True)),
        ]:
            got = wave_times(base, n)
            rows, error = prices(base, n, marks, got)
            test_errors(n, name, got, error, 4*LEVELS[-1])
            if name == "vacuum":
                check(not any(x for row in rows for x in row), "exact vacuum zeros")
                check(abs(got["Riemann"][1, 2]+4) < F(50, n*n), "nonzero curvature")
            if name == "two":
                check(any(x for row in rows for x in row), "nonzero finite matter residual")
            if name in ("two", "removed"):
                same[name] = got
            if name in ("defect", "removed"):
                target = 2 if name == "defect" else charge
                check(all(abs(x+target) < F(1, n*n) for x in rows[1]) and
                      all(abs(x-target) < F(1, n*n) for x in rows[5]), "two different entries")
        a, b = same["two"], same["removed"]
        check(a["Riemann"] == b["Riemann"], "same metric")
        check(abs(b["E_uu"]-a["E_uu"]-charge) < F(1, n*n), "only the matter changes")


def local_times(base, n, m):
    """Seven short geodesics from a mesh, with no field equations."""
    r = mp.mpf(1)/m
    origin = mp.zeros(4, 1)
    axes = [mp.eye(4)[:, a] for a in range(4)]
    metric = mp.diag([1, -1, -1, -1])

    @lru_cache(None)
    def sample(site):
        record = base(site)
        e = mp.matrix([list(record[j:j+4]) for j in range(0, 16, 4)])/n**6
        phi = [mp.log(mp.mpf(x)/n**6) for x in record[64:66]]
        return e, e.T*metric*e, phi

    def at(x):
        return sample(tuple(2*int(mp.nint(n*s)) for s in x))

    def connection(x):
        _, g, _ = at(x)
        dg = [(at(x+r*y)[1]-at(x-r*y)[1])/(2*r) for y in axes]

        def bilinear(v, w):
            normal = mp.matrix([mp.fdot(v, d*w) for d in dg])
            part = sum((v[j]*dg[j]*w+w[j]*dg[j]*v for j in range(4)), origin)
            return mp.lu_solve(g, (part-normal)/2)
        return bilinear

    e, g, _ = at(origin)
    c = connection(origin)
    diff = [(connection(r*y), connection(-r*y)) for y in axes]
    points, fields = [], []
    for i, ray in enumerate(V):
        v = mp.lu_solve(e, mp.matrix(list(map(int, ray))))
        a = c(v, v)
        b = sum((v[j]*(p(v, v)-q(v, v)) for j, (p, q) in enumerate(diff)), origin)/(2*r)
        jerk = 2*c(v, a)-b
        x = [v*t-a*t**2/2+jerk*t**3/6 for t in (-r, -r/2, r/2, r)]
        points.append(x)
        if i < 5:
            fields.append([at(z)[2] for z in x])

    def duration(x, y):
        d = y-x
        avg = (at(x)[1]+4*at((x+y)/2)[1]+at(y)[1])/6
        a = c(d, d)
        return mp.fdot(d, avg*d)-mp.fdot(a, g*a)/12

    def pair(i, j, k):
        # Use the same two lines with the temporal roles reversed too.
        return (duration(points[i][k], points[j][-k-1])
                + duration(points[j][k], points[i][-k-1]))/2

    chords = {(i, j): [pair(i, j, k) for k in (0, 1)] for i, j in LINKS}
    return read(r, chords, fields)


def diagnostics(marks):
    mp.dps = 170
    for m in LEVELS:
        n = m**4
        for name in ("line", "circle", "transverse", "radiation", "extra"):
            base = issued_base(name, n)
            got = local_times(base, n, m)
            _, error = prices(base, n, marks, got)
            test_errors(m, name, got, error, LEVELS[-1])
            if name == "extra":
                check(abs(got["E_uu"]-Q(15, 16))*m**2 < 700, "energy test")
            if name == "circle":
                check(abs(got["E_uu"]) < F(50, m*m) and max(map(abs, got["wave"])) > Q(1, 3),
                      "scalar equation independent of energy")


if __name__ == "__main__":
    calibrated()
    markers = clock.literal_retention()
    compare(markers)
    diagnostics(markers)
    print(9*len(LEVELS)*148, "signed price responses checked.")
