#!/usr/bin/env python3
"""D0-PHI-STURMIAN-PROFINITE-CODE-CONJUGACY-001. Check two prefix algorithms.

For every n>=1, sigma^(n+1)(a) = sigma^n(a) sigma^(n-1)(a) since
sigma(a)=ab and sigma(b)=a. This recurrence and the seeds prove equality
at all substitution depths. The executable checks only finite words.
"""
from collections import Counter

from vp_phi_sturmian_cylinder_conjugacy import fib_word as sub_word, factors

if not __debug__:
    raise RuntimeError("Run certificate without -O")

def concat_word(min_len):
    s_prev, s = "b", "a"          # S_1=b, S_2=a, S_{n}=S_{n-1}.S_{n-2}
    while len(s) < min_len:
        s, s_prev = s + s_prev, s
    return s


def counts(w, length):
    return Counter(w[i:i + length] for i in range(len(w) - length + 1))


def main() -> int:
    print("=== D0-PHI-STURMIAN-PROFINITE-CODE-CONJUGACY-001  Fibonacci substitution and concatenation prefixes ===")
    print("STRUCTURE_FIXED_BEFORE_NUMBER: inverse system of finite cylinder partitions of the golden word; two "
          "constructions (substitution; Fibonacci concatenation) compared over increasing windows before any value")

    sub = sub_word(6000)
    con = concat_word(6000)
    N = len(sub)
    assert len(con) == N

    # (1)+(2) projection compatibility: the two codings agree letter-by-letter over increasing windows
    for W in (50, 200, 1000, 4000):
        assert sub[:W] == con[:W], f"two codings must agree on the length-{W} window"
    print("PASS_INVERSE_SYSTEM_COMPATIBLE  substitution and Fibonacci-concatenation codings agree letter-by-letter over "
          "windows 50,200,1000,4000 (projection-compatible inverse system)")

    # (3) equal cylinder languages AND frequencies over increasing windows
    for L in range(1, 12):
        assert factors(sub[:N], L) == factors(con[:N], L), f"cylinder languages must match at L={L}"
        assert counts(sub, L) == counts(con, L), f"Factor counts at {L}"
    print("PASS_LANGUAGE_AND_FREQUENCY_EQUAL  finite cylinder languages AND frequencies agree for L=1..11 over the full window")

    assert sub == con, "Whole prefixes must agree"
    print(f"PASS_PREFIX_EQUALITY  full length {N}. Book 06 supplies the recurrence proof.")

    # ---- negative controls (must be distinguished / rejected) ----
    per = "ab" * 3000
    assert factors(per, 8) != factors(sub[:N], 8), "control: a periodic (rational-slope) coding has a different cylinder language"
    print("FAIL_PERIODIC_RATIONAL_REJECTED  a periodic/rational-slope coding is distinguished (different cylinder language)")
    wrong = sub_word(6000).replace("a", "aa", 1)
    assert wrong[:200] != sub[:200], "control: a wrong substitution diverges on a finite window"
    print("FAIL_WRONG_SUBSTITUTION_REJECTED  a perturbed substitution diverges on a finite window")
    # language equality WITHOUT frequency equality: a finite rearrangement keeps short factors but shifts frequencies
    skew = ("a" * 100) + sub[:N]
    assert factors(skew, 2) == factors(sub, 2)
    assert abs(skew.count("a") / len(skew) - sub.count("a") / N) > 1e-3
    print("FAIL_LANGUAGE_WITHOUT_FREQUENCY_REJECTED  matching the factor SET but not the frequencies is rejected (both required)")
    # frequency equality on SHORT windows only: a word agreeing for length<=8 then going periodic
    short = sub[:300] + "ab" * 1000
    assert short[:300] == sub[:300] and short[400:600] != sub[400:600], "control: short-window agreement is not enough"
    print("FAIL_SHORT_WINDOW_ONLY_REJECTED  agreement on short windows only (then periodic) FAILS on longer windows")
    inj = sub[:1000] + "X" + sub[1000:2000]
    assert inj[:1001] != sub[:1001], "control: an injected stray symbol is detected"
    print("FAIL_INJECTED_WORD_REJECTED  an injected stray symbol is detected on a finite window")

    print("PASS_PHI_STURMIAN_PROFINITE_CODE_CONJUGACY")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
