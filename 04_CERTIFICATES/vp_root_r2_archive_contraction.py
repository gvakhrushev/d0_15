#!/usr/bin/env python3
"""Book 08 §08.51. Test the proposed integer Laplacian on its archive block."""
from sympy import Matrix, eye, ones, diag
from vp_connectivity_threshold_owner import ZONES, adjacency
from vp_phason_wz_transfer_owner import main as check_roles


def main():
    a = Matrix(adjacency().tolist())
    q = eye(33)-diag(*(ones(n)/n for n in ZONES))
    d = diag(*(a*ones(33, 1)))
    block = q*(d-a)*q
    if (q*q != q or q.trace() != 30 or not (a*q).is_zero_matrix
            or block != d*q or max(d.diagonal()) != 24 or min(d.diagonal()) != 20):
        raise AssertionError("Wrong archive restriction")
    if not (24 > 1 > 24/sum(a)) or block/sum(a) == block:
        raise AssertionError("A rescale must change the operator")
    if check_roles():
        raise AssertionError("Role control failed")
    print("PASS_INTEGER_ARCHIVE_RADIUS_24")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
