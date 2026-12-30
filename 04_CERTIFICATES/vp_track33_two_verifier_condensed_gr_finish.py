#!/usr/bin/env python3
"""Track 33. Finite agreement, count, radial and readout examples.

Research draft. Equal reports need not be correct or independent. The
directional encoder tests an assigned real vector against a threshold.
Its entries are separate from the Kottler parameters. The examples do
not derive physical field equations or establish GR closure.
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
from vp_track25_kottler_sm_rg import check_kottler, profile
from vp_track28_condensed_liquid_propinquity import finite_real
from vp_track30_condensed_variational_gr_wave import slope

ROOT = Path(__file__).resolve().parent.parent
MOD_33A = ROOT / "03_FORMALIZATION/D0/Condensed/TwoVerifierReproducibilityDescent.lean"
MOD_33B = ROOT / "03_FORMALIZATION/D0/Condensed/CondensedGRFinishRealization.lean"

REQUIRED_33A_THEOREMS = [
    "verifier_disagreement_possible_iff",
    "verifier_agreement_shared_alternative",
    "verifier_agreement_iff_reference",
    "fibre_pair_agreement_iff",
    "fibre_pair_agreement_iff_descent",
    "two_verifier_budget_forces_equality_iff",
    "no_factor_of_fibre_disagreement",
    "one_verifier_agreement_trivial",
    "single_verifier_indistinguishable_from_fiction",
    "single_verifier_admits_nonzero_einstein_defect",
    "k_verifiers_iff_pairwise_two_verifiers",
    "two_verifiers_separate_physics_from_fiction",
    "two_verifier_reproducibility_iff_descent",
    "condensed_two_verifier_einstein_descent",
    "two_verifier_count_iff_finiteReading",
    "two_verifiers_reject_fictional_disagreement",
]

REQUIRED_33B_THEOREMS = [
    "kottler_radial_identity",
    "kottlerKretschmann_pos_iff",
    "kottler_vacuum_exact_and_curved",
    "twoVerifierDirReading_possible_iff",
    "twoVerifierDirReading_bound_iff",
    "directional_questions_separate_components",
    "condensedGRStage_nonzero_leakage",
    "condensedGRStage_error_on_lift",
    "condensedGRFinish_solves_iff",
    "condensedGRFinish_questions_ignore_sign",
    "condensedGRFinish_issued_iff",
    "condensedGRFinish_admission",
    "condensedGRFinish_limits",
    "condensedGRFinish_realization",
    "condensedGRFinish_stationary_iff",
    "condensedGRFinish_stationary_not_issued",
    "offShell_kottler_defect_rejected_by_two_verifiers",
    "constant_leakage_breaks_small_work",
]


def check_lean_module(path: Path, required: list[str]) -> None:
    if path.name == MOD_33A.name:
        structures = ()
        definitions = ("VerifierAgreement", "fibrePairReports", "twoVerifierCountReading")
        lemmas = ()
    else:
        structures = ("Curved4DEinsteinState", "CondensedGRTape")
        definitions = (
            "kottlerLapse", "kottlerLapseDeriv", "kottlerKretschmann", "twoVerifierDirReading",
            "proj4D", "lift4D", "leakage4D", "einsteinSource4D", "condensedGRStage",
            "condensedGR_rowReadout", "condensedGRFinishFamily",
        )
        lemmas = ("einsteinSource4D_apply", "einsteinSource4D_norm_le",
                  "abs_le_einsteinSource4D_norm", "leakage4D_apply", "condensedGRStage_sub_eq")
    check_source(str(path), tuple(required) + lemmas)
    code = strip_comments(path.read_text(encoding="utf-8"))
    assert not re.search(r"\bnative_decide\b", code), path
    for kind, names in (("theorem", required), ("structure", structures), ("def", definitions)):
        for name in names:
            assert re.search(rf"^\s*(?:noncomputable\s+)?{kind}\s+{re.escape(name)}\b", code, re.M), name


def check_agreement_and_descent():
    # Vary the number of probes and values, including empty types.
    for k in (0, 1, 2, 3, 5):
        for probes, values in product(range(3), repeat=2):
            disagreement = False
            outcomes = tuple(product(range(values), repeat=probes))
            for reports in product(outcomes, repeat=k):
                pairwise = all(x[a] == y[a] for x in reports
                               for y in reports for a in range(probes))
                assert pairwise == (len(set(reports)) <= 1)
                for ref in reports:
                    assert pairwise == all(x == ref for x in reports)
                disagreement |= not pairwise
            assert disagreement == (k >= 2 and probes > 0 and values >= 2)

    zero = (0, 0, 0, 0)
    for values in ((0, 1), (zero, (1, 0, 0, 0), (0, -2, 1, 0))):
        for projection in ((0, 1, 0, 1), (0, 0)):
            for local in product(values, repeat=len(projection)):
                agrees = all(local[i] == local[j] for i, t in enumerate(projection)
                             for j, u in enumerate(projection) if t == u)
                pairs = [(i, j) for i, t in enumerate(projection)
                         for j, u in enumerate(projection) if t == u]
                assert agrees == ([local[i] for i, _ in pairs] == [local[j] for _, j in pairs])
                # Search both base values without selecting representatives.
                lifts = [g for g in product(values, repeat=2)
                         if tuple(g[t] for t in projection) == local]
                assert bool(lifts) == agrees
                if set(projection) == {0, 1}:
                    assert (len(lifts) == 1) == agrees
                    if agrees and values[0] == zero:
                        base = lifts[0]
                        assert all(v == zero for v in base) == all(v == zero for v in local)
                        assert max(abs(x) for v in base for x in v) == max(
                            abs(x) for v in local for x in v)
                elif agrees:
                    assert len(lifts) == len(values) > 1


def reading(left, right, budget):
    """Build the three filtered finite sets used by twoVerifierCountReading."""
    counts = (left, right, budget)
    if any(type(x) is not int or x < 0 for x in counts):
        raise ValueError("expected natural counts")
    size = sum(counts) + 1
    return size, tuple(frozenset(k for k in range(size) if k < c) for c in counts)


def allocations(record):
    size, sets = record
    if len(sets) != 3 or any(not s <= set(range(size)) for s in sets):
        raise ValueError("invalid finite reading")
    left, right, budget = map(len, sets)
    return {(dl, dr) for dl in range(budget+1) for dr in range(budget+1-dl)
            if left + dr == right + dl}


def check_two_verifier_logic() -> None:
    check_agreement_and_descent()
    # A single report passes even with a nonzero residual.
    v1 = [(1.0, 0.0, 0.0, 0.0)]
    assert all(v1[i] == v1[j] for i in range(1) for j in range(1))
    assert v1[0] != (0.0, 0.0, 0.0, 0.0)

    # Two different reports fail. Two matching nonzero reports still pass.
    v2 = [(0.0, 0.0, 0.0, 0.0), (1.0, 0.0, 0.0, 0.0)]
    assert not all(v2[i] == v2[j] for i in range(2) for j in range(2))

    assert all(x == y for x, y in product(v1*2, repeat=2)) and any(v1[0])

    # Original equal-report samples.
    for k in (2, 3, 5):
        agree = [(2.5,)] * k
        assert all(agree[i] == agree[j] for i in range(k) for j in range(k))
        assert all(agree[i] == agree[0] for i in range(k))

    # Count discrepancy <-> FiniteReading.bound
    for c1 in range(5):
        for c2 in range(5):
            for B in range(5):
                cond = (c1 <= c2 + B) and (c2 <= c1 + B)
                possible = any(
                    dL + dR <= B and c1 + dR == c2 + dL
                    for dL in range(B + 1)
                    for dR in range(B + 1)
                )
                entry = reading(c1, c2, B)
                assert tuple(map(len, entry[1])) == (c1, c2, B)
                witnesses = allocations(entry)
                assert cond == possible == bool(witnesses) == (abs(c1-c2) <= B)
                if witnesses:
                    minimal = (max(0, c1-c2), max(0, c2-c1))
                    assert minimal in witnesses
                    assert min(dl + dr for dl, dr in witnesses) == abs(c1-c2)
    for B in range(5):
        unequal = any(allocations(reading(i, j, B)) for i in range(5)
                      for j in range(5) if i != j)
        assert unequal == (B > 0)
    # A reading may have several witnesses.
    assert allocations(reading(2, 2, 2)) == {(0, 0), (1, 1)}


def vector4(vector):
    if len(vector) != 4 or not all(map(finite_real, vector)):
        raise ValueError("expected four finite real coordinates")
    return tuple(map(F, vector))


def directional(e, n, mu):
    if type(n) is not int or n < 0 or type(mu) is not int or not 0 <= mu < 4:
        raise ValueError("invalid stage or component")
    x = vector4(e)[mu]
    budget = int(abs(x) <= F(1, n+1))
    return reading(1, 0, budget)


def check_directions():
    # Zero extra copies. Both sign queries use the same absolute-value test.
    for n in range(10):
        edge = F(1, n+1)
        for mu in range(4):
            for sign in (-1, 1):
                for excess in (F(0), F(1, 2**80)):
                    e = [0]*4
                    e[mu] = sign*(edge + excess)
                    for j in range(4):
                        q = directional(e, n, j)
                        ok = j != mu or not excess
                        assert bool(allocations(q)) == ok
                        assert q[0] == (3 if ok else 2)
                        assert q == directional([-x for x in e], n, j)
    # At stage zero the original off-shell component is exactly on the boundary.
    assert allocations(directional((1, 0, 0, 0), 0, 0))
    for args in (((0,)*3, 0, 0), ((0,)*5, 0, 0), ((0,)*4, -1, 0),
                 ((0,)*4, 0, -1), ((0,)*4, True, 0), ((0, 0, 0, math.nan), 0, 0)):
        try:
            directional(*args)
        except ValueError:
            continue
        raise AssertionError("invalid reading accepted")


def source(e, w):
    e, w = vector4(e), vector4(w)
    return sum(e[i]*w[i] for i in range(4))


def stage(e, w, u, leakage):
    """At gain one, evaluate the paid and pulled functionals separately."""
    if not all(map(finite_real, (u, leakage))):
        raise ValueError("expected a finite apparatus input and coefficient")
    pulled = source(e, w)
    coefficients = vector4(e) + (F(leakage),)
    variation = vector4(w) + (F(u),)
    paid = sum(coefficients[i]*variation[i] for i in range(5))
    return paid, pulled


def check_stage_norms(n, lift_norm):
    edge = F(1, n+1)
    tail = F(1, 2**n)
    unit = tuple(product((-1, 1), repeat=4))
    # A linear functional on a sup-norm cube attains its norm at a vertex.
    # The chosen lift (w,0) preserves the sup norm and drops back to w.
    lifted = [(w, 0) for w in unit]
    assert tuple(v[0] for v in lifted) == unit
    weight = 1 + max(max(*map(abs, w), abs(u)) for w, u in lifted)
    assert weight == 1 + lift_norm == 2
    for e in ((edge,)*4, (1, 0, 0, 0), (edge, -edge, 0, -edge/2), (0,)*4):
        for w, u in lifted:
            paid_on_lift, pull_on_lift = stage(e, w, u, tail)
            assert paid_on_lift == pull_on_lift == source(e, w)
        evaluations = [stage(e, w, u, tail) for w in unit for u in (-1, 1)]
        pull = max(abs(y) for _, y in evaluations)
        paid = max(abs(x) for x, _ in evaluations)
        error = max(abs(x-y) for x, y in evaluations)
        assert pull == sum(map(abs, e))
        assert max(map(abs, e)) <= pull <= 4*max(map(abs, e))
        assert error == tail and paid == pull + tail
        for mu in range(4):
            basis = tuple(int(j == mu) for j in range(4))
            assert stage(e, basis, 0, tail) == (e[mu], e[mu])
        admitted = all(allocations(directional(e, n, j)) for j in range(4))
        assert admitted == (max(map(abs, e)) <= edge)
        if admitted:
            assert 2*pull <= 8*edge
        if e == (edge,)*4:
            assert 2*paid == 8*edge + 2*tail
        if e == (1, 0, 0, 0):
            assert admitted == (n == 0) and 2*paid >= 2
    return weight*error


def check_row(n, p):
    # The Lean witness is supported at exactly j=n. All later partial
    # sums therefore agree with the full finite sum.
    coeff = [F(1, 2**j) for j in range(n+3)]
    tail = coeff[n]
    assert max(coeff[n:]) == tail == F(1, 2**n)
    for sign in (-1, 1):
        for root in (F(0), F(1, 2), F(1)):
            u = sign*root**2
            w = (1, -1, 0, 0)
            assert max(*map(abs, w), abs(u)) == 1
            x = [u if j == n else F(0) for j in range(len(coeff))]
            # For p=1/2 the only nonzero budget term is sqrt(|u|).
            assert root**2 == abs(u) and root <= 1
            # A unit budget alone cannot detect the wrong exponent.
            assert abs(u)**p == root
            assert tail*(root**(1/p)) == tail*abs(u)
            for cut in range(len(x)+1):
                partial = sum(root for term in x[:cut] if term)
                assert partial == (root if cut > n else 0) and partial <= 1
            terms = [coeff[j]*x[j] for j in range(len(x))]
            total = sum(terms)
            prefix = sum(terms[:n])
            paid, pulled = stage((1, 0, 0, 0), w, u, tail)
            assert paid - pulled == total - prefix == tail*u
            assert abs(total - prefix) <= tail
            if u:
                # Moving the cut one step erases the only row contribution.
                assert total - sum(terms[:n+1]) == 0 and paid != pulled
    # Unit apparatus vector attains the bound. Omitting it would miss the error.
    assert stage((0,)*4, (0,)*4, 1, tail) == (tail, 0)


def check_radial(M, lam, r):
    M, lam, r = map(F, (M, lam, r))
    f, fp, fpp = profile(M, lam, r)
    # r*f is cubic, including at the zero of f. Its derivative gives
    # the same algebraic identity without dividing by the lapse.
    derivative = slope(lambda x: r+x - 2*M - lam*(r+x)**3/3)
    assert r*fp + f == derivative == 1 - lam*r**2
    K = fpp**2 + 4*(fp/r)**2 + 4*((1-f)/r**2)**2
    assert K == 48*M**2/r**6 + F(8, 3)*lam**2
    assert (K > 0) == bool(M or lam)
    if f:
        check_kottler(M, lam, r)
    return f, K


def check_kottler_and_row_readout() -> None:
    # Original radial samples. The first has a negative lapse factor.
    for M, Lam, r in [(1.0, 0.3, 4.0), (2.5, -0.1, 3.0), (0.8, 0.0, 2.0)]:
        f = 1.0 - 2.0 * M / r - (Lam / 3.0) * r * r
        fp = 2.0 * M / (r * r) - (2.0 * Lam / 3.0) * r
        einstein_res = r * fp + f - 1.0 + Lam * r * r
        assert abs(einstein_res) < 1e-13
        K = 48.0 * M * M / (r ** 6) + (8.0 / 3.0) * Lam * Lam
        assert K > 0.0
        exact_f, exact_K = check_radial(M, Lam, r)
        assert math.isclose(f, exact_f, rel_tol=1e-14, abs_tol=1e-14)
        assert math.isclose(K, exact_K, rel_tol=1e-14)
    # The exact Lean parameters differ from the nearest binary 0.3.
    assert check_radial(1, F(3, 10), 4)[0] == F(-11, 10)
    assert check_radial(1, 0, 2)[0] == 0
    assert check_radial(0, 0, 4)[1] == 0
    assert check_radial(0, F(-1, 2), 4)[1] == F(2, 3)
    # An algebraic sample outside the positive-radius state type.
    assert check_radial(-1, 0, -4)[1] == check_radial(1, 0, 4)[1]

    # The same curved background allows both a zero and a nonzero
    # defect label. Only the latter fails the first directional test at n=1.
    assert check_radial(1, 0, 4)[1] > 0
    assert allocations(directional((0,)*4, 1, 0))
    assert not allocations(directional((1, 0, 0, 0), 1, 0))

    check_directions()
    # The four-component input is independent of M, Lambda and r.
    e_off = [1.0, 0.0, 0.0, 0.0]
    for n in range(1, 10):
        tol = 1.0 / (n + 1)
        pass_0 = abs(e_off[0]) <= tol
        pass_1 = abs(e_off[1]) <= tol
        assert (not pass_0) and pass_1
        assert bool(allocations(directional(e_off, n, 0))) == pass_0
        assert bool(allocations(directional(e_off, n, 1))) == pass_1

    # Geometric leakage and the p=1/2 row estimate.
    p = 0.5
    budget = 1.0
    lift_norm = 1.0
    prev = float("inf")
    for n in range(0, 20):
        leakage = (0.5) ** n
        assert leakage > 0.0
        bound = (1.0 + lift_norm) * (leakage * (budget ** (1.0 / p)))
        assert math.isclose(bound, 2.0 * leakage, rel_tol=1e-14)
        check_row(n, p)
        assert check_stage_norms(n, lift_norm) == bound
        assert bound < prev
        prev = bound
    assert prev < 1e-5

    # The Lean witness has four twos at stage zero and zeros thereafter.
    for n in (0, 1, 2, 20, 1100):
        e = (2 if n == 0 else 0,)*4
        assert all(bool(allocations(directional(e, n, j))) == (n > 0) for j in range(4))
        paid, pulled = stage(e, (1,)*4, 1, F(1, 2**n))
        assert pulled == (8 if n == 0 else 0)
        assert paid == pulled + F(1, 2**n)

    # A second example has a single late outlier in one direction.
    for n in (0, 1, 2, 20, 1100):
        spike = (int(n == 1), 0, 0, 0)
        assert bool(allocations(directional(spike, n, 0))) == (n != 1)
        tail = F(1, 2**n)
        payment, pull = stage(spike, (1, 0, 0, 0), 1, tail)
        assert payment - pull == tail > 0
        assert payment == tail + int(n == 1)
        # A different lift with growing norm could hide a failure of the
        # weighted estimate if only the unweighted discrepancy were tested.
        assert (1 + 2**n)*tail >= 1

    # Constant leakage has an explicit positive lower bound.
    for c in (0.1, 1.0):
        assert (1.0 + lift_norm) * c > 0.0
        for n in (0, 1, 10, 100):
            paid, pull = stage((F(1, n+1),)*4, (0,)*4, 1, c)
            assert 2*abs(paid-pull) == 2*F(c) > F(c)


def main() -> int:
    check_lean_module(MOD_33A, REQUIRED_33A_THEOREMS)
    check_lean_module(MOD_33B, REQUIRED_33B_THEOREMS)
    check_two_verifier_logic()
    check_kottler_and_row_readout()
    print("PASS Track 33 finite agreement, descent, radial identity and row readout checks.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
