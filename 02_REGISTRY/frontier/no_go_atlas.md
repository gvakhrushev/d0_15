# Where the exclusions apply

Search a row with `python3 -B tools/research_find.py --claim ID`. The
[register](../claims.csv) links to the exact statement and tests. A failure
of one rule leaves open the question of another admissible rule. The
[physical argument](../research/D0_RESEARCH_MAP_RU.md) determines which
questions affect the derivation of GR.

| Result | What fails | What remains possible |
|---|---|---|
| `D0-ALPHA-PRESENT-CORE-MAXIMALITY-NOGO-001` | For natural `a ≤ 2` the geometric blocks of rate `φ^(a−3)` are summable. Their logarithmic coefficient vanishes. | A different growth law requires a justified carrier, trace and normalization. Critical growth alone gives no specific physical residue. |
| `D0-CMB-CANONICAL-SMOOTHING-MAXIMALITY-NOGO-001` | Three admissible weightings give different slopes in the test. | A narrower rule could select a window. Test it against the [heat family](../research/sources/d0_cmb_heat_window_2026_11_26/RESULT_RU.md). |
| `D0-PHASON-MAGNITUDE-MAXIMALITY-NOGO-001` | `−φ−z` and `−φ−2z` share the sign and initial value on `z ≥ 0` but differ at one. | Specify the physical magnitude and redshift map. |
| `D0-HIGGS-CONDENSATION-PRESENT-CORE-MAXIMALITY-NOGO-001` | Conjugation by `T` fixes every `aI+bT` in the tested algebra. | Other projectors can fail to commute. Their physical selection and the existence of a broken minimum need a derivation. |
| `D0-CKM-OVERLAP-UNDERDETERMINATION-NOGO-001` | Orthogonality allows squared overlaps `16/25` and `144/169`. | Check whether both bases meet the physical constraints. |
| `D0-TORAL-SEED-MARKOV-MAXIMALITY-NOGO-001` | Relabeling symbols and adding an unused state preserve the tested nonzero spectrum. | A different presentation need not change the bi-infinite dynamics. Compare actual partitions and their boundary quotients. |
| `D0-LEPTON-PUISEUX-UNIQUENESS-OBSTRUCTION-001` | Two different labelled companions have polynomial `x⁴−λ`. | The companions are permutation conjugate. A distinct invariant prediction needs a further argument. |
| `D0-INDUCTIVE-SPECTRAL-TRIPLE-OWNER-001` (open) | The [word-space embedding](../../01_BOOKS/BOOK_02_MATHEMATICAL_PROOF_SPINE_AND_INVARIANT_CALCULUS.md#02152-bratteli-refinement-and-the-finite-dirac-compatible-leg) intertwines the chosen Dirac and algebra actions. Its commutator gives infinite distance between two states. | This excludes a finite metric for this grading. Other representations, the archive map and the physical scale remain separate. |
| `D0-ARCHIVE-NAIVE-WEIGHTED-CAR-DEGREE-LEAKAGE-NOGO-001` | For positive nonconstant weights, left multiplication `√w d` gives nonzero degree-two leakage on a scalar witness at every level. | The [theorem](../../03_FORMALIZATION/D0/Geometry/ArchiveWeightedExterior.lean) leaves other weight placements open. |

## A4D results outside the release registry

These packet labels identify earlier research. Read their exact assumptions
before reusing any result in the [assembly](../gr_assembly/VIEW.md).

### A4D-SHARED-F-EVEN-PLAQUETTE-FLAT

For a single-valued [common site frame](../research/MEMO_A4D_MIXED_LETTER_PLAQUETTE_CURVATURE.md)
the plaquette reduces to `F T_(d1 κ) F⁻¹`. It is the identity at `κ=0`.
Independent link-local linear transport falls outside that restriction.

### A4D-AFFINE-TRACE-TRANSLATION-BLIND

[Ordinary character traces](../research/MEMO_A4D_CURVATURE_ACTION_GRAVITY_GATE.md)
of the graded affine representation lose the translation block. A different
observable needs a justified covariant pairing.

### A4D-BROAD-CURVATURE-ACTION-NONSELECTION

The [quadratic countermodel](../research/MEMO_A4D_CURVATURE_ACTION_GRAVITY_GATE.md)
has different Hessian spectra under broad locality and symmetry constraints.
The more restrictive Role insertion `e∧e∧F` requires the
[separate symmetry analysis](../research/MEMO_A4D_AFFINE_CONJUGACY_ROLE_BIVECTOR_INSERTION_AUDIT.md).

### A4D-AFFINE-TRANSLATION-BINARY-NOGO

For [fixed linear holonomy](../research/MEMO_A4D_AFFINE_CONJUGACY_ROLE_BIVECTOR_INSERTION_AUDIT.md)
`P`, changes of origin identify translations modulo `im(I−P)`. Even for
`P ≠ I` this quotient can be nonzero. A scalar readout has to respect the
centralizer action on the quotient.

### A4D-ROLE-INSERTION-SELECTOR-BOUNDARY

The [oriented-density calculation](../research/MEMO_A4D_ROLE_BIVECTOR_INSERTION_UNIQUENESS.md)
starts with `span{I,star}` under proper Lorentz covariance. The stated spatial
Role and site relabeling in the A-stabilizer leaves `star`. The
[finite check](../research/certificates/a4d_role_spatial_stabilizer_selector_check.py)
uses six permutations and six degree-two faces, with rank 35. A fixed-base
internal reflection instead leaves `I`. A parity-breaking input changes the
problem.
