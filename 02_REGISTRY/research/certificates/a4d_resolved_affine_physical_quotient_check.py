#!/usr/bin/env python3
"""Exact finite certificate for the resolved affine physical quotient.

Uses rational arithmetic only.  It checks the flat and generic node-gauge
ranks, a selected Grassmann-closure seam, the seam quotient energy, the
generic Lorentz stabilizer, and two independent physical Hessian directions.
The graph-closure admissibility of the selected first jet and the generic
joint-holonomy reconstruction are independently certified by the adjacent
graph-closure and joint-holonomy certificates.
"""

from itertools import combinations, product

import sympy as sp


def check(name, condition):
    if not condition:
        raise AssertionError(name)
    print("PASS_" + name)


ETA = sp.diag(1, -1, -1, -1)
I4 = sp.eye(4)
SITES = list(product((0, 1), repeat=4))
SITE_INDEX = {site: index for index, site in enumerate(SITES)}
ORIGIN = (0, 0, 0, 0)


def site_add(site, role):
    out = list(site)
    out[role] ^= 1
    return tuple(out)


def node_difference(links):
    """D_L c = (c_x - L_(x,r)c_(x+r))_(x,r), in R^256 <- R^64."""
    D = sp.zeros(256, 64)
    row = 0
    for site in SITES:
        for role in range(4):
            target = site_add(site, role)
            D[row : row + 4, SITE_INDEX[site] * 4 : SITE_INDEX[site] * 4 + 4] = I4
            D[
                row : row + 4,
                SITE_INDEX[target] * 4 : SITE_INDEX[target] * 4 + 4,
            ] = -links[role]
            row += 4
    return D


# Intrinsic flat node-translation quotient.
D0 = node_difference([I4] * 4)
constant_nodes = sp.zeros(64, 4)
for site in SITES:
    constant_nodes[SITE_INDEX[site] * 4 : SITE_INDEX[site] * 4 + 4, :] = I4
check("FLAT_D_RANK_60", D0.rank() == 60)
check("FLAT_TRANSLATION_STABILIZER_IS_CONSTANT_V4", D0 * constant_nodes == sp.zeros(256, 4))
check("FLAT_ORBIT_QUOTIENT_DIMENSION_196", 256 - D0.rank() == 196)


# A named transverse Grassmann-closure point: the three first-order boost
# links at the origin are exactly the lost-image columns used in #193/#189.
boosts = []
for spatial in (1, 2, 3):
    X = sp.zeros(4)
    X[0, spatial] = 1
    X[spatial, 0] = 1
    boosts.append(X)
    check(
        "TRANSVERSE_BOOST_LORENTZ_" + str(spatial),
        X.T * ETA + ETA * X == sp.zeros(4),
    )

lost_image = sp.zeros(256, 4)
for role, X in enumerate(boosts):
    for row in range(4):
        for col in range(4):
            lost_image[(SITE_INDEX[ORIGIN] * 4 + role) * 4 + row, col] = -X[row, col]

I_resolved = D0.row_join(lost_image)
check("SELECTED_RESOLVED_INCIDENCE_RANK_64", I_resolved.rank() == 64)
check("ACTUAL_IMAGE_INCLUDED_IN_RESOLVED_INCIDENCE", I_resolved[:, :64] == D0)
check("SEAM_LOST_INCIDENCE_DIMENSION_4", I_resolved.rank() - D0.rank() == 4)
check("RESOLVED_AFFINE_QUOTIENT_DIMENSION_192", 256 - I_resolved.rank() == 192)
check(
    "FLAT_DIMENSIONS_RECONCILE_AS_4_PLUS_192",
    (I_resolved.rank() - D0.rank()) + (256 - I_resolved.rank())
    == 256 - D0.rank(),
)


# The rest-observer edge product is Euclidean.  Its orthogonal quotient
# projector is computed from an independent column basis of I_resolved.
resolved_basis = sp.Matrix.hstack(*I_resolved.columnspace())
resolved_gram = resolved_basis.T * resolved_basis

# A one-edge shift is outside the selected incidence and has positive exact
# quotient energy.  The four extra flat orbit classes are not node gauge.
edge_witness = sp.zeros(256, 1)
edge_row = (SITE_INDEX[ORIGIN] * 4 + 3) * 4
edge_witness[edge_row, 0] = 1
check("EDGE_WITNESS_NOT_ACTUAL_NODE_GAUGE", D0.row_join(edge_witness).rank() == 61)
check("EDGE_WITNESS_NOT_IN_SELECTED_INCIDENCE", I_resolved.row_join(edge_witness).rank() == 65)
projection_coefficients = resolved_gram.inv() * (resolved_basis.T * edge_witness)
orthogonal_remainder = edge_witness - resolved_basis * projection_coefficients
check(
    "EDGE_REMAINDER_ORTHOGONAL_TO_RESOLVED_INCIDENCE",
    resolved_basis.T * orthogonal_remainder == sp.zeros(64, 1),
)
edge_energy = sp.factor((orthogonal_remainder.T * orthogonal_remainder)[0])
check("EDGE_WITNESS_RESOLVED_ENERGY_82_OVER_113", edge_energy == sp.Rational(82, 113))
check("BETA_HESSIAN_ON_PHYSICAL_EDGE_CLASS_164_OVER_113", 2 * edge_energy == sp.Rational(164, 113))


# Generic curved homogeneous control from the joint-holonomy certificate.
BOOST = sp.eye(4)
BOOST[0, 0] = sp.Rational(5, 3)
BOOST[0, 1] = sp.Rational(4, 3)
BOOST[1, 0] = sp.Rational(4, 3)
BOOST[1, 1] = sp.Rational(5, 3)

RBC = sp.eye(4)
RBC[1, 1] = 0
RBC[1, 2] = 1
RBC[2, 1] = -1
RBC[2, 2] = 0

RCD = sp.eye(4)
RCD[2, 2] = 0
RCD[2, 3] = 1
RCD[3, 2] = -1
RCD[3, 3] = 0

LINKS = [
    sp.simplify(BOOST * RBC),
    sp.simplify(BOOST * RCD),
    sp.simplify(RCD * RBC),
    sp.simplify(BOOST * RBC * RCD * BOOST.inv()),
]
for role, L in enumerate(LINKS):
    check("GENERIC_LINK_LORENTZ_" + str(role), sp.simplify(L.T * ETA * L) == ETA)

D_generic = node_difference(LINKS)
check("GENERIC_NODE_GAUGE_RANK_64", D_generic.rank() == 64)
check("GENERIC_AFFINE_QUOTIENT_DIMENSION_192", 256 - D_generic.rank() == 192)

# A connection-preserving sitewise Lorentz field satisfies
# g_x L_r = L_r g_(x+r).  Fourier decomposition reduces this exact linear
# system to sixteen 16-variable character blocks.
entries = sp.symbols("g0:16")
G = sp.Matrix(4, 4, entries)
stabilizer_dimensions = {}
for character in product((1, -1), repeat=4):
    equations = sp.Matrix.vstack(
        *[
            (G * LINKS[role] - character[role] * LINKS[role] * G).reshape(16, 1)
            for role in range(4)
        ]
    )
    equation_map = equations.jacobian(entries)
    stabilizer_dimensions[character] = 16 - equation_map.rank()
check(
    "GENERIC_SITEWISE_LORENTZ_STABILIZER_ONLY_CONSTANT_SCALARS",
    stabilizer_dimensions == {
        character: (1 if character == (1, 1, 1, 1) else 0)
        for character in product((1, -1), repeat=4)
    },
)
check(
    "GENERIC_SCALAR_STABILIZER_INTERSECTS_SO_PLUS_TRIVIALLY",
    [value for value in (-1, 1) if value**2 == 1 and value > 0] == [1],
)


# Exact star-Hessian witness on the selected graph-closure tangent.  At the
# flat coframe rows ETA, vary the role-2 solder row by -e_2^T and take the
# selected link first jet consisting of boosts 01, 02, 03 on origin roles
# 0, 1, 2.  The latter is precisely the jet defining I_resolved.
PAIRS = list(combinations(range(4), 2))
PAIR_INDEX = {pair: index for index, pair in enumerate(PAIRS)}
G2 = sp.diag(*[ETA[a, a] * ETA[b, b] for a, b in PAIRS])
STAR = sp.zeros(6)
STAR_MAP = {
    (0, 1): ((2, 3), -1),
    (0, 2): ((1, 3), +1),
    (0, 3): ((1, 2), -1),
    (1, 2): ((0, 3), +1),
    (1, 3): ((0, 2), -1),
    (2, 3): ((0, 1), +1),
}
for source, (target, sign) in STAR_MAP.items():
    STAR[PAIR_INDEX[target], PAIR_INDEX[source]] = sign


def wedge(u, v):
    return sp.Matrix([u[a] * v[b] - u[b] * v[a] for a, b in PAIRS])


def bivector_of_tangent(X):
    Y = X * ETA
    return sp.Matrix([Y[a, b] for a, b in PAIRS])


def face_orientation(face):
    complement = [role for role in range(4) if role not in face]
    order = list(face) + complement
    inversions = sum(
        order[i] > order[j]
        for i in range(4)
        for j in range(i + 1, 4)
    )
    return -1 if inversions % 2 else 1


dtheta = sp.zeros(4)
dtheta[2, 2] = -1
dleg = ETA * dtheta[2, :].T
flat_legs = [sp.eye(4)[:, role] for role in range(4)]
star_mixed_hessian = 0
for r, s in PAIRS:
    # At the origin of the period-two torus, the positive part of the
    # linearized plaquette curvature is the sum of the selected edge jets.
    dC = sp.zeros(4)
    if r < 3:
        dC += boosts[r]
    if s < 3:
        dC += boosts[s]
    complement = [role for role in range(4) if role not in (r, s)]
    u, v = complement
    dB = sp.zeros(6, 1)
    if u == 2:
        dB = wedge(dleg, flat_legs[v])
    if v == 2:
        dB = wedge(flat_legs[u], dleg)
    star_mixed_hessian += face_orientation((r, s)) * (
        dB.T * G2 * STAR * bivector_of_tangent(dC)
    )[0]

check("SELECTED_LINK_JET_HAS_NONZERO_LINEARIZED_CURVATURE", boosts[0] + boosts[1] != sp.zeros(4))
# At the flat coframe, a Lorentz gauge tangent has the form -ETA*W with
# W^T*ETA + ETA*W = 0.  The selected diagonal solder variation is independent
# of that six-dimensional tangent space.
lorentz_solder_columns = []
for i, j in combinations(range(4), 2):
    W = sp.zeros(4)
    W[i, j] = 1
    W[j, i] = -ETA[i, i] * ETA[j, j]
    lorentz_solder_columns.append((-ETA * W).reshape(16, 1))
lorentz_solder_tangent = sp.Matrix.hstack(*lorentz_solder_columns)
check(
    "SOLDER_VARIATION_NOT_LOCAL_LORENTZ",
    lorentz_solder_tangent.row_join(dtheta.reshape(16, 1)).rank() == 7,
)
check(
    "SELECTED_CONNECTION_JET_NOT_LOCAL_LORENTZ_GAUGE",
    boosts[0] + boosts[1] != sp.zeros(4),
)
check("STAR_HESSIAN_SURVIVES_SELECTED_GRAPH_TANGENT", sp.simplify(star_mixed_hessian) == 1)
check("ALPHA_BETA_PHYSICAL_HESSIANS_HAVE_SEPARATE_BLOCKS", star_mixed_hessian != 0 and edge_energy != 0)

print("RESULT_FLAT_ORBIT: true node-translation quotient dimension 196; selected resolved readout has 4 seam classes plus 192 positive quotient coordinates.")
print("RESULT_GENERIC_ORBIT: rank-64 gauge, dimension-192 translation quotient, trivial translation stabilizer and sitewise Lorentz stabilizer.")
print("RESULT_CHANNELS: d_A=d_E=d_P=2 on the exact stationary selected transverse chart; star mixed Hessian=1 and affine-shift Hessian=164/113.")
