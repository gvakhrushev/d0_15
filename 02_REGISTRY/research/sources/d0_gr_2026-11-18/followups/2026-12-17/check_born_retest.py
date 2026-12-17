"""Bounds for the physical retest on a finite scalar instrument, LB174-189.

No continuum assertion. Rational checks use exact arithmetic. Decimal checks
use the actual golden constants with a separate numerical tolerance.
"""
from decimal import Decimal as D, ROUND_CEILING, localcontext
from fractions import Fraction as F
from itertools import product
from math import comb


def need(ok, what):
    if not ok:
        raise ArithmeticError(what)


def dot(x, y):
    return sum(a*b for a, b in zip(x, y, strict=True))


def effects():
    # Exact real two-bit table. Test the full pulled-back matrix, not only a
    # mean on the originally prepared column.
    v = (F(1, 2),)*4
    q = (F(2, 5), F(7, 16), F(23, 50), F(12, 25))
    p = dot(v, [a*b for a, b in zip(v, q)])
    d = [(x-p)*a for x, a in zip(q, v)]
    e = (tuple(1-x for x in q), q)
    retest = [[sum(v[i]*v[j]*r[i]*r[j]/s for r, s in zip(e, (1-p, p)))
               for j in range(4)] for i in range(4)]
    for i, j in product(range(4), repeat=2):
        need(retest[i][j] == v[i]*v[j] + d[i]*d[j]/(p*(1-p)), "LB175")
    need(dot(d, d) > 0 and dot(d, d) <= p*(1-p), "nontrivial loss")
    for x in product(range(-2, 3), repeat=3):
        u = x+(-sum(x),)
        t = 2*dot(u, d)
        need(dot(v, u) == 0, "orthogonality")
        need(4*p*(1-p)*dot(u, [dot(r, u) for r in retest]) == t*t, "LB176")
        if dot(u, u):
            # A different retest which accepts all states cannot lower the loss.
            need(4*p*(1-p)*dot(u, u) >= t*t, "larger effect")

    # A retained fine bit distinguishes two orthogonal tangent components
    # even when neither of the two original outcomes has any first variation.
    masses = (F(3, 10), F(3, 10), F(1, 5), F(1, 5))
    slopes = (F(1, 5), F(-1, 5), F(1, 10), F(-1, 10))
    fine = sum(t*t/p for t, p in zip(slopes, masses))
    coarse = sum(sum(slopes[j:j+2])**2/sum(masses[j:j+2]) for j in (0, 2))
    need(coarse == 0 and fine == F(11, 30), "LB178 additional loss")
    print("LB175-178 exact, 125 tangents, fine additional loss", fine/4)


def close(x, y, tol=D("1e-50")):
    need(abs(x-y) < tol, f"numeric mismatch {x} vs {y}")


def golden():
    p = (D(5).sqrt()-1)/2
    v = p.sqrt(), p
    a, b = v[0], p*v[0]
    c0 = 2*a*p
    close(dot(v, v), 1)
    for q in (p*p, D("0.421"), D("0.5")):
        x, y = (1-q).sqrt(), q.sqrt()
        for sign in (1, -1):
            d = a*x+sign*b*y
            need(d >= (p/2).sqrt()*(1-p)-D("1e-60"), "LB184 floor")
            slope = (a/x-sign*b/y)/d
            need(slope >= (1-a)/(1+p), "LB184 sign")
            h = D("1e-22")
            cold = lambda t: (a*(1-t).sqrt()+sign*b*t.sqrt())**2
            close((cold(q-h)-cold(q+h))/(2*h*cold(q)), slope, D("1e-38"))
            for z0, z1 in ((D(1), D(1)), (D("0.96"), D("0.99"))):
                actual = a*x*z0 + sign*b*y*z1
                bound = a*x*(1-z0)+b*y*(1-z1)
                need(abs(actual-d) <= bound+D("1e-60"), "LB185")
        need(2*a*b*x*y > 0, "relative phase row at pi/2")
        need(a*x-b*y > 0 and (a*x-b*y)**2 < (a*x+b*y)**2, "unequal gains")

    # The Hessian term forbids exact recovery even when the field gradient vanishes.
    for slope in (0, 1):
        for k in (2, 4, 8, 12):
            s = D(10)**-k
            base = D("0.425")
            vals = []
            for i, j in product(range(2), repeat=2):
                x, y = i-p*p, j-p*p
                q = base+s*s*x*y+s*slope*x
                vals.append((v[i]**2*v[j]**2, q))
            mean = sum(w*q for w, q in vals)
            var = sum(w*(q-mean)**2 for w, q in vals)
            close(var, p**3*s**2*slope**2+p**6*s**4, D("1e-61"))
            need(var > 0, "LB182 finite obstruction")
            close(var/s**2, p**3*slope**2+p**6*s**2, D("1e-47"))

    # LB189 over shrinking scales including a vanishing derivative and a plateau.
    for t in (D(0), D("0.3"), D(1), D("1.75")):
        for h in (4, 5, 9, 20, 38):
            scale = D(2)**(-h)
            n = int((1/(c0*scale)**2).to_integral_value(rounding=ROUND_CEILING))
            dx = c0*scale*t/2
            x, y = D("0.44")+dx, D("0.44")-dx
            need(p*p <= y <= x <= D("0.5"), "collar")
            aff = (x*y).sqrt()+((1-x)*(1-y)).sqrt()
            low = 1-aff**n
            high = (1-aff**(2*n)).sqrt()
            tol = D("1e-46")
            need(t*t/(2+t*t)-tol <= low <= high+tol, "critical lower")
            need(high <= t/p+tol, "critical upper")
            if h == 4:
                def mass(k, a):
                    return comb(n, k)*a**k*(1-a)**(n-k)
                tv = sum(abs(mass(k, x)-mass(k, y)) for k in range(n+1))/2
                need(low-tol <= tv <= high+tol, "full record variation")
    print("LB182-189 numeric, golden signs, phase, Hessian and finite laws checked")


if __name__ == "__main__":
    effects()
    with localcontext() as ctx:
        ctx.prec = 88
        golden()
