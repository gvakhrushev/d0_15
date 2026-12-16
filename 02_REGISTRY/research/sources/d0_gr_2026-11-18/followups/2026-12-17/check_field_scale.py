"""KW4--7 / LB163--166. Rational tests of a movable price scale.

u,v are displacements of two independent bit probabilities from p^2,
where 1/3 < p^2 < 1/2. a,n are independent apparatus and internal axes.
These are local model prices, not prescriptions for the D0 action.
The primal norm is max, the dual norm is sum. No native implementation,
uniform gain in a refinement limit, or permission to move centers is assumed.
"""
from fractions import Fraction as Q
from itertools import product
from math import comb


def need(ok, label):
    if not ok:
        raise ArithmeticError(label)


def norm(row):
    return sum(map(abs, row))


def move(x, j, h):
    return tuple(y+(h if i == j else 0) for i, y in enumerate(x))


def secants(price, x, h):
    return tuple((price(move(x, j, h))-price(move(x, j, -h)))/(2*h)
                 for j in range(len(x)))


def ordered(A, B, C, m):
    # Each axis is affine individually, allowing exact central differences.
    def J(x):
        u, v, a, n = x
        return A*u+B*v+C*u*v+(2*A+u)*a+(2*B+v)*n

    def P(x):
        return J(x)**m

    return J, P


O = (Q(0),)*4
STEPS = tuple(Q(1, 2**i) for i in range(3, 9))


def shifted(A, B, C, m, t):
    J, P = ordered(A, B, C, m)
    x = (t, t, Q(0), Q(0))
    y = J(x)
    linear = A+B
    floor = abs(linear)*t/2 if linear else abs(C)*t*t
    need(not linear or abs(C)*t <= abs(linear)/2, "small common shift")
    need(abs(y) >= floor > 0, "positive separation from the flat price value")
    g, gmin = m*y**(m-1), m*floor**(m-1)
    need(g >= gmin > 0, "actual scale and certified lower bound")
    # An independent interval check. The secant on [t/2,t] bounds the
    # slope somewhere by |Delta P| / max|J'| / (t/2), not at every point.
    xhalf = tuple(v/2 for v in x)
    lo, hi = sorted((abs(J(xhalf)), abs(y)))
    M = abs(linear)+2*abs(C)*t
    need(0 < abs(P(x)-P(xhalf))/(M*t/2) <= m*hi**(m-1), "mean value bound")
    need(lo > 0 and J(xhalf)*y > 0, "one side of the flat point")

    h = t**4
    need(t+h < Q(1, 4), "all displaced probabilities are interior")
    D = (A+C*t, B+C*t, 2*A+t, 2*B+t)
    need(secants(J, x, h) == D, "all four independent J rows")
    row = secants(P, x, h)
    # Gamma_J is a model calibration, kept distinct from the price slope.
    gamma = t if A == B == 0 else Q(1)
    gain = g*gamma
    need(1 <= norm(D)/gamma <= 16, "nondegenerate normalized J row")
    coeff = Q(2**(m-1)-m, m)
    bound = Q(0)
    for d, value in zip(D, row):
        r = h*d/y
        need(abs(r) < 1, "local calibration window")
        exact = d*sum(Q(comb(m,j), m)*r**(j-1) for j in range(3, m+1, 2))
        need(value/g-d == exact, "exact normalized central secant error")
        bound += abs(d)*coeff*r*r/gamma
    err = norm([w/gain-d/gamma for w, d in zip(row, D)])
    need(err <= bound, "dual secant error")

    # The two values in every comparison are separately allowed errors eta.
    # Noise is chosen with signs making all errors add in the dual norm.
    eta = gmin*gamma*h*t**3
    noisy = []
    for j, (w,d) in enumerate(zip(row,D)):
        sign = 1 if w/gain >= d/gamma else -1
        plus = P(move(x,j,h))+sign*eta
        minus = P(move(x,j,-h))-sign*eta
        noisy.append((plus-minus)/(2*h*gain)-d/gamma)
    need(norm(noisy) == err+4*eta/(h*gain), "two-endpoint error, all axes")
    # Test a deteriorating recovery map with norm 1/t.
    estimate = (1+1/t)*(bound+4*eta/(h*gmin*gamma))
    need((1+1/t)*norm(noisy) <= estimate, "lifted budget")
    return estimate


def missing_rows(A, B, C, m):
    J, P = ordered(A, B, C, m)
    t = STEPS[0]
    corners = [(i*t,j*t,Q(0),Q(0)) for i,j in product((-1,1), repeat=2)]
    values = [J(x) for x in corners]
    need(min(values) <= -abs(C)*t*t and max(values) >= abs(C)*t*t, "LB165")
    need(min(map(P,corners)) < P(O) < max(map(P,corners)), "strict order, flat slope")
    need(all((J(x) <= J(y)) == (P(x) <= P(y)) for x in corners+[O]
             for y in corners+[O]), "KW same order including ties")

    def U(x):
        u,v,a,n = x
        return a+u*(v*v-t*t)

    need(all(P(x)+U(x) == P(x) for x in corners+[O]), "identical five prices")
    need(secants(U,O,t**4) == (-t*t,0,1,0), "unseen field and apparatus rows")
    # Even equality on the entire SAM plane cannot control a transverse row.
    def alternative(x):
        return P(x)+x[3]

    for r in STEPS:
        x = (r,r,Q(0),Q(0))
        a, b = secants(P,x,r**4), secants(alternative,x,r**4)
        need(alternative(x) == P(x) and
             tuple(y-z for y,z in zip(b,a)) == (0,0,0,1), "internal drift")


def unshifted(m):
    J, P = ordered(1,2,3,m)
    # At J=0 the costs remain strictly ordered, but D P=0 and D J != 0.
    # No common rescaling of the two equal-step secants can repair them.
    minimum = Q(2**m-2,2**m+1)
    for h in STEPS:
        d = secants(J,O,h)[:2]
        actual = secants(P,O,h)[:2]
        need(d == (1,2) and actual == (h**(m-1),(2**m)*h**(m-1)), "flat KW rows")
        a,b = actual
        # |b*d0-a*d1| <= (a+b)*max_i |d_i-lambda*actual_i| for every lambda.
        need((b*d[0]-a*d[1])/(a+b) == minimum > 0, "uniform rescaling obstruction")
        best = (d[0]+d[1])/(a+b)
        need(max(abs(di-best*wi) for di,wi in zip(d,actual)) == minimum, "sharp floor")
    # At A+B=0 a common displacement produces only quadratic J even
    # though the center is regular. h=t^2 then need not be small enough.
    J, P = ordered(1,-1,1,m)
    for t in STEPS:
        x = (t,t,Q(0),Q(0))
        h = t*t
        g = m*J(x)**(m-1)
        need(secants(P,x,h)[0]/g-secants(J,x,h)[0] >= Q(comb(m,3),m),
             "step as large as price displacement fails")


def original_kw7():
    # Divide the KW5 action by d=2*lambda*b*c and write h for the
    # physical half-step divided by 2*b. The normalized secant slopes
    # of the cube are C*sqrt(5),-D after removing d^3*half_step^2.
    # Keep sqrt(5) symbolic. In units of |d| the sharp max-norm floor is
    # (D-5*C)*sqrt(5)/(C*sqrt(5)+D), exceeding 1 even at finite step.
    for h in STEPS+(Q(0),):
        C, D = 5+3*h*h, 125+375*h*h
        need(D > 6*C and 5*(D-6*C)**2 > D**2, "KW7 positive bound by squaring")
        if not h:
            need((D-5*C, C, D) == (100,5,125), "literal KW7 limit")


def main():
    original_kw7()
    cases = {"critical":(0,0,2), "regular":(1,2,-3), "cancelling":(1,-1,1)}
    for m in (3,5,9):
        unshifted(m)
        for name, abc in cases.items():
            missing_rows(*abc,m)
            estimates = [shifted(*abc,m,t) for t in STEPS]
            need(all(y < x for x,y in zip(estimates, estimates[1:])), "shrinking budget")
            need(estimates[-1] < Q(1,10000), "small lifted error at 1/256")
            print(name, "power", m, "positive gain and lifted error < 1/10000 at t=1/256")
    print("Unshifted KW, hidden rows and overlarge secants detected.")


if __name__ == "__main__":
    main()
