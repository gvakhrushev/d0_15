# `D0.GRClosure` — Supporting Modules, Counterexamples, and Build Guide

This directory contains self-contained Lean 4 supporting modules accompanying the
[Core Paper](../../../00_CORE_PAPER/D0_CORE_PAPER.md). Each module states its own
types and explicit hypotheses, separates algebraic identities from conditional
transport theorems, and provides sharp counterexamples where hypotheses are dropped.
Scientific status remains `GR_closed=false` pending external review.

## Quick Build Commands

From the repository root, with Lean 4 (`03_FORMALIZATION/lean-toolchain`) on `PATH`:

```sh
python3 -B -W error 04_CERTIFICATES/vp_run_all_core_tracks.py
python3 -B tools/lean_task_build.py narrow D0.Condensed.EinsteinSpectralClosureAndScalars
python3 -B tools/lean_task_build.py final
```

## Module Map

### 1. Verification, Realization Boundaries, and Conditional Transport
- `CoreFamily.lean` — Abstract weighted-error transport `CoreFamily.sameFamily` and `FamilyMorphism`.
- `M1RealizationBoundary.lean` — Counterexamples where a smaller record erases required readings.
- `M1InvolutiveReturn.lean` — Golden partition and involutive return estimates.
- `GRFinishWiring.lean` — Explicit comparison between asymptotic convergence and uniform finite bounds (`stage_questions_identical`, `finite_spike_separates_issuance`).
- `TypedBridgeInterfaces.lean` — Seven typed bridge witnesses illustrating how free `Prop` fields only certify the estimate placed in them.
- `RealizationPrototype.lean`, `GlobalSynthesis.lean`, `Cech0GlobalContinuation.lean` — Finite prototype realizations and Čech-0 gluing checks.

### 2. Algebraic Identities and Mesh Estimates
- `Q8EYMBianchi.lean` — Dimension selection `D = 4` from `(1 - D/4) F² = 0` when `F² ≠ 0`.
- `CliffordSpinLorentz.lean` — Clifford/Spin Lorentz algebra identities.
- `R5CliffordFockDichotomy.lean` — Exact dichotomy `w · 2^N = 12288/5` showing dimension is not fixed without fixing `w`.
- `ConnesSpectralTripleTorus.lean` — Finite torus triple with explicit `nonconstant_zero_commutator` caveat.
- `CompactCoframeInfSup.lean`, `CompactCurvedFamily.lean`, `Curved4DRealization.lean`, `NonlinearMeshLift.lean`, `NonlinearCurved4DGR.lean` — Inf-sup bounds, mesh lifts, and Kantorovich nonlinear closure.
- `RAW216StencilThreshold.lean` — Stencil threshold `r ≥ 4` (RAW-216 itself remains open).

### 3. Prescribed Geometries, Heat Coefficients, and RG Checks
- `CurvedLorentzianBianchi.lean`, `EinsteinFriedmannCosmology.lean`, `InhomogeneousLorentzianBianchi.lean`, `EinsteinMaxwellCoupling.lean` — Exact Bianchi and coupled field checks on prescribed FLRW, Schwarzschild, and Reissner–Nordström profiles.
- `DeSitterBlackHoleHorizons.lean`, `ReissnerNordstromDeSitterHorizons.lean`, `RNdSThermodynamicsExtremal.lean` — Exact horizon polynomials and first-law / Smarr identities.
- `HeatTraceWeylAsymptotics.lean`, `SeeleyDeWittCurvature.lean`, `CurvedSpectralAction.lean`, `CurvedSpectralActionA4.lean`, `SpectralActionGaugeCurvature.lean` — Euler–Maclaurin `a₀, a₂, a₄` coefficients on `S⁴` and gauge-curvature terms.
- `SpectralActionRenormFlow.lean`, `HiggsQuarticStabilityRG.lean`, `TwoLoopSMBetaInvariants.lean` — Exact invariants of supplied 1-loop/2-loop beta-function laws.

---

## Key Counterexamples and Scope Notes

### Can a future choice bypass the bound?
Even an adaptive detector with access to the full public transcript cannot classify
every unrestricted history using a uniformly finite output alphabet and bounded
private memory (`D0.Condensed.ResourceClosedChannelBound`). By contradiction,
replacing selected small inputs with a fixed positive amplitude preserves all public
responses while exceeding any finite-memory channel capacity; conversely, a one-bit
output suffices once the channel bound is satisfied.

### Which current is actually checked?
In `D0.Condensed.CondensedTwoVerifierGRMasterBridge`, the finite algebraic identities
and `paired_frame_forces_zero` bound the missing-energy / old-letter scalar current
directly on paired frame readouts (excluding the spurious `C = 15/16` branch whenever
disturbance rank `< 4`). Passing from finite paired counts to the continuum limiting
current is an analytic step separated from the algebraic rank bound; transferring it
to the 42-coordinate realization requires matching the stage norms.

### What Track 38 checks
`D0.Condensed.GenuineLatremolierePropinquity` (Track 38) proves the exact scalar
4D grid Monge–Kantorovich metricization bounds
`1 / (2 max(N, M)) ≤ D(N, M) ≤ 1 / (2 min(N, M))` over the full class of scalar
1-Lipschitz tests. The upper bound comes from nearest-site transfer; the lower bound
constructs an allowed test after the transfer is fixed. Extending from scalar grids
to noncommutative `M₂(ℝ)` spin-Dirac fibers and position-dependent curved coframes
is carried out in `NoncommutativeDiracPropinquity.lean` (Track 39),
`ContinuumSpinDiracSpectralLimit.lean` (Track 40), and `CurvedCoframePropinquity.lean`
(Node 1).
