# D0 Referee Entry Package (`GR_closed=false`)

This self-contained entry guide lets an external mathematical referee verify the entire end-to-end **M1 → Condensed Curved Spin-Dirac → 4D GR + Λ + Matter Ward + 12D SM Gauge + PPN** formalization chain in under 15 minutes using **17 core Lean 4.30 files** and a single replay command, without navigating the 1,200+ historical modules in the repository.

> **Epistemic boundary**: `GR_closed=false` (0/16 externally accepted obligations in `02_REGISTRY/gr_assembly/VIEW.md`). Every Lean theorem below is machine-checked with **0 `sorry`, 0 custom `axiom`, 0 `native_decide`**, and every finite certificate uses exact Python standard-library arithmetic. External scientific acceptance of physical premises remains strictly separate from machine verification.

## 1. Quick Verification Commands (from repository root)

```bash
# 1. Build all 16 library modules of the 17-file referee spine in Lean 4.30
lake --dir=03_FORMALIZATION build \
  D0.Foundation.VerificationCore \
  D0.Foundation.QuaternionPriceDeterminant \
  D0.Foundation.GoldenClockHarmonics \
  D0.Foundation.KLEarlyReceiptRigidity \
  D0.Foundation.ProspectiveCostInfoAndTwoTickArrow \
  D0.Foundation.ForcedExchangeAndUnifiedPrice \
  D0.Foundation.PhysicalExchangeNecessity \
  D0.Condensed.M1CondensedGRBridge \
  D0.Condensed.CurvedCoframePropinquity \
  D0.Condensed.TwoVerifierDeliveryBudgetReductio \
  D0.Condensed.OperationalWorkFromTwoTickPrice \
  D0.Condensed.CurvedSpinDiracLichnerowiczSeeleyDeWitt \
  D0.Condensed.EinsteinSpectralClosureAndScalars \
  D0.GRClosure.Lattice74ToEinsteinCoreFamily \
  D0.GRClosure.RAW216ConcreteClosureBridge \
  D0.Gauge.CommutingSMGaugeAndSpinDiracWard
# (#17, 02_REGISTRY/gr_assembly/GRFinish.lean, is a standalone consumer file checked via:
#  lake --dir=03_FORMALIZATION env lean ../02_REGISTRY/gr_assembly/GRFinish.lean)

# 2. Run all 54 exact finite certificates (pure Python stdlib, ~10s)
python3 -B -W error 04_CERTIFICATES/vp_run_all_core_tracks.py

# 3. Run full repository integrity, claim-strength, and link checks
python3 tools/validate_repo.py && python3 tools/check_status_board.py && python3 tools/gr_assembly.py check
```

## 2. The 17-Module Logical Spine (Linear Reading Order)

| # | Stage | Lean 4.30 Module | Key Proved Result | Remaining Open / Conditional Scope |
|---|---|---|---|---|
| 1 | Operational kernel | [VerificationCore.lean](../03_FORMALIZATION/D0/Foundation/VerificationCore.lean) | Retained records coincide iff all admissible future tests agree | Requires physical identification of carrier and permitted actions |
| 2 | $Q_8$ price determinant | [QuaternionPriceDeterminant.lean](../03_FORMALIZATION/D0/Foundation/QuaternionPriceDeterminant.lean) | Exact `price_determinant` on quaternionic exchange channels | Scoped to the four-holder operational protocol |
| 3 | Golden clock harmonics | [GoldenClockHarmonics.lean](../03_FORMALIZATION/D0/Foundation/GoldenClockHarmonics.lean) | Nonzero golden clock harmonic (`nonzero_clock_harmonic`) | Physical clock calibration remains an external bridge |
| 4 | KL prefix-code rigidity | [KLEarlyReceiptRigidity.lean](../03_FORMALIZATION/D0/Foundation/KLEarlyReceiptRigidity.lean) | Exact `code_gap` and `paid_interval` bounds from prefix codes | Requires physical access to early receipts |
| 5 | Prospective `Cost - Info` & arrow | [ProspectiveCostInfoAndTwoTickArrow.lean](../03_FORMALIZATION/D0/Foundation/ProspectiveCostInfoAndTwoTickArrow.lean) | Prospective `Cost - Info` from KL rigidity + two-tick $O(4,\mathbb{Q})$ irreversibility | Physical embedding of $O(4,\mathbb{Q})$ tick operators |
| 5b | Forced exchange & unified price | [ForcedExchangeAndUnifiedPrice.lean](../03_FORMALIZATION/D0/Foundation/ForcedExchangeAndUnifiedPrice.lean) | Refutes $4xy+x^2$ on faithful physical exchanges, proves sharp necessity of A–D (`escape_A/B/C`), unifies `#716` `Cost - Info` + `74 → 42` + same-record `SectionOperator.RowReadout` | Physical realization of single-port routing and shared evidence remains under external review |
| 5c | Exchange necessity (Escapes A & B + Transducer) | [PhysicalExchangeNecessity.lean](../03_FORMALIZATION/D0/Foundation/PhysicalExchangeNecessity.lean) | Proves `common ↔ ExchangeNonRedundant`, `two_socket_blind_impossible`, `DiscreteClockTransducer` (explicit clock-calibration interface for `4xy+x²`), and conditional budget inequality `single_port_kl_budget_forbids_paid_sidechannel` (`-log r_t ≤ log 2 ⇒ < log 4`) | Physical enforcement of 1-bit single-port cap and clock calibration remain under external review |
| 6 | M1 → Condensed bridge | [M1CondensedGRBridge.lean](../03_FORMALIZATION/D0/Condensed/M1CondensedGRBridge.lean) | Signature sign-duality `(+,-,-,-) ↔ (-,+,+,+)` + combined decay (`max N₁ N₂`) + `[EffectiveEpi]` descent | Requires delivery-budget decay (`hdecay`) |
| 7 | Node 1: Curved coframe propinquity | [CurvedCoframePropinquity.lean](../03_FORMALIZATION/D0/Condensed/CurvedCoframePropinquity.lean) | Position-dependent 4D coframes ($\det g_e = -(\det e)^2$), $\Lambda^{\mathrm{NC}} \le c_{\max}/N \to 0$, crumpled-phase reductios | Diagonal arc-length pullbacks have $R=0$ (lifted in #10) |
| 8 | Node 2: Two-verifier reductio | [TwoVerifierDeliveryBudgetReductio.lean](../03_FORMALIZATION/D0/Condensed/TwoVerifierDeliveryBudgetReductio.lean) | Discharges `hdecay` by contradiction (`2Δ < Δ`) from asymptotic two-verifier reproducibility | Assumes asymptotic two-verifier access on shared records |
| 9 | Step 2: Operational `Work` discharge | [OperationalWorkFromTwoTickPrice.lean](../03_FORMALIZATION/D0/Condensed/OperationalWorkFromTwoTickPrice.lean) | Derives `CoreFamily.Work` ($(1+\|L_n\|)\|e_n\|\to 0$) by reductio from two-verifier reproducibility + bounded lift + sharp unbounded-lift boundary | Still requires `CoreFamily.Limits` and `Admission` for `sameFamily` |
| 10 | Wave 2: Curved Spin-Dirac & $a_2(x)$ | [CurvedSpinDiracLichnerowiczSeeleyDeWitt.lean](../03_FORMALIZATION/D0/Condensed/CurvedSpinDiracLichnerowiczSeeleyDeWitt.lean) | Irreducibly curved 4D coframe ($R\neq 0$), 256-term Lichnerowicz $D_e^2 = \nabla^*\nabla + \tfrac{1}{4}R$, algebraic trace $a_2(x)=-\tfrac{1}{3}R(x)$ & polynomial heat-trace limit | Differential heat-kernel asymptotics and non-toroidal self-adjointness remain open |
| 11 | Node 3: Einstein–Palatini–Bianchi closure | [EinsteinSpectralClosureAndScalars.lean](../03_FORMALIZATION/D0/Condensed/EinsteinSpectralClosureAndScalars.lean) | Modular 5-block conjunction: $\{0,15\}$ scalar classification, $d\Phi_0 = d\Phi_{15} = 0$ under spatially uniform heat-trace premise `hsingle`, and Palatini–Levi-Civita–Bianchi–Lovelock identities | Spatially uniform `hsingle` and single-action unification remain explicit premises |
| 12 | Wave 1: $74 \to 32+42$ bridge & PPN | [Lattice74ToEinsteinCoreFamily.lean](../03_FORMALIZATION/D0/GRClosure/Lattice74ToEinsteinCoreFamily.lean) | Exact $74 \to 32+42$ elimination + multi-component `coupled74CoreFamily` (`ℝ⁴²×ℝ³² → ℝ⁴²`, `‖lift42To74‖ = 4`, `1+‖L‖ = 5`, full 42-comp `source42`, `paid` genuinely coupled to internal 32-coords via `internalDefect0`, same-record `RowReadout`) + Cassini PPN check | Inherits `CoreFamily` conditional structure |
| 12b | RAW-216 concrete closure bridge | [RAW216ConcreteClosureBridge.lean](../03_FORMALIZATION/D0/GRClosure/RAW216ConcreteClosureBridge.lean) | Exact $r=3$ failure ($36\neq 0$ on $x^7$) vs $r=4$ closure ($0$ on $x^7$, $-576 h^2\to 0$ on $x^9$) under $h^{-6}$ amplification + Brinkmann $\sqrt{2}$ lift → `CoreFamily.Work`; proposed scoped `gr_assembly` application `raw216-r4-bridge-to-raw-terminal` | External acceptance of `raw_response_terminal` (`raw-216-v1`) and 4D curved PDE residual |
| 13 | Wave 3: 12D SM gauge & Ward | [CommutingSMGaugeAndSpinDiracWard.lean](../03_FORMALIZATION/D0/Gauge/CommutingSMGaugeAndSpinDiracWard.lean) | Commuting $\mathfrak{su}(3)\oplus\mathfrak{su}(2)\oplus\mathfrak{u}(1)$ on $\mathcal{H}_{16}$, Killing negativity, 3-gen intertwining, 27D Albert $E_6$ $\mathbb{Z}_6$ kernel, $\nabla_\mu T^{\mu\nu}=0$ | Physical embedding and Book 04 `PROOF-TARGET` items remain open |
| 14 | Conditional GR assembly consumer | [GRFinish.lean](../02_REGISTRY/gr_assembly/GRFinish.lean) | Abstract ~15-line composition `CoreFamily.sameFamily` combining supplied `Limits`, `Admission`, `Work` | All analytic/physical content enters via hypotheses; `0/16` externally accepted |

## 2b. Immediate External Review Frontier (`gr_assembly`)

Running `python3 -B tools/gr_assembly.py finish --require-closed` identifies the exact two leaf obligations with zero missing bindings ready for immediate external referee review (followed by `constitutive` once `verification_core` is accepted):
- `verification_core` ← `lean-verification-core-to-foundation`
- `probe_law` ← `endpoint-probe-to-geometric-law`
- `raw_response_terminal` (`RAW-216`) ← `raw216-r4-bridge-to-raw-terminal` (scoped polynomial/work bridge; general 4D curved PDE residual retained as explicit open assumption)

## 3. Empirical Tension & Falsifiers (Honest Audit)

- **Cassini PPN bound**: Passed exactly in weak-field GR limit ($|\gamma_{\mathrm{PPN}} - 1| = 0 < 2.3 \times 10^{-5}$, `vp_wave1_foundation_execution_and_74_bridge.py`).
- **Newton's constant $G$ anomaly ($-28.46\sigma$)**: The fixed-depth electron-calibrated proposal in [BOOK_07 §07.7](../01_BOOKS/BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#077-a-depth-proposal-and-its-newton-comparison) yields $G^{\mathrm{D0}} = 6.67003131 \times 10^{-11}$ vs. CODATA 2022 $6.67430(15) \times 10^{-11}$ ($\Delta G / G = -6.396 \times 10^{-4}$). See [newton_g_anomaly_audit.md](../05_EXPERIMENTS/newton_g_anomaly_audit.md) and `vp_step3_newton_g_anomaly_audit.py` for the quantitative diagnostic comparing this $-6.396 \times 10^{-4}$ deficit against 1-loop radiative scales ($\alpha/(4\pi) \approx 5.807 \times 10^{-4}$, $\alpha/(3\pi) \approx 7.743 \times 10^{-4}$) without post-hoc fitting.
- **PMNS & Book 04 targets**: Full pre-data falsification checks for all 16 Book 04 `PROOF-TARGET` entries are listed in [REVIEW_TESTS.md](../02_REGISTRY/REVIEW_TESTS.md#book-04).
