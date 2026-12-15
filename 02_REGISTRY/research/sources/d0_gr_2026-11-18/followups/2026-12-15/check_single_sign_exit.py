"""Two paid pulse trains around one paired-CX body, before recording.

Exact integer angle certificates, then high-precision RC3 checks at
the actual residual angles. Fixed leaf support, scalar returns and a
per-call Lipschitz hypothesis for the exit tariff only.
"""
from mpmath import mp

import check_single_sign_clock_gauge as clock
from check_single_sign_clock_gauge import need
from check_single_sign_synchronous import Dyadic, exponents


def exits():
    # theta/pi = 1/4-atan((1-a)/(1+a))/pi. Outward integer enclosure.
    iv = Dyadic(7000)
    R, S = iv.rational, iv.scale
    a = iv.sqrt(iv.div(iv.sub(iv.sqrt(R(5)), R(1)), R(2)))
    z = iv.div(iv.sub(R(1), a), iv.add(R(1), a))
    need(0 < z[0] <= z[1] < S//8, "arctan reduction")
    power, z2, total = z, iv.mul(z, z), R(0)
    for j in range(1200):
        t = 2*j+1
        term = (power[0]//t, -(-power[1]//t))
        total = iv.add(total, term if j % 2 == 0 else iv.neg(term))
        power = iv.mul(power, z2)
        if power[1] <= 1:
            break
    need(power[1] <= 1, "alternating remainder")
    lo, hi = iv.sub(R(1, 4), iv.div((total[0]-1, total[1]+1), iv.pi()))
    x, y = lo+hi, 2*S
    a, b, c, d = 0, 1, 1, 0
    while d < 2**3301:
        k, rem = divmod(x, y)
        x, y = y, rem
        a, b, c, d = c, d, k*c+a, k*d+b
    result = []
    for bit, bound in ((0, 577), (1, 74)):
        u = ((-d-4*bit*c+4)//8*pow(c, -1, d)) % d
        n = 2*u+1+bit
        period = ((1-n)*lo-S//4+S)//(2*S)
        err = max(abs((1-n)*x-S//4-2*S*period) for x in (lo, hi))
        need(0 < n < 2**3303 and 22*err*1000*2**3300 < 7*S*bound,
             "backward passive target at exit")
        result.append(n)
    return result


def pairs():
    ms, ns = exponents(), exits()
    # The entire pulse after the paired body is forward G_ell. The
    # former JU29 length includes reversals internal to that body.
    need(max(ms)+max(ns)+2*2**4182 < 2**7502, "JU29 plus both pulses")
    need({(m+n) % 2 for m in ms for n in ns} == {0, 1}, "either body parity")
    with mp.workprec(15600):
        theta = mp.atan(mp.sqrt((mp.sqrt(5)-1)/2))

        def error(k):
            x = k*theta-mp.pi/4
            return x-2*mp.pi*mp.nint(x/(2*mp.pi))

        return [(m, n, error(m+1), error(1-n), theta-mp.pi/4)
                for m in ms for n in ns]


def data():
    # Reuse the literal finite 17-G paired body, excluding the former
    # 19-G preparation. X_ell sectors are unnormalized |0> +/- |1>.
    body = clock.word(True)[19:]
    need(sum(g[0] == "G" for g in body) == 17, "short body")
    p = (mp.sqrt(5)-1)/2

    def value(u):
        return mp.polyval(u[::-1], mp.sqrt(p))/mp.sqrt(p)

    # Original prepared(i) includes one extra factor a at ell=0.
    old = range(clock.ELL)
    vectors = []
    for sign in (1, -1):
        inputs = {i: clock.prepared(i) for i in old}
        inputs.update({i+clock.ELL: u if sign > 0 else clock.neg(u)
                       for i, u in list(inputs.items())})
        out = clock.forward(body, inputs)
        for i in old:
            u = out.get(i, clock.zero)
            need(out.get(i+clock.ELL, clock.zero) == (u if sign > 0 else clock.neg(u)),
                 "diagonal body on ell")
            if clock.label(i) == 2:
                need(u == clock.zero, "structurally empty 11 in both sectors")
        vectors.append([value(out.get(i, clock.zero)) for i in old])
    passive = [value(clock.prepared(i)) for i in old]
    return vectors[0], vectors[1], passive


def dot(x, y):
    return mp.fsum(mp.conj(u)*v for u, v in zip(x, y))


def check(case, rows):
    m, n, e, d, unbalanced = case
    need((m+n+17) % 2 == 0, "RC1 parity")
    need(abs(e) < mp.ldexp(1, -7500) and abs(d) < mp.ldexp(1, -3300),
         "residuals at the certified integers")
    # A unit Lipschitz price on the incoming reduced ell state in
    # trace distance differs by <= |sin(e)| from the fixed reference
    # G^j|+> at every j<n. No field cost bound for the initial pulse
    # or for arbitrary joint tariffs follows. The reference sum remains.
    need(n*abs(mp.sin(e)) < mp.ldexp(1, -4197), "exit work per Lipschitz unit")
    A, B, j = rows
    z, r = mp.mpf(1)/3, 4
    C = r*z/(1-z)
    delta = 2*abs(e)+abs(d)
    tol = mp.ldexp(1, -8200)
    ids = [[i for i in range(len(A)) if clock.label(i) == b] for b in (0, 1)]

    def rc3(x, y, direction, alter_minus=False):
        # Rotate the passive reference back across the exit. Increasing
        # the physical exit angle decreases y. The leaf projector is
        # unchanged by the exit rotation, unlike its passive overlap.
        c, s, u, v = mp.cos(x), -mp.sin(x), mp.cos(y), -mp.sin(y)
        h = dh = total = drift = 0
        for leaf in ids:
            active, active_dot, ref, ref_dot = [], [], [], []
            for i in leaf:
                minus = B[i]
                if alter_minus:
                    # A separate finite test. The minus sector has a
                    # unitary permutation and phases. The plus sector
                    # stays fixed, as does the structural dark leaf.
                    minus = (1j)**(i+1)*B[{0: clock.H, clock.H: 0}.get(i, i)]
                a, b = c*A[i], s*minus
                active.extend((a, b))
                ref.extend((u*j[i], v*j[i]))
                da = db = du = dv = 0
                if direction == "entry":
                    da, db = s*A[i], -c*minus
                elif direction == "exit":
                    du, dv = -v*j[i], u*j[i]
                elif direction == "hidden":
                    # Any finite unitary leaving + untouched has only
                    # the -- block free. Test a nonconstant phase.
                    db = 1j*b
                elif direction == "mixed":
                    # A skew-Hermitian tangent, zero ++ block, norm <=1.
                    # Swap addresses 0 and 10 as well, so the derivative
                    # of the actual leaf mass cannot be dropped.
                    need(not alter_minus, "mixed test uses the original body")
                    t = {0: clock.H, clock.H: 0}.get(i, i)
                    k = (1+1j)/4
                    da, db = -mp.conj(k)*s*B[t], k*c*A[t]+1j*b/3
                active_dot.extend((da, db))
                ref_dot.extend((du, dv))
            F = dot(active, active).real
            need(F >= mp.mpf(1)/4, "occupied scalar leaf")
            total += F
            N = dot(ref, active)
            dN = dot(ref_dot, active)+dot(ref, active_dot)
            dF = 2*dot(active, active_dot).real
            drift += abs(dF)
            h += abs(N)**2/F
            dh += (2*(mp.conj(N)*dN).real-abs(N)**2*dF/F)/F
        need(abs(total-1) < tol, "no omitted occupied leaf")
        if direction == "mixed" and x:
            need(drift > tol, "nonzero denominator variation")
        # L=2r. The (1-z)^(L-r) factor is retained.
        J = -r*mp.log(1-z)-r*mp.log(1-z+z*h)
        return h, J, -r*z*dh/(1-z+z*h)

    h0, J0, _ = rc3(0, 0, None)
    h, J, _ = rc3(e, d, None)
    need(abs(rc3(0, 0, None, True)[1]-J0) < tol, "unobserved unitary freedom")
    for direction in ("entry", "exit"):
        need(abs(rc3(0, 0, direction, True)[2]) < tol, "independent turns after a unitary")
    # Per leaf the conditional mixing angle is
    # atan(sqrt(f_minus/f_plus)*tan(e)), of size <=2|e| for f_plus>=1/4.
    need(abs(h-h0) <= delta**2 and abs(J-J0) <= C*delta**2, "quadratic return")
    for direction, bound in (("entry", 4*delta), ("exit", 2*delta),
                             ("mixed", 25*abs(e)+5*abs(d)), ("hidden", 2*delta)):
        need(abs(rc3(0, 0, direction)[2]) < tol, "ideal stationarity")
        need(abs(rc3(e, d, direction)[2]) <= C*bound, "actual first variation")
    # Without the paid exit, the entry and mixed directions remain visible.
    for direction in ("entry", "mixed"):
        need(abs(rc3(0, unbalanced, direction)[2]) > mp.mpf("1e-4"),
             "one-pulse hostile control")


if __name__ == "__main__":
    with mp.workprec(8800):
        entries = pairs()
        rows = data()
        for entry in entries:
            if (entry[0]+entry[1]) % 2:
                check(entry, rows)
    print("Both exit parities, paired 17-G body, scalar RC3 and independent tangents verified.")
    print("n < 2^3303, JU29 with pulses < 2^7502 calls. Conditional. GR_closed=false")
