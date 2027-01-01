# Reading proof targets and open formalizations

The [claims ledger](claims.csv) records the formal result and the release
decision in different columns. Here we select every row where
`release_status` is `PROOF-TARGET` **or** `lean_status` is `OPEN`.
Of the 889 registered rows, 77 satisfy at least one test.

* 74 are proof targets. Of those, 54 have Lean status `OPEN`, 19 have
  `LEAN_PROVED` and one has `UNPROVED`. A proved lemma can leave its
  intended physical use open.
* Three more rows have Lean status `OPEN`. Two have release status
  `CERT-CLOSED` and one is `DEPRECATED`. This index leaves those decisions
  in force. In particular, it creates no assignment to revive a withdrawn
  proposal.

The [earlier review](https://github.com/gvakhrushev/d0_15/blob/3b162c2f9b1b9a0f0543385dbc21a6a36104d020/02_REGISTRY/OPEN_PROOF_TARGETS_AUDIT.md)
examined 27 single-book rows. The tables also include 22 shared rows
and 28 single-book rows from the application volumes. Find the full
statement in `notes`, then inspect the named declarations, assumptions
and calculation before using a result. The [book index](book_claim_coverage.csv)
and [assumption index](ASSUMPTIONS_STRATIFICATION.md) help locate the inputs.

## Applying a model calculation to a proof target

For the [four-coordinate test](../00_CORE_PAPER/D0_CORE_PAPER.md#what-can-two-reports-establish)
identify the permitted comparisons and the origin of the threshold.
The [Lean family](../03_FORMALIZATION/D0/Condensed/CondensedGRFinishRealization.lean)
allows different residual vectors at exactly the same radial parameters.
A physical application must connect the residual to the equations of
the chosen field and preserve the comparison through both limits.

The heat-trace entry in the table below illustrates the distinction.
The [series calculation](../00_CORE_PAPER/D0_CORE_PAPER.md#which-spectral-information-survives-the-limit)
supplies three coefficients at a fixed positive radius. Applying them to
an archive requires identifying the operator and controlling the joint
refinement and small-time limit. For a gravitational source the comparison
must also cover the first variation. [Book 07, §07.6](../01_BOOKS/BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#076-geometric-heat-trace-and-einstein-interface)
explains why convergence of scalar values is insufficient.

The [grid model](../00_CORE_PAPER/D0_CORE_PAPER.md#what-converges-in-the-sequence-and-grid-models)
gives a concrete instance of the record named in
`D0-LATREMOLIERE-QUANTUM-PROPINQUITY-TARGET-001`. Its two proposition
fields are choices. In this instance two distinct indices have the same
type of observables and strictly positive assigned distance. To use the
estimate for quantum propinquity, construct admissible comparisons and
bound their extent for the intended algebras.

The [comparison with right inverses](../00_CORE_PAPER/D0_CORE_PAPER.md#when-do-local-metric-readings-give-one-continuous-field)
has to hold for the lifts under study. Quantifying instead over every
bounded operator family would force all these lifts to vanish. The
pointwise Kottler calculation takes the mass and cosmological term
as inputs. Applying it to records still requires a construction of
that family with the same physical source and comparison.

The [matrix variation](../03_FORMALIZATION/D0/Condensed/CondensedSpectralActionGravity.lean)
leaves open how to account for the derivative of metric-dependent
curvature and the boundary terms. To use the
[wave profiles](../03_FORMALIZATION/D0/Condensed/CondensedLorentzianCausalWave.lean)
in the same argument, derive the wave operator and the data it acts on
from the same evolution.

For the [slice calculation](../03_FORMALIZATION/D0/Condensed/CondensedADMHamiltonianGR.lean)
identify the curvature data, derive the momentum constraints and prove
constraint propagation. The [expansion estimate](../03_FORMALIZATION/D0/Condensed/CondensedGeodesicRaychaudhuri.lean)
requires a congruence realizing its evolution and global hypotheses
before one can conclude geodesic incompleteness.

To turn the [radial calculation](../03_FORMALIZATION/D0/Condensed/CondensedPositiveEnergyADM.lean)
into a geometric mass bound, identify the boundary integral and justify
its sign on the same data. For the [Kerr–Newman parameters](../03_FORMALIZATION/D0/Condensed/CondensedKerrNewmanBH.lean),
relate the roots of the polynomial to the causal structure of a spacetime
before drawing conclusions about visibility.

The [fluid and charged examples](../00_CORE_PAPER/D0_CORE_PAPER.md#what-changes-when-a-source-is-specified)
start with their own clocks, metric profiles and source formulas. To
use either example on the specified family, identify the actual data,
gain and equations on that family and check both limits. The examples
leave the entries and release decisions below unchanged.

For instance, two [zeros of a radial profile](../00_CORE_PAPER/D0_CORE_PAPER.md#what-can-be-evaluated-at-a-zero-of-the-radial-profile)
give equal absolute derivatives in a chosen time coordinate. To use that
comparison one must supply a common clock. The [affine flow](../00_CORE_PAPER/D0_CORE_PAPER.md#which-conclusions-depend-on-a-common-starting-value)
preserves a linear combination for different initial values as well.
Checking that invariant cannot replace a proof of common initial data.

The [charged profile](../00_CORE_PAPER/D0_CORE_PAPER.md#where-do-the-charge-derivatives-apply)
gives a criterion for zeros at positive radius. A claim about formation
under evolution requires control of solutions from admissible initial
data. Likewise, a [vanishing component of a rate](../00_CORE_PAPER/D0_CORE_PAPER.md#does-a-zero-rate-give-a-fixed-point)
leaves the evolution of the other variables to check.

For [the extension to 42 coordinates](../01_BOOKS/BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#what-do-74-addresses-determine)
check the signed source separately from the threshold readings. Two
issued histories can agree on every reading while their finite prices
differ. Outside issuance even stationarity can differ. The [local
access test](../00_CORE_PAPER/D0_CORE_PAPER.md#which-distinctions-reach-each-reader)
specifies the extra evidence required for exact late answers. Neither
the threshold result nor the channel count establishes a physical
identification or changes the ledger below.

## Single-book entries from the original review

| Claim | Book | Section | Lean status | Release status | What still needs checking |
|---|---|---|---|---|---|
| `D0-M1-UNIVERSALITY-001` | `BOOK_00` | `§00.9` | `LEAN_PROVED` | `PROOF-TARGET` | Does the map of target sentences preserve every required physical test? |
| `D0-GAP-E-PORT-EXHAUSTION-001` | `BOOK_01` | `§01.20` | `LEAN_PROVED` | `PROOF-TARGET` | Physical identification of binary ladder ports |
| `D0-GAP-W-COPY-CAP-M1-001` | `BOOK_01` | `§01.20` | `LEAN_PROVED` | `PROOF-TARGET` | Which operation distinguishes the proposed selection from other permutations? |
| `D0-P-INVARIANT-MINIMAL-001` | `BOOK_01` | `§01.8.1` | `LEAN_PROVED` | `PROOF-TARGET` | Operational realization of degree-fiber classifier |
| `D0-QUANT-MET-004` | `BOOK_01` | `§01.19a.2` | `OPEN` | `PROOF-TARGET` | Requires calibrated Bragg spectrum & measurement protocol |
| `D0-WINDOW-9-13-DISSOLVE-001` | `BOOK_01` | `§01.19a.2` | `OPEN` | `CERT-CLOSED` | The finite check has its own certificate. The Lean column remains open. |
| `D0-ZONE-TOWER-READING-FORK-001` | `BOOK_01` | `§01.20` | `OPEN` | `PROOF-TARGET` | Explicit metric-preserving embedding map between `V11` and `V13` over `V9` |
| `D0-ALPHA-FESHBACH-DIXMIER-OWNER-001` | `BOOK_02` | `§02.13.7` | `OPEN` | `PROOF-TARGET` | Concrete effective operator whose Dixmier trace yields `Delta_alpha` (`ASSUMP-DIXMIER-TRACE`). naive trace-class tower excluded by `D0-ALPHA-PROFINITE-TOWER-NOGO-001` |
| `D0-ALPHA-SEAM-FORM-FORCED-001` | `BOOK_02` | `§02.13.h` | `OPEN` | `PROOF-TARGET` | Identify the crossings, detector and entropy rate on one physical record. |
| `D0-HBAR-SYMPLECTIC-CAPACITY-MECH-LIMIT-001` | `BOOK_02` | `§02.9A` | `OPEN` | `PROOF-TARGET` | Identify the symplectic domain, capacity and dimensional conversion on the same data. |
| `D0-VNEXT-ISOMETRIC-DIRAC-TOWER-OWNER-001` | `BOOK_02` | `§02.15.3` | `LEAN_PROVED` | `PROOF-TARGET` | Physical scale, carrier, and comparison map |
| `D0-VNEXT2-ENDPOINT-CONDITIONAL-EXPECTATION-OWNER-001` | `BOOK_02` | `§02.15.5` | `OPEN` | `PROOF-TARGET` | Physical history law selecting between `11/24` and `10/23` endpoint conditioning |
| `D0-VNEXT2-SCENE-DIRAC-COVARIANCE-OWNER-001` | `BOOK_02` | `§02.15.3` | `OPEN` | `PROOF-TARGET` | Scale condition deriving step ratio `phi` from the physical history law |
| `D0-VNEXT2-SCENE-FESHBACH-LIFT-OWNER-001` | `BOOK_02` | `§02.15.5` | `OPEN` | `PROOF-TARGET` | Joint derivation of physical transfer, projection, and reduced resolvent memory term |
| `D0-VNEXT2-SCENE-SPECTRAL-LIFT-OWNER-001` | `BOOK_02` | `§02.15.5` | `OPEN` | `PROOF-TARGET` | Physical transfer operator satisfying `U J = J P` and observable preservation |
| `D0-PERRON-PHI3-NORMALIZATION-ORIGIN-001` | `BOOK_03` | `§03.21` | `OPEN` | `PROOF-TARGET` | Derive the normalization independently of the target value. |
| `D0-ARCHIVE-CAR-DIRAC-SQUARE-001` | `BOOK_06` | `§06.spectral` | `LEAN_PROVED` | `PROOF-TARGET` | Continuum Dirac-square normalization beyond lattice |
| `D0-ARCHIVE-CAR-SPECTRUM-AMPLIFICATION-001` | `BOOK_06` | `§06.spectral` | `LEAN_PROVED` | `PROOF-TARGET` | Control the remaining spectrum beyond the tested harmonic shell. |
| `D0-ARCHIVE-CAR-ZERO-MODE-OWNER-001` | `BOOK_06` | `§06.spectral` | `LEAN_PROVED` | `PROOF-TARGET` | Does the finite-dimensional kernel persist through the proposed continuum comparison? |
| `D0-ARCHIVE-CONCRETE-SPECTRAL-PROPINQUITY-001` | `BOOK_06` | `§06.spectral` | `LEAN_PROVED` | `PROOF-TARGET` | Constructive 16-state fibre Leibniz Lip-norm, state space, tunnel, and proved `1/L + 1/M` rate (`D0.Geometry.ArchiveConcreteSpectralPropinquity`); full 4D noncommutative Dirac commutator propinquity remains open under `D0-LATREMOLIERE-QUANTUM-PROPINQUITY-TARGET-001`. |
| `D0-ARCHIVE-DIRAC-HEATTRACE-MULTIPLICITY-001` | `BOOK_06` | `§06.spectral` | `LEAN_PROVED` | `PROOF-TARGET` | Supply the smooth expansion of the heat trace and justify its use here. |
| `D0-ARCHIVE-LATREMOLIERE-TORUS-INSTANTIATION-001` | `BOOK_06` | `§06.spectral` | `OPEN` | `PROOF-TARGET` | Match the representations, twist, Lip-norms and metric estimates on the stated torus. |
| `D0-PORT-GOLDEN-SPLIT-BRIDGE-001` | `BOOK_06` | `§06.6.A` | `OPEN` | `PROOF-TARGET` | Physical port count and signed-comparison reuse beyond the proved algebraic `G = Z + Zx` theorem (`D0.Phi`) |
| `D0-QUANT-MET-003` | `BOOK_06` | `§06.V16-TWO-SPLIT-RULE` | `OPEN` | `PROOF-TARGET` | Requires calibrated physical flux comparison |
| `D0-STURMIAN-REFINEMENT` | `BOOK_06` | `§06.6.C` | `LEAN_PROVED` | `PROOF-TARGET` | Identification of Fibonacci substitution maps with physical refinement |
| `D0-LATREMOLIERE-QUANTUM-PROPINQUITY-TARGET-001` | `BOOK_07` | `§07.52` | `OPEN` | `PROOF-TARGET` | Concrete stage algebras, state spaces, valid Lip-norms, and stage-by-stage propinquity bound |
| `D0-PASSPORT-LIGO-CATALOG-001` | `BOOK_07` | `§07.48` | `OPEN` | `PROOF-TARGET` | Verify the catalog version, selection and calibration before comparison. |

## Entries shared by several books

| Claim | Book | Section | Lean status | Release status |
|---|---|---|---|---|
| `D0-P-DEGREE2-EXHAUSTION-001` | `BOOK_00/01` | `§01.14` | `OPEN` | `PROOF-TARGET` |
| `D0-PHYSICAL-COMPARISON-REPRESENTATION-REDUCTION-001` | `BOOK_00/01` | `§01.14` | `LEAN_PROVED` | `PROOF-TARGET` |
| `D0-CYCLOTOMIC-MU2-REALIZATION-001` | `BOOK_00/03` | `§03.21` | `OPEN` | `PROOF-TARGET` |
| `D0-M2-NO-CANONICAL-CYCLIC-LABELING-V9-001` | `BOOK_01/05` | `§05.8.V` | `OPEN` | `PROOF-TARGET` |
| `D0-M2-PHASE-LABELING-V9-SHELL-001` | `BOOK_01/05` | `§05.8.V` | `OPEN` | `PROOF-TARGET` |
| `D0-P-ABELIAN-001` | `BOOK_01/05` | `§05.8.W` | `LEAN_PROVED` | `PROOF-TARGET` |
| `D0-P-M1-SATURATION-001` | `BOOK_01/05` | `§05.8.W` | `LEAN_PROVED` | `PROOF-TARGET` |
| `D0-WITHINZONE-GAUGE-ORGANIZING-LEMMA-001` | `BOOK_01/05` | `§05.8.V` | `OPEN` | `PROOF-TARGET` |
| `D0-ISOTROPIZATION-MECH-001` | `BOOK_01/07` | `§07.10.1` | `LEAN_PROVED` | `PROOF-TARGET` |
| `D0-VNEXT-FESHBACH-TOWER-COMPATIBILITY-OWNER-001` | `BOOK_02/03` | `§03.21` | `OPEN` | `PROOF-TARGET` |
| `D0-ALBERT-SM-SUBGROUP-REPRESENTATION-OWNER-001` | `BOOK_02/04` | `§04.11` | `LEAN_PROVED` | `PROOF-TARGET` |
| `D0-CVFT-001B` | `BOOK_04/06/07/08` | `§04.1` | `OPEN` | `PROOF-TARGET` |
| `D0-HODGE-LINKS-001` | `BOOK_04/07` | `§07.41` | `OPEN` | `PROOF-TARGET` |
| `D0-CKM-K0-001` | `BOOK_04/08` | `§04.4.5` | `OPEN` | `PROOF-TARGET` |
| `D0-CVFT-F5` | `BOOK_04/08` | `§04.4.9` | `OPEN` | `PROOF-TARGET` |
| `D0-MESON-K0-001` | `BOOK_04/08` | `§04.4.3` | `OPEN` | `PROOF-TARGET` |
| `D0-PASSPORT-ICECUBE-HESE-001` | `BOOK_04/08` | `§08.45` | `OPEN` | `PROOF-TARGET` |
| `D0-TOWER-STOP-NOEXT-001` | `BOOK_05/01` | `§01.14` | `OPEN` | `PROOF-TARGET` |
| `D0-INDUCTIVE-SPECTRAL-TRIPLE-OWNER-001` | `BOOK_07/02` | `§02.15.2` | `OPEN` | `PROOF-TARGET` |
| `D0-DUSTY-PLASMA-001` | `BOOK_07/06` | `§06.40` | `OPEN` | `PROOF-TARGET` |
| `D0-CVFT-F2` | `BOOK_07/08` | `§07.45` | `OPEN` | `PROOF-TARGET` |
| `D0-PASSPORT-SPARC-001` | `BOOK_07/08` | `§08.47` | `OPEN` | `PROOF-TARGET` |

## Single-book entries for Books 04, 08 and 09

| Claim | Book | Section | Lean status | Release status |
|---|---|---|---|---|
| `D0-CLIFFORD-SINGLE-GAUGE-SECTOR-001` | `BOOK_04` | `§04.8` | `OPEN` | `PROOF-TARGET` |
| `D0-CLIFFORD-THREE-INDEPENDENT-FAMILIES-001` | `BOOK_04` | `§04.8` | `OPEN` | `PROOF-TARGET` |
| `D0-COMPLETION-RESIDUAL-COLLAPSE-001` | `BOOK_04` | `§04.0` | `LEAN_PROVED` | `PROOF-TARGET` |
| `D0-CVFT-F3` | `BOOK_04` | `§04.CVFT.F3` | `OPEN` | `CERT-CLOSED` |
| `D0-EDGE-001` | `BOOK_04` | `§04.8` | `OPEN` | `DEPRECATED` |
| `D0-EDGE-002` | `BOOK_04` | `§04.8` | `OPEN` | `PROOF-TARGET` |
| `D0-GRADING-MINIMAL-COMPLETION-SELECTION-001` | `BOOK_04` | `§04.0` | `LEAN_PROVED` | `PROOF-TARGET` |
| `D0-HIGGS-PHASON-CONDENSATION-OWNER-001` | `BOOK_04` | `§04.16.7` | `OPEN` | `PROOF-TARGET` |
| `D0-HYPERCHARGE-GRAPH-FLOW-OWNER-001` | `BOOK_04` | `§04.11` | `OPEN` | `PROOF-TARGET` |
| `D0-INVARIANT-GENERATION-BRIDGE-001` | `BOOK_04` | `§04.4.1` | `LEAN_PROVED` | `PROOF-TARGET` |
| `D0-LEPTON-INDIRECT-COEFFICIENT-OWNER-001` | `BOOK_04` | `§04.8` | `OPEN` | `PROOF-TARGET` |
| `D0-LEPTON-PUISEUX-DECIMAL-SECTION-001` | `BOOK_04` | `§04.8` | `OPEN` | `PROOF-TARGET` |
| `D0-LEPTON-YUKAWA-HIERARCHY-OWNER-001` | `BOOK_04` | `§04.16.7` | `OPEN` | `PROOF-TARGET` |
| `D0-PMNS-DELTACP-PI0-001` | `BOOK_04` | `§04.5.5` | `OPEN` | `PROOF-TARGET` |
| `D0-PRIM-HIGGS-SSB-SIGN-001` | `BOOK_04` | `§04.16.7` | `OPEN` | `PROOF-TARGET` |
| `D0-PRIM-WINDING-METRIC-001` | `BOOK_04` | `§04.16.2` | `OPEN` | `PROOF-TARGET` |
| `D0-SEDENION-D0-REPRESENTATION-FUNCTOR-001` | `BOOK_04` | `§04.8` | `OPEN` | `PROOF-TARGET` |
| `D0-UNIFIED-EDGE-SPINE-001` | `BOOK_04` | `§04.8` | `LEAN_PROVED` | `PROOF-TARGET` |
| `D0-CMB-IDS-SMOOTHING-OWNER-001` | `BOOK_08` | `§08.COSMOLOGY-CLOSURE` | `OPEN` | `PROOF-TARGET` |
| `D0-CMB-PHASON-SPECTRUM-OWNER-001` | `BOOK_08` | `§08.COSMOLOGY-CLOSURE` | `OPEN` | `PROOF-TARGET` |
| `D0-CVFT-F8` | `BOOK_08` | `§08.12` | `OPEN` | `PROOF-TARGET` |
| `D0-H0-EVOLVING-W-001` | `BOOK_08` | `§08.13` | `OPEN` | `PROOF-TARGET` |
| `D0-INFLATIONLESS-EARLY-UNIVERSE-OWNER-001` | `BOOK_08` | `§08.49` | `OPEN` | `PROOF-TARGET` |
| `D0-PASSPORT-DESI-BAO-001` | `BOOK_08` | `§08.48` | `OPEN` | `PROOF-TARGET` |
| `D0-PHASON-COORDINATE-FUNCTOR-OWNER-001` | `BOOK_08` | `§08.51` | `LEAN_PROVED` | `PROOF-TARGET` |
| `D0-PHASON-WZ-EXPLICIT-FUNCTION-001` | `BOOK_08` | `§08.51` | `OPEN` | `PROOF-TARGET` |
| `D0-PHASON-WZ-LOGDET-WINDOW-OWNER-001` | `BOOK_08` | `§08.12.5` | `OPEN` | `PROOF-TARGET` |
| `D0-SDE-K0-001` | `BOOK_08` | `§08.12.3` | `OPEN` | `PROOF-TARGET` |

## Check the scope against the ledger

Run from the repository root. The comparison includes repeated rows
and verifies both status columns along with the recorded book and section.

```sh
python3 -B - <<'PY'
from collections import Counter
from pathlib import Path
import csv
reg = Path("02_REGISTRY")
fields = ("claim_id", "book", "section", "lean_status", "release_status")
with (reg / "claims.csv").open(encoding="utf-8", newline="") as f:
    expected = Counter(tuple(row[k] for k in fields) for row in csv.DictReader(f)
                       if row["release_status"] == "PROOF-TARGET" or row["lean_status"] == "OPEN")
text = (reg / "OPEN_PROOF_TARGETS_AUDIT.md").read_text(encoding="utf-8")
actual = Counter(tuple(s.strip().strip("`") for s in line.split("|")[1:6])
                 for line in text.splitlines() if line.startswith("| `D0-"))
if actual != expected:
    raise SystemExit((expected - actual, actual - expected))
print(sum(actual.values()), "matching rows")
PY
```
