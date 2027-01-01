# Registry Structure Audit: Assumptions, Books, and Status Axes

Snapshot `eeed003f3`, November 28, 2026.
Counts and observations below describe that historical snapshot. Current active metadata live in
[CLOSURE_CONTRACT.md](CLOSURE_CONTRACT.md) and [assumption_review.csv](assumption_review.csv).

## Assumptions

`assumptions.csv` contains 31 entries, all marked `EXPLICIT`, spanning 23 distinct `assumption_type` values. In `claims.csv`, 39 claims populate `assumption_ids` with 45 direct metadata links (all resolving cleanly).

The companion [candidate classification table](assumption_review.csv) assigns overlapping audit tags across the 31 entries (not a proof decision or Mathlib equivalence claim):

- `CLASSICAL_MATH_REFERENCE` (13) — cites a classical theorem or sub-result;
- `PHYSICAL_REPRESENTATION` (12) — requires a concrete physical realization, continuum limit, or observable map;
- `INTERNAL_D0_OBLIGATION` (5) — requires an internal D0 selection or typed construction;
- `EXTERNAL_PROGRAM_OR_FRAMEWORK` (5) — references an external framework;
- `MATHEMATICAL_COMPARISON` (1) — states a mathematical estimate whose applicability is separate from its statement;
- `SCOPE_REVIEW_REQUIRED` (9) — exact statement boundary or application requires dedicated review.

Tag counts exceed 31 because a single assumption can carry multiple tags. Standard Connes reconstruction does not automatically construct the D0 spectral triple, and Dixmier-trace hypotheses require operator-specific verification. Concerning the Killing sign premise in `assumptions.csv`, its converse does not characterize compact Lie algebras in general (a 3D Heisenberg counterexample exists), whereas on the concrete 12D skew-Hermitian Standard Model representation over $\mathcal{H}_{16}$ negative-definiteness is proved unconditionally in `D0/Gauge/CommutingSMGaugeAndSpinDiracWard.lean`.

## Books and Claim Coverage Map

At snapshot `eeed003f3`, `book` had 66 distinct strings (698 single-book rows, 181 multi-book lists, 10 non-book labels). The non-authoritative [ownership index generator](../tools/book_ownership_index.py) preserves `source_book` while splitting `primary_book` and `related_books` without mutating `claims.csv`.

## Status Axes

`lean_status` and `release_status` are orthogonal axes: `LEAN_PROVED / PROOF-TARGET` rows record proved mathematical lemmas whose intended physical application remains open, while `OPEN / CERT-CLOSED` rows record finite certificate closure with open Lean formalization. They must never be collapsed via `LEAN_PROVED ↔ CORE-FORMALIZED`. The single `UNPROVED` row (`D0-ALBERT-SM-SUBGROUP-REPRESENTATION-OWNER-001`) tracks full octonionic $F_4$ Jordan-product subgroup closure on $J_3(\mathbb{O})$, kept distinct from the complexified $E_6$ 27-coordinate compact group embedding $G_{\mathrm{SM}} = (SU(3)\times SU(2)\times U(1))/\mathbb{Z}_6 \hookrightarrow U(27)$ proved in `D0/Gauge/AlbertSMGlobalGroupEmbedding.lean`.
