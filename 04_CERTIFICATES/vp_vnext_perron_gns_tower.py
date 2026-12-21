#!/usr/bin/env python3
"""Check trace-form preservation on the actual two-block inclusions of Book 02."""
from golden_arithmetic import mul, powphi
from vp_inductive_spectral_triple_isometric_leg import adj, check, eye, levels, matrix, mul as product
from vp_inductive_spectral_triple_tower import extend


def trace(t, a, n):
    # tau_0(I) = phi^-2 (phi + 1) = 1.
    x = sum(t[i][i] for i in range(a))
    y = sum(t[i][i] for i in range(a, len(t)))
    return mul(powphi(-n - 2), (y, x))


def main():
    print("STRUCTURE_FIXED_BEFORE_NUMBER  Compare the same trace form before and after inclusion.")
    check(powphi(-1) == (-1, 1) and mul(powphi(-1), powphi(1)) == (1, 0), "Perron identities")
    for n, (x, y) in enumerate(levels(3)):
        a, b = len(x), len(y)
        unit = eye(a+b)
        check(trace(unit, a, n) == trace(extend(unit, a), a+b, n+1) == (1, 0), "normalization")
        # Pairing with every diagonal matrix unit determines the block trace.
        for i in range(a+b):
            p = matrix(a+b, a+b, lambda r, s: int(r == s == i))
            check(trace(p, a, n) == trace(extend(p, a), a+b, n+1), "weight mismatch")
        t = matrix(a+b, a+b, lambda i, j: (i-2*j) if (i<a) == (j<a) else 0)
        u = matrix(a+b, a+b, lambda i, j: (2*i+j+1) if (i<a) == (j<a) else 0)
        lhs = product(adj(extend(u, a)), extend(t, a))
        rhs = product(adj(u), t)
        check(lhs == extend(rhs, a) and trace(lhs, a+b, n+1) == trace(rhs, a, n), "GNS form")
    print("PASS_TRACE_COMPATIBLE")
    print("PASS_GNS_ISOMETRY")
    p = [[1, 0], [0, 0]]
    check(trace(p, 1, 0) != trace(extend(p, 1), 2, 0), "missed wrong trace scale")
    print("FAIL_NON_TRACE_PRESERVING_REJECTED")
    # Uniform normalized matrix traces would assign these projections 1/2 and 2/3.
    q = extend(p, 1)
    check(len(q) * p[0][0] != len(p) * sum(q[i][i] for i in range(len(q))), "state mismatch")
    print("FAIL_CHOSEN_GNS_STATE_REJECTED")
    print("PASS_VNEXT_PERRON_GNS_TOWER")


if __name__ == "__main__":
    main()
