"""Four exchange controls for a fixed reader of two opaque independent bits.

Work at one SITE. The operator bounds concern every state of DATA (also with
a spectator). They assume the same four effects on every test, no access to
the preparation, selector or purifying registers, and no further queries.
This does not assert a choice of units, compulsory retests or matching marks.
Mixtures below are probability laws. A physical realization must pay for the
selection, calls, omitted branches, retained witnesses and any uncomputation.
"""
from itertools import product
import json
from pathlib import Path

from mpmath import mp

from check_masked_full42 import (bank, base, chart, delta, epsilon, h, k0, kappa,
                                 moments, need, p, report, rho)


mp.dps = 180  # large extrapolation weights at the four deterministic corners
pilot = Path(__file__).resolve().parents[3] / "d0_two_agent_pilot_2026-11-13"
owner = pilot / "open/round49/SC6_ACTIVE_PORT_OWNER_CHECK.json"
terms = json.loads(owner.read_text(encoding="utf-8"))["term_normal_forms"]
bits = tuple(product((0, 1), repeat=2))
P0 = report(0, 0)[0]
xp, xm = (report(s*k0*delta, 0)[0] for s in (1, -1))
yp, ym = (report(0, s*delta)[0] for s in (1, -1))
X, Y = xp-xm, yp-ym
t, visibility = mp.mpf(1)/8, kappa*p**7
a, b = t*X, t*Y
controls = ((0, 0), (a, -b), (-a, b), (a, 0))
eye = mp.eye(2)


def close(x, y, label, tol="1e-96"):
    need(abs(x-y) < mp.mpf(tol), label)


def sc6(pf, pq, refs=(yp, ym, P0, xp, xm)):
    """B49/A27 sign and call indices, retaining all eight RAW selectors."""
    y_pos, y_neg, zero, x_pos, x_neg = refs
    calls = (y_pos, y_neg, pf, zero, x_pos, x_neg, pq)
    total = 0
    for term in terms:
        i, j = term["call_indices"]
        w = mp.fprod(p if bit == "0" else p*p for bit in term["selector"])
        mass = calls[i]*calls[j]
        total += w*(mass if term["sign"] > 0 else 1-mass)
    return kappa*total


def target(u, v):
    return visibility*(4+Y*u+X*v)


def mixture(plus, minus, change):
    # An offline choice using the calibrated laws. The resulting injected
    # probability need not be a member of the original geometric palette.
    end = plus if change >= 0 else minus
    w = change/(end-P0)
    need(0 <= w <= 1, "positive mixture")
    return (1-w)*P0+w*end


def retest():
    need(xm < P0 < xp and ym < P0 < yp, "both units are oriented")
    need(len({q["selector"] for q in terms}) == len(terms) == 8, "SC6 selectors")
    for u, v in controls:
        pf, pq = mixture(xp, xm, u), mixture(yp, ym, v)
        close(pf-P0, u, "f mixture")
        close(pq-P0, v, "q mixture")
        close(sc6(pf, pq), target(u, v), "literal neutral or scale control")

    # Alternative without knowing the probabilities. A DIFFERENT interface
    # acts on each current bit with independent selectors. Use three equal
    # RAW words, no postselection, all other words give zero. Marginalizing
    # an orthogonal selector retained outside the reader gives this same law.
    chi = p**4
    for word in ("001", "010", "100"):
        close(mp.fprod(p if z == "0" else p*p for z in word), chi, "equal weights")
    baseline = chi*(1+P0)
    wrapped = tuple(chi*(1+v) for v in (yp, ym, P0, xp, xm))
    for plus, minus in ((xp, xm), (yp, ym)):
        for i, j in ((plus, minus), (minus, plus), (P0, P0)):
            prob = chi*(P0+i+(1-j))
            close(prob-baseline, chi*(i-j), "blind exchange at one full span")
        for current in (P0, plus, minus):
            prob = chi*(current+P0+(1-P0))
            close(prob-baseline, chi*(current-P0), "same blind current channel")
    # With every slot wrapped, t=1 and Xi is attenuated by chi^2.
    for i, j in ((0, 0), (1, -1), (-1, 1), (1, 0)):
        x = (P0, xp, xm)
        y = (P0, yp, ym)
        pf = chi*(P0+x[i]+(1-x[-i]))
        pq = chi*(P0+y[j]+(1-y[-j]))
        close(sc6(pf, pq, wrapped), visibility*(4+chi**2*(i+j)*X*Y),
              "blind controls on modified seven-slot input")


def weights(u, v):
    r, s = u/a, v/b
    return (1-r)*(1-s), -s*(1+r)/2, s*(1-r)/2, r+s


def interpolate(values, u, v):
    return sum((w*V for w, V in zip(weights(u, v), values)), mp.zeros(2))


def norm(H):
    """Spectral norm of a Hermitian 2 by 2 matrix."""
    need(mp.norm(H-H.H) < mp.mpf("1e-92"), "Hermitian DATA effect")
    return max(abs(x) for x in mp.eighe(H, eigvals_only=True))


def effect(E):
    need(norm(E-eye/2) <= mp.mpf(".5"), "0 <= E <= I in Loewner order")


def read(table, u, v, covariance=0):
    x, y = P0+u, P0+v
    value = mp.zeros(2)
    for (i, j), E in zip(bits, table):
        w = (x if i else 1-x)*(y if j else 1-y)+(-1)**(i+j)*covariance
        need(0 <= w <= 1, "nonnegative joint law")
        value += w*E
    return value


def data_effects(cells):
    # Invertibility gives uniqueness for arbitrary DATA dimension, entrywise.
    M = mp.matrix([[1, u, v, u*v] for u, v in controls])
    close(mp.det(M)/(a*a*b*b), 2, "invertible four-control matrix")
    ideal = [target(u, v)*eye for u, v in controls]
    eta = mp.mpf("1e-65")
    perturb = (eye, mp.matrix([[0, 1], [1, 0]]), mp.diag([1, -1]),
               mp.matrix([[0, -1j], [1j, 0]]))
    measured = [E+eta*D for E, D in zip(ideal, perturb)]
    corners = [(i-P0, j-P0) for i, j in bits]
    table = [interpolate(measured, *point) for point in corners]
    for point, E in zip(corners, table):
        effect(E)
        close(norm(interpolate(ideal, *point)-target(*point)*eye), 0,
              "unique exact reader on deterministic inputs", "1e-58")
    for point, E in zip(controls, measured):
        close(norm(read(table, *point)-E), 0, "all DATA controls", "1e-96")
    factors = []
    for u, v in cells+corners:
        r, s = u/a, v/b
        factor = abs((1-r)*(1-s))+abs(s)*max(1, abs(r))+abs(r+s)
        close(sum(map(abs, weights(u, v)))/factor, 1, "exact drift factor")
        factors.append(factor)
        err = norm(read(table, u, v)-target(u, v)*eye)
        need(err <= eta*factor+mp.mpf("1e-96"), "uniform DATA drift bound")
        # A legal table attaining the bound at the requested point.
        aligned = [E+eta*mp.sign(w)*eye for E, w in zip(ideal, weights(u, v))]
        sharp = [interpolate(aligned, *point) for point in corners]
        for E in sharp:
            effect(E)
        close(norm(read(sharp, u, v)-target(u, v)*eye)/(eta*factor), 1,
              "sharp Loewner bound", "1e-30")
    print("drift factors at two sites", *(mp.nstr(x, 10) for x in factors[:2]),
          "max over all probability pairs", mp.nstr(max(factors[2:]), 10))


def hostile():
    # One extra independent draw of the second bit permits the invisible term
    # v*(u+X/Y*v). A correlated input can instead hide a uv correction.
    scale = mp.mpf(1)/64
    pair = [(target(i-P0, j-P0)+scale*(i-P0)*(j-P0))*eye for i, j in bits]
    for E in pair:
        effect(E)
    triple = {}
    for i, j, k in product((0, 1), repeat=3):
        value = target(i-P0, j-P0)+scale*(j-P0)*(i-P0+X/Y*(k-P0))
        need(0 < value < 1, "legal three-bit reader")
        triple[i, j, k] = value
    for u, v in (*controls, (a, b)):
        x, y = P0+u, P0+v
        three = sum(w*(x if i else 1-x)*(y if j else 1-y)*(y if k else 1-y)
                    for (i, j, k), w in triple.items())
        # The same fixed coupling rule applies to controls and test inputs.
        covariance = min(max(0, -u*v), x*(1-y), (1-x)*y)
        joint = read(pair, u, v, covariance)[0, 0]
        for result in (three, joint):
            if (u, v) in controls:
                close(result, target(u, v), "hostile calibration passes")
            else:
                need(result-target(u, v) > scale*a*b/2, "hostile off-control failure")


if __name__ == "__main__":
    retest()
    x = [mp.mpf(i%7-3)/10000 for i in range(42)]
    nodes = chart.fields(x, h, base)
    cells, combined = [], 0
    for j in range(2):
        f, m, _ = moments(nodes, j)
        pf, pq = report(epsilon*f/rho, 0)[0], report(0, -epsilon*m/rho)[0]
        cells.append((pf-P0, pq-P0))
        close(sc6(pf, pq), target(*cells[-1]), "same-SITE T3")
        combined += h**4*rho*sc6(pf, pq)
    close(p*p+p**3*combined, bank(x), "one PF average on the F1 fixture")
    data_effects(cells)
    hostile()
    print("Four controls, anonymous DATA effects and both failure cases. GR_closed=false")
