"""Exact two-record return on a measured clock with one root column.

The reached columns agree on both clocks. In the first, the split is an
isometry from one input and its unused direction is a free return slot.
In the second, a full projective router supplies the other input. Its image
then occupies that direction and no unitary closure can return to it.
"""
import sympy as sp


def need(ok, label):
    if not ok:
        raise ArithmeticError(label)


def same(left, right, label):
    need(all(sp.cancel(x) == 0 for x in left - right), label)


def rotation(t):
    """Rational parametrization of a plane rotation about t = 0."""
    return sp.Matrix([[1 - t*t, -2*t], [2*t, 1 - t*t]]) / (1 + t*t)


def clock(t, full):
    # The two extra leaf columns are unoccupied, but part of the full tick.
    identity = sp.eye(8 + int(full))
    root, before, u0, u1, l0, l1, extra, spare = identity[:, :8].columnspace()
    y0, y1 = 3*u0/5, 4*u1/5
    need((y0.T*y0 + y1.T*y1)[0] == 1 and y0.norm()*y1.norm() != 0, "two records")
    split = y0 + y1
    gap = y1.norm()*u0 - y0.norm()*u1
    inputs = sp.Matrix.hstack(root, before, u0, u1)
    interior = before*root.T + split*before.T + l0*u0.T + l1*u1.T
    slot = gap
    if full:
        # The other column of the orthogonal pre-readout matrix [split, gap].
        slot = identity[:, 8]
        interior += gap*slot.T
    leaves = sp.Matrix.hstack(l0, l1)
    # Unit return rows. Tilting the second and third leaves the root row
    # fixed. Its compression to the reached leaves is not an isometry.
    v, w = (3*l0 + 4*l1)/5, (4*l0 - 3*l1)/5
    first = (3*v + 4*extra)/5
    other = (4*v - 3*extra)/5
    third, fourth = (5*other + 12*w)/13, (12*other - 5*w)/13
    tilt = sp.Matrix.hstack(slot, extra)*rotation(t)*sp.Matrix.hstack(spare, third).T
    tick = interior + root*first.T + tilt + spare*fourth.T
    same(tick.T*tick, identity, "unitarity on all columns")
    same(tick*inputs, sp.Matrix.hstack(before, split, l0, l1), "common chronology")
    same(tick**3*root, 3*l0/5 + 4*l1/5, "same three ticks to the leaves")
    P_in = inputs*inputs.T
    P = P_in + leaves*leaves.T
    residual = sp.Matrix.hstack(root, gap)
    same(P - tick*P_in*tick.T, residual*residual.T, "root and split complement")
    E = residual.T*tick*leaves
    same(P*tick*leaves, residual*E, "only the two residual directions return")
    leakage = (identity - P)*tick*P
    F = leakage.T*leakage
    same(F, leaves*(sp.eye(2) - E.T*E)*leaves.T, "full feedback operator")
    return E[:1, :], E[1:, :], F


def check(t, full):
    C, W, F = clock(t, full)
    same(C, sp.Matrix([[9, 12]])/25, "constant root compression")
    if full:
        same(W, sp.zeros(1, 2), "projective router fills the split complement")
    else:
        same(W.subs(t, 0), sp.zeros(1, 2), "zero at the matched closure")
        need((W.diff(t).subs(t, 0)*C.T)[0] != 0, "nonzero, nonorthogonal tilt")
    z = sp.Symbol("z", positive=True)
    base = (1 - z)*sp.eye(2) + z*C.T*C
    changed = base + z*W.T*W
    nominal = (1 - z)*(1 - z + z*(C*C.T)[0])
    need(sp.cancel(base.det() - nominal) == 0, "RC3 at zero gap")
    det = (sp.eye(F.rows) - z*F).det()
    need(sp.cancel(det - changed.det()) == 0, "full determinant and marked return")
    need(sp.cancel(det.diff(t).subs(t, 0)) == 0, "zero first price variation")
    # For 0 < z < 1 the base is positive definite. The update has rank
    # at most one, so J(0) - J(W) = log(1 + x) lies in [0, x].
    x = sp.cancel(z*(W*base.inv()*W.T)[0])
    need(sp.cancel(det - nominal*(1 + x)) == 0, "exact determinant ratio")
    # The trace bound minus x is a square divided by positive factors.
    bound = z*(W*W.T)[0]/(1 - z)
    need(sp.cancel(bound - x - z**2*(W*C.T)[0]**2/nominal) == 0, "trace bound")
    for value in (sp.Rational(1, 2**20), sp.Rational(9, 10)):
        point = {t: sp.Rational(1, 3), z: value}
        gain = x.subs(point)
        need(0 <= gain <= bound.subs(point) and (gain == 0) == full, "strict control")


if __name__ == "__main__":
    angle = sp.Symbol("t", real=True)
    for exhaustive in (False, True):
        check(angle, exhaustive)
    print("Exact marked determinant, trace bound and zero first variation. "
          "Only the free split admits nonzero W. GR_closed=false")
