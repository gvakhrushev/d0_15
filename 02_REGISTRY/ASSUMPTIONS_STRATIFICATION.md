# Reading the assumptions by role

The [ledger](assumptions.csv) records 31 explicit assumptions. Its
[review view](assumption_review.csv) lists direct references from the
claims. The three groups below follow the [Core Paper proposal](https://github.com/gvakhrushev/d0_15/blob/3b162c2f9b1b9a0f0543385dbc21a6a36104d020/02_REGISTRY/ASSUMPTIONS_STRATIFICATION.md)
and the [finite partition check](../04_CERTIFICATES/vp_assumptions_stratification_audit.py).
They serve as a reading order. The registered type, release status and
scope of each application remain those of the source files.

Start with the claim ID in the last column. Read the Lean type at the
linked assumption, then compare the `justification` and `failure_meaning`
columns of the ledger with the intended application. One ledger claim
may have several inputs. Other consumers can also use the same input.

## Mathematical inputs

Eight named inputs enter classification, counting and arithmetic arguments.
For each use, compare the actual object with the hypotheses in the linked
file. The grouping makes no claim about the availability of another proof
in a particular library release.

| Group | Assumption and Lean source | Type in the ledger | Ledger claim |
|---|---|---|---|
| M | [`ASSUMP-ADLER-WEISS`](../03_FORMALIZATION/D0/Bridge/AdlerWeissBridge.lean) | `SYMBOLIC_DYNAMICS_CLASSIFICATION` | `D0-ADLER-WEISS-PARTITION-OWNER-001` |
| M | [`ASSUMP-BELLISSARD-GAP-LABEL`](../03_FORMALIZATION/D0/Bridge/Assumptions/BellissardGapLabel.lean) | `K_THEORY_GAP_LABELLING_THEOREM` | `D0-GAP-LABEL-GENERICITY-NOGO-001` |
| M | [`ASSUMP-COMPACT-LIE-KILLING-NEGATIVE`](../03_FORMALIZATION/D0/Bridge/Assumptions/YangMillsKilling.lean) | `CARTAN_COMPACTNESS_CRITERION` | `D0-GAUGE-YANG-MILLS-KILLING-POSITIVITY-001` |
| M | [`ASSUMP-FROBENIUS-1877`](../03_FORMALIZATION/D0/Bridge/Assumptions/Frobenius.lean) | `DIVISION_ALGEBRA_CLASSIFICATION` | `D0-FROBENIUS-DIVISION-3D-001` |
| M | [`ASSUMP-JONES-INDEX`](../03_FORMALIZATION/D0/Bridge/Assumptions/JonesIndex.lean) | `SUBFACTOR_INDEX_QUANTIZATION` | `D0-JONES-SLOT-SELECTOR-001` |
| M | [`ASSUMP-LINDEMANN-LNPHI`](../03_FORMALIZATION/D0/Bridge/Assumptions/LindemannLnPhi.lean) | `TRANSCENDENCE_THEOREM_LINDEMANN_WEIERSTRASS` | `D0-CVFT-F1` |
| M | [`ASSUMP-MORDELL-E8`](../03_FORMALIZATION/D0/Bridge/Assumptions/MordellE8.lean) | `LATTICE_GENUS_THEOREM` | `D0-ICOSIAN-E8-GRAM-001` |
| M | [`ASSUMP-SMITH-ONE-POSITIVE`](../03_FORMALIZATION/D0/Bridge/Assumptions/SmithOnePositive.lean) | `SPECTRAL_GRAPH_CHARACTERISATION` | `D0-MULTIPARTITE-LORENTZIAN-001` |

## Analytic transfer

Seven passages from finite data to a limiting or physical statement
require special care. The examples following the table show how to
check the remaining input.

| Group | Assumption and Lean source | Type in the ledger | Ledger claim |
|---|---|---|---|
| A | [`ASSUMP-CONNES-RECONSTRUCTION`](../03_FORMALIZATION/D0/Bridge/ConnesReconstructionBridge.lean) | `NONCOMMUTATIVE_GEOMETRY_THEOREM` | `D0-CONNES-RECONSTRUCTION-OWNER-001` |
| A | [`ASSUMP-DIXMIER-TRACE`](../03_FORMALIZATION/D0/Bridge/DixmierTraceBridge.lean) | `NONCOMMUTATIVE_INTEGRAL_THEOREM` | `D0-DIXMIER-RESIDUE-OWNER-001` |
| A | [`ASSUMP-LORENTZ-MACRO`](../03_FORMALIZATION/D0/Bridge/LorentzBridge.lean) | `MACRO_LIMIT` | `D0-CARRIER-003` |
| A | [`ASSUMP-RG-SMOOTH-INTERP`](../03_FORMALIZATION/D0/Bridge/Assumptions/SmoothInterpolation.lean) | `QFT_RG_BRIDGE` | `D0-RG-001` |
| A | [`ASSUMP-RIEFFEL-GHP`](../03_FORMALIZATION/D0/Bridge/RieffelGHPBridge.lean) | `QUANTUM_METRIC_CONVERGENCE` | `D0-RIEFFEL-GHP-CONTINUUM-OWNER-001` |
| A | [`ASSUMP-SMOOTH-COVARIANCE`](../03_FORMALIZATION/D0/Bridge/SmoothMetricBridge.lean) | `SMOOTH_LIMIT` | `D0-SMOOTH-001` |
| A | [`ASSUMP-SMOOTH-HEATTRACE`](../03_FORMALIZATION/D0/Bridge/Assumptions/HeatTraceWeyl.lean) | `SMOOTH_LIMIT` | `D0-SMOOTH-001` |

* The [two reports](../00_CORE_PAPER/D0_CORE_PAPER.md#what-can-two-reports-establish)
  characterize descent when they compare one continuous readout on all
  pairs above the same record. Access to those pairs is an assumption.
  The four-coordinate example supplies a separate threshold at each stage.
* [Grid coverage](../03_FORMALIZATION/D0/Condensed/TorusSpectralPropinquity.lean)
  bounds Hausdorff distance in a common metric space. Quantum convergence
  requires the appropriate algebras, state spaces and seminorms.
  In the [comparison of grid weights](../03_FORMALIZATION/D0/Condensed/CondensedQuantumPropinquity.lean)
  a single transfer works for all observables with the specified unit
  bound. The estimate concerns matrix averages. Identifying the states
  of the intended algebras and controlling the quantum distance remain open.
* [Sequence completeness](../03_FORMALIZATION/D0/Condensed/CondensedLiquidCompleteness.lean)
  uses a uniform bound on partial sums within each record. Uniqueness
  concerns its coordinates. Extension to measures on profinite spaces
  is a separate question.
* [Coframe estimates](../03_FORMALIZATION/D0/Condensed/CoframeCovarianceTower.lean)
  distinguish a single stage from a tower. At a fixed point a uniform bound
  on the unweighted partial sums of positive powers forces the entries
  to tend to zero. A uniform positive determinant floor cannot hold
  there. The needed convergence and nondegeneracy must be checked together.
  [Descent](../03_FORMALIZATION/D0/Condensed/CondensedLorentzianDescent.lean)
  assumes that the metric readings agree on each fibre. The
  [determinant estimate](../03_FORMALIZATION/D0/Condensed/CondensedEinsteinBianchi.lean)
  passes a supplied gap to a limit of perturbations at a fixed coordinate.
  The background and the choice of coordinate matter for this statement.
* The [density variation](../00_CORE_PAPER/D0_CORE_PAPER.md#what-varies-in-the-density)
  fixes the symmetric matrix called `Ric` and supplies the source variation.
  For stationary data, fibre agreement of the metric, cosmological term
  and stress matrix implies agreement of the curvature matrix. The
  [wave profiles](../00_CORE_PAPER/D0_CORE_PAPER.md#which-waves-have-a-domain-of-dependence)
  assume their own propagation speed and initial data.
* The [ADM split](../00_CORE_PAPER/D0_CORE_PAPER.md#what-does-the-constraint-on-a-slice-determine)
  assumes scalar curvature and extrinsic data on the slice. Positive
  determinant alone permits two negative spatial directions. The
  [expansion bound](../00_CORE_PAPER/D0_CORE_PAPER.md#how-long-can-a-negative-expansion-stay-finite)
  assumes the scalar evolution law and a sign condition on its source.
* The [radial flux](../00_CORE_PAPER/D0_CORE_PAPER.md#what-does-the-radial-flux-determine)
  recovers the mass parameter for either sign. The family supplies positive
  mass and the area bound. The [radius formulas](../00_CORE_PAPER/D0_CORE_PAPER.md#when-do-the-radius-formulas-give-real-roots)
  require $M^2\ge a^2+Q^2$ to give real roots.
* [Matrix gluing](../03_FORMALIZATION/D0/GRClosure/NonlinearCurved4DGR.lean)
  assumes overlap agreement. It does not furnish a smooth metric or
  heat-trace asymptotics. Check the geometric hypotheses of reconstruction
  separately.
* [Sphere heat coefficients](../03_FORMALIZATION/D0/GRClosure/CurvedSpectralActionA4.lean)
  follow from the supplied series and its product with sixteen exponentials.
  [`ASSUMP-SMOOTH-HEATTRACE`](../03_FORMALIZATION/D0/Bridge/Assumptions/HeatTraceWeyl.lean)
  takes heat-trace convergence, four-dimensional Weyl asymptotics and
  Lorentz signature as separate inputs. Check them on the intended geometry.
  [Substituting curvature invariants](../03_FORMALIZATION/D0/GRClosure/SpectralActionGaugeCurvature.lean)
  checks the coefficient in that model. The gauge contribution is an input.
* [Radial profiles](../03_FORMALIZATION/D0/GRClosure/EinsteinMaxwellCoupling.lean)
  use specified source components. The [fluid calculation](../03_FORMALIZATION/D0/GRClosure/EinsteinFriedmannCosmology.lean)
  assumes a spatially flat FLRW background and its clock. Neither selects
  that geometry, clock or source from the retained observations.
* [Zeros of charged profiles](../03_FORMALIZATION/D0/GRClosure/ReissnerNordstromDeSitterHorizons.lean)
  can be compared using the profile and its derivative. Evaluating its
  reciprocal there would leave the domain of the component calculation.
* The [scale polynomial](../03_FORMALIZATION/D0/GRClosure/SpectralActionRenormFlow.lean)
  uses assigned moments and normalizations. The [quartic rate](../03_FORMALIZATION/D0/GRClosure/HiggsQuarticStabilityRG.lean)
  takes a prescribed polynomial as input. Neither selects physical
  parameters or a running law on the specified family.
* The [charged entropy identities](../03_FORMALIZATION/D0/GRClosure/RNdSThermodynamicsExtremal.lean)
  use specified entropy, temperature and potential. The two partial
  derivatives require a strictly positive discriminant. The
  [rate calculation](../03_FORMALIZATION/D0/GRClosure/TwoLoopSMBetaInvariants.lean)
  assumes the coefficients and the sign convention for the scale variable.
* [Clifford relations](../03_FORMALIZATION/D0/GRClosure/CliffordSpinLorentz.lean)
  specify a signature and a matrix action. Establish the group image and
  the physical macroscopic comparison before identifying a spin cover.
* [Scale interpolation](../03_FORMALIZATION/D0/Condensed/GoldenRGFlow.lean)
  exhibits different derivatives at identical samples. State the
  additional law that selects an interpolation.
* [Multiplicity and trace](../03_FORMALIZATION/D0/GRClosure/R5CliffordFockDichotomy.lean)
  distinguish fixed normalization from a fitted weight. The physical
  operator and the residue identification remain separate inputs.

## Physical interpretations and other hypotheses

These sixteen entries include choices of observation protocol,
representation assumptions and hypotheses for conditional tests.
Membership in this group gives no empirical confirmation. The original
type of each assumption remains in the ledger.

| Group | Assumption and Lean source | Type in the ledger | Ledger claim |
|---|---|---|---|
| P | [`ASSUMP-CLASS-RECORD-IS-ADDRESSABLE`](../03_FORMALIZATION/D0/Bridge/Assumptions/ClassRecordIsAddressable.lean) | `D0_INTERNAL_FORCING_TARGET` | `D0-GAP-W-WITNESS-PLUS-ONE-001` |
| P | [`ASSUMP-COMPLEX-QM`](../03_FORMALIZATION/D0/Bridge/ComplexQMBridge.lean) | `QM_FOUNDATIONS_THEOREM` | `D0-COMPLEX-QM-FORCING-001` |
| P | [`ASSUMP-CONSTANT-RATE-FLRW-REDSHIFT-DRIFT`](../03_FORMALIZATION/D0/Bridge/RedshiftExpansionArchiveCoupling.lean) | `PHYSICS_DICTIONARY` | `D0-REDSHIFT-DRIFT-EXPANSION-COUPLING-001` |
| P | [`ASSUMP-GLOBAL-LYAPUNOV-POTENTIAL`](../03_FORMALIZATION/D0/Complexity/HeatTraceLyapunov.lean) | `COMPLEXITY_NAVIGATION_POTENTIAL` | `D0-PVSNP-LYAPUNOV-M1-001` |
| P | [`ASSUMP-HODGE-ALGEBRAIC-FORCING`](../03_FORMALIZATION/D0/Topology/HodgeAlgebraicRealization.lean) | `D0_INTERNAL_FORCING_TARGET` | `D0-HODGE-M1-REDUCTIO-001` |
| P | [`ASSUMP-HST-EXTERNAL`](../03_FORMALIZATION/D0/Bridge/Assumptions/ExternalHST.lean) | `PHYSICS_DICTIONARY` | `D0-HST-ARCHIVE-001` |
| P | [`ASSUMP-HURWITZ-GOLDEN`](../03_FORMALIZATION/D0/Bridge/Assumptions/Hurwitz.lean) | `PHYSICS_DICTIONARY` | `D0-PHI-HURWITZ-001` |
| P | [`ASSUMP-KERNEL-CHARGE-LOCALIZATION`](../03_FORMALIZATION/D0/Bridge/Assumptions/KernelChargeLocalization.lean) | `PHYSICS_DICTIONARY` | `D0-HYPERCHARGE-BL-DIRECTION-BRIDGE-001` |
| P | [`ASSUMP-LOCAL-RAYCHAUDHURI-REPRESENTATION`](../03_FORMALIZATION/D0/Bridge/LocalRaychaudhuriRepresentation.lean) | `PHYSICS_DICTIONARY` | `D0-LOCAL-RAYCHAUDHURI-REPRESENTATION-001` |
| P | [`ASSUMP-M1-INFO-RECONSTRUCTION`](../03_FORMALIZATION/D0/Bridge/M1InfoReconstructionBridge.lean) | `QM_RECONSTRUCTION_THEOREM` | `D0-M1-INFO-RECONSTRUCTION-001` |
| P | [`ASSUMP-MEASURED-DARK-RESPONSE-REPRESENTATION`](../03_FORMALIZATION/D0/Bridge/RedshiftExpansionArchiveCoupling.lean) | `PHYSICS_DICTIONARY` | `D0-EXPANSION-DARK-RESPONSE-COUPLING-001` |
| P | [`ASSUMP-PACKAGING-REFLECTION-SYMMETRY`](../03_FORMALIZATION/D0/Spectral/CriticalAxisM1.lean) | `SPECTRAL_PACKAGING_SYMMETRY` | `D0-RIEMANN-AXIS-M1-001` |
| P | [`ASSUMP-PREREGISTERED-SELF-RETURN-FREQUENCY-REPRESENTATION`](../03_FORMALIZATION/D0/Bridge/PhysicalRedshiftDetection.lean) | `PHYSICS_DICTIONARY` | `D0-PHYSICAL-REDSHIFT-DETECTION-PASSPORT-001` |
| P | [`ASSUMP-TOMITA-TAKESAKI`](../03_FORMALIZATION/D0/Bridge/TomitaTakesakiBridge.lean) | `VON_NEUMANN_MODULAR_THEOREM` | `D0-TIME-MODULAR-FLOW-OWNER-001` |
| P | [`ASSUMP-VERLINDE-ENTROPIC`](../03_FORMALIZATION/D0/Bridge/VerlindeEntropicBridge.lean) | `EMERGENT_GRAVITY_PROGRAM` | `D0-ENTROPIC-DARK-GRAVITY-001` |
| P | [`ASSUMP-WILSON-LATTICE-1974`](../03_FORMALIZATION/D0/Bridge/Assumptions/Wilson.lean) | `LATTICE_GAUGE_RIGOR` | `D0-LATTICE-FINITENESS-BRIDGE-001` |

## Check the partition

From the repository root, run
`python3 -B -W error 04_CERTIFICATES/vp_assumptions_stratification_audit.py`.
The check requires 31 distinct ledger IDs and a disjoint exhaustive
partition. The following comparison also checks the table rows.

```sh
python3 -B - <<'PY'
import csv, re, runpy
from pathlib import Path
reg = Path("02_REGISTRY")
groups = runpy.run_path("04_CERTIFICATES/vp_assumptions_stratification_audit.py")
text = (reg / "ASSUMPTIONS_STRATIFICATION.md").read_text(encoding="utf-8")
with (reg / "assumptions.csv").open(encoding="utf-8", newline="") as f:
    rows = {r["assumption_id"]: r for r in csv.DictReader(f)}
expected = []
for g in "MAP":
    for key in sorted(groups["CLASS_" + g]):
        r = rows[key]
        link = f"[`{key}`](../03_FORMALIZATION/{r['lean_file']})"
        expected.append(f"| {g} | {link} | `{r['assumption_type']}` | `{r['claim_id']}` |")
actual = [s for s in text.splitlines() if re.match(r"^\| [MAP] \| ", s)]
if actual != expected:
    raise SystemExit("Assumption table differs from the checked partition")
print(len(actual), "matching rows")
PY
```
