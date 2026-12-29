"""Check moments, transport cancellation and all ring powers in (1899)-(1912)."""
from fractions import Fraction as Q

import sympy as s


def moments():
    # Signed measure with the same first moments as the smooth kernel.
    delay = (Q(5,4), Q(7,4))
    weights = (Q(7,2), -Q(5,2))
    assert sum(weights) == 1 and sum(q*p for q,p in zip(delay, weights)) == 0
    t,r,u = s.symbols('t r u')
    hor = lambda v: sum(q*v.subs(t,t-r*p) for q,p in zip(weights, delay))
    assert s.expand(hor(u*t+1)-u*t-1) == 0
    assert s.expand(s.diff(hor(u*t+1),r)) == 0
    print("moments", *(sum(q*p**k for q,p in zip(weights,delay)) for k in range(3)))
    # General scalar principal part with matrix lower coefficients.
    # Coefficient of a' for the unsmoothed linear-in-time mode.
    A, D = (s.Function(name)(r) for name in ('A','D'))
    g, m, n = s.symbols("g m n")
    P = lambda v: s.diff(v,t,2)+2*g*s.diff(v,r,t)-s.diff(v,r,2)+m*s.diff(v,t)+n*v
    a = s.Function('a')(t)
    product = P(A*a+D*s.diff(a,t)).expand().coeff(s.diff(a,t))
    relation = s.expand(P(t*A+D)-t*P(A))
    assert s.simplify(product-relation) == 0
    print("coefficient of a' minus stationary generalized mode equation =", s.simplify(product-relation))


def worst(x, zone):
    # x = log_L R. All the maxima below are convex piecewise linear.
    e, ep = Q(-5,2), Q(-3)
    B = (Q(1,2), Q(3,2)-x, Q(3,2)-2*x)[zone]
    C = max(-3+2*x, -2, Q(-11,4)+x)
    slow = max(ep, 2+ep-2*x, 2+e-3*x, e-x)
    jfast = max(3*x-3+slow,2*x-3+e)
    hfast = max(x-2, x+Q(-11,4), -x-2, 2*x-3, Q(-11,4), -x-2)+e
    lin = Q(1,2)+B+C+e
    quad = Q(1,2)+2*B+2*e
    mixed = max(x,x+B)+2*e
    return [v-e for v in (jfast,hfast,lin,quad,mixed)]


def check():
    a = Q(2,3)
    bounds = []
    for zone, corners in enumerate(((Q(0),a),(a,a),(a,Q(1)))):
        maxima = [max(values) for values in zip(*(worst(x,zone) for x in corners))]
        assert max(maxima) <= -Q(1,3)
        bounds.extend(maxima)
        print("zone",zone,"relative powers",*(str(v) for v in maxima))
    assert Q(-5,2)+max(bounds) == Q(-17,6)
    print("total power",Q(-5,2)+max(bounds))
    for c in (Q(1,2),Q(3,5),Q(2,3),Q(3,4),Q(1)):
        loss=max(worst(c,1))
        print("cut radius exponent",c,"gain",-loss)
    assert max(worst(Q(1,2),1)) == 0
    assert max(worst(Q(1),1)) == 0
    # The temporal correction uses two derivatives of the retarded
    # regular part and the shift in the initial velocity.
    assert 3-3+Q(-5,2) > Q(-17,6)
    print("without sharper time bound, relative power at R=L = 0")


if __name__ == "__main__":
    moments()
    check()
