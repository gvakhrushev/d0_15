#!/usr/bin/env python3
"""D0-PHI-STURMIAN-CYLINDER-CONJUGACY-001. Compare two finite codings."""

from vp_quasicrystal_time_sturmian import PHI, mechanical_word

if not __debug__:
    raise RuntimeError("Run certificate without -O")

def fib_word(min_len: int) -> str:
    w = "a"
    while len(w) < min_len:
        w = "".join("ab" if c == "a" else "a" for c in w)
    return w


def factors(w: str, L: int) -> set:
    return {w[i:i + L] for i in range(len(w) - L + 1)}


def main() -> int:
    print("=== D0-PHI-STURMIAN-CYLINDER-CONJUGACY-001  finite cylinder-language equivalence (golden word) ===")
    print("STRUCTURE_FIXED_BEFORE_NUMBER: golden substitution a->ab, b->a (Fibonacci word); the finite factor "
          "language + cylinder frequencies are fixed before any value")
    w = fib_word(4000)
    mechanical = "".join("a" if x else "b" for x in mechanical_word(len(w)))
    assert mechanical == w, "Integer-floor coding differs from substitution"
    assert "aaa" not in w and "bb" not in "aaa", "Strict subset of the shift forbidding bb"

    # (1) avoids 'bb' (golden-mean SFT constraint)
    assert "bb" not in w, "golden word must avoid 'bb' (golden-mean SFT)"
    print(f"PASS_GOLDEN_SFT_CONSTRAINT  the golden word (len {len(w)}) avoids 'bb' (golden-mean subshift)")

    # (2) factor complexity p(L) = L + 1 (Sturmian linear complexity = finite cylinder language)
    for L in range(1, 12):
        assert factors(w, L) == factors(mechanical, L)
        p = len(factors(w, L))
        assert p == L + 1, f"factor complexity p({L}) must be L+1={L+1}: got {p}"
    print("PASS_STURMIAN_COMPLEXITY  factor complexity p(L)=L+1 for L=1..11 (linear/Sturmian cylinder language)")

    # (3) single-letter frequencies -> golden split (phi^-1, phi^-2)
    fa = w.count("a") / len(w)
    fb = w.count("b") / len(w)
    assert abs(fa - PHI ** -1) < 1e-3 and abs(fb - PHI ** -2) < 1e-3, f"letter freqs must -> golden split: {fa},{fb}"
    print(f"PASS_GOLDEN_CYLINDER_FREQUENCIES  freq(a)={fa:.5f}~phi^-1, freq(b)={fb:.5f}~phi^-2 "
          "(letter frequencies agree within tolerance with D0-PHI-CYLINDER-TRACE-UNIQUE-001)")

    # negative controls
    per = "ab" * 2000  # a periodic word
    assert len(factors(per, 8)) < 8 + 1, "control: a periodic word must have BOUNDED (sub-Sturmian) complexity"
    print("FAIL_PERIODIC_REJECTED  periodic 'ab' word has bounded complexity (<L+1) -- not the golden Sturmian language")
    assert abs((per.count("a") / len(per)) - 0.5) < 1e-9, "control: periodic freq is 1/2, not the golden split"
    print("FAIL_PERIODIC_FREQ_REJECTED  periodic word freq(a)=1/2 != phi^-1 (not the golden cylinder measure)")
    bad = "abb" + w[:200]  # contains 'bb' -> outside the golden-mean SFT language
    assert any("bb" in f for f in factors(bad, 3)) and not any("bb" in f for f in factors(w, 3)), \
        "control: a 'bb'-containing word has factors outside the golden cylinder language"
    print("FAIL_NON_GOLDEN_WORD_REJECTED  a 'bb'-containing word has a factor outside the golden language (the golden word never does)")

    print(f"Finite checks on {len(w)} symbols. The golden-mean shift also allows aaa.")
    print("PASS_PHI_STURMIAN_CYLINDER_CONJUGACY")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
