"""Finite rechecks and hidden price changes on the pinned #334 clocks.

From the Git root, python3 -B -W error .../check_paid_neutral.py --fields.
The exact bounds use integer arithmetic. Sparse and dense tests are controls.
"""
from fractions import Fraction
import math
import sys

import numpy as np
from scipy import sparse as sp
from check_paid_recheck import G, L, a, c, dark, machine, p, q0, step

if not __debug__:
    raise SystemExit("Run without -O")

REL = Fraction(8, 10**8)


def bounds():
    # beta = 3 - sqrt(5), chi = beta/22, j(1) >= z.
    beta_lo, beta_hi = Fraction(76393, 100000), Fraction(76394, 100000)
    assert (3-beta_lo)**2 > 5 > (3-beta_hi)**2
    z = Fraction(1, 2**20)
    assert float(beta_lo) < c.BETA < float(beta_hi) and c.z == float(z)
    x = beta_hi/22
    eta = 264/(359*beta_lo)*x**6/(720*(1-x/7))
    assert eta < Fraction(2356, 10**15) and eta/(33*z) < REL < Fraction(1, 2)
    # If a change of a single integer verdict is cancelled, at least this
    # many summed errors in the old contact probabilities must be present.
    floor = (1-REL)*(1-z)
    assert floor > Fraction(9999989, 10**7)
    assert 1805*x**2/(8*9)/(1-x/10) < Fraction(31, 1000)
    print("Exact rational upper bounds: eta6 < %.10g, eta6/(33 z) < %.10g" %
          (float(eta), float(eta/(33*z))))
    print("One cancelled count requires summed error > %.10g" % float(floor))


def fixed_clock(coef):
    # Reuse the old invisible rotation: same reached columns AND derivatives.
    source, hidden, rate, residual = dark(q0, coef)
    print("18 stages, original dB/dq %.9g, dB/dt %.9g, t' %.9g, residual ratio %.3g" %
          (source, hidden, rate, residual))
    # Gauge the first L-1 transfers to identity with the stage-zero frame fixed.
    # Differentiate the actual unnormalised live arm of a coherent comparator.
    W = machine(q0, angle=math.pi/2+1j*step)
    end = np.kron(np.linalg.matrix_power(G, L), W)
    X = np.zeros((L, 64), complex)
    X[0, 24] = 1
    for j in range(1, L+1):
        Y = np.roll(X, 1, axis=0)
        Y[0] = np.einsum("ij,j->i", end, X[-1])
        X = p*X + p*p*Y
        slope = 2*np.sum(X.real*X.imag)/step
        if j < L:
            assert slope == 0
    exact = -2*(p**3)**L*p*math.cos(L*c.ALPHA)
    assert abs(slope/exact-1) < 2.e-13
    print("Occupied only in enlarged test: d Pr(0^18 | name 24)/dt %.12g" % slope)


def growing_clock(coef):
    # At every stage retain the old reference A, change the sign only on B.
    d = c.complete_birth([np.arange(4)]*2, 0)
    U = sp.hstack([d["S"], d["R"] @ d["g"]], format="csr")
    widths = [1+2**j for j in range(9)]+[257]*5
    D = sum(widths)
    assert U.shape == (D, D) and D == 1805 and d["ticks"] == len(widths)
    addresses = np.cumsum([0]+widths[:-1])
    b = np.ones(D, bool)
    b[addresses] = False
    V = U @ sp.diags(np.where(b, -1., 1.))
    assert (U.multiply(U)-V.multiply(V)).nnz == 0
    assert (U @ sp.diags(b.astype(float))-sp.diags(b.astype(float)) @ U).nnz == 0
    Q = sp.eye(D)-d["P"]
    def gram(T):
        X = Q @ T @ d["P"]
        return X.T @ X
    assert (gram(U)-gram(V)).nnz == 0
    # The existing B root and A certificate go to the next stage.
    old = np.eye(D, 1, 0)[:, 0]
    root = np.roll(old, 1)
    prep = a*old + p*root
    target = U @ prep
    accept = np.array([np.sum(target*(T @ prep))**2 for T in (U, V)])
    np.testing.assert_allclose(accept, [1., (p-p**2)**2], atol=2.e-15, rtol=0)
    print("Same addressed intensities and feedback, A/B coherent probabilities", *accept)

    def traces(T):
        A = sp.eye(D, format="csr")
        result = []
        for _ in range(9):
            A = A @ T
            result.append(A.diagonal().sum())
        return np.asarray(result)
    u, v = traces(U), traces(V)
    np.testing.assert_allclose(u, [0]*5+[48, 28, 16, 9], atol=1.e-12, rtol=0)
    np.testing.assert_allclose(v, u*(-1.)**np.arange(1, 10), atol=1.e-12, rtol=0)
    # First odd term. Later odd terms are < .031/28 of this one by bounds().
    dZ7 = 8*coef[7]*28
    assert dZ7 > 0
    print("Tr(U^6..9)", u[5:], "Tr(V^6..9)", v[5:], "leading dZ %.10g" % dZ7)

    def moment(T):
        C = p*sp.eye(D)+p*p*T
        return ((C.T @ C)**7).diagonal().sum()/D
    delta = moment(U)-moment(V)
    assert abs(delta/(4*(p**3)**7*28/D)-1) < 1.e-9
    print("Difference of seventh survival means %.12g" % delta)


def imperfect():
    # A non-diagonal positive contraction. Both contact errors contribute,
    # even when the trace is unchanged. Include two endpoints of the interval.
    basis = np.array([[a, -p, 0.], [p, a, 0.], [0., 0., 1.]])
    unit = -math.log1p(-c.z)
    for spectrum in ([1., 0., 0.], [.72, .25, .03], [.8, 0., 0.], [1., .7, .3]):
        loss = np.einsum("ik,k,jk->ij", basis, spectrum, basis)
        verdicts = loss.diagonal()
        plus, minus = sum(verdicts[1:]), 1-verdicts[0]
        change = -sum(np.log1p(-c.z*np.linalg.eigvalsh(loss)))-unit
        assert -c.z/(1-c.z)*minus-1.e-20 <= change <= unit*(plus-minus)+1.e-20
    print("Contact bounds checked on coherent losses including equal trace.")


def fields():
    """Inspect the *returned integers* in the owner's unmodified experiment.
    Avoid subtracting two huge, rounded prices, or perturbing rounded sources.
    """
    import types
    experiment, = [x for x in c.issued_source.__code__.co_consts
                   if isinstance(x, types.CodeType) and x.co_name == "experiment"]
    batches, counts = [], {}

    def observe(frame, event, value):
        if event != "return" or value is None:
            return
        if frame.f_code is experiment:
            local = frame.f_locals
            if local["k"] is not None:
                key = local["k"], local["inc"]
                assert key not in counts and isinstance(value, (int, np.integer))
                counts[key] = int(value)
        elif frame.f_code is c.issued_source.__code__ and frame.f_locals["together"] is None:
            n = frame.f_locals["n"]
            assert len(counts) == 3*74 and value.shape == (74, 2)
            ratios = []
            for k in range(74):
                for side, sign in enumerate((-1, 1)):
                    change = counts[k, sign]-counts[k, 0]
                    ratio = Fraction(change*sign*n**8, 32*(2*n**12)**4)
                    assert float(ratio) == value[k, side]
                    ratios.append(ratio)
            counts.clear()
            batches.append((n, ratios))

    # The very same calls also check both signs, the 42-component right lift,
    # 32 internal directions, two successive issues and independent continuum targets.
    assert sys.getprofile() is None
    try:
        sys.setprofile(observe)
        c.verdict_probes()
    finally:
        sys.setprofile(None)
    assert not counts and [n for n, _ in batches] == [16, 32, 64]*4
    for i, (n, rows) in enumerate(batches):
        # Unit of the archived integer already divided by (2l-2)qD_2 >= 2.
        err = REL*Fraction(n**8, 2*32*(2*n**12)**4)
        nonzero = [abs(r) for r in rows if r]
        assert nonzero and min(nonzero) > err
        if i < 3:
            assert len(nonzero) == 148
        print("temperature envelope", ("off", "flat", "curved", "solution")[i//3], n,
              "nonzero", len(nonzero), "/ 148, minimum %.6g, per row <= %.6g" %
              (float(min(nonzero)), float(err)))


if __name__ == "__main__":
    bounds()
    coefficients = c.thermal_coefficients()[0]
    fixed_clock(coefficients)
    growing_clock(coefficients)
    imperfect()
    if "--fields" in sys.argv:
        fields()
    print("Conditional finite separation. Physical admission remains open. GR_closed=false.")
