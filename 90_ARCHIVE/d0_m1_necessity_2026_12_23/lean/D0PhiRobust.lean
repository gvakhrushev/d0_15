import D0PhiAgreement
import D0PhiSwap

/-! Robustness of one AB/BA exchange. This is an absolute mass on
the entire binary input, prior to losses on any readout. On the other
two initial pairs the same allocation is used before and after. -/
namespace D0.PhiTest
open D0.GRFinish D0.Physical D0.Resolution Filter Topology
noncomputable section

theorem gold_decay : 4*p^3 < 1 := by
  have h : 0 < (p-p^2)^2 := sq_pos_of_ne_zero (by nlinarith [split,p_bounds.1])
  nlinarith [congrArg (fun a : ℝ => a^2) split]

theorem finite_swap {n b : ℕ} (f : ℕ → Prop) (eq : f 0) {δ : ℝ} (d : 0 < δ)
    (small : swapMass (2*n) f ≤ 2*p^3*(p^2-δ))
    (late : (4*p^3)^(2*n) < δ^2*p^b) :
    ∃ w : Word (2*n), b < plain w ∧ f (plain w) := by
  have pos := p_pos
  have less := (mul_le_mul_iff_right₀ (show 0 < 2*p^3 by positivity)).mp
    ((swap_lower _ _).trans small)
  have enough : δ ≤ fixedYes (2*n) f := by linarith [zero_enough n f eq]
  by_contra bad
  have upper := fixed_small (2*n) b f fun w hw =>
    le_of_not_gt (fun h => bad ⟨w,h,hw⟩)
  exact (not_le_of_gt late) ((mul_le_mul_of_nonneg_right
    (pow_le_pow_left₀ d.le enough 2) (pow_nonneg pos.le b)).trans upper)

variable {F : Family} {A V : ℝ} {J : ℕ} {l : Log}
  {a : Sequence F (fun _ => 0) V} (s : Assay a A J l)

def exchanged (t : F.Tape) (k : ℕ) :=
  swapMass (2*pairs l (J+k)) (result s t k)

/-- A gap below 2p⁵ suffices. No convergence of the disagreement to
zero is needed. The integer sequence may grow arbitrarily slowly. -/
theorem exchange_limit (sep : separates l) (t : F.Tape) {r : ℝ} (hr : r < 2*p^5)
    (few : ∀ᶠ k in atTop, exchanged s t k ≤ r) :
    Tendsto (peak V 0 F t) atTop (𝓝 0) := by
  let δ := p^2 - r / (2*p^3)
  have pos := p_pos
  have d : 0 < δ := by
    unfold δ
    rw [sub_pos,div_lt_iff₀ (by positivity)]
    convert hr using 1
    ring
  have bound : r = 2*p^3*(p^2-δ) := by unfold δ; field_simp; ring
  have decay := (tendsto_pow_atTop_nhds_zero_of_lt_one (by positivity) gold_decay).comp
    (unbounded_pairs l sep J)
  apply peak_from_pressure a t A J
  intro b
  filter_upwards [few,decay.eventually (gt_mem_nhds
    (show 0 < δ^2 * p^b by positivity))] with k low late
  obtain ⟨w,big,ok⟩ := finite_swap _ (balance_pass s t k) d (low.trans bound.le) late
  intro i
  have h := (abs_le.mp (s.linear t k i _ (plain_can w))).1
  have u := (assay_iff s t k _ i).mp (ok i)
  refine (mul_le_mul_of_nonneg_right (by exact_mod_cast big.le : (b:ℝ) ≤ plain w)
    (show 0 ≤ unitBill a t k i from abs_nonneg _)).trans ?_
  linarith

theorem exchange_stationary (sep : separates l) (t : F.Tape) {r : ℝ} (hr : r < 2*p^5)
    (few : ∀ᶠ k in atTop, exchanged s t k ≤ r) :
    F.stationary t := by
  apply stationary_from_bound a t (exchange_limit s sep t hr few)
  exact Eventually.of_forall fun k i => le_trans (magnitude (a.panels t k) i).le
    (Finset.le_sup' (s := Finset.univ) (fun j : Index F t k =>
      score V 0 (ask F t k j)) (Finset.mem_univ i))

/-- At exact agreement just the two settings of the old order
already impose all the tests in the conditional assembly. -/
theorem one_exchange (t : F.Tape) :
    (∀ k, exchanged s t k = 0) ↔ (compared s).issued t :=
  forall_congr' fun k => exact_swap _ _ (balance_pass s t k)

end
end D0.PhiTest
