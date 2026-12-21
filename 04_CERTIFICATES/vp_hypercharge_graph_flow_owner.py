#!/usr/bin/env python3
"""D0-HYPERCHARGE-FLOW-LATTICE-001. The physical map to fields remains open."""

from sympy import Matrix, SparseMatrix, ones, zeros

from vp_hypercharge_anomaly_variety import BL, Y, check, free
from vp_kernel_zone_split import A, N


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
