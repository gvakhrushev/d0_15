# GR_closed=false · What Is Verified in D0

**[Necessity of GR from M1 alone remains under external review (`GR_closed=false`)](research/D0_GR_CLOSURE_ARCHITECTURE.md#necessity-from-m1).** Under static `M1` alone, the profile $4xy+x^2$ (`traceAt = 2`) is admissible ([M1QuadraticReadout.lean](../03_FORMALIZATION/D0/Foundation/M1QuadraticReadout.lean)). Once coupled to a non-redundant single-port physical exchange via the explicit `DiscreteClockTransducer` calibration interface (`|normResidual| = scale · |traceAt|`, `scale ≥ 1`) with asymptotic two-verifier reproducibility, $4xy+x^2$ is strictly refuted by contradiction ([ForcedExchangeAndUnifiedPrice.lean](../03_FORMALIZATION/D0/Foundation/ForcedExchangeAndUnifiedPrice.lean), [PhysicalExchangeNecessity.lean](../03_FORMALIZATION/D0/Foundation/PhysicalExchangeNecessity.lean)): **no fourth escape exists** beyond (A) a side-channel violating single-port faithfulness (for which `single_port_kl_budget_forbids_paid_sidechannel` proves the conditional budget inequality `-log r_t = C - I - F ≤ log 2 ⇒ < log 4`; blind two-socket bypass is impossible), (B) a redundant exchange (`common ↔ ExchangeNonRedundant`), or (C) failure of two-verifier reproducibility. Physical acceptance of the no-side-channel / 1-bit port cap and transducer calibration remains an external review decision.

## GR Derivation Boundary

- [Architecture §7](research/D0_GR_CLOSURE_ARCHITECTURE.md#two-exchanges-and-prior-start-verdict) uses conditions A–D, now sharply characterized by the exhaustive 3-escape boundary (`complete_escape_classification_no_fourth_escape`). For the declared family, exact finite zeros in curved vacuum, $\kappa$-recovery with two scalar fields, and unified `#716` `Cost - Info` + multi-component `74 → 32+42` `coupled74CoreFamily` (`ℝ⁴²×ℝ³² → ℝ⁴²`, `‖lift42To74‖ = 4`, `1+‖L‖ = 5`, full 42-component `source42`, `paid` genuinely coupled to the 32 internal variables via `internalDefect0`, same-record `SectionOperator.RowReadout`) discharge are formalized ([Lattice74ToEinsteinCoreFamily.lean](../03_FORMALIZATION/D0/GRClosure/Lattice74ToEinsteinCoreFamily.lean), [ForcedExchangeAndUnifiedPrice.lean](../03_FORMALIZATION/D0/Foundation/ForcedExchangeAndUnifiedPrice.lean)).
- [Assembly](gr_assembly/VIEW.md) tracks external review decisions across 16 obligations (`0/16` accepted, `review_policy: "external"`). Current English Lean certificates and `REFEREE_PACKAGE.md` are pinned as evidence on `two-verdicts-same-clock-price` and `one-history-operational-realization`. The [conditional Lean theorem](gr_assembly/GRFinish.lean#L189) requires `Limits`, `Admission`, and `Work`. [Review tests](REVIEW_TESTS.md) target concrete preparation, actual price, and both limits.
- `RAW-216` (`raw_response_terminal` in `gr_assembly`) remains open for external acceptance with a proposed scoped application (`raw216-r4-bridge-to-raw-terminal`, retaining an explicit open assumption for the general 4D nonlinear curved PDE residual); the concrete polynomial $r=3$ failure ($36\neq 0$ on $x^7$) vs $r=4$ closure ($0$ on $x^7$, $-576 h^2 \to 0$ on $x^9$), the general $C^9$ Taylor–Peano bound `≤ (1957/22050) M₉ h²` discharging `CoreFamily.Work` from smoothness alone (`raw216_r4_c9_discharges_coreFamily_work`), and the MVT-derived 4D Lorentzian volume-density homotopy closure (`regge_volume_density_discharges_coreFamily_work`) are formalized in [RAW216ConcreteClosureBridge.lean](../03_FORMALIZATION/D0/GRClosure/RAW216ConcreteClosureBridge.lean) and [ReggeHomotopyBridge.lean](../03_FORMALIZATION/D0/GRClosure/ReggeHomotopyBridge.lean).

## What the Core Paper Checks

The [Core Paper](../00_CORE_PAPER/D0_CORE_PAPER.md) separates algebraic identities, conditional estimates, and analysis of fixed geometries, together with the condensed curved Spin-Dirac Lichnerowicz–Seeley–DeWitt pipeline ([CurvedSpinDiracLichnerowiczSeeleyDeWitt.lean](../03_FORMALIZATION/D0/Condensed/CurvedSpinDiracLichnerowiczSeeleyDeWitt.lean)), prospective `Cost - Info` two-tick continuation ([ProspectiveCostInfoAndTwoTickArrow.lean](../03_FORMALIZATION/D0/Foundation/ProspectiveCostInfoAndTwoTickArrow.lean)), and commuting 12D Standard Model gauge representation plus Spin-Dirac matter Ward conservation ([CommutingSMGaugeAndSpinDiracWard.lean](../03_FORMALIZATION/D0/Gauge/CommutingSMGaugeAndSpinDiracWard.lean)). The [finite-sum lift](../03_FORMALIZATION/D0/Condensed/SectionResidual.lean) bounds the total error over all unit variations by the series tail using the actual lift norm. Physical application requires deriving this bound independently on the same record. Selection of the FLRW metric and sphere spectrum from M1 alone remains open. The [Lean depth inventory](LEAN_DEPTH_CLASSIFICATION.md) classifies all source files. A `LEAN_PROVED` status by itself does not determine the scope of premises or physical applicability.

## Coverage

The [registry](claims.csv) contains 889 claims. 672 have status `LEAN_PROVED`, 130 are `PYTHON_CERTIFIED`, and 25 are `LEAN_PROVED_WITH_BRIDGE_ASSUMPTIONS`. The same rows may appear across multiple slices.

29 use bridge assumptions, and the [assumptions registry](assumptions.csv) contains 31 entries. Empirical passports: 16; negative results: 139. 0 rows lack a literal ID in the books. The [coverage index](book_claim_coverage.csv) maps claims to book sections and Lean modules.

[Open proof targets](OPEN_PROOF_TARGETS_AUDIT.md) separates proof status from release status. [Assumptions stratification](ASSUMPTIONS_STRATIFICATION.md) locates transfer conditions.

The [Core Paper](../00_CORE_PAPER/D0_CORE_PAPER.md) explains how the variation lift norm affects the bound. The [GRClosure module guide](../03_FORMALIZATION/D0/GRClosure/README.md) lists input hypotheses. Running `python3 -B -W error 04_CERTIFICATES/vp_run_all_core_tracks.py` replays finite certificates and audits source files. Checking the declared family composition still uses `python3 -B tools/gr_assembly.py finish --require-closed`.

## Five Comparisons with Fixed Reference Data

The deviation equals the computed value minus the reference benchmark. The last column uses only the published reference uncertainty in the direction of the computed value. Joint significance and model uncertainty are not evaluated.

| Quantity and reference | Computed | Reference | Deviation | In uncertainty units |
|---|---:|---:|---:|---:|
| [G, CODATA 2022](../01_BOOKS/BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#077-a-depth-proposal-and-its-newton-comparison), 10⁻¹¹ SI | 6.67003131 | 6.67430(15) | −0.00426869 | −28.46 |
| [sin² θ₁₂, JUNO](../05_EXPERIMENTS/passport_pmns.md) | 0.305469 | 0.3036 | +0.001869 | +0.29 |
| [sin² θ₁₃, NuFIT 6.1 IC24](../04_CERTIFICATES/vp_pmns_delta0_nufit.py) | 0.0225425 | 0.02248 | +0.0000625 | +0.11 |
| [sin² θ₂₃, same dataset](../05_EXPERIMENTS/passport_pmns.md) | 0.559017 | 0.470 | +0.089017 | outside 1σ, inside 3σ |
| [sin θ_C, fixed test](../04_CERTIFICATES/vp_class5_aliasing_cabibbo.py) | 0.223607 | 0.22501 | −0.001403 | uncertainty not specified |

$G$ uses the electron calibration and selected depth; the Planck length repeats the same information. For $\theta_{23}$, local error cannot be extrapolated across the octant boundary. See [the quantitative Newton $G$ anomaly audit](../05_EXPERIMENTS/newton_g_anomaly_audit.md) for the $-28.46\sigma$ diagnostic.
