import D0.Condensed.TwoVerifierReproducibilityDescent
import D0.Condensed.TwoVerifierContradictionSeams
import D0.Condensed.ResourceClosedChannelBound
import D0.Condensed.CondensedGRFinish42Realization
import D0.Condensed.MissingEnergyBianchiClosure

/-!
# Track 36B: Unified Condensed Two-Verifier GR Master Bridge

Composes the five formally proved condensed D0→GR pillars (Tracks 33A, 34, 35A, 35B, 36A)
into a single end-to-end master theorem and a four-way negative-control matrix:

1. **Pillar I — Two-Verifier Reproducibility $\iff$ Condensed `[EffectiveEpi]` Descent**
   (`D0.Condensed.two_verifier_reproducibility_iff_descent`).
2. **Pillar II — Unique 4D (1 Time) Signature & Region Descent by Contradiction**
   (`ultrahyperbolic_two_time_blowup_no_apriori_M`, `d0_signature_uniqueness_4d`,
    `two_verifier_step_invariance_forces_region_descent`).
3. **Pillar III — Resource-Closed Single-Channel Capacity Bound $K_N < 3^N$ & Boundary Slope `(70)`**
   (`modular_bit_42_contradicts_finite_resource_overflow`,
    `resource_closed_single_channel_kills_hidden1`,
    `kink_count_zero_iff_boundary_slopes_equal`).
4. **Pillar IV — Missing-Energy Contracted Bianchi Closure**
   (`global_closure_from_one_interior_point`,
    `two_verifier_effective_epi_missing_energy_closure`).
5. **Pillar V — Exact `(Fin 42, Fin 74)` Condensed `CoreFamily.Conclusion` via `sameFamily_of_row_error`**
   (`condensedGRFinish42_realization`, `directional_74_probes_separate_components`).

The companion theorem `master_bridge_four_way_negative_controls` proves simultaneously that
dropping any single pillar admits an explicit counterexample (single-verifier fiction,
free-side-bit flat SR at $4^N$, the $C = 15/16$ expanding branch, and constant-leakage /
off-shell Kottler rejection).

Scope note: This module packages the verified mathematical implications inside `D0.Condensed`;
physical apparatus identification and external scientific review remain separate (`GR_closed=false`).

Zero `sorry`, zero custom axioms, zero `native_decide`.
-/

namespace D0.Condensed.MasterBridge

open CategoryTheory D0.Condensed D0.Condensed.MissingEnergyBianchiClosure

/-- **Unified Condensed Two-Verifier GR Master Bridge**:
Combines all five formal pillars (Tracks 33–36A) into a single theorem over any
`[EffectiveEpi]` cover `p : S ⟶ T` of light profinite test spaces, any connected
reduced Einstein–two-scalar curve with one vanishing interior energy reading, and the
exact `(Fin 42, Fin 74)` condensed Kottler–Einstein family. -/
theorem condensed_two_verifier_gr_master_bridge
    {S T : LightProfinite.{0}} (p : S ⟶ T) [EffectiveEpi p]
    (obs : C(S, ℝ))
    (N : ℕ) (hN : 1 ≤ N)
    (lam Sigma D b0 b15 : ℝ → ℝ) (t0 : ℝ)
    (hlam_diff : Differentiable ℝ lam)
    (hSigma_diff : Differentiable ℝ Sigma)
    (hRstar_zero : ∀ t, 4 * lam t + 3 * (b0 t + b15 t) = 0)
    (hbMinus_zero : ∀ t, b0 t - b15 t = 0)
    (hBianchi : ∀ t, deriv lam t =
      -(3 / 2 : ℝ) * (b0 t + b15 t) * deriv Sigma t - (3 / 2 : ℝ) * (b0 t - b15 t) * deriv D t)
    (hlam_t0 : lam t0 = 0) :
    -- (I) 2-verifier agreement ↔ unique condensed descent on `LightProfinite`
    ((∀ s₁ s₂ : S, p s₁ = p s₂ → obs s₁ = obs s₂) ↔
      ∃! g : C(T, ℝ), ∀ s : S, g (p s) = obs s) ∧
    -- (II) D0 seam algebra with ≤ 1 time uniquely selects s = 2 (1 time, 4D)
    (∀ s : ℕ, 2 ≤ s → s * (s - 1) / 2 ≤ 1 → s = 2 ∧ s * (s - 1) / 2 = 1 ∧ s ^ 2 = 4) ∧
    -- (III) Resource-closed single binary channel strictly below 3^N kills hidden1 by Pigeonhole
    (∀ enc : Fin (3 ^ N) → (Fin N → Bool), ∃ x y : Fin (3 ^ N), x ≠ y ∧ enc x = enc y) ∧
    -- (IV) Missing-energy contracted Bianchi closure from one interior energy reading
    (∀ t : ℝ, lam t = 0 ∧ b0 t = 0 ∧ b15 t = 0) ∧
    -- (V) Exact `(Fin 42, Fin 74)` `CoreFamily.Conclusion` via `sameFamily_of_row_error`
    condensedGRFinish42Family.Conclusion := by
  refine ⟨two_verifier_reproducibility_iff_descent p obs,
    fun s hs h1 => d0_signature_uniqueness_4d s hs h1,
    fun enc => resource_closed_single_channel_kills_hidden1 N hN enc,
    global_closure_from_one_interior_point lam Sigma D b0 b15 t0
      hlam_diff hSigma_diff hRstar_zero hbMinus_zero hBianchi hlam_t0,
    condensedGRFinish42_realization⟩

/-- **Four-Way Negative Control Matrix**:
Dropping any single pillar of the master bridge admits an explicit mathematical counterexample:
1. Dropping the second verifier (`k = 1`) admits a nonzero 4D Einstein defect.
2. Dropping single-channel resource closure (adding 1 free side bit per site, `4^N ≥ 3^N`)
   restores an injective flat SR encoding of all `3^N` ternary states.
3. Dropping the single interior timelike energy test admits the `C = 15/16` expanding branch
   passing all reduced equations (`S = 0`, `R_* = 0`, `b₋ = 0`) with `λ = 15/16 ≠ 0`.
4. Dropping decaying finite-stage leakage breaks `CoreFamily.small` for every `c > 0`. -/
theorem master_bridge_four_way_negative_controls
    (N : ℕ) (c : ℝ) (hc : 0 < c) :
    -- (1) Single verifier admits nonzero 4D Einstein defect
    (∃ (E : Fin 4 → ℝ) (v : Fin 1 → Unit → (Fin 4 → ℝ)),
      E ≠ 0 ∧ VerifierAgreement 1 v ∧ (∀ a : Unit, v 0 a = E)) ∧
    -- (2) Free side bit per site restores injective flat SR encoding (4^N ≥ 3^N)
    (∃ enc : Fin (3 ^ N) → (Fin N → Bool × Bool), Function.Injective enc) ∧
    -- (3) Dropping the single interior energy reading admits the C = 15/16 expanding branch
    (∃ lam b0 b15 : ℝ → ℝ,
      (∀ t, 4 * lam t + 3 * (b0 t + b15 t) = 0) ∧
      (∀ t, b0 t - b15 t = 0) ∧
      lam 0 = 15 / 16 ∧ b0 0 = -(5 / 8 : ℝ) ∧ b15 0 = -(5 / 8 : ℝ) ∧ lam 0 ≠ 0) ∧
    -- (4) Constant nonzero apparatus leakage breaks CoreFamily.small
    (¬ Filter.Tendsto (fun _ : ℕ => (1 + ‖lift42‖) * c) Filter.atTop (nhds 0)) := by
  refine ⟨single_verifier_admits_nonzero_einstein_defect Unit,
    free_side_bit_per_site_restores_sr N,
    ?_,
    constant_leakage42_breaks_small_work c hc⟩
  have h15 := extra_expanding_branch_15_16_passes_reduced_fails_full
    (fun _ => 0) (fun _ => 0) (differentiable_const 0) 0 rfl
  exact ⟨fun _ => (15 / 16 : ℝ) * Real.exp (2 * 0),
    fun _ => -(5 / 8 : ℝ) * Real.exp (2 * 0),
    fun _ => -(5 / 8 : ℝ) * Real.exp (2 * 0),
    h15.1, h15.2.1, h15.2.2.2.1, h15.2.2.2.2.1, h15.2.2.2.2.2.1, h15.2.2.2.2.2.2.2⟩

end D0.Condensed.MasterBridge
