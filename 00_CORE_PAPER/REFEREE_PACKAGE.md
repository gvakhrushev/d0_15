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
| 5c | Exchange necessity (Escapes A & B + Constructive 4xy+x² + Kraft KL) | [PhysicalExchangeNecessity.lean](../03_FORMALIZATION/D0/Foundation/PhysicalExchangeNecessity.lean) | Proves `common ↔ ExchangeNonRedundant`, `two_socket_blind_impossible`, constructive finite-stage `stage4xyPlusX2` (`normResidual = 2` computed directly from `Finset.card` → `constructive4xy_refutes_reproducibility`), and Kraft/Gibbs prefix-code lower bound `two_socket_kraft_exceeds_single_port_budget` from `Fintype.card (Bool × Bool) = 4` | Physical realization of single-port 1-bit enforcement and clock hardware remains under external review |
| 6 | M1 → Condensed & $Cl(1,3)$ bridge | [M1CondensedGRBridge.lean](../03_FORMALIZATION/D0/Condensed/M1CondensedGRBridge.lean) | Direct $Q_8 \to Cl(1,3)$ representation (`{γ^μ,γ^ν} = 2 Point.form·I₄`, `diracSlash_sq_eq_objectionFormQuad`, null-cone ↔ nilpotency), signature sign-duality, `[EffectiveEpi]` descent, and single-record coupled descent + propinquity convergence (`single_record_coupled_descent_and_nc_limit`, unified `N₀`) | Requires delivery-budget decay (`hdecay`) |
| 7 | Node 1: Curved coframe propinquity | [CurvedCoframePropinquity.lean](../03_FORMALIZATION/D0/Condensed/CurvedCoframePropinquity.lean) | Position-dependent 4D coframes ($\det g_e = -(\det e)^2$), $\Lambda^{\mathrm{NC}} \le c_{\max}/N \to 0$, crumpled-phase reductios | Diagonal arc-length pullbacks have $R=0$ (lifted in #10) |
| 8 | Node 2: Two-verifier reductio | [TwoVerifierDeliveryBudgetReductio.lean](../03_FORMALIZATION/D0/Condensed/TwoVerifierDeliveryBudgetReductio.lean) | Discharges `hdecay` by contradiction (`2Δ < Δ`) from asymptotic two-verifier reproducibility | Assumes asymptotic two-verifier access on shared records |
| 9 | Step 2: Operational `Work` discharge | [OperationalWorkFromTwoTickPrice.lean](../03_FORMALIZATION/D0/Condensed/OperationalWorkFromTwoTickPrice.lean) | Derives `CoreFamily.Work` ($(1+\|L_n\|)\|e_n\|\to 0$) by reductio from two-verifier reproducibility + bounded lift + sharp unbounded-lift boundary | Still requires `CoreFamily.Limits` and `Admission` for `sameFamily` |
| 10 | Wave 2: Curved Spin-Dirac & $a_2(x)$ | [CurvedSpinDiracLichnerowiczSeeleyDeWitt.lean](../03_FORMALIZATION/D0/Condensed/CurvedSpinDiracLichnerowiczSeeleyDeWitt.lean) | Irreducibly curved 4D coframe ($R\neq 0$), 256-term Lichnerowicz $D_e^2 = \nabla^*\nabla + \tfrac{1}{4}R$, Hermitian self-adjointness & $D^2 \ge 0$ (`curvedSpinDiracMode_selfAdjoint_and_positive`), and direct bridge from `localSpinDiracA2Density` to the infinite $S^4_r$ Euler–Maclaurin spectral series (`curved_S4_spin_dirac_infinite_series_matches_lichnerowicz_a2`) | General curved 4D manifold heat-kernel asymptotics beyond $S^4_r$ and $T^4$ remain open |
| 11 | Node 3: Single-action Einstein & non-uniform scalar elimination | [EinsteinSpectralClosureAndScalars.lean](../03_FORMALIZATION/D0/Condensed/EinsteinSpectralClosureAndScalars.lean) | Single-action variational derivation of $G_{\mu\nu}+\Lambda g_{\mu\nu}=\kappa T_{\mu\nu}$ & trace $R=4\Lambda-\kappa T$ (`spectral_action_stationarity_derives_einstein`), discrete Dirichlet-energy harmonic constancy (`harmonic_scalar_constant_via_dirichlet_energy`), pointwise cross-depth $c(x)^2=1 \land c(x)^3=1$ scalar killing without `hsingle`, and Palatini–Levi-Civita–Bianchi–Lovelock identities | Continuum manifold variational embedding remains external to finite-pointwise algebra |
| 12 | Wave 1: $74 \to 32+42$ curved Kottler `CoreFamily` & PPN | [Lattice74ToEinsteinCoreFamily.lean](../03_FORMALIZATION/D0/GRClosure/Lattice74ToEinsteinCoreFamily.lean) | Exact $74 \to 32+42$ elimination + curved Schwarzschild–de Sitter (Kottler) radial metric `kottlerLapse` proved via `HasDerivAt` to solve $r f'(r)+f(r)-1+\Lambda r^2=0$, instantiated into `curvedKottler74CoreFamily` (`‖lift42To74‖=4`, `1+‖L‖=5`, `curvedKottler74_discharges_coreFamily`) + Cassini PPN check | General non-symmetric 4D curved PDE backgrounds remain open |
| 12b | RAW-216 concrete closure bridge | [RAW216ConcreteClosureBridge.lean](../03_FORMALIZATION/D0/GRClosure/RAW216ConcreteClosureBridge.lean) | Exact $r=3$ failure ($36\neq 0$ on $x^7$) vs $r=4$ closure ($0$ on $x^7$, $-576 h^2\to 0$ on $x^9$) under $h^{-6}$ amplification + Brinkmann $\sqrt{2}$ lift → `CoreFamily.Work`; proposed scoped `gr_assembly` application `raw216-r4-bridge-to-raw-terminal` | External acceptance of `raw_response_terminal` (`raw-216-v1`) and 4D curved PDE residual |
| 13 | Wave 3: 12D SM gauge & Ward | [CommutingSMGaugeAndSpinDiracWard.lean](../03_FORMALIZATION/D0/Gauge/CommutingSMGaugeAndSpinDiracWard.lean) | Commuting $\mathfrak{su}(3)\oplus\mathfrak{su}(2)\oplus\mathfrak{u}(1)$ on $\mathcal{H}_{16}$, Killing negativity, 3-gen intertwining, 27D Albert $E_6$ $\mathbb{Z}_6$ kernel, $\nabla_\mu T^{\mu\nu}=0$ | Physical embedding and Book 04 `PROOF-TARGET` items remain open |
| 14 | Conditional GR assembly consumer | [GRFinish.lean](../02_REGISTRY/gr_assembly/GRFinish.lean) | Abstract composition `CoreFamily.sameFamily` (non-vacuously instantiated on curved Kottler $74 \to 42$ in #12 via `curvedKottler74_discharges_coreFamily`) | General 4D physical `Limits`/`Admission`/`Work` and `0/16` external acceptances remain open |

## 2b. Immediate External Review Frontier (`gr_assembly`)

Running `python3 -B tools/gr_assembly.py finish --require-closed` identifies the exact two leaf obligations with zero missing bindings ready for immediate external referee review (followed by `constitutive` once `verification_core` is accepted):
- `verification_core` ← `lean-verification-core-to-foundation`
- `probe_law` ← `endpoint-probe-to-geometric-law`
- `raw_response_terminal` (`RAW-216`) ← `raw216-r4-bridge-to-raw-terminal` (scoped polynomial/work bridge; general 4D curved PDE residual retained as explicit open assumption)

## 3. Empirical Tension & Falsifiers (Honest Audit)

- **Cassini PPN bound**: Passed exactly in weak-field GR limit ($|\gamma_{\mathrm{PPN}} - 1| = 0 < 2.3 \times 10^{-5}$, `vp_wave1_foundation_execution_and_74_bridge.py`).
- **Newton's constant $G$ anomaly ($-28.46\sigma$)**: The fixed-depth electron-calibrated proposal in [BOOK_07 §07.7](../01_BOOKS/BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#077-a-depth-proposal-and-its-newton-comparison) yields $G^{\mathrm{D0}} = 6.67003131 \times 10^{-11}$ vs. CODATA 2022 $6.67430(15) \times 10^{-11}$ ($\Delta G / G = -6.396 \times 10^{-4}$). See [newton_g_anomaly_audit.md](../05_EXPERIMENTS/newton_g_anomaly_audit.md) and `vp_step3_newton_g_anomaly_audit.py` for the quantitative diagnostic comparing this $-6.396 \times 10^{-4}$ deficit against 1-loop radiative scales ($\alpha/(4\pi) \approx 5.807 \times 10^{-4}$, $\alpha/(3\pi) \approx 7.743 \times 10^{-4}$) without post-hoc fitting.
- **PMNS & Book 04 targets**: Full pre-data falsification checks for all 16 Book 04 `PROOF-TARGET` entries are listed in [REVIEW_TESTS.md](../02_REGISTRY/REVIEW_TESTS.md#book-04).
