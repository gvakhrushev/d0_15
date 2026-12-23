import D0Threshold

/-!
The switch changes only on a small terminal segment. The number of checked
blocks doubles at each refinement, starting with the original single block.
Combine the occurrence with the M1 readout and the full paid norm.
-/
namespace D0.Response
open D0.GRFinish D0.Foundation.VerifiabilityNecessity
open D0.Foundation.M1ClassAdmissibility Filter Topology
variable {F : Family} {s : Mask} (P : Schedule F s) (t : F.Tape)

def Schedule.single : Schedule F none where
  read := P.read
  base := P.base
  pos := P.pos
  last := P.last
  blocks _ := 1
  count := by intros; simp [none]

structure Example : Prop where
  slot : ∀ k, P.base k = allowance k
  doubling : ∀ k, P.blocks k = 2^k
  upper : ∀ k, P.within t k (1/32 + remainder k)
  witness : ∀ k, ∃ c i sign, 1/32 - remainder k ≤ |(P.read t k c i sign).response|

theorem example_issued (e : Example P t) : (route F s).issued t :=
  fun k => (threshold P t k (e.slot k) (e.upper k) (e.witness k)).mpr
    (by rw [e.doubling]; exact min_cover k)

theorem single_test (e : Example P t) (k : ℕ) :
    (∀ c i sign, (wired (F.question t k c i sign) none).returns) ↔ k = 0 := by
  rw [threshold P.single t k (e.slot k) (e.upper k) (e.witness k)]
  change (steps k + 35) / 36 ≤ 1 ↔ _
  cases k with
  | zero => decide
  | succ k =>
    have h : 64 ≤ steps (k+1) := by
      unfold steps
      rw [show 5+(k+1) = 6+k by omega,pow_add]
      have : 0 < (2:ℕ)^k := by positivity
      norm_num
      omega
    omega

theorem repeated (e : Example P t) (k : ℕ) (late : k ≠ 0) :
    ∃ c i sign, let q := F.question t k c i sign
                ¬ q.bound ∧ (wired q s).returns ∧
                ∀ l a b early p r, q.last.card < (contrast q l a b early p r).natAbs := by
  have fail := (single_test P t e k).not.mpr late
  push Not at fail
  obtain ⟨c,i,sign,miss⟩ := fail
  have bad := (original_test _).not.mp miss
  exact ⟨c,i,sign,bad,example_issued P t e k c i sign,detected_excess _ bad⟩

/-- One current physical direction in row 5, repeated over copies and
interior nodes. The fee per integer confirmation precedes division by
the measured gain. Positions of zero weight, including the collar, may
remain. The wave equality is the signed formula for the positive step. -/
structure Window where
  probe : ∀ k, (F.stage t k).V
  bounded : ∀ k, ‖probe k‖ ≤ 1
  mass : ℝ
  positive : 0 < mass
  weight : ∀ k, Fin (F.extraCopies t k + 1) → ℝ
  fee : ∀ k, Fin (F.extraCopies t k + 1) → ℝ
  occupied : ∀ k c, 0 ≤ weight k c
  volume : ∀ᶠ k in atTop, mass ≤ ∑ c, weight k c
  rate : ∀ k c, fee k c * (P.read t k c 5 true).unit = (F.stage t k).gain * weight k c
  price : ∀ k, (F.stage t k).paid (probe k) =
    - ∑ c, fee k c * (((F.question t k c 5 true).right.card : ℝ) -
                        (F.question t k c 5 true).left.card)
  wave : ∀ k c, 0 < weight k c → ∃ z r : ℝ, 1/32 ≤ z ∧ 0 ≤ r ∧
      (P.read t k c 5 true).response = z*(1+r)

/-- Either separately prepared readout recovers the same *unnormalized*
physical work, for any legal early bits, layouts and seeds. -/
theorem bill_from_either (a : Window P t) (k : ℕ) (l : Bool)
    (x y : ∀ c, Fin (F.question t k c 5 true).size → Names)
    (early : ∀ c, Fin (F.question t k c 5 true).size → Bool)
    (p r : ∀ c, Equiv.Perm (Fin (F.question t k c 5 true).size)) :
    (F.stage t k).paid (a.probe k) =
      -∑ c, a.fee k c * (contrast (F.question t k c 5 true) l
          (x c) (y c) (early c) (p c) (r c) : ℝ) := by
  simp only [a.price,contrast_eq,Int.cast_sub,Int.cast_natCast]

theorem measured_lower (a : Window P t) (positive : ∀ k, 0 < (F.stage t k).gain) :
    ∀ᶠ k in atTop, a.mass/32 ≤ ‖(F.stage t k).normalized‖ := by
  filter_upwards [a.volume] with k volume
  let g := (F.stage t k).gain
  have gp : 0 < g := positive k
  let r := fun c => (P.read t k c 5 true).response
  have total : a.mass/32 ≤ ∑ c, a.weight k c * r c := by
    calc
      _ ≤ (∑ c, a.weight k c) * (1/32) := by linarith
      _ = ∑ c, a.weight k c * (1/32) := Finset.sum_mul ..
      _ ≤ _ := by
        apply Finset.sum_le_sum
        intro c _
        rcases (a.occupied k c).eq_or_lt with zero | alive
        · rw [← zero,zero_mul,zero_mul]
        obtain ⟨z,delta,lo,pos,exact⟩ := a.wave k c alive
        apply mul_le_mul_of_nonneg_left _ alive.le
        unfold r
        rw [exact]
        nlinarith
  have scaled (c) :
      a.fee k c * (((F.question t k c 5 true).right.card : ℝ) -
                      (F.question t k c 5 true).left.card) = g * (a.weight k c * r c) := by
    rw [← mul_assoc]
    change _ = ((F.stage t k).gain * a.weight k c) * _
    rw [← a.rate]
    unfold r Scale.response
    have u := (P.read t k c 5 true).pos
    field_simp
  have computed : (F.stage t k).normalized (a.probe k) = - ∑ c, a.weight k c * r c := by
    rw [Stage.normalized, ContinuousLinearMap.smul_apply,smul_eq_mul,a.price]
    simp_rw [scaled]
    rw [← Finset.mul_sum]
    change g⁻¹ * _ = _
    rw [mul_neg,inv_mul_cancel_left₀ gp.ne']
  calc
    _ ≤ ‖(F.stage t k).normalized (a.probe k)‖ := by
        rw [computed,norm_neg,Real.norm_eq_abs]
        exact total.trans (le_abs_self _)
    _ ≤ ‖(F.stage t k).normalized‖ * ‖a.probe k‖ := ContinuousLinearMap.le_opNorm _ _
    _ ≤ _ := mul_le_of_le_one_right (norm_nonneg _) (a.bounded k)

/-- No field equation, continuum implication, or source estimate is used
to prove this obstruction to stationarity. -/
theorem nonstationary (a : Window P t) (positive : ∀ k, 0 < (F.stage t k).gain) :
    ¬ F.stationary t := by
  intro small
  have limit := small.eventually (gt_mem_nhds (div_pos a.positive (by norm_num : (0:ℝ) < 32)))
  obtain ⟨k,lo,hi⟩ := ((measured_lower P t a positive).and limit).exists
  have wide : 1 ≤ 1 + ‖(F.stage t k).lift‖ := by simp
  exact not_lt_of_ge (lo.trans (le_mul_of_one_le_left (norm_nonneg _) wide)) hi

/-- There is no input about the stationarity of an issued tape.
The wrong limiting field and nonzero work are checked separately. -/
theorem occurrence (e : Example P t) (w : F.Work) (x : F.Field)
    (tx : F.tends t x) (wrong : ¬ F.solves x)
    (a : Window P t) :
    (∀ h, VerificationContract (experiment h)) ∧
    (∀ h l, M1ClassAdmissible (verificationCatalogueSystem (experiment h)) l) ∧
    (route F s).Work ∧ (route F s).Admission ∧ (route F s).tends t x ∧
    ¬ (route F s).solves x ∧ ¬ (route F none).issued t ∧ (route F s).issued t ∧
    ¬ (route F s).stationary t ∧ ¬ (route F s).Limits ∧ ¬ (route F s).Conclusion ∧
    ∀ k, k ≠ 0 → ∃ c i sign, let q := F.question t k c i sign
                             ¬ q.bound ∧ (wired q s).returns ∧
                             ∀ l a b early p r,
                               q.last.card < (contrast q l a b early p r).natAbs := by
  have no : ¬ (route F none).issued t :=
    fun ok => Nat.one_ne_zero ((single_test P t e 1).mp (ok 1))
  have paid := same_work F s w
  have admitted := admission F s
  have issued := example_issued P t e
  have nonzero : ¬ (route F s).stationary t :=
    nonstationary P t a (w.positive t)
  have openEnd : ¬ (route F s).Conclusion := fun yes => nonzero (yes.2.1 t issued)
  exact ⟨accurate,m1,paid,admitted,tx,wrong,no,issued,nonzero,
    fun l => openEnd ((route F s).sameFamily l admitted paid),openEnd,repeated P t e⟩

end D0.Response
