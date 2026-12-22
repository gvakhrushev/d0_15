#!/usr/bin/env python3
"""D0-HYPERCHARGE-FLOW-LATTICE-001. The physical map to fields remains open."""

from sympy import Matrix, SparseMatrix, ones, zeros

from vp_hypercharge_anomaly_variety import BL, Y, check, free
from vp_kernel_zone_split import A, N, ZONE


def main():
    edges = [(i, j) for i in range(N) for j in range(i+1, N) if A[i, j]]
    index = {edge: i for i, edge in enumerate(edges)}
    check(N == 33 and len(index) == 359, "incorrect graph")
    B = SparseMatrix.zeros(N, len(edges))
    for edge, k in index.items():
        i, j = edge
        B[i, k], B[j, k] = -1, 1
    # Rank at most N-1. Removing vertex 0 on this tree gives a unit minor.
    tree = [(0, j) for j in range(9, N)] + [(i, 9) for i in range(1, 9)]
    check(ones(1, N)*B == zeros(1, len(edges)), "non-zero column sum")
    check(abs(B[1:, [index[e] for e in tree]].det()) == 1, "tree minor")
    check(len(edges) - len(tree) == 327, "cycle rank")

    # Columns are unit flows on the three cyclic zone pairs. Work on
    # actual edges so every endpoint contributes its full multiplicity.
    pairs = ((0, 1), (1, 2), (2, 0))
    lift = Matrix([[int((ZONE[i], ZONE[j]) == pair) - int((ZONE[j], ZONE[i]) == pair)
                    for pair in pairs] for i, j in edges])
    div = B * lift
    check(lift.rank() == 3 and div.rank() == 2, "invariant cycle dimension")
    weights = Matrix([13, 9, 11])
    check(div*weights == zeros(N, 1), "invariant cycle ratios")
    check(div*ones(3, 1) != zeros(N, 1), "constant weights ignore zone sizes")
    labels = set(Y) - {0}
    values = set(lift*weights) | set(-lift*weights)
    check(len(labels | {-x for x in labels}) == 10 > len(values) == 6, "odd readout")
    print("PASS_INVARIANT_CURRENT cyclic weights 13t,9t,11t. Odd scalar readout excluded.")

    cycle = zeros(len(edges), 1)
    for edge in [(0, 9), (9, 20), (0, 20)]:
        cycle[index[edge]] = -1 if edge == (0, 20) else 1
    check(B*cycle == zeros(N, 1), "triangle current")
    broken = cycle.copy()
    broken[index[0, 20]] *= -1
    check(B*broken != zeros(N, 1), "reversing one edge must break conservation")

    # Two rational linear maps on the same current lattice. Both use the
    # same edge and give anomaly-free rows. Neither is physically preferred here.
    outputs = [cycle[index[0, 9]]*row for row in (Y, BL)]
    check(all(map(free, outputs)) and Matrix.hstack(*outputs).rank() == 2, "distinct readouts")
    check([max(x.q for x in row) for row in outputs] == [6, 3], "denominators")
    print("PASS_VP_HYPERCHARGE_GRAPH_FLOW_OWNER rank 32, 327 free currents. "
          "D0-HYPERCHARGE-GRAPH-FLOW-OWNER-001 remains a PROOF-TARGET.")


if __name__ == "__main__":
    main()
