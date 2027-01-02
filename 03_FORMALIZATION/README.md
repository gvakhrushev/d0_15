# D0 Lean 4.30 Formalization

Start with [REFEREE_PACKAGE.md](../00_CORE_PAPER/REFEREE_PACKAGE.md) for the
self-contained **17-module Tier-1 verification spine**, or with
[VerificationCore](D0/Foundation/VerificationCore.lean) and
[TheoryTransfer](D0/Foundation/TheoryTransfer.lean) for the operational kernel.
Always inspect theorem hypotheses at the use site (for example,
[ProspectiveExecution](D0/Foundation/ProspectiveExecution.lean#L147-L157) takes
`optimal` as an input).

## Module Architecture & Disambiguation

The `D0.*` library spans 1,200+ modules accumulated across the full programme.
For external review and new proofs, focus on the **Tier-1 Spine** and the
**2026 External-Literature Bridge Modules**:

- **Operational & Condensed Spine**: `D0.Foundation.*` (`VerificationCore`,
  `ComparisonExchange`, `GoldenClockHarmonics`, `KLEarlyReceiptRigidity`,
  `ForcedExchangeAndUnifiedPrice`, `PhysicalExchangeNecessity`) and
  `D0.Condensed.*` (`M1CondensedGRBridge`, `CurvedCoframePropinquity`,
  `TwoVerifierDeliveryBudgetReductio`, `OperationalWorkFromTwoTickPrice`,
  `CurvedSpinDiracLichnerowiczSeeleyDeWitt`, `EinsteinSpectralClosureAndScalars`).
- **2026 Cutting-Edge Bridges**:
  - `D0.Condensed.LorentzianGromovSyntheticEinstein` & `D0.Condensed.CausalDiamondNetBridge` (synthetic Lorentzian Gromov reconstruction & $\mathrm{TCD}_p(K,4)$ Ricci pinning).
  - `D0.Geometry.NoncommutativeDiracPropinquity` & `D0.Geometry.SpectralTruncationPropinquity` (4D torus Dirac operator, $\ell^2$ operator-norm bound, twisted commutator $[D_L, A]_\sigma$, Anosov Fibonacci $\mathrm{SL}(2,\mathbb{Z})$ weights).
  - `D0.Condensed.FiniteClockTypeIIAndCausalAction` & `D0.Condensed.Curved4DHeatKernelAsymptotics` (causal convexity no-return locality, Type $\mathrm{II}_1$ clocks, curved 4D $S^3 \times S^1$ heat-kernel asymptotics).
  - `D0.Condensed.LightSolidMModules` & `D0.Condensed.LiquidMeasureContraction` (light-solid $M$-modules & $\ell^p$ measure contraction).

### Known Same-Basename Module Pairs (Disambiguation)

Five filenames currently appear in two namespaces for historical compatibility
with `02_REGISTRY/claims.csv` and `formal_support.csv`:

| Basename | Module A (Role) | Module B (Role) |
|---|---|---|
| `NoncommutativeDiracPropinquity.lean` | `D0.Condensed.NoncommutativeDiracPropinquity` — Track 39 matrix-fiber $M_2(\mathbb{R})$ UCP multilinear tunnel propinquity | `D0.Geometry.NoncommutativeDiracPropinquity` — 4D torus Dirac operator $D_L$, $\ell^2$ operator-norm bound, twisted commutator $[D_L, A]_\sigma$, Anosov Fibonacci $\mathrm{SL}(2,\mathbb{Z})$ |
| `Phi.lean` | `D0.Phi` — top-level golden-ratio arithmetic | `D0.Core.Phi` — core namespace compatibility |
| `Delta.lean` | `D0.Delta` — top-level $\delta_0$ constants | `D0.Core.Delta` — core namespace compatibility |
| `Book04Selectors.lean` | `D0.Matter.Book04Selectors` — matter selector definitions | `D0.Claims.Book04Selectors` — claim-ledger bridge |
| `ScalarPoissonReduction.lean` | `D0.Interface.ScalarPoissonReduction` — interface reduction | `D0.Active.ScalarPoissonReduction` — active route wrapper |

### Modularization Hygiene Targets

Run `python3 -B tools/repo_health_audit.py` from the repository root to track
structural debt before refactoring Lean modules (any Lean file split or
namespace move must be compiled locally with `lake` and checked against
`02_REGISTRY/claims.csv`):

- **Single-file subdirectories (8 consolidation candidates)**:
  `D0/CVFT/BoundaryRankLocalization.lean`, `D0/Complexity/HeatTraceLyapunov.lean`,
  `D0/CondensedAnchor/DetectorSupportGoldenWeight.lean`,
  `D0/Detector/WeakCouplingClassicalization.lean`, `D0/NoGo/StressTestSuite.lean`,
  `D0/Passport/IceCubePhasonDecoherence.lean`,
  `D0/TasksCenterAttack/LeptonWitnessBranchConstruction.lean`,
  `D0/Traceability/StatusTaxonomy.lean`.
- **Oversized modules ($\ge 1{,}000$ nonblank lines, priority split targets)**:
  `D0/Geometry/A4DMetricNullHessianComplex.lean` (6,512 lines),
  `D0/Geometry/A4DDiscreteEnergyKernel.lean` (2,063),
  `D0/Condensed/NoncommutativeDiracPropinquity.lean` (1,858),
  `D0/Gravity/A4DQ0PhysicalCokernel.lean` (1,719),
  `D0/Foundation/ComparisonExchange.lean` (1,401),
  `D0/GRClosure/ReggeHomotopyBridge.lean` (1,282).

## Check a change

Run from the repository root with the pinned [toolchain](lean-toolchain)
and [Lake manifest](lake-manifest.json). To compile the entire Tier-1 referee
spine + 2026 bridge modules in one command, build `D0.Spine`; for an individual
claim, find the declaration and compile its module while editing:

```sh
lake --dir=03_FORMALIZATION build D0.Spine
python3 -B tools/research_find.py --claim D0-FIBONACCI-AF-TOWER-OWNER-001
python3 -B tools/lean_task_build.py narrow D0.Algebra.FibonacciAFTower
```

Run the relevant integration checks on final inputs:

```sh
python3 -B 03_FORMALIZATION/tools/check_no_sorry_in_core.py --all
python3 -B 03_FORMALIZATION/tools/check_claim_map_coverage.py
python3 -B tools/generate_lean_views.py --check
python3 -B tools/lean_task_build.py final
(cd 03_FORMALIZATION && lake env lean tools/CheckClaimReferences.lean)
```

For direct Lake use, run `lake build D0.All` from `03_FORMALIZATION/`. On a
fresh checkout, `lake exe cache get` fetches prebuilt Mathlib oleans.

## Check a research proof

Some research proofs live outside `D0.All`. For example:

```sh
(cd 03_FORMALIZATION && lake env lean ../02_REGISTRY/research/certificates/a4d_native_engine_correlated_current_extension.lean)
python3 -B tools/check_native_checkpoint_compatibility.py
```

[Historical Python replays](../02_REGISTRY/CERTIFICATE_INVENTORY.md) verify data
fixed by earlier reports. Lean builds always compile current sources.
