#!/usr/bin/env python3
"""Track 10: Honest R5 Selection Boundary Audit for (V_11, 6/5).

Tests whether canonical finite D0 scene invariants uniquely force dim(V) = 11
and geometric weight w = 6/5, or whether multiple algebraically valid
decompositions exist (triggering the honest stop-rule: R5 selection remains open).
Uses Python standard library only.
"""

from __future__ import annotations

from fractions import Fraction


def main() -> int:
    target = Fraction(12288, 5)  # 2457.6

    # 1. Exact uniqueness of w for each candidate dimension d (matching Lean theorem
    #    D0.GRClosure.r5_selection_underdetermination).
    candidates = []
    for d in range(1, 16):
        w = target / (2 ** d)
        assert w * (2 ** d) == target
        candidates.append((d, w))

    # 2. Check small-denominator rational weights w = p / q with q <= 10 across d = 1..15.
    simple_hits = [(d, w) for d, w in candidates if w.denominator <= 10]
    assert (11, Fraction(6, 5)) in simple_hits
    assert (10, Fraction(12, 5)) in simple_hits
    assert (12, Fraction(3, 5)) in simple_hits
    assert (13, Fraction(3, 10)) in simple_hits

    # 3. Check structural decompositions of 11 from D0 core invariants:
    #    - 3 (spatial Q_8/su(2) axes) + 8 (|Q_8| / octonion dim) = 11
    #    - 1 (time) + 3 (space) + 7 (Im(O) / Fano) = 11
    #    - 33 / 3 = 11 (33-vertex complete tripartite scene divided by 3 zones)
    d_decomps = {
        "space3_plus_Q8": 3 + 8,
        "spacetime4_plus_ImO7": 4 + 7,
        "scene33_div_3zones": 33 // 3,
    }
    assert all(v == 11 for v in d_decomps.values())

    # 4. Check structural decompositions of 6/5:
    #    - 1 + 1/5 (discriminant 5 of Q(phi))
    #    - 12/10 (12 edges of 3-zone bipartite block / 10)
    #    - 6/5 (ratio of 6 antisymmetric bivector planes in 4D to 5)
    w_decomps = {
        "one_plus_inv_disc5": Fraction(1) + Fraction(1, 5),
        "bivector6_over_disc5": Fraction(6, 5),
    }
    assert all(v == Fraction(6, 5) for v in w_decomps.values())

    # 5. Stop-rule verdict: multiple small-denominator (d, w) pairs satisfy w * 2^d = 2457.6
    #    and multiple distinct combinatorial expressions equal 11 and 6/5, so without an
    #    operator-level derivation from the D0 axiom, (V_11, 6/5) is a *compatible*
    #    realization, NOT a uniquely forced theorem.
    assert len(simple_hits) >= 4

    print("R5 Selection Boundary Audit (Track 10)")
    print(f"  Target: {target} ({float(target)})")
    print(f"  Simple-denominator (q<=10) solutions (d, w): {[(d, str(w)) for d, w in simple_hits]}")
    print(f"  Candidate D0 decompositions of d=11: {d_decomps}")
    print(f"  Candidate D0 decompositions of w=6/5: { {k: str(v) for k, v in w_decomps.items()} }")
    print("  VERDICT: STOP-RULE TRIGGERED — (V_11, 6/5) is algebraically compatible,")
    print("           but not uniquely forced by existing D0 core operators.")
    print("PASS Track 10 R5 selection boundary audit.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
