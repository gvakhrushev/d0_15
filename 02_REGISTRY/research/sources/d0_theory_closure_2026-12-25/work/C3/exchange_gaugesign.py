"""Check the moving target in (1854),(1897) and its four consumers."""

from pathlib import Path

import sympy as sp


def gauge():
    # Independent pure coordinate variation about Minkowski space:
    # compute Ricci, contracted Christoffels and the reduced operator.
    t, x, y, z = c = sp.symbols("t x y z")
    v = [(1+x*x)*(t**6+t**4*z+y), x*t**4+y*y*t**5, z*t**7, t**6*y*z+x]
    sig = [-1, 1, 1, 1]

    def grad(a):
        return sp.Matrix(4, 4, lambda i, j: (a[i].diff(c[j])+a[j].diff(c[i]))/2)

    def wave(a):
        return sum(s*a.diff(p, 2) for p, s in zip(c, sig))

    h = grad(v)
    tr = sum(sig[i]*h[i, i] for i in range(4))
    div = [sum(sig[j]*h[j, i].diff(c[j]) for j in range(4)) for i in range(4)]
    ric2 = (2*grad(div)-h.applyfunc(wave)-sp.hessian(tr, c)).applyfunc(sp.expand)
    ups = [d-tr.diff(p)/2 for d, p in zip(div, c)]
    lin = ric2-2*grad(ups)
    gauge_change = 2*grad([-u for u in ups])
    assert ric2 == sp.zeros(4) and lin != sp.zeros(4)
    assert (gauge_change-lin).applyfunc(sp.expand) == sp.zeros(4)
    assert (lin+h.applyfunc(wave)).applyfunc(sp.expand) == sp.zeros(4)
    assert gauge_change.diff(t, 3) != sp.zeros(4)
    print("1854/1897: 16 Ricci variations zero, nonzero target change = +LZ")


def cut():
    # Formal nonzero LZ on the support a=1. Include both mixed and zeroth orders.
    t, x = sp.symbols("t x")
    H = t**5*x**2
    Z = t**6*(x**3+1) + t**5
    U = t**7*x+t*x**4+3

    def op(q):
        return (1+x*x)*q.diff(t, 2)+2*x*q.diff(x, t)-q.diff(x, 2)+q.diff(t)+3*q

    fb = 1+x**2
    # The unreduced remainder is fixed by P_new=0, do not assume (2001).
    nonlinear = -op(U)-fb-op(Z)
    forcing = -fb-nonlinear-op(H)
    v = U-H+Z
    assert sp.expand(op(v)-forcing) == 0
    wrong_rhs = op(Z)-fb-nonlinear
    assert sp.expand(wrong_rhs-op(U)-2*op(Z)) == 0 and op(Z) != 0
    for p in [2, 3, 4]:
        w = t**3*x+p*t
        rhs = -nonlinear.diff(t, p)-op(w)
        for s in (1, -1):
            remainder = (U+s*Z).diff(t, p)-w
            residual = sp.expand(op(remainder)-rhs)
            assert (residual == 0) == (s == 1)
            assert sp.expand(residual-(s-1)*op(Z).diff(t, p)) == 0
    assert all(Z.diff(t, p).subs(t, 0) == 0 for p in range(5))
    print("2001/2166: -LZ, 2204/3284: +D^p Z, old residuals +2LZ and -2D^p LZ")


def links():
    expected = {
        "BLOCK_TRANSFER": r"\mathcal L u=-\mathcal L\mathcal S_M v-a F_b+C-a Q(U)",
        "POWER_SPACE": r"=-\mathcal L\mathcal S_M v-F_b+Q_{\rm low}",
        "POWER_RETURN": r"+\mathsf D^p\mathcal S_M v,",
        "SHARP_SELF": r"-I_i+\mathsf D^2\mathcal S_M v_{\rm loc},",
    }
    for key, eq in expected.items():
        src = Path(__file__).with_name("EXCHANGE_"+key+"_RU.md").read_text()
        assert src.count(eq) == 1, key
    print("gauge correction: all 4 displayed substitutions match")


if __name__ == "__main__":
    gauge()
    cut()
    links()
