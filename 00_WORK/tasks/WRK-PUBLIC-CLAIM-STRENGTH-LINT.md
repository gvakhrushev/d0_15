# WRK-PUBLIC-CLAIM-STRENGTH-LINT

## Class
WORKER

## Parent
CTRL-REVIEW-SEMANTIC-HARDENING

## State
REVIEW

## Objective

Implement a narrow, deterministic repository lint preventing known classes of public semantic overstatement.

## Initial targets

- stale Born/area-preservation forcing language;
- unconditional ΛCDM-exclusion language that drops the EOS/model premises;
- SM gauge “derived automorphism algebra” wording without a representation owner;
- unqualified “independent forcing routes” when \`forcing_routes.json\` records shared premises;
- future explicit NO-GO/scope repairs registered in a machine-readable rule table.

## Fresh gravity semantic rules

Add deterministic guards/allowlist-aware rules for the fresh A4D truth boundaries registered in PRs #66–#70, especially:

- shell compression is not BOOK `F_N`;
- `U_A` is not physical time;
- located `J` preserves parity in 4D;
- Nyquist/corner do not distinguish the two strict-cell nonlinear laws;
- the 48-dimensional shell intertwiner space is nonselection, not a matter selector;
- 99-cut couples through coframe/source data, not directly into the shell;
- degree/chirality signs must not be erased from located Dirac conjugacy;
- reverse-star locality no-go does not negate located `J`;
- `CORE-FORMALIZED` subclaims do not promote the full gravity closure.

## Surfaces

- README.md
- 01_BOOKS/
- 02_REGISTRY/frontier/

## Constraints

This is not an LLM semantic judge in CI. Use deterministic phrases/metadata/rules with actionable file/line diagnostics and an allowlist where necessary.

Do not change mathematical claim status merely to satisfy prose lint.

Completion requires normal tooling tests/guards and a small set of negative test fixtures.


## Affected Claims

- `D0-BORN-AREA-PRESERVATION-INSUFFICIENT-NOGO-001`
- `D0-DARK-EOS-DISCRETE-SET-001`
- `D0-ALBERT-SM-GAUGE-DIMENSION-ALIGNMENT-001`
- `D0-PHI-HURWITZ-CLASS-CANONIZATION-001`



- `D0-TYPED-ROLE-OPPOSITE-CUT-WELD-001`
- `D0-DIAGONAL-ROLE-HODGE-SYMMETRY-001`
- `D0-HODGE-GRADING-SYMMETRY-001`
- `D0-SPATIAL-HODGE-SHELL-OPERATOR-001`
- `D0-MOVING-GRADED-DIFFERENTIAL-001`
- `D0-PRIMAL-DUAL-MOVING-ACTION-001`
- `D0-PATH-HODGE-STABILIZER-001`
- `D0-MOVING-D-PARENT-WARD-001`
- `D0-RADIUS-ONE-WARD-KERNEL-001`
- `D0-CONSTITUTIVE-KERNEL-FAMILY-001`
- `D0-CONSTITUTIVE-HOLONOMY-COMPATIBILITY-001`
- `D0-AFFINE-CARTAN-PATH-CLOSURE-001`

## Result

`tools/lint_public_claim_strength.py` scans `README.md`, `01_BOOKS/`, and `02_REGISTRY/frontier/` using `tools/claim_strength_rules.json` and `tools/claim_strength_allowlist.json`. `tools/validate_repo.py` and the guards workflow run that scan, and `tools/test_claim_strength_lint.py` checks the negative fixtures. Claim release status is unchanged. Stale area-preservation and phi-route sentences in BOOK_00, BOOK_01, and BOOK_02 now cite `BornAreaPreservationNoGo` or the shared premises in `forcing_routes.json`.
