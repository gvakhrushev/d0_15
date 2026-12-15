"""JQ: compare spans on the original seven conditional report laws.

PC13-20 on the rational two-cell fixture of check_masked_full42. The
reference equality is a test of laws, not equality of two sampled bits.
The two comparison runs require the same blind reader, independent
selectors, identical visibility and paid re-preparations. Neither their
admission nor a requirement to perform this test is inferred here.
"""
from mpmath import mp
import sympy as sp

from check_exchange_controls import sc6, visibility
from check_masked_full42 import (Fh, base, chart, delta, epsilon,
                                 h, moments, need, p, ready, report, rf, rho, rq, z)


mp.dps = 180
P0 = report(0, 0)[0]
s_ref = 16


def equal(x, y, label):
    need(abs(x-y) < mp.mpf("1e-110"), label)


def identities():
    """Polynomial identities for arbitrary currents, before PF averaging."""
    x, E, w, Z, R = sp.symbols("x E w Z R")
    length = 4*E*(1+x)*(1-E*(1+x))
    A = length+(1-length)*w
    P = R*(Z*(A+w)-Z**2*A*w)
    need(sp.expand(P-P.subs(x, -x)-2*x*P.diff(x).subs(x, 0)) == 0,
         "PC14 exact horizontal span, including common READY")
    X, Y, a, b, c = sp.symbols("X Y a b c")
    cross = Y*(a-c)+X*(b-c)
    need(sp.expand(cross-X*(a+b-2*c)-(Y-X)*(a-c)) == 0,
         "all-field reduction at matching")
    # At a null pair a=b=c the span variation vanishes, as in PC20.
    need(cross.diff(X).subs(b, c) == cross.diff(Y).subs(a, c) == 0,
         "reference responses at zero currents")
    # For a fixed anonymous reader even the other two truth-table entries
    # are irrelevant. A nonzero contrast e10-e01 must be tested separately.
    e00, e01, e10, e11 = sp.symbols("e00 e01 e10 e11")

    def reader(u, v):
        return (1-u)*((1-v)*e00+v*e01)+u*((1-v)*e10+v*e11)

    need(sp.expand(reader(a, b)-reader(b, a)-(a-b)*(e10-e01)) == 0,
         "order comparison for arbitrary fixed effects entry by entry")


def compare(u, v):
    # Independent AB and BA selector words, each of mass p^3. No conditioning.
    return p**3*(u+(1-v))


def slots(x, y):
    return (report(0, y)[0], report(0, -y)[0], P0,
            report(x, 0)[0], report(-x, 0)[0])


def detector(x, y):
    yp, ym, _, xp, xm = slots(x, y)
    A, B = compare(xp, xm), compare(yp, ym)
    gap = compare(A, B)-compare(B, A)
    equal(gap, 2*p**6*((xp-xm)-(yp-ym)), "blinded order reversal")
    return gap


def reference(y):
    # y is free. No a priori aspect ratio in this computation.
    Y = report(0, y)[0]-report(0, -y)[0]
    x = Y/(2*rf)
    need(0 < x < epsilon*Fh/(2*s_ref**2), "strict PC18 bracket")
    equal(detector(x, y), 0, "equal spans")
    need(compare(1, 0) > compare(0, 1), "nonzero oriented reader contrast")
    # Solve the same equation by comparing the two blinded outputs only.
    # PC15 gives a strictly increasing geometric parameterization.
    t = h/2
    ca, sa = (1+t*t)/(1-t*t), 2*t/(1-t*t)

    def arc(v):
        F = 2*sa*v*(1+ca*v*v)/(h*h*(1+v*v)**2)
        return epsilon*F/s_ref**2

    lo, hi = mp.mpf(0), h/20
    need(detector(arc(lo), y) < 0 < detector(arc(hi), y), "opposite orders")
    for _ in range(395):
        mid = (lo+hi)/2
        if detector(arc(mid), y) > 0:
            hi = mid
        else:
            lo = mid
    equal(arc(mid)/x, 1, "blinded calibration recovers PC14")
    # Reconstruct both signed PC15 and PC19 references on the full CAR
    # trace, including the inverse density and the forward matter signs.
    e = s_ref*chart.I/mp.sqrt(rho)
    for sign in (1, -1):
        U = [chart.cayley(h*chart.L[1]), chart.cayley(2*sign*mid*chart.L[3]),
             chart.I, chart.I]
        fg = dict(e=e, U=U, v=mp.zeros(2, 4))
        f, m, _ = moments([fg, fg], 0)
        equal(epsilon*f/rho, sign*x, "signed PC15")
        equal(m, 0, "zero reference matter")
        gradients = mp.zeros(2, 4)
        gradients[0, 1 if sign > 0 else 0] = s_ref*mp.sqrt(y/epsilon)
        mg = dict(e=e, U=[chart.I]*4, v=gradients)
        f, m, _ = moments([mg, mg], 0)
        equal(f, 0, "flat PC19")
        equal(-epsilon*m/rho, sign*y, "signed PC19")
    return x, Y


def cubic(y):
    # The old linear approximation appears only in this negative control.
    def residual(d):
        yp, ym, _, xp, xm = slots((rq/rf)*d, d)
        return (xp-xm)-(yp-ym)

    gap = residual(y)
    need(0 < gap and detector((rq/rf)*y, y) > 0, "linear aspect misses calibration")
    # The y polynomial has degree eight. Extract its cubic independently.
    u, L = p, 4*p*p*(1-p*p)
    B = [4*u*u*(1-u*u), 8*p*p*u*(1-2*u*u), 4*p**4*(1-6*u*u), -16*p**7]
    r3 = (z*(2-L)-z*z*L)*B[3]-2*z*z*(1-L)*(B[0]*B[3]+B[1]*B[2])
    need(abs(gap/y**3+2*ready*r3) < mp.mpf("1e-40"), "nonzero cubic coefficient")
    print("delta", mp.nstr(y, 12), "raw span defect", mp.nstr(gap, 12),
          "defect/delta^3", mp.nstr(gap/y**3, 12))


def rows(x, y, span):
    refs = slots(x, y)
    gain = visibility*span*epsilon*rf
    need(gain > 0, "positive PC20 event gain")
    # Only at zero currents do the exact first variations have the PC20
    # ratio. Test the two independent directions without dividing by a
    # reference contrast to choose the detector.
    dt = mp.mpf("1e-28")
    for df, dm in ((1, 0), (0, 1)):
        pf = report(1j*dt*epsilon*df/rho, 0)[0]
        pq = report(0, -1j*dt*epsilon*dm/rho)[0]
        normalized = rho*mp.im(sc6(pf, pq, refs))/dt/gain
        need(abs(normalized-(df-rq/rf*dm)) < mp.mpf("1e-82"), "PC20 at the origin")
    point = [mp.mpf(i%7-3)/10000 for i in range(42)]
    max_error, moving = 0, [0, 0]
    for i in range(42):
        trial = point.copy()
        trial[i] += 1j*dt
        nodes = chart.fields(trial, h, base)
        full, short = 0, 0
        for j in range(2):
            f, m, _ = moments(nodes, j)
            pf = report(epsilon*f/rho, 0)[0]
            pq = report(0, -epsilon*m/rho)[0]
            left = sc6(pf, pq, refs)
            right = visibility*(4+span*(pf+pq-2*P0))
            equal(left, right, "literal SC6 and equal-span reduction at each SITE")
            moving[j] += int(abs(mp.im(left)/dt/gain) > mp.mpf("1e-40"))
            full += h**4*rho*left
            short += h**4*rho*right
            max_error = max(max_error, abs(mp.im(left-right)/dt/gain))
        max_error = max(max_error, abs(mp.im(full-short)/dt/gain))
        need(abs(mp.im(full)/dt/gain) > mp.mpf("1e-16"), "off-shell field direction")
    need(max_error < mp.mpf("1e-100"), "normalized 42 rows")
    print("event gain", mp.nstr(gain, 12), "active site rows", moving,
          "max normalized error", mp.nstr(max_error, 6))


if __name__ == "__main__":
    identities()
    # A test material amplitude fixed by the common reference envelope.
    # Also check the original PC16 choice delta/4 separately.
    for d in (epsilon*Fh/(128*s_ref**2), delta/4):
        angle, span = reference(d)
        cubic(d)
        rows(angle, d, span)
    print("Blinded exchange, PC14-19 and two-site off-shell derivatives. GR_closed=false")
