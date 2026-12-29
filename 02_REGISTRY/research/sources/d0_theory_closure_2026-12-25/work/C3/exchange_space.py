"""Exact finite Fourier test of (1248), and a moving affine projection.

The independent variables have period 2*pi. The time integral runs only
to pi/2. These are algebraic checks, not vacuum initial data.
"""
import sympy as s

I = s.I


def add(*args):
    result = {}
    for a in args:
        for ij, weight in a.items():
            result[ij] = result.get(ij, 0)+weight
    return {ij: s.expand(w) for ij, w in result.items() if s.expand(w) != 0}


def mul(*args):
    out = {(0, 0): 1}
    for arg in args:
        out = add(*({(i+p, j+q): w*b for (i, j), w in out.items()}
                    for (p, q), b in arg.items()))
    return out


def scale(a, c):
    return {key: c*w for key, w in a.items()}


def dx(a):
    return {(p, q): I*p*b for (p, q), b in a.items() if p}


def dt(a):
    return {(p, q): I*q*b for (p, q), b in a.items() if q}


def cos(p, q, amp=1):
    return add({(p, q): amp*s.S.Half}, {(-p, -q): amp*s.S.Half})


def sin(p, q, amp=1):
    return {(p, q): -I*amp/2, (-p, -q): I*amp/2}


def integral(a):
    return s.expand(sum(w*((I**(q % 4)-1)/(I*q) if q else s.pi/2)
                        for (p, q), w in a.items() if p == 0))


def ends(a):
    return s.expand(sum(w*(I**(q % 4)-1) for (p, q), w in a.items() if p == 0))


def amplitude(a):
    return sum(abs(w) for w in a.values())


def check(j):
    h = 1/s.Integer(j)
    v = add(cos(1, 1), sin(j, -j, h))
    n = scale(add(cos(0, 0, 5), cos(1, 2, s.S.Half), sin(1, 2, s.S.Half), cos(0, j**3)), s.Rational(1, 8))
    e = sin(j, -j, h)
    c = add(cos(0, 0), cos(1, 0))
    c2 = mul(c, c)
    speed = add(scale(mul(n, v), 2), e)
    assert all(q for p, q in speed)
    u = {(p, q): w/(I*q) for (p, q), w in speed.items()}
    assert add(dt(u), scale(speed, -1)) == {}
    lhs = 2*integral(mul(c2, n, dx(v), dx(v)))
    div = dx(mul(c2, dx(u)))
    boundary = -ends(mul(v, div))
    volume = integral(mul(dt(v), div))
    lapse = -2*integral(mul(c2, dx(v), v, dx(n)))
    extension = -integral(mul(c2, dx(v), dx(e)))
    assert s.expand(lhs-boundary-volume-lapse-extension) == 0
    assert boundary != 0 and lapse != 0 and extension != 0
    assert amplitude(dx(dx(u))) < 10 and amplitude(dt(v)) <= 2
    assert amplitude(dt(n)) > j**3/8
    print(f"1/{j} {float(amplitude(dt(n))):.6f} {float(amplitude(dx(dx(u)))):.6f}"
          f" {float(lhs):.6f} {float(boundary):.6f} {float(lapse):.6f}"
          f" {float(extension):.6f}")


def projection():
    x, t, h, y = s.symbols("x t h y", real=True)
    mu2, mu4 = s.symbols("M2 M4", positive=True)
    location = t+t**2
    # Any even weight with unit mass and the two prescribed moments.
    def avg(f):
        p = s.Poly(f, y)
        assert p.degree() <= 4
        return p.nth(0)+mu2*p.nth(2)+mu4*p.nth(4)

    def proj(f):
        v = f.subs(x, location+h*y)
        return s.expand(avg(v)+(x-location)*avg(y*v)/(h*mu2))

    def comm(g):
        return s.factor(s.diff(proj(g), t)-proj(s.diff(g, t)))

    assert comm((1+t)*x+3*t) == 0
    assert s.expand(comm(x**2)-2*s.diff(location, t)*(x-location)) == 0
    cubic = s.factor(comm(x**3).subs(x, location+h*y))
    assert s.simplify(cubic.subs(h, 0)) == 0
    assert s.simplify(s.diff(cubic, h).subs({t: 0, h: 0})) == 0
    print("1253-1254: [dt,P]affine=0, [dt,P]x^2=2*Xdot*(x-X), exact")


if __name__ == "__main__":
    projection()
    print("1248: h |Nt|_Fourier |uxx|_Fourier lhs boundary lapse extension")
    for j in (4, 8, 16, 64, 256):
        check(j)
    print("all identities exact; deleting any displayed correction fails")
