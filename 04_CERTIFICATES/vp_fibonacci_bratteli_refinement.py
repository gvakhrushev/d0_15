#!/usr/bin/env python3
"""Recover finite incidence from allowed pairs and test the positive weight vector."""
from golden_arithmetic import mul, powphi
from vp_inductive_spectral_triple_isometric_leg import check, levels


def incidence(words):
    return [[int(i + j in words) for j in "01"] for i in "01"]


def derived(words, matrix):
    return set(words) == {a + b for a in "01" for b in "01" if a + b != "11"} and incidence(words) == matrix


def main():
    print("STRUCTURE_FIXED_BEFORE_NUMBER  Start with words avoiding 11.")
    pairs = list(levels(5))
    words = pairs[1][0] + pairs[1][1]
    m = incidence(words)
    check(derived(words, m) and m == [[1, 1], [1, 0]], "incidence")
    print("PASS_INCIDENCE_FROM_LANGUAGE")
    for i in range(2):
        for j in range(2):
            check(sum(m[i][k] * m[k][j] for k in range(2)) == m[i][j] + (i == j), "M^2 = M+I")
    print("PASS_PERRON_GOLDEN")
    a, b = 1, 1
    for x, y in pairs:
        check((len(x), len(y)) == (a, b), "word counts differ from incidence")
        a, b = a + b, a
    counts = [len(x + y) for x, y in pairs]
    check(counts == [2, 3, 5, 8, 13, 21], "Fibonacci counts")
    print("PASS_FIBONACCI_DIMS", counts)
    weights = (powphi(1), powphi(0))
    for j in range(2):
        image = tuple(sum(weights[i][k] * m[i][j] for i in range(2)) for k in range(2))
        check(image == mul(weights[j], powphi(1)), "Perron vector")
    print("PASS_TRACE_RATIO_PHI  Positive left eigenvector (phi, 1).")
    for tag, evidence, candidate in [
        ("MANUAL_INCIDENCE", [], m), ("FIBONACCI_INSERTED", words + ["11"], m),
        ("EXTERNAL_SUBSTITUTION", ["01", "10"], [[0, 1], [1, 0]]),
        ("WRONG_ORDER", words, [[0, 1], [1, 1]]),
    ]:
        check(not derived(evidence, candidate), tag)
        print(f"FAIL_{tag}_REJECTED")
    print("PASS_FIBONACCI_BRATTELI_REFINEMENT")


if __name__ == "__main__":
    main()
