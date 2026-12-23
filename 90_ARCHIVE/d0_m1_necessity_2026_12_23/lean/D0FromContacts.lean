import D0RawLimit
import D0Necessary

/-!
Feed the original consumer from the finite first-contact peak and weak
consistency on arbitrary fields. The physical estimates are explicit inputs.
This file neither assumes Limits nor derives the instrument from M1.
-/
namespace D0.Resolution
open D0.GRFinish Filter Topology

/-- A uniform starting exponent chosen before the target field. The natural
index k counts the earlier issues, the multiplier is k+1. -/
theorem uniform_start (C A : ℝ) (positive : 0 < C) (nonneg : 0 ≤ A) :
    ∃ J : ℕ, ∀ k : ℕ, width k * (A * ((1/4 : ℝ)^J * (1/4 : ℝ)^k)) ≤ C := by
  have lim : Tendsto (fun j : ℕ => A * (1/4 : ℝ)^j) atTop (𝓝 0) := by
    simpa using (tendsto_pow_atTop_nhds_zero_of_lt_one
      (r := (1/4 : ℝ)) (by norm_num) (by norm_num)).const_mul A
  obtain ⟨J,hJ⟩ := (lim.eventually (gt_mem_nhds positive)).exists
  refine ⟨J,fun k => ?_⟩
  have b : width k ≤ (4:ℝ)^k := by
    have a : width k ≤ (2:ℝ)^k := by
      unfold width
      exact_mod_cast Nat.lt_two_pow_self (n := k)
    exact a.trans (pow_le_pow_left₀ (by norm_num) (by norm_num) _)
  calc
    _ ≤ (4:ℝ)^k * (A * ((1/4 : ℝ)^J * (1/4 : ℝ)^k)) :=
      mul_le_mul_of_nonneg_right b (by positivity)
    _ = (A * (1/4 : ℝ)^J) * ((4:ℝ)^k * (1/4 : ℝ)^k) := by ring
    _ ≤ C := by rw [← mul_pow]; norm_num; exact hJ.le

/-- Pairing a vanishing source with a sequence of unit tests must give zero.
The convergence to the continuum value is tested off shell as well. -/
theorem weak_limit (s : ℕ → Stage) (v : ∀ k, (s k).W)
    (unit : ∀ᶠ k in atTop, ‖v k‖ ≤ 1) {value : ℝ}
    (approximation : Tendsto (fun k => (s k).source (v k)) atTop (𝓝 value))
    (small : Tendsto (fun k => ‖(s k).source‖) atTop (𝓝 0)) :
    value = 0 := by
  apply tendsto_nhds_unique approximation
  rw [tendsto_iff_norm_sub_tendsto_zero]
  simp only [sub_zero]
  refine tendsto_of_tendsto_of_tendsto_of_le_of_le' tendsto_const_nhds small
    (Eventually.of_forall fun _ => norm_nonneg _) ?_
  filter_upwards [unit] with k b
  exact ((s k).source.le_opNorm (v k)).trans
    (mul_le_of_le_one_right (norm_nonneg _) b)

/-- The actual upper estimate sums the signed probes with quadrature and
adds the previously paid releases. It is valid before testing the contacts. -/
theorem counted_stationary (F : Family) {q : ℕ → ℕ} {C : ℝ}
    (go : Tendsto (fun k => width (q k)) atTop atTop) (positive : 0 < C)
    (t : F.Tape) (z : ∀ k c i s, 0 < (F.question t k c i s).last.card)
    (measured : ∃ (A : ℝ) (err : ℕ → ℝ), 0 ≤ A ∧ Tendsto err atTop (𝓝 0) ∧
      ∀ᶠ k in atTop, (1 + ‖(F.stage t k).lift‖) * ‖(F.stage t k).normalized‖ ≤
        A * peak C (q k) F t k + err k)
    (access : F.tests t Reading.possible) : F.stationary t := by
  obtain ⟨A,e,hA,he,b⟩ := measured
  refine raw_upper (C := C) (A := A) go he (Eventually.of_forall fun _ => by positivity) ?_
  filter_upwards [b] with k h
  have mx := (peak_iff C positive (q k) F t k (z k)).mp (access k)
  have up := (le_div_iff₀ (width_pos (q k))).mpr ((mul_comm ..).trans_le mx)
  exact h.trans (add_le_add_left (mul_le_mul_of_nonneg_left up hA) _)

/-- No use of the desired endpoint. The supplied weak pairings and signed
count bounds must be justified on the device, independently of admission. -/
theorem limits_from_contacts (F : Family) (w : F.Work)
    {q : ℕ → ℕ} {C : ℝ} (go : Tendsto (fun k => width (q k)) atTop atTop)
    (positive : 0 < C) (z : ∀ t k c i s, 0 < (F.question t k c i s).last.card)
    (measured : ∀ t, ∃ (A : ℝ) (err : ℕ → ℝ), 0 ≤ A ∧ Tendsto err atTop (𝓝 0) ∧
      ∀ᶠ k in atTop, (1 + ‖(F.stage t k).lift‖) * ‖(F.stage t k).normalized‖ ≤
        A * peak C (q k) F t k + err k)
    {Test : Type} (E : F.Field → Fin 42 → Test → ℝ)
    (equations : ∀ x i, F.equation x i ↔ ∀ v, E x i v = 0)
    (consistency : ∀ t x, F.tends t x → ∀ i u, ∃ v : ∀ k, (F.stage t k).W,
       (∀ᶠ k in atTop, ‖v k‖ ≤ 1) ∧
       Tendsto (fun k => (F.stage t k).source (v k)) atTop (𝓝 (E x i u)))
    (curved : ∃ x, F.curved x ∧ ∀ i u, E x i u = 0)
    (control : ∃ t x i u, F.tends t x ∧ E x i u ≠ 0)
    (b : ℕ → ℝ) (budget : ∀ k, width (q k) * b k ≤ C)
    (rounding : ∀ x, (∀ i u, E x i u = 0) → ∃ t, F.liftCandidate t ∧ F.tends t x ∧
       ∀ k, peak C (q k) F t k ≤ b k) : F.Limits := by
  constructor
  · obtain ⟨x,h,e⟩ := curved
    exact ⟨x,h,fun i => (equations x i).mpr (e i)⟩
  · obtain ⟨t,x,i,u,tx,bad⟩ := control
    exact ⟨t,x,tx,fun sol => bad ((equations x i).mp (sol i) u)⟩
  · intro t pass
    exact (F.transfer w t).mp (counted_stationary F go positive t (z t) (measured t)
      ((F.capacity t).mpr pass))
  · intro t x tx small i
    apply (equations x i).mpr
    intro u
    obtain ⟨v,unit,limit⟩ := consistency t x tx i u
    exact weak_limit (F.stage t) v unit limit small
  · intro x sol
    obtain ⟨t,c,tx,up⟩ := rounding x (fun i => (equations x i).mp (sol i))
    refine ⟨t,c,tx,(F.capacity t).mp ?_⟩
    intro k
    exact (peak_iff C positive (q k) F t k (z t k)).mpr
      ((mul_le_mul_of_nonneg_left (up k) (width_pos _).le).trans (budget k))

/-- A checked function with every dependency of limits_from_contacts.
The original statement and input order of sameFamily are unchanged. -/
def assembled := fun (F : Family) (a : F.Admission) (w : F.Work)
    {q : ℕ → ℕ} {C : ℝ} go positive z measured {Test : Type} E equations
      consistency curved control b budget rounding =>
    F.sameFamily (limits_from_contacts F w (q := q) (C := C) go positive z measured
      (Test := Test) E equations consistency curved control b budget rounding) a w

end D0.Resolution
