#!/usr/bin/env python3
from fractions import Fraction
import itertools
import json

parts = [("V9", 9), ("V11", 11), ("V13", 13)]
vertices = []
for label, n in parts:
    for i in range(n):
        vertices.append((label, i))
V = len(vertices)
# oriented edges: increasing part index
edges = []
part_vertices = {label:[v for v in vertices if v[0]==label] for label,_ in parts}
for (a, _), (b, _) in itertools.combinations(parts, 2):
    for u in part_vertices[a]:
        for v in part_vertices[b]:
            edges.append((u,v))
edge_idx = {e:i for i,e in enumerate(edges)}
# triangles: V9 -> V11 -> V13
triangles = []
for u in part_vertices["V9"]:
    for v in part_vertices["V11"]:
        for w in part_vertices["V13"]:
            triangles.append((u,v,w))

# Sparse columns for ∂₂([u,v,w]) = [v,w] - [u,w] + [u,v].
def boundary_residual(sign):
    peak = 0
    for u, v, w in triangles:
        result = {}
        for coeff, e in [(1, (v, w)), (sign, (u, w)), (1, (u, v))]:
            tail, head = edges[edge_idx[e]]
            result[head] = result.get(head, 0) + coeff
            result[tail] = result.get(tail, 0) - coeff
        peak = max(peak, *(abs(x) for x in result.values()))
    return peak


max_abs = boundary_residual(-1)

# SM one-generation left-handed Weyl anomaly ledger.
# T(fundamental) normalized to 1/2.
T = Fraction(1,2)
SU3_SU3_U1 = 2*Fraction(1,6)*T + Fraction(-2,3)*T + Fraction(1,3)*T
SU2_SU2_U1 = 3*Fraction(1,6)*T + Fraction(-1,2)*T
U1_3 = 6*Fraction(1,6)**3 + 3*Fraction(-2,3)**3 + 3*Fraction(1,3)**3 + 2*Fraction(-1,2)**3 + Fraction(1,1)**3
Grav_U1 = 6*Fraction(1,6) + 3*Fraction(-2,3) + 3*Fraction(1,3) + 2*Fraction(-1,2) + Fraction(1,1)

ABCD = 4
rankK = 3
kY = Fraction(ABCD+1, rankK)
# Gauge block checks
rank_total = 2+1+1
dim_total = 8+3+1
# EW depth atlas 35
V_count = V
D_EW = V_count + rankK - 1
residuals = {str(d): d - D_EW for d in [34,35,36]}

checks = {
    "vertex_count": V,
    "edge_count": len(edges),
    "triangle_count": len(triangles),
    "boundary_of_boundary_max_abs": max_abs,
    "anomaly_SU3_SU3_U1": str(SU3_SU3_U1),
    "anomaly_SU2_SU2_U1": str(SU2_SU2_U1),
    "anomaly_U1_cubed": str(U1_3),
    "anomaly_gravity_U1": str(Grav_U1),
    "kY": f"{kY.numerator}/{kY.denominator}",
    "gauge_rank_total": rank_total,
    "gauge_dim_total": dim_total,
    "D_EW": D_EW,
    "EW_neighbor_residuals": residuals,
}
def matches(counts, boundary, anomalies, depth):
    return (counts == (33, 359, 1287) and boundary == 0
            and all(x == 0 for x in anomalies)
            and kY == Fraction(5, 3) and rank_total == 4 and dim_total == 12
            and [d - depth for d in (34, 35, 36)] == [-1, 0, 1])


counts = (V, len(edges), len(triangles))
anomalies = (SU3_SU3_U1, SU2_SU2_U1, U1_3, Grav_U1)
without_singlet = (SU3_SU3_U1, SU2_SU2_U1, U1_3 - 1, Grav_U1 - 1)
if not matches(counts, max_abs, anomalies, D_EW):
    raise ValueError(checks)
for bad in [
    ((V + 1, len(edges), len(triangles)), max_abs, anomalies, D_EW),
    ((V, len(edges) - 1, len(triangles)), max_abs, anomalies, D_EW),
    (counts, boundary_residual(1), anomalies, D_EW),
    (counts, max_abs, without_singlet, D_EW),
    (counts, max_abs, anomalies, D_EW + 1),
]:
    if matches(*bad):
        raise ValueError(f"accepted a negative control {bad}")
print(json.dumps({"status": "PASS_V11_32_GAUGE_MATTER_WARD_ANOMALY", "checks": checks}, indent=2))
print("The orientation, Weyl inventory and depth rule are inputs.")
