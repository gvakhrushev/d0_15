"""The same signed #334 clock before any stationarity selection.

From the checkout root, run without -O. All price differences below are
integers in units 33 j(1) (2l-2) q D_2, with the physically common heat,
birth and fixed work contributions cancelled at equal width (Sk34-35).
"""
from fractions import Fraction as F
from itertools import permutations, product
import math
import sys
import types

import numpy as np
from check_paid_trace import c

if not __debug__:
    raise SystemExit("Run without -O")


def family(X, kind):
    # issued_source stores ell = ((a+psi)/(a-psi))^2, not psi itself.
    v = np.zeros((len(X), 74))
    v[:, :16] = np.eye(4).ravel()
    if kind == "affine":
        v[:, 64] = c.a*np.tanh(np.log1p(.25*X[:, 0])/4)
    elif kind == "stress":
        # Phi_0=x^0/4, v=(1/4,0,0,0); y=4v. Both connections in Sk40.
        v[:, 64] = c.a*np.tanh(.25*X[:, 0]/4)
        v[:, 66] = 1.
        for r in range(1, 4):
            v[:, 16+6*r+r-1] = .25
    else:
        assert kind == "flat"
    return v


def original(n, kind, markers, joint=None):
    # Inspect exactly the integers BEFORE the owner's final division. Capture
    # actual rounded addresses, including all the neighbouring loop calls.
    code, = [x for x in c.issued_source.__code__.co_consts
             if isinstance(x, types.CodeType) and x.co_name == "experiment"]
    raw = {}
    m = n**6

    def observe(frame, event, value):
        if event != "return" or value is None:
            return
        if frame.f_code is code:
            args = frame.f_locals
            key = args["k"], args["inc"]
            assert key not in raw and isinstance(value, (int, np.integer))
            raw[key] = int(value)
        if (frame.f_code.co_name == "base" and
                frame.f_code.co_filename == c.issued_source.__code__.co_filename):
            x = frame.f_locals["x"]
            if not callable(kind) and kind in ("flat", "affine"):
                assert value[64] == m+(x[0]*n**5//8 if kind == "affine" else 0)
                assert value[65] == m and all(a == 0 for a in value[66:])
    assert sys.getprofile() is None
    try:
        sys.setprofile(observe)
        input_field = kind if callable(kind) else lambda x: family(x, kind)
        out = c.issued_source(n, input_field, markers, joint)
    finally:
        sys.setprofile(None)
    # The owner returns W. The total B in Sk35 has the opposite sign.
    if joint is not None:
        assert len(raw) == 2
        delta = raw[None, 0]-raw[None, 1]
        assert float(F(-delta*n**5, 32*(2*n**12)**4)) == out
        return delta
    assert len(raw) == 74*3 and out.shape == (74, 2)
    for k in range(74):
        for j, sign in enumerate((-1, 1)):
            delta = raw[k, 0]-raw[k, sign]
            assert float(F(-delta*sign*n**8, 32*(2*n**12)**4)) == out[k, j]
            if kind in ("flat", "affine"):
                expected = sign*96*n**40 if (kind == "affine" and k == 66) else 0
                assert delta == expected, (n, k, sign, delta)
    return -out


def mixed(n, markers):
    # The neighbour is outside the support of some of the enumerated loops.
    # Loops away from the origin have y=0 and linear part I even after changing
    # ell. Their contribution to the difference is identically zero.
    for s, r in product((-1, 0, 1), repeat=2):
        w = {(0,)*4: np.zeros(74, dtype=int), (2, 0, 0, 0): np.zeros(74, dtype=int)}
        w[(0,)*4][66] = s*n**3
        w[(2, 0, 0, 0)][64] = r*n**3
        assert original(n, "flat", markers, w) == s*r*96*n**41


def half_up(x):
    return (2*x.numerator+x.denominator)//(2*x.denominator)


def price_at_time(n, k):
    """Direct, independent rational contraction of Sk21-24 for affine ell.
    Change y_0 at time k/n by -h^3. Sum all 48 ordered, signed paths
    of the responding sector. The other sector has zero change.
    """
    T = n**12
    ell = F(4*n+k, 4*n)
    ordered_sum = 0
    hits = 0
    for r, t in permutations(range(4), 2):
        for s, u in product((-1, 1), repeat=2):
            position = k
            shift = [F(0)]*4
            for axis, orientation in ((r, s), (t, u), (r, -s), (t, -u)):
                end = position + (orientation if axis == 0 else 0)
                shift[axis] += orientation*F(8*n+position+end, 8*n*n)/ell
                position = end
            assert position == k
            z = [half_up(-T*x/n**3) for x in shift]
            term = s*u*(int(t == 0)*z[r]-int(r == 0)*z[t])
            ordered_sum += term
            hits += term != 0
    assert hits == 24
    q = F(n**7, 4)/ell
    assert ordered_sum == 12*(half_up(q)-half_up(-q))
    return 16*T**3*ordered_sum


def cube(n):
    # Spatial unit cube, times [-1/2,1/2), all copies land on y_0 only.
    # y is read only at the base of a loop. These exact differences add
    # even in ONE simultaneous change. No combination of different clocks.
    saved = n**3*sum(price_at_time(n, k) for k in range(-n//2, n//2))
    step = F(1, n**3)
    normalized = F(saved, 32*n**2*(2*n**12)**4)/step
    bound = F(1, 6)-F(3, 8*n**7)
    assert normalized >= bound > F(1, 7)
    return float(normalized)


def saddle(n, markers, kind):
    # One simultaneous two-site change. Each owner call computes an integer
    # sum over loops meeting its own origin. Include the loops meeting only
    # the neighbour by first counting its whole support, then the mixed
    # difference on the original support. No signed-price cancellation in floats.
    x, z = (0,)*4, (2, 0, 0, 0)
    step = np.array([1/n, 0., 0., 0.])
    def state(X):
        if kind == "solution":
            return c.scene.field(1.21+np.einsum("ij,j->i", X, c.scene.P[0]))
        if kind == "off":
            base, grad = c.scene.fixture()
            return base+c.product(X, grad)
        return family(X, kind)
    center = state(np.zeros((1, 4)))[0]
    E = center[:16].reshape(4, 4)
    ell = float(c.scene.old.odds(center[64]))
    # C=2 and eta=1/8 on these fixtures, t=h^3.
    v = np.zeros(74, dtype=int)
    v[66:70] = np.rint(n**3*E[:, 0]/2).astype(int)
    w = np.zeros(74, dtype=int)
    w[64] = n**3//8
    assert 0 < max(abs(v)) <= n**3
    # Same lattice roundings at the two origins (dyadic displacement).
    def at_z(X):
        return state(X+step)
    direct = {}
    for a, b in product((-1, 1), repeat=2):
        if b not in direct:
            direct[b] = original(n, at_z, markers, {x: b*w})-original(n, state, markers, {z: b*w})
        direct[a, b] = direct[b]+original(n, state, markers, {x: a*v, z: b*w})
    # Symmetric second differences divided by 2*Gamma*h^3*t^2, without j(1)
    # and copies on both sides. A positive result forces one higher bill.
    den = 2*32*n**2*(2*n**12)**4
    curv = [F((direct[1, s]+direct[-1, -s])*n**9, den) for s in (1, -1)]
    assert curv[0] > 0 > curv[1], (kind, n, curv)
    if kind == "flat":
        assert curv == [F(3, 256), -F(3, 256)]
    cross = float(curv[0]-curv[1])/2
    expected = 3*np.linalg.det(E)/(16*2*8*ell)
    return float(curv[0]), float(curv[1]), abs(cross-expected)


def main():
    markers = c.literal_retention()
    # The complete occupied clock and two issues, with Q and wrong inputs.
    assert c.actual_birth() == 4
    target = np.zeros((74, 1))
    target[[0, 5, 10, 15], 0] = np.array([-3., 3., 3., 3.])/32
    print("Columns: n, affine B[66] signs, two-site delta / n^41, "
          "cube saving, stress B[0] signs, maximum node and link errors")
    prev_node = prev_link = 1.
    for n in (8, 16, 32, 64):
        original(n, "flat", markers)
        affine = original(n, "affine", markers)
        assert np.all(affine[66] == 3/16)
        mixed(n, markers)
        w = {(0,)*4: np.zeros(74, dtype=int)}
        w[(0,)*4][66] = -n**3
        assert original(n, "affine", markers, w) == -price_at_time(n, 0)
        total = cube(n)
        stress = original(n, "stress", markers)
        err = abs(stress-target)
        node = err[np.r_[0:16, 64:74]].max()
        link = err[16:64].max()
        assert node < .01/n**2 and link < .01/n
        assert node < prev_node and link < prev_link
        prev_node, prev_link = node, link
        print(n, *affine[66], "+/-96", "%.10f" % total, *stress[0],
              "%.5g %.5g" % (node, link), flush=True)
    print("Reference limits: cube %.12g, stress B[0] -3/32" % (.75*math.log(9/7)))
    print("74 signed rows, 3 centres, 4 meshes, 2 signs, 1776 exact integer comparisons.")
    for kind in ("flat", "affine", "stress", "off", "solution"):
        for n in (8, 16, 32, 64):
            values = saddle(n, markers, kind)
            print("Two-site", kind, n, "%.10g %.10g mixed error %.5g" % values, flush=True)
            assert values[2] < .02/n
    print("An admitted query need not be a dynamically selected history. GR_closed=false.")


if __name__ == "__main__":
    main()
