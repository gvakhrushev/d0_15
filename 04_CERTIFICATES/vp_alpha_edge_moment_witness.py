#!/usr/bin/env python3
"""D0-ALPHA-SEAM-REALIZATION-NOGO-001. Orthogonal edge splits, one trace scale."""
from itertools import combinations

from sympy import Matrix, Rational, SparseMatrix, diag, ones, trace


def modes_and_incidence():
    # Vertex 0 is the marker. The others in part A have order 1,i,j,k,-1,-i,-j,-k.
    part = [0]*9 + [1]*11 + [2]*13
    edges = [(i, j) for i, j in combinations(range(33), 2) if part[i] != part[j]]
    if len(edges) != 359:
        raise ValueError("edge count")
    incidence = SparseMatrix(33, len(edges),
                             {(i, k): 1 for k, e in enumerate(edges) for i in e})
    columns = [{k for k, (u, _) in enumerate(edges) if u == 0}]
    columns += [{k for k, (u, v) in enumerate(edges) if u == i and part[v] == 1}
                for i in (1, 2, 5, 6)]
    columns += [{k for k, (u, v) in enumerate(edges) if u in (i, i+4) and part[v] == 2}
                for i in (2, 3, 4)]
    basis = SparseMatrix(len(edges), 8, {(k, j): 1 for j, c in enumerate(columns) for k in c})
    if basis.T*basis != diag(24, 11, 11, 11, 11, 26, 26, 26):
        raise ValueError("terminal Gram matrix")
    # On vertices, A and the degree matrix both preserve the space of part means.
    zone = SparseMatrix(33, 3, {(i, label): 1 for i, label in enumerate(part)})
    proj = zone*(zone.T*zone).inv()*zone.T
    degrees = diag(*list(incidence*ones(len(edges), 1)))
    adjacency = incidence*incidence.T - degrees
    if any(op*proj != proj*op for op in (degrees, adjacency)):
        raise ValueError("vertex split")
    return basis, incidence


def moments(x, line):
    """Use unnormalised orthogonal columns. The inverse Gram gives the ordinary trace."""
    inverse = (x.T*x).inv()

    def outside(v):
        return v - x*(inverse*(x.T*v))

    y = outside(line(x))
    z = outside(line(y))
    if not (x.T*y).is_zero_matrix or not (x.T*z).is_zero_matrix:
        raise ValueError("orthogonal projection")
    return tuple(trace(inverse*(u.T*v)) for u, v in ((y, y), (y, z), (z, z)))


def main():
    basis, incidence = modes_and_incidence()

    def line(v):
        return incidence.T*(incidence*v) - 2*v

    # A symmetric line adjacency with nonnegative entries has norm at most
    # its largest row sum. The same bound holds on every orthogonal compression.
    row_sums = line(ones(basis.rows, 1))
    bound = max(row_sums)
    target = Rational(12288, 5) / Rational(1, 3)
    if set(row_sums) != {40, 42, 44} or not bound < target:
        raise ValueError("uniform ratio bound")
    for x, expected in [(basis, (Rational(2678, 3), Rational(84971, 6))),
                        (basis[:, 1:], (871, 13911))]:
        first, second, third = moments(x, line)
        if (first, second) != expected or not 0 < second <= bound*first:
            raise ValueError(("moment mismatch", x.cols, first, second))
        if third <= 0 or second**2 > first*third:
            raise ValueError("symmetric moment inequality")
        print(f"rank {x.cols}   moments {first}, {second}, {third}   ratio {second/first}")
    print(f"Every orthogonal compression has |M2| ≤ {bound} M1. Required ratio {target}.")
    print("PASS_ALPHA_EDGE_MOMENT_WITNESS")


if __name__ == "__main__":
    main()
