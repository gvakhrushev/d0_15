#!/usr/bin/env python3
"""Book 02 §02.15.2. Test the chosen representation and its metric obstruction."""
from vp_inductive_spectral_triple_isometric_leg import (
    adj, check, compatible, diag, eye, grade, isometry, levels, matrix, mul, word_inclusion,
)


def extend(t, a):
    """Represent (A,B) at the next level by (diag(A,B),A), with A of size a."""
    n = len(t)
    return matrix(n + a, n + a, lambda i, j:
                  t[i][j] if i < n and j < n else
                  t[i - n][j - n] if i >= n and j >= n else 0)


def intertwines(t, a, j):
    return mul(extend(t, a), j) == mul(j, t)


def main():
    print("STRUCTURE_FIXED_BEFORE_NUMBER  Test all block matrix units at four transitions.")
    pairs = list(levels(4))
    p = diag([1, 0])
    for n, ((x, y), (u, v)) in enumerate(zip(pairs, pairs[1:])):
        a, b = len(x), len(y)
        check((len(u), len(v)) == (a + b, a), "wrong Bratteli incidence")
        j = word_inclusion(x + y, u + v)
        d, e = list(map(grade, x + y)), list(map(grade, u + v))
        check(compatible(d, e, j), "Dirac compatibility")
        check(not isometry(adj(j)), "the downward projection has a kernel")
        check(extend(eye(a + b), a) == eye(2 * a + b), "unit")
        for block in (range(a), range(a, a + b)):
            for r in block:
                for s in block:
                    t = matrix(a + b, a + b, lambda i, k: int(i == r and k == s))
                    check(intertwines(t, a, j), f"failed matrix unit {(n, r, s)}")
                    # On the new block D is scalar. The old commutator extends by zero.
                    image = extend(t, a)
                    for i, row in enumerate(image):
                        for k, value in enumerate(row):
                            old = (d[i] - d[k]) * t[i][k] if max(i, k) < a + b else 0
                            check((e[i] - e[k]) * value == old, "incorrect commutator")
        p = extend(p, a)
        check(mul(diag(e), p) == mul(p, diag(e)) and p[0][0] - p[1][1] == 1,
              "lost nonscalar element of the seminorm kernel")
    print("PASS_ALGEBRA_EMBEDS  Representation dimensions 2,3,5,8,13. Algebra dimensions 2,5,13,34,89.")
    print("PASS_OBSTRUCTION  The two initial vector states separate a projection of zero seminorm.")
    print("FAIL_INVERSE_AS_EMBEDDING_REJECTED")

    # Exchanging the initial vectors preserves grade but breaks the representation.
    x, y = pairs[0]
    u, v = pairs[1]
    swap = word_inclusion(y + x, u + v)
    check(compatible([0, 0], [0, 0, 1], swap), "control must pass compression")
    check(not intertwines(diag([1, 0]), 1, swap), "manual embedding escaped the algebra test")
    print("FAIL_MANUAL_HILBERT_REJECTED")
    print("MISSING_ARTIFACT  Physical identification, scale selection, metric and convergence.")
    print("PASS_INDUCTIVE_SPECTRAL_TRIPLE_TOWER")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
