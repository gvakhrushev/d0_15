#!/usr/bin/env python3
"""Leading metric response of the period-4 diagonal Y-microstructure.

The connection family is the exact joint vacuum of
a4d_joint_palatini_exact_diagonal_vacuum_check.py. The smooth comparison
K_sm is the identity-link connection: its curvature vanishes, so its metric
partial vanishes for every Gram. On the constant Gram path

    Q(h) = eta + h q + h^2 (q eta q) / 4,

with q = E_12 + E_21, the microstructure metric partial in the direction
v = E_01 + E_10 is exactly

    sigma(p) * h * z / (4 + 3 z^2)

at every phase p. The coefficient of h is nonzero for z != 0, and there is
no h^2 term on this path. The owned normalization h^{-2} therefore diverges
as h -> 0.

A pure spatial-trace Gram is a control: the same derivative is identically
zero, so a nonzero result is not forced by the bookkeeping. The sum of the
four phase values is zero. That cell sum is not the metric partial.
"""
from __future__ import annotations

from itertools import combinations

import sympy as sp


def check(name: str, condition: bool) -> None:
    if not condition:
        raise AssertionError(name)
    print("PASS_" + name)


PAIRS = list(combinations(range(4), 2))
PINDEX = {pair: index for index, pair in enumerate(PAIRS)}
ETA = sp.diag(1, -1, -1, -1)
I4 = sp.eye(4)


def rot(i: int, j: int) -> sp.Matrix:
    matrix = sp.zeros(4)
    matrix[i, j] = 1
    matrix[j, i] = -1
    return matrix


def boost(i: int) -> sp.Matrix:
    matrix = sp.zeros(4)
    matrix[0, i] = matrix[i, 0] = 1
    return matrix


Y = rot(1, 2) - rot(1, 3) + rot(2, 3)
check("Y_CUBIC", sp.expand(Y**3 + 3 * Y) == sp.zeros(4))

G2 = sp.diag(*[ETA[a, a] * ETA[b, b] for a, b in PAIRS])
STAR = sp.zeros(6)
for src, (dst, sign) in {
    (0, 1): ((2, 3), -1),
    (0, 2): ((1, 3), +1),
    (0, 3): ((1, 2), -1),
    (1, 2): ((0, 3), +1),
    (1, 3): ((0, 2), -1),
    (2, 3): ((0, 1), +1),
}.items():
    STAR[PINDEX[dst], PINDEX[src]] = sign
check("STAR_SQUARE_MINUS_ID", STAR * STAR == -sp.eye(6))


def orient(i: int, j: int) -> int:
    rest = [k for k in range(4) if k not in (i, j)]
    seq = [i, j] + rest
    inversions = sum(seq[p] > seq[q] for p, q in combinations(range(4), 2))
    return -1 if inversions % 2 else 1


def wedge(left: sp.Matrix, right: sp.Matrix) -> sp.Matrix:
    return sp.Matrix([left[a] * right[b] - left[b] * right[a] for a, b in PAIRS])


def bivector(tangent: sp.Matrix) -> sp.Matrix:
    dressed = tangent * ETA
    return sp.Matrix([dressed[a, b] for a, b in PAIRS])


z, h, t = sp.symbols("z h t")
U = sp.simplify((I4 - z * Y / 2).inv() * (I4 + z * Y / 2))
Ui = sp.simplify(U.subs(z, -z))
check("U_INVERSE", sp.simplify(U * Ui - I4) == sp.zeros(4))
check("U_LORENTZ", sp.simplify(U.T * ETA * U - ETA) == sp.zeros(4))
c = sp.together(4 * z / (4 + 3 * z**2))
check("ODD_CURVATURE", sp.simplify((U - Ui) / 2 - c * Y) == sp.zeros(4))
check("CURVATURE_COEFFICIENT_NONZERO", sp.factor(c) != 0)

W = [U, I4, Ui, I4]
Winv = [Ui, I4, U, I4]
plaquettes = [sp.simplify(W[phase] * Winv[(phase + 1) % 4]) for phase in range(4)]
curvatures = [sp.simplify((plaquette - plaquette.inv()) / 2) for plaquette in plaquettes]
expected_signs = (1, 1, -1, -1)
for phase, sign in enumerate(expected_signs):
    check(
        f"PHASE_{phase}_CURVATURE_SIGN",
        sp.simplify(curvatures[phase] - sign * c * Y) == sp.zeros(4),
    )


def site_density(theta: sp.Matrix, curvature: sp.Matrix):
    response = G2 * STAR * bivector(curvature)
    total = 0
    for s in (1, 2, 3):
        complement = [i for i in range(4) if i not in (0, s)]
        area = wedge(theta[:, complement[0]], theta[:, complement[1]])
        total += orient(0, s) * (area.T * response)[0]
    return sp.expand(total)


def gram_section(displacement: sp.Matrix) -> sp.Matrix:
    return I4 + displacement * ETA / 2


def gram_of(displacement: sp.Matrix) -> sp.Matrix:
    theta = gram_section(displacement)
    return sp.expand(theta * ETA * theta.T)


q = sp.zeros(4)
q[1, 2] = q[2, 1] = 1
v = sp.zeros(4)
v[0, 1] = v[1, 0] = 1
check("BACKGROUND_AND_PROBE_ARE_SYMMETRIC", q == q.T and v == v.T)

background = gram_of(h * q)
check(
    "GRAM_PATH",
    sp.expand(background - (ETA + h * q + h**2 * (q * ETA * q) / 4)) == sp.zeros(4),
)
check("GRAM_NONDEGENERATE_AT_ZERO", sp.factor(background.det().subs(h, 0)) == -1)

probe_path = gram_section(h * q + t * v)


def directional(curvature: sp.Matrix):
    return sp.expand(sp.diff(site_density(probe_path, curvature), t).subs(t, 0))


flat = directional(sp.zeros(4))
check("SMOOTH_IDENTITY_RESPONSE_ZERO", flat == 0)

phase_values = [sp.factor(directional(curvatures[phase])) for phase in range(4)]
witness = sp.factor(h * z / (4 + 3 * z**2))
for phase, sign in enumerate(expected_signs):
    check(f"PHASE_{phase}_EXACT_RESPONSE", phase_values[phase] == sign * witness)
check("NO_QUADRATIC_H_ON_THIS_PATH", all(value.coeff(h, 2) == 0 for value in phase_values))
check("VANISHES_AT_STANDARD_SOLDER", all(value.subs(h, 0) == 0 for value in phase_values))
check("FOUR_PHASE_SUM_ZERO", sp.factor(sum(phase_values)) == 0)

normalized = sp.factor(witness / h**2)
check("NORMALIZED_RESPONSE_IS_H_INVERSE", normalized == z / (h * (4 + 3 * z**2)))
for n in (1, 2, 4, 8):
    value = sp.Abs(normalized.subs({h: sp.Rational(1, n), z: 1}))
    check(f"NORMALIZED_GROWS_AT_H_1_OVER_{n}", value == sp.Rational(n, 7))

# A pure spatial trace is symmetric and slow, but this microstructure does not
# see it. The witness above is therefore not an artifact of every Gram path.
trace = sp.diag(0, 1, 1, 1)
trace_probe = gram_section(h * trace + t * v)
trace_response = sp.expand(
    sp.diff(site_density(trace_probe, curvatures[0]), t).subs(t, 0)
)
check("SPATIAL_TRACE_CONTROL_ZERO", trace_response == 0)

# A slow amplitude envelope changes the curvature coefficient at order h and
# cannot cancel the order-h metric partial.
zeta = sp.symbols("zeta")
envelope = sp.series(sp.together(4 * (z + h * zeta) / (4 + 3 * (z + h * zeta) ** 2)) * h / 4, h, 0, 3)
envelope = sp.expand(envelope.removeO())
check(
    "ENVELOPE_PRESERVES_ORDER_H_COEFFICIENT",
    sp.expand(envelope.coeff(h, 1) - z / (4 + 3 * z**2)) == 0,
)
check(
    "ENVELOPE_CORRECTION_STARTS_AT_H2",
    sp.simplify(
        envelope.coeff(h, 2) - zeta * (4 - 3 * z**2) / (4 + 3 * z**2) ** 2
    )
    == 0,
)

# Period cell of the curvature sign. Mean and first moments vanish. This is
# recorded separately from the pointwise partial.
sign_of = {0: 1, 1: 1, 2: -1, 3: -1}
moment = [0, 0, 0, 0]
total_sign = 0
for x0 in range(4):
    for x1 in range(4):
        for x2 in range(4):
            for x3 in range(4):
                sign = sign_of[(x0 + x1 + x2 + x3) % 4]
                total_sign += sign
                for axis, coord in enumerate((x0, x1, x2, x3)):
                    moment[axis] += sign * coord
check("CELL_SIGN_SUM_ZERO", total_sign == 0)
check("CELL_FIRST_MOMENTS_ZERO", moment == [0, 0, 0, 0])

print("LEADING_DIRECTIONAL_RESPONSE", "sigma(p) * h * z / (4 + 3*z**2)")
print("NORMALIZED_LEADING_RESPONSE", "sigma(p) * z / (h * (4 + 3*z**2))")
print("TERMINAL", "DIAGONAL-MICROSTRUCTURE-SLOW-BACKGROUND-RESPONSE-ORDER-H-NOGO")
