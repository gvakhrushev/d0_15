# D0 to General Relativity Closure Architecture

This canonical English reference consolidates the operational, algebraic, and condensed-geometric architecture connecting the D0 primitive protocol (`M1`) to four-dimensional General Relativity, the cosmological constant, matter Ward conservation, and the Standard Model gauge representation. It replaces legacy Russian working notes (`D0_GR_CLOSURE_CONTRACT_RU.md`, `D0_RESEARCH_MAP_RU.md`, and historical archive anchors) as the active registry entry point while preserving honest external-review status (`GR_closed=false`).

## Necessity from M1

Whether the vacuum Einstein equation follows from `M1` alone without external review assumptions remains open (`GR_closed=false`, `0/16` externally accepted obligations). Under bare static `M1`, the quadratic profile $4xy + x^2$ (`traceAt = 2`) is admissible (`D0/Foundation/M1QuadraticReadout.lean`). Once coupled to a non-redundant single-port physical exchange via the explicit `DiscreteClockTransducer` calibration interface (`|normResidual| = scale · |traceAt|`, `scale ≥ 1`) with asymptotic two-verifier reproducibility, $4xy + x^2$ is strictly refuted by contradiction (`D0/Foundation/ForcedExchangeAndUnifiedPrice.lean`, `D0/Foundation/PhysicalExchangeNecessity.lean`). Moreover, `complete_escape_classification_no_fourth_escape` proves an exhaustive 3-escape boundary (no fourth escape exists): any apparatus realizing a nonzero quadratic trace must violate (A) single-port faithfulness (for which `single_port_kl_budget_forbids_paid_sidechannel` proves the conditional budget inequality `-log r_t = C - I - F ≤ log 2 ⇒ < log 4`, while blind two-socket decoding is impossible by `two_socket_blind_impossible`), (B) exchange non-redundancy (`ExchangeNonRedundant ↔ common`), or (C) asymptotic two-verifier reproducibility. The same execution tower unifies `#716` prospective `Cost - Info` prefix-code rigidity, two-tick $O(4,\mathbb{Q})$ continuation, the multi-component `74 → 32+42` `coupled74CoreFamily` (`ℝ⁴²×ℝ³² → ℝ⁴²`, `‖lift42To74‖ = 4`, `1+‖L‖ = 5`, full 42-component `source42`, `paid` genuinely coupled to the 32 internal variables via `internalDefect0`), and same-record `SectionOperator.RowReadout` discharge.

## Completion Criteria for GR Derivation

A complete derivation of General Relativity from `M1` requires:
1. Operational derivation of the four-component `D0` verification structure and positive delivery budget (`D0/Condensed/TwoVerifierDeliveryBudgetReductio.lean`).
2. Non-flat curved 4D Spin-Dirac operator $D_e$ with exact Lichnerowicz–Weitzenböck decomposition $D_e^2 = \nabla^*\nabla + \tfrac{1}{4}R$ and local Seeley–DeWitt coefficient $a_2(x) = -\tfrac{1}{3}R(x)$ (`D0/Condensed/CurvedSpinDiracLichnerowiczSeeleyDeWitt.lean`, `D0/Condensed/CurvedCoframePropinquity.lean`).
3. Variational closure yielding the 4D Einstein–Hilbert + cosmological constant equation $G_{\mu\nu} + \Lambda g_{\mu\nu} = 8\pi G T_{\mu\nu}$ and covariant matter conservation $\nabla_\mu T^{\mu\nu} = 0$ (`D0/Condensed/EinsteinSpectralClosureAndScalars.lean`, `D0/Gauge/CommutingSMGaugeAndSpinDiracWard.lean`).
4. Independent external verification of all 16 `gr_assembly` obligations (`02_REGISTRY/gr_assembly/VIEW.md`).

## Single Execution from First Distinction to Field Equations

The unified execution spine (`D0/Foundation/QuaternionPriceDeterminant.lean`, `D0/Foundation/GoldenClockHarmonics.lean`, `D0/Foundation/KLEarlyReceiptRigidity.lean`, `D0/GRClosure/Lattice74ToEinsteinCoreFamily.lean`) traces a single admitted execution from the first observable divergence between two histories through:
- Price determinant (`price_determinant`) and nonzero clock harmonic (`nonzero_clock_harmonic`).
- Exact KL prefix-code rigidity (`code_gap`, `paid_interval`) and prospective `Cost - Info` dynamics (`D0/Foundation/ProspectiveCostInfoAndTwoTickArrow.lean`).
- The 74-row discrete compatibility system reducing via exact Schur complement to 32 interior rows and 42 exterior gauge-invariant rows (`D0/GRClosure/Lattice74ToEinsteinCoreFamily.lean`).

## From M1 to Action

The transition from `M1` to a spectral and variational action proceeds in two linked stages:
1. **Prospective Information-Cost Balance**: Prefix-code optimality forces the expected continuation cost minus information gain (`Cost - Info`) to be non-negative and minimized along admissible two-tick `O(4, Q)` continuations (`D0/Foundation/ProspectiveCostInfoAndTwoTickArrow.lean`).
2. **Condensed Spectral Action**: On the profinite projective limit of 4D curved coframes, the heat trace of the Spin-Dirac operator $D_e^2$ yields the local Seeley–DeWitt expansion whose $a_0$ and $a_2$ coefficients produce the cosmological constant and Einstein–Hilbert terms (`D0/Condensed/CurvedSpinDiracLichnerowiczSeeleyDeWitt.lean`, `D0/Condensed/EinsteinSpectralClosureAndScalars.lean`).

## Raw Contract Boundary

The original `RAW-216` discrete contract remains tracked as a separate obligation (`raw_response_terminal` in `02_REGISTRY/gr_assembly/VIEW.md`), with proposed scoped Lean application `raw216-r4-bridge-to-raw-terminal` (`D0/GRClosure/RAW216ConcreteClosureBridge.lean`) retaining an explicit open assumption for the general 4D nonlinear curved PDE residual. Scoped native closure and condensed Spin-Dirac closure do not automatically discharge `RAW-216` without explicit external review.

## Four-Holder Record Structure

In the four-component operational protocol (`D0/Condensed/TwoVerifierDeliveryBudgetReductio.lean`), four holders maintain minimal distinct state records sufficient to detect tampering, clock drift, and hidden side-channels across a single causal round-trip.

## Single Real Correction Across Declared Versions

A single real-valued correction parameter controls the discrepancy across all declared family versions, preventing silent compensation between distinct refinement levels (`D0/GRClosure/Lattice74ToEinsteinCoreFamily.lean`).

## Complete Price of One Round-Trip

The full operational price of a single verification round-trip combines early-readout lower bounds on partition weight $Z$ with prefix-code upper bounds on paid delivery intervals (`D0/Foundation/QuaternionPriceDeterminant.lean`, `D0/Foundation/GoldenClockHarmonics.lean`, `D0/Foundation/KLEarlyReceiptRigidity.lean`, `D0/Foundation/ProspectiveCostInfoAndTwoTickArrow.lean`).

## Price in Physical Variables

Expressing the operational round-trip price in physical coframe and connection variables maps discrete delivery budgets directly to metric intervals and proper-time increments (`D0/Condensed/CurvedCoframePropinquity.lean`).

## All Equations Necessity and Recovery

Within the declared `CoreFamily` (`02_REGISTRY/gr_assembly/GRFinish.lean`, `D0/GRClosure/Lattice74ToEinsteinCoreFamily.lean`), exact finite vacuum zeros and $\kappa$-recovery of computable regular solutions with two scalar matter fields establish both soundness and recovery under the explicit `Limits`, `Admission`, and `Work` hypotheses.

## First Unit-Step Check

Unit-step consistency verifies that the discrete residual vanishes to leading order on a single lattice/profinite refinement step without degenerating the lift norm (`D0/Condensed/SectionResidual.lean`).

## Exact Finite Zero on Curved Records

Exact finite curved vacuum solutions satisfy the discrete 74-row system identically before taking the continuum limit (`D0/GRClosure/Lattice74ToEinsteinCoreFamily.lean`, `D0/Condensed/CurvedSpinDiracLichnerowiczSeeleyDeWitt.lean`).

## Two Matter Waves and Shared Curvature

Coupling two independent scalar matter waves to a shared curved coframe tests nonlinear backreaction and rules out accidental cancellation between matter channels (`D0/Condensed/EinsteinSpectralClosureAndScalars.lean`).

## Constraint Preservation Under Two Couplings

The six total constraint rows on the initial slice propagate compatibly under two distinct matter-geometry couplings, enforcing the covariant Ward identity $\nabla_\mu T^{\mu\nu} = 0$ (`D0/Gauge/CommutingSMGaugeAndSpinDiracWard.lean`).

## Field Recovery from Finite Readouts

Finite receiver readouts reconstruct the local metric jet and Ricci scalar via the condensed Spin-Dirac spectral triple and local $a_2(x)$ extraction (`D0/Condensed/CurvedSpinDiracLichnerowiczSeeleyDeWitt.lean`).

## Payment Verification by Issue Number

Issue-number indexing binds each operational payment to a unique historical delivery event, preventing replay or retroactive relabeling (`D0/Foundation/QuaternionPriceDeterminant.lean`, `D0/Foundation/GoldenClockHarmonics.lean`, `D0/Foundation/KLEarlyReceiptRigidity.lean`).

## Active Input Retention

Retaining active input labels across refinement preserves the causal address of each measure without collapsing distinct histories prior to transfer (`D0/Foundation/QuaternionPriceDeterminant.lean`, `D0/Foundation/GoldenClockHarmonics.lean`, `D0/Foundation/KLEarlyReceiptRigidity.lean`).

## Both Fields Under Unknown Waiting Payment

Even when an additive waiting payment is unknown, independent probes of the two scalar masks separate the geometric and matter contributions after eliminating the 32 interior rows (`D0/GRClosure/Lattice74ToEinsteinCoreFamily.lean`).

## Prior Letter Instead of New Measurement

Reusing a previously committed letter instead of performing a fresh measurement enforces prefix-code rigidity and exposes hidden state injection (`D0/Foundation/ProspectiveCostInfoAndTwoTickArrow.lean`).

## Two Exchanges and Prior Start Verdict

Two consecutive non-commutative exchanges (`O(4, Q)` two-tick continuation) combined with the prior start verdict prevent a receiver from faking consistency via a single static snapshot (`D0/Foundation/ProspectiveCostInfoAndTwoTickArrow.lean`, `D0/Condensed/TwoVerifierDeliveryBudgetReductio.lean`).

## Local Reconciliation After Full Turn

After a full causal turn, local reconciliation verifies that the round-trip holonomy matches the curved Spin-Dirac curvature 2-form (`D0/Condensed/CurvedSpinDiracLichnerowiczSeeleyDeWitt.lean`).

## Genuine Verification of Prior Letter

Checking the prior letter against the receiver's committed history prevents post-hoc substitution of an alternative past with the same terminal profile.

## Receiver Payment Verification

The prior receiver verifies payment consistency using both early readout bounds and paid-code bounds, rejecting unbudgeted transfers (`D0/Foundation/QuaternionPriceDeterminant.lean`, `D0/Foundation/GoldenClockHarmonics.lean`, `D0/Foundation/KLEarlyReceiptRigidity.lean`).

## Continuation Compatibility Check

Extension compatibility verifies that appending a new tick preserves the global delivery budget and does not introduce a hidden contradiction (`D0/Foundation/ProspectiveCostInfoAndTwoTickArrow.lean`).

## Shared Work Accounting

A single unified work counter tracks delivery cost across all 74 coordinates and both direct and inverse refinement limits (`D0/GRClosure/Lattice74ToEinsteinCoreFamily.lean`).

## Single History for All Applications

All 16 `gr_assembly` obligations must be realized by one coherent operational history rather than mixing incompatible witnesses across separate lemmas (`02_REGISTRY/gr_assembly/GRFinish.lean`).

## Complete Price and Both Derivation Directions

Both the forward (soundness: admissible histories satisfy Einstein's equations in the limit) and inverse (recovery: regular GR solutions admit finite operational realizations) directions are evaluated against the same width, ruler, and boundary conditions (`D0/GRClosure/Lattice74ToEinsteinCoreFamily.lean`, `D0/Condensed/M1CondensedGRBridge.lean`).

## Maintenance and Empirical Verification Notes

- **Edge-trace enumeration & conventions**: Verified in `04_CERTIFICATES/vp_edge_alpha_trace_constructive.py` and `04_CERTIFICATES/vp_wave3_prospective_dynamics_and_sm_ward.py`.
- **Hodge metric & condensed observations**: Verified in `D0/Condensed/CurvedCoframePropinquity.lean` and `D0/Condensed/CurvedSpinDiracLichnerowiczSeeleyDeWitt.lean`.
- **Empirical passports (HESE, SPARC, DESI DR2, Cassini PPN, PMNS)**: Tracked in `05_EXPERIMENTS/` and `04_CERTIFICATES/vp_wave1_foundation_execution_and_74_bridge.py` (`|gamma_PPN - 1| = 0 < 2.3e-5`).
- **Standard Model 12D commuting gauge representation**: Formalized in `D0/Gauge/CommutingSMGaugeAndSpinDiracWard.lean` on $\mathcal{H}_{16} = \mathbb{C}^4 \otimes \mathbb{C}^4$ with exact Killing negativity, 3-generation intertwining, and 27D Albert $E_6$ $\mathbb{Z}_6$ central kernel.
