"""Algebra and negative controls for §7ic. Run with python3 -B or python3 -OB."""
from itertools import product

import numpy as np
import sympy as sp

p = (sp.sqrt(5) - 1) / 2


def need(condition, name):
    if not condition:
        raise ArithmeticError(name)


def zero(expr, name):
    need(sp.simplify(expr) == 0, name)


def reduction():
    u, v, w, a = sp.symbols("u v w a", real=True)
    local = u**2 + 2*v**2 - 3*w**2
    action = sp.exp(local) + (a - u*w - v)**2
    sol = {a: u*w + v}
    red = action.subs(sol)
    for x in (u, v):
        schur = action.diff(x, w) - action.diff(x, a)*action.diff(a, w)/action.diff(a, 2)
        zero(schur.subs(sol) - red.diff(x, w), "IC4")
        need((action.diff(x, w).subs(sol) - red.diff(x, w)).expand() != 0,
             "freezing the apparatus should fail")
        zero(red.diff(x, w) - red.diff(x)*red.diff(w)/red, "IC6")
        zero((sp.exp(-local)*red.diff(x)).diff(w), "IC9")
    zero(red.diff(w, u)*red.diff(v) - red.diff(w, v)*red.diff(u), "IC5")
    bad = (u+v+w)**2
    need(bad.diff(u, v).subs({u: 0, v: 0, w: 0}) == 2, "critical counterexample")
    disconnected = sp.exp(u+v) + w
    need(disconnected.diff(u, v) != 0 and disconnected.diff(u, w) == 0,
         "chronological counterexample")
    difference = (u-v)*w
    log_odds = sp.log(sp.Rational(3, 4))
    defect = log_odds + sp.log(1/p)*difference
    zero(defect.diff(w) - sp.log(1/p)*difference.diff(w), "IC11")
    need(defect.diff(w) != 0, "marginal does not measure its attachment")
    print("IC4-11   reactions, calibration, loss of spatial links, critical and flag controls")


def source():
    x, y = sp.symbols("x y", positive=True)
    q = x**2/(p**2+x**2)
    f = 1+x-y+x*y
    t = (1-q)*f**2
    b = -t.diff(x)/(t*q.diff(x))
    zero(b - (q-x*(1+y)/f)/(q*(1-q)), "IC19 source")
    zero(b.diff(y) + 2*x/(q*(1-q)*f**2), "IC19 ratio")
    need(bool(p**sp.Rational(3, 2) > sp.sqrt(2)-1), "IC19 negative sign")
    # A multiaffine polynomial is a convex combination of corner values.
    for lo, hi, bound in ((p, sp.sqrt(p), (1-sp.sqrt(p))**2),
                          (p*sp.sqrt(p), p, (1-p)**2)):
        for r, s, d in product((-1, 1), repeat=3):
            values = [1+r*i+s*j+d*i*j for i, j in product((lo, hi), repeat=2)]
            lower = min(bound, 2*lo+lo**2-1)
            need(bool(lower > 0), "positive lower bound")
            orientation = -1 if (r, s, d) == (-1, -1, -1) else 1
            for val in values:
                need(bool(sp.simplify(orientation*val - lower) >= 0), "IC17/27")
    print("IC17-19  correlation obstruction and nonzero turn of the stationary rows")
    print("IC27     all corners of both independent-input intervals")


def quantum_memory():
    # Numerical Hilbert-space vectors in head,tail order for each symbol.
    h = float(p)
    a = h**0.5
    gate = np.array([[a, -h], [h, a]])
    basis = [np.array([a, h, 0., 0.]), np.array([0., 0., 1., 0.])]
    words = list(product(range(2), repeat=3))
    columns = np.column_stack([np.kron(np.kron(basis[i], basis[j]), basis[k])
                               for i, j, k in words])
    passive = np.array([1.])
    for _ in range(6):
        passive = np.kron(passive, [a, h])
    mu = np.array([h**(3+2*sum(w)) for w in words])
    need(np.max(abs((columns.T @ passive)**2-mu)) < 2e-15, "actual passive mass")
    need(abs(sum(mu)-(1-h**4)**3) < 2e-15, "missing invalid mass")
    signals = []
    for q3 in (0.39, 0.48):
        q = (0.41, 0.44, q3)
        prob = np.array([np.prod([q[i] if bit else 1-q[i]
                                  for i, bit in enumerate(w)]) for w in words])
        signs = np.array([(-1)**(k+i*k) for i, j, k in words])
        unsigned, signed = [columns @ (np.sqrt(prob)*s) for s in (1, signs)]
        for state in (unsigned, signed):
            need(abs(np.linalg.norm(state)-1) < 2e-15, "unit column")
        for col in columns.T:
            support = np.flatnonzero(col)
            need(np.array_equal(np.outer(unsigned[support], unsigned[support]),
                                np.outer(signed[support], signed[support])),
                 "complete post-read state")
        need(abs(passive @ signed - np.sqrt(mu*prob) @ signs) < 2e-15, "IC15")
        for i in (0, 1):
            measured = np.tensordot(gate, signed.reshape((2,)*6), axes=(1, 2*i))
            # The remaining axes keep their original relative order.
            other = 2*(1-i)
            at = 1+other-int(other > 2*i)
            for bit in (0, 1):
                indices = [slice(None)]*6
                indices[0], indices[at] = 1, bit
                actual = np.sum(measured[tuple(indices)]**2)
                py = q[1-i] if bit else 1-q[1-i]
                avg = 1-2*q3 if i == 0 else 1
                expected = py*(h**2*(1-q[i])+h*q[i]+2*h**2*np.sqrt(q[i]*(1-q[i]))*avg)
                need(abs(actual-expected) < 2e-15, "IC21 head effect")
            if i == 0:
                signals.append(np.sum(measured[1]**2))
                need(abs(np.sum(measured[1, 1]**2)-h**4*(1-q[i])) < 2e-15,
                     "G changes AD1")
    need(abs(signals[0]-signals[1]) > 0.05, "missing pre-read distinction")
    print("IC14-16,21   post-read states agree, coherent continuation distinguishes")


def menu():
    for l, h in [(sp.Rational(2, 5), sp.Rational(12, 25)), (p**2, sp.Rational(1, 2))]:
        for d, e, f, g in product((-1, 1), repeat=4):
            left, right = (1-l)*d+l*e, (1-h)*f+h*g
            if sp.simplify(left-right) == 0:
                need(d == e == f == g, "IC20 changing sign table")
            else:
                need(bool(sp.simplify(abs(left-right)-2*min(l, h-l)) >= 0),
                     "IC22 gap")
    print("IC20-22  independent sign choices, endpoint at one half and exact separation")


def grids():
    # In Z[p]/(p^2+p-1) with exact integer coefficients. Each product
    # coefficient stays below 10^6 in magnitude on these grids.
    corners = np.array(list(product((0, 1), repeat=3)))
    signs = np.array(list(product((-1, 1), repeat=8)), dtype=np.int64)
    separable = []
    for j in range(3):
        idx = np.where(corners[:, j] == 0)[0]
        ratio = signs[:, idx]*signs[:, idx+2**(2-j)]
        separable.append(np.all(ratio == ratio[:, :1], axis=1))

    def derivatives(i, j, last, a, b, bit):
        weights = np.zeros((8, 2), dtype=np.int64)
        for k, row in enumerate(corners):
            if row[last] == bit:
                # tan=a/10, b/10. Remove positive common denominators
                # and the constant last-column factor p^bit.
                factor = (10 if row[i] else -a)*(b if row[j] else 10)
                weights[k] = factor*np.array([(1, 0), (0, 1), (1, -1)][row[i]+row[j]])
        return signs @ weights

    def mul(l, r):
        x, y = l.T
        u, v = r.T
        return np.stack((x*u+y*v, x*v+y*u-y*v), axis=1)

    for last in (1, 2):
        i, j = [k for k in range(3) if k != last]
        valid = np.ones(len(signs), dtype=bool)
        for a, b in product((8, 9, 10), repeat=2):
            ai, bi = [derivatives(i, j, last, a, b, bit) for bit in (0, 1)]
            aj, bj = [derivatives(j, i, last, b, a, bit) for bit in (0, 1)]
            valid &= np.all(mul(ai, bj) == mul(aj, bi), axis=1)
        need(np.array_equal(valid, separable[last]), "IC25 interpolation")
        need(valid.sum() == 32, "unrestricted earliest pair")
    both = separable[1] & separable[2]
    need(both.sum() == 16 and np.all(separable[0][both]), "second order")
    print("IC24-26  all 256 three-bit tables, 32 with one order, 16 with both")


if __name__ == "__main__":
    reduction()
    source()
    quantum_memory()
    menu()
    grids()
    print("Physical selection and refinement open. GR_closed=false")
