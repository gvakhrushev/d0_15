#!/usr/bin/env python3
"""Track 34. Finite mode, descent, saturation and channel checks.

B51 samples a mode family. The signature bound is a separate hypothesis.
B50 uses a specified region map. In #513 the observation available to a
reader and the number of distinguishable messages are inputs. These
conditional examples establish no physical selector, coupling or GR closure.
"""

from __future__ import annotations

if not __debug__:
    raise SystemExit("Assertions are required. Run without -O.")

from fractions import Fraction as F
from itertools import product
import math
import re
from pathlib import Path

from vp_track23_einstein_maxwell_spectral_a4 import check_source, strip_comments

ROOT = Path(__file__).resolve().parent.parent
MOD_34 = ROOT / "03_FORMALIZATION/D0/Condensed/TwoVerifierContradictionSeams.lean"

REQUIRED_34_THEOREMS = [
    "ultrahyperbolic_mode_pde_exact",
    "ultrahyperbolic_two_time_blowup_no_apriori_M",
    "ultraMode_abs_le_of_frequency_bound",
    "d0_signature_uniqueness_4d",
    "one_time_wave_uniform_stability",
    "step_recoding_dependence_contradicts_two_verifier_independence",
    "all_point_recodings_iff_fibre_agreement",
    "two_verifier_step_invariance_forces_region_descent",
    "modular_bit_42_contradicts_finite_resource_overflow",
    "modularBit42_add_periods",
    "modularBit42_no_factor_of_saturation",
    "modularBit42_finite_counter",
    "overflow_binary_detector_unique",
    "finite_record_injective_iff",
    "sr_with_free_side_channel_is_two_verifier_consistent",
    "no_free_side_channel_pigeonhole_kills_hidden1",
]


def check_lean_module(path: Path, required: list[str]) -> None:
    check_source(str(path), tuple(required))
    code = strip_comments(path.read_text(encoding="utf-8"))
    assert not re.search(r"\bnative_decide\b", code), path
    definitions = ("ultraMode", "modularBit42", "overflowSaturate")
    for kind, names in (("theorem", required), ("def", definitions)):
        for name in names:
            assert re.search(rf"^\s*(?:noncomputable\s+)?{kind}\s+{re.escape(name)}\b", code, re.M), name


def ultra_mode(k, delta, t, s):
    return delta * math.cosh(k * t) * math.cos(k * s)


def derivatives(f, x, h):
    """Five-point differences from the sampled values."""
    a, b, c, d, e = (f(x + i*h) for i in range(-2, 3))
    return (math.fsum((a, -8*b, 8*d, -e)) / (12*h),
            math.fsum((-a, 16*b, -30*c, 16*d, -e)) / (12*h*h))


def check_mode(k, delta, t, s):
    # Scale increments with wavelength, and errors with the envelope.
    h = 0.01/k
    envelope = delta * math.cosh(k*t)
    dt, dtt = derivatives(lambda tau: ultra_mode(k, delta, tau, s), t, h)
    ds, dss = derivatives(lambda sigma: ultra_mode(k, delta, t, sigma), s, h)
    assert abs(dt/(k*envelope) - math.tanh(k*t)*math.cos(k*s)) < 1e-8
    assert abs(ds/(k*envelope) + math.sin(k*s)) < 1e-8
    scale = k*k*envelope
    assert abs(dtt/scale - math.cos(k*s)) < 1e-8
    assert abs(dss/scale + math.cos(k*s)) < 1e-8
    assert abs(dtt + dss) < 1e-8 * scale
    if s == 0:
        assert dtt - dss > scale  # The opposite PDE sign fails.
    if t == 0:
        assert dt == 0


def check_b51_ultrahyperbolic_and_4d() -> None:
    # The Lean witness can overflow cosh in binary64. Check its rational
    # lower bound separately, including A <= delta.
    cases = [(6e-5, 0.5, 1e10), (1e-3, 0.25, 1e6), (1e-6, 0.1, 1e12)]
    for d, time, bound in cases + [(1, 1, 1), (2, 1, 1)]:
        d, time, bound = F(d), F(time), F(bound)
        freq = (2*bound/d + 1)/time
        assert freq > 0 and d*(freq*time + 1)/2 == bound + d > bound

    for delta, t, A in cases:
        k = (math.acosh(A / delta) + 1.0) / t
        assert k > 0.0
        for s in [0.0, 0.3, 1.7, math.pi]:
            u0 = ultra_mode(k, delta, 0.0, s)
            assert abs(u0) <= delta + 1e-15
            check_mode(k, delta, 0.0, s)
            check_mode(k, delta, t, s)
        ut = ultra_mode(k, delta, t, 0.0)
        assert ut > A
        assert math.isclose(ut, delta*(math.exp(k*t) + math.exp(-k*t))/2, rel_tol=1e-14)
        assert ultra_mode(k, 0, t, 0) == 0 and ultra_mode(k, delta, 0, 0) == delta < A
        # A cap |k| <= 1/t bounds the growth on these examples.
        cap = 1/t
        assert cap < k
        for limited, d, time in product((-cap, 0, cap), (-delta, delta), (-t, 0, t)):
            assert abs(ultra_mode(limited, d, time, 0)) <= abs(d)*math.exp(cap*abs(time)) < A

    valid = [s for s in range(2, 50) if (s * (s - 1)) // 2 <= 1]
    assert valid == [2]
    assert (2 * (2 - 1)) // 2 == 1 and 2 ** 2 == 4
    # Removing either hypothesis permits a different dimension.
    assert [(s, math.comb(s, 2), s*s) for s in (0, 1, 3)] == [(0, 0, 0), (1, 0, 1), (3, 3, 9)]

    delta = 6e-5
    for k in [1.0, 100.0, 1e5]:
        for t in [0.0, 0.5, 100.0]:
            for x in [0.0, 0.7, 3.1]:
                assert abs(delta * math.cos(k * t) * math.cos(k * x)) <= delta + 1e-15


def check_b50_recoding() -> None:
    # Finite discrete spaces. Enumerate all fibre-preserving self-maps,
    # including noninvertible ones, and all binary verdicts on two regions.
    records = range(4)
    for pi in ((0, 0, 0, 1), (0, 0, 0, 0)):
        recodings = [sigma for sigma in product(records, repeat=4)
                     if tuple(pi[j] for j in sigma) == pi]
        for local in product((0, 1), repeat=4):
            lifts = [base for base in product((0, 1), repeat=2)
                     if tuple(base[t] for t in pi) == local]
            agrees = all(local[i] == local[j] for i, j in product(records, repeat=2)
                         if pi[i] == pi[j])
            changes = [(sigma, i) for sigma in recodings for i in records
                       if local[sigma[i]] != local[i]]
            assert agrees == (not changes) == bool(lifts)
            if changes:
                assert not lifts
                assert any(len(set(sigma)) == 4 for sigma, _ in changes)
                assert any(len(set(sigma)) < 4 for sigma, _ in changes)
            elif set(pi) == {0, 1}:
                assert len(lifts) == 1
            else:
                assert len(lifts) == 2  # Missing region, both values possible.

    # Invariance under one same-region swap need not give fibre agreement.
    pi, local = (0, 0, 0, 1), (0, 0, 1, 0)
    swap = (1, 0, 2, 3)
    assert tuple(pi[j] for j in swap) == pi and tuple(local[j] for j in swap) == local
    assert pi[0] == pi[2] and local[0] != local[2]
    # A change across different regions can occur even for a pullback.
    base = (0, 1)
    lifted = tuple(base[t] for t in pi)
    assert pi[0] != pi[3] and lifted[0] != lifted[3]


def modular_bit(H, J):
    # Lean's natural division by zero returns zero.
    return ((J + H) // (2 * H)) % 2 if H else 0


def check_threshold_detectors(C):
    # The two-class observation forgets more than saturation when C > 0.
    counts = range(C + 3)
    threshold = tuple(j > C for j in counts)
    complement = tuple(not bit for bit in threshold)
    outputs = {tuple(table[bit] for bit in threshold)
               for table in product((False, True), repeat=2)}
    assert len(outputs) == 4
    assert {d for d in outputs if d[0] != d[C+1]} == {threshold, complement}
    assert (False,)*len(counts) in outputs  # Nonconstancy matters.
    if C:
        other = tuple(min(j, C+1) != 0 for j in counts)
        assert other[0] != other[C+1] and other not in outputs
    if C <= 5:
        # Classify directly on the observed counts without assuming dependence.
        detectors = set()
        for d in product((False, True), repeat=len(counts)):
            if all(d[i] == d[j] for i, j in product(counts, repeat=2)
                   if threshold[i] == threshold[j]):
                detectors.add(d)
        assert detectors == outputs


def check_ledger_counts():
    # D8/M1/M1_LEDGER_RU.md §19, (41)-(43). H is the contribution of a
    # mark. C is the capacity. This checks the arithmetic of the supplied
    # row at n=4^16, without rerunning the underlying physical preparation.
    n = 4**16
    h = F(1, n)
    M, Tc, D2, P = n**6, n**12 * math.isqrt(n), 3432, 24
    H = 24*(2*Tc)**3 * 2*M//n
    C = 2*192*D2*(n//16)**4 * (16*Tc)**3 * P
    assert F(C, H) == 5148*h < 1

    def refusal(J):
        return int(J > C)

    # Both cutoffs happen to give the same answers on the ledger rows.
    # Compare the arithmetic at the boundary, without assuming reachability.
    assert C+1 < H and [refusal(j) for j in (C, C+1, H)] == [0, 1, 1]

    X = Z = F(-1, 16*math.isqrt(n))
    offset = (X - 4*Z)/h
    assert offset == 12288
    for base, ratios in ((offset, [12288, 12290, 12286, 12288]), (0, [0, 2, 2, 0])):
        assert base % 4 == 0 and F(C, H) < 1  # strict margin (43)
        rows = []
        for sigma, tau in product((1, -1), repeat=2):
            signed = H*(base + sigma - tau)
            assert F(signed).denominator == 1
            J = abs(int(signed))
            assert J % H == 0
            rows.append((J//H, refusal(J), modular_bit(H, J)))
            for error in (-C, 0, C):
                assert modular_bit(H, abs(int(signed) + error)) == (sigma != tau)
        assert [row[0] for row in rows] == ratios
        assert [row[1] for row in rows] == ([1]*4 if base else [0, 1, 1, 0])
        assert [row[2] for row in rows] == [0, 1, 1, 0]
        if base:
            assert {min(ratio*H, C+1) for ratio, _, _ in rows} == {C+1}
    # At equality in (43), an error of C can put equal signs on the
    # rounding boundary, even though the unperturbed bit is zero.
    assert modular_bit(H, H-C) == 0 and modular_bit(H, H-C+C) == 1


def check_513_modular_bit_and_channel_boundary() -> None:
    check_ledger_counts()
    check_threshold_detectors(0)
    assert modular_bit(0, 1) == modular_bit(0, 3) == 0
    for H in [1, 2, 5, 17, 100]:
        # Original example with an additional saturation assumption C=H.
        J1 = H + 1
        J2 = 3 * H + 1
        sat1 = min(J1, H + 1)
        sat2 = min(J2, H + 1)
        assert sat1 == sat2 == H + 1
        b1 = modular_bit(H, J1)
        b2 = modular_bit(H, J2)
        assert b1 == 1 and b2 == 0 and b1 != b2
        check_threshold_detectors(H)

        # Compare counters on identical streams. The cyclic one uses 4H
        # states for each fixed H. No H-independent state bound is claimed.
        period = 4*H
        phase = 0
        for j in range(2*period + 1):
            bit = modular_bit(H, j)
            assert phase == j % period
            assert bit == int(H <= phase < 3*H)
            assert modular_bit(H, j + 2*H) == 1 - bit
            assert modular_bit(H, j + period) == bit
            phase = (phase + 1) % period
        # With a separate threshold C, the saturating observation merges
        # opposite bits at C+1 and C+1+2H. The test here uses natural counts.
        for C in (0, H-1, H, 11*H+2):
            shifted = (J1 + period*C, J2 + period*C)
            assert [min(j, C+1) for j in shifted] == [C+1, C+1]
            assert [modular_bit(H, j) for j in shifted] == [1, 0]
            saturated = 0
            fibres = {}
            for j in range(C + 2*H + 2):
                assert saturated == min(j, C+1)
                fibres.setdefault(saturated, set()).add(modular_bit(H, j))
                saturated = min(saturated + 1, C+1)
            assert {x for x, values in fibres.items() if len(values) > 1} == {C+1}
            assert modular_bit(H, C+1) != modular_bit(H, C+1+2*H)

    # Exhaust all encodings for N=1. At K=0 there is no encoding at all.
    for size in range(5):
        maps = tuple(product(range(size), repeat=3))
        injections = [enc for enc in maps if len(set(enc)) == 3]
        assert len(maps) == size**3
        assert len(injections) == size*(size-1)*(size-2)
        assert bool(injections) == (size >= 3)
    assert 3**0 == 4**0 == 1
    assert tuple(product(range(1), repeat=3**0)) == ((0,),)
    for N in range(1, 8):
        assert 3 ** N <= 4 ** N
        K = 3 ** N - 1
        assert K < 3 ** N
        # Enumerate ternary inputs and recover each one from its index,
        # both at the exact message threshold and in the larger alphabet.
        states = tuple(product(range(3), repeat=N))
        assert len(states) == 3**N
        for size in (3**N, 4**N):
            code = {state: i for i, state in enumerate(states)}
            assert len(set(code.values())) == len(states)
            for state, i in code.items():
                assert 0 <= i < size
                assert tuple((i // 3**p) % 3 for p in reversed(range(N))) == state
        short = tuple(i % K for i in range(len(states)))
        assert len(set(short)) == K
        assert short[0] == short[K] and states[0] != states[K]
        # A collision only rules out recovery of the full input. Here a
        # coarser question still factors through the short message.
        assert all((state == states[1]) == (short[i] == 1)
                   for i, state in enumerate(states))


def main() -> int:
    check_lean_module(MOD_34, REQUIRED_34_THEOREMS)
    check_b51_ultrahyperbolic_and_4d()
    check_b50_recoding()
    check_513_modular_bit_and_channel_boundary()
    print("PASS Track 34 finite mode, recoding, overflow and channel checks.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
