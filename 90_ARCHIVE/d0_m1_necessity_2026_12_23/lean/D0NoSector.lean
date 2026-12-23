import D0M1Detector

/-!
The change from "every family" to "some faithful sector inside every
instrument" does not follow from verifiability either. Keep the old
positive cost comparator, the whole receipt and one accessible probe.
-/
namespace D0.M1Test
open D0.GRFinish Filter Topology

noncomputable section

/-- A single compulsory task per signed call. Read the presented pair,
then read the previously occupied pair 11 by the very same instrument.
Both calls are charged, even when the delivery is refused. -/
def twoCharges (x : Pair) (n : ℕ) (u : Inputs n) (h : History) : ℝ :=
  let r := panel extra x n u
  let z := panel extra (true,true) n u
  meter.action h (r :: h) + meter.action (r :: h) (z :: r :: h)

theorem both_read (x : Pair) (n : ℕ) (u : Inputs n) (h : History) :
    twoCharges x n u h = charge extra x n u + charge extra (true,true) n u := by
  unfold twoCharges charge
  rw [read_price _ _ h, read_price _ _ (panel extra x n u :: h)]

def totalPaid (x : Pair) (n : ℕ) : Bank n →L[ℝ] ℝ :=
  measured extra x n + measured extra (true,true) n

theorem both_paid (x : Pair) (n : ℕ) (v : Bank n) (h : History) :
    totalPaid x n v =
      ∑ c : Fin (n+1), ∑ i : Fin 74,
        (twoCharges x n (c,i,true) h - twoCharges x n (c,i,false) h) * v c i := by
  have eq (y : Pair) : measured extra y n v =
      ∑ c : Fin (n+1), ∑ i : Fin 74,
        (charge extra y n (c,i,true) - charge extra y n (c,i,false)) * v c i :=
    same_observable extra y n v
  simp only [totalPaid,ContinuousLinearMap.add_apply,eq,both_read,← Finset.sum_add_distrib]
  refine Finset.sum_congr rfl fun c _ => Finset.sum_congr rfl fun i _ => ?_
  ring

def focus (n : ℕ) : Bank n := fun _ i => if i = 0 then 1 else 0

theorem focus_bound (n : ℕ) : ‖focus n‖ ≤ 1 := by
  apply (pi_norm_le_iff_of_nonneg (by norm_num : (0:ℝ) ≤ 1)).mpr
  intro c
  apply (pi_norm_le_iff_of_nonneg (by norm_num : (0:ℝ) ≤ 1)).mpr
  intro i
  by_cases e : i = 0 <;> simp [focus,e]

theorem uncompensated (x : Pair) (n : ℕ) :
    totalPaid x n (focus n) = gain n * (1 + (x.1.toNat : ℝ)) := by
  have p : project n (focus n) 0 = 1 := by
    rw [project_eval]
    have e : col 0 = 0 := rfl
    simp only [e,focus,↓reduceIte,Finset.sum_const,Finset.card_univ,Fintype.card_fin,
      nsmul_eq_mul,Nat.cast_add,Nat.cast_one,mul_one]
    exact inv_mul_cancel₀ (gain_pos n).ne'
  have amount_x (z : Pair) : amount extra z = (z.1.toNat : ℝ) := by
    rcases z with ⟨f,b⟩
    cases b <;> cases f <;> norm_num [amount,contrast,ticks,flag,extra]
  simp only [totalPaid,ContinuousLinearMap.add_apply,measured,ContinuousLinearMap.smul_apply,
    ContinuousLinearMap.comp_apply,component_apply,p,amount_x,smul_eq_mul]
  norm_num
  ring

/-- Only one actual experiment must remain available in the claimed sector.
The index, inputs, chart and material equations can all vary. The displayed
gain and probe size are allowed bounded changes of units on each tape. -/
def preservesCall (F : Family) : Prop :=
  ∀ t, F.issued t → ∃ A B : ℝ, 0 < A ∧ 0 < B ∧
    ∀ᶠ k in atTop, ∃ (x : Pair) (n : ℕ) (v : (F.stage t k).V),
      ‖v‖ ≤ A ∧ (F.stage t k).gain ≤ B * gain n ∧
      (F.stage t k).paid v = totalPaid x n (focus n)

def doubleStage (x : Pair) (n : ℕ) : Stage :=
  { station extra x n with paid := totalPaid x n, gain := 2 * gain n }

def twoCall : Family := { family extra with stage := doubleStage }

theorem realized :
    preservesCall twoCall ∧ twoCall.Admission ∧ twoCall.Limits ∧
    twoCall.issued (true,true) ∧ twoCall.issued (false,false) ∧
    (∀ t n, 0 < (twoCall.stage t n).gain) := by
  have a := (admission_iff extra).mpr rfl
  have l := (limits_iff extra).mpr rfl
  refine ⟨?_,⟨a.required,a.allowed⟩,⟨l.inhabited,l.offShell,l.count,l.forward,l.backward⟩,?_,?_,?_⟩
  · intro t _
    refine ⟨1,2,by norm_num,by norm_num,Eventually.of_forall fun k => ?_⟩
    exact ⟨t,k,focus k,focus_bound k,le_rfl,rfl⟩
  · change deliver extra (true,true) = true
    decide
  · change deliver extra (false,false) = true
    decide
  · intro t n
    exact mul_pos (by norm_num : (0:ℝ) < 2) (gain_pos n)

theorem both_checked (x : Pair) :
    (twoCall.issued x ↔ deliver extra x = true ∧ deliver extra (true,true) = true) ∧
    (twoCall.tests x Reading.possible ↔
      (family extra).tests x Reading.possible ∧ (family extra).tests (true,true) Reading.possible) ∧
    ∀ n v h, (twoCall.stage x n).paid v =
      ∑ c : Fin (n+1), ∑ i : Fin 74,
        (twoCharges x n (c,i,true) h - twoCharges x n (c,i,false) h) * v c i := by
  have e : deliver extra (true,true) = true := by decide
  exact ⟨(and_iff_left e).symm,(and_iff_left (required extra _ e)).symm, both_paid x⟩

theorem detected_everywhere (F : Family) (access : preservesCall F)
    (t : F.Tape) (issued : F.issued t) (positive : ∀ k, 0 < (F.stage t k).gain) :
    ¬ F.stationary t := by
  obtain ⟨A,B,a,b,obs⟩ := access t issued
  intro stat
  have small : Tendsto (fun k => ‖(F.stage t k).normalized‖) atTop (𝓝 0) := by
    refine squeeze_zero (fun _ => norm_nonneg _) (fun k => ?_) stat
    exact le_mul_of_one_le_left (norm_nonneg _) (by simp)
  obtain ⟨k,⟨x,n,v,hv,hg,hp⟩,low⟩ :=
    (obs.and (small.eventually (gt_mem_nhds (one_div_pos.mpr (mul_pos a b))))).exists
  let z := F.stage t k
  have exactPay : gain n ≤ z.paid v := by
    rw [hp,uncompensated]
    exact le_mul_of_one_le_right (gain_pos _).le (by simp)
  have inv : z.paid v = z.gain * z.normalized v := by
    simp [Stage.normalized,(positive k).ne',z]
  have upper : z.paid v ≤ B * gain n * (‖z.normalized‖ * A) := by
    rw [inv]
    apply le_trans (mul_le_mul_of_nonneg_left
      (le_trans (le_abs_self _) ((z.normalized.le_opNorm v).trans
        (mul_le_mul_of_nonneg_left hv (norm_nonneg _)))) (positive k).le)
    exact mul_le_mul_of_nonneg_right hg (by positivity)
  have lt : ‖z.normalized‖ * (A * B) < 1 := (lt_div_iff₀ (mul_pos a b)).mp low
  have impossible : B * gain n * (‖z.normalized‖ * A) < gain n := by
    convert mul_lt_mul_of_pos_left lt (gain_pos n) using 1 <;> ring
  exact (not_lt_of_ge (exactPay.trans upper)) impossible

theorem no_sector (F : Family) (access : preservesCall F) :
    ¬ F.Conclusion ∧ ¬ (F.Limits ∧ F.Admission ∧ F.Work) := by
  have no : ¬ F.Conclusion := by
    intro c
    obtain ⟨t,_,issue,_⟩ := c.2.2.2.1
    exact detected_everywhere F access t issue (c.1 t) (c.2.1 t issue)
  exact ⟨no,fun ⟨l,a,w⟩ => no (F.sameFamily l a w)⟩

theorem no_internal_sector :
    (∃ F, preservesCall F ∧ F.Admission ∧ F.Limits ∧ ∃ t, F.issued t) ∧
    ¬ ∃ F, preservesCall F ∧ F.Limits ∧ F.Admission ∧ F.Work := by
  exact ⟨⟨twoCall,realized.1,realized.2.1,realized.2.2.1,_,realized.2.2.2.1⟩,
    fun ⟨F,a,w⟩ => (no_sector F a).2 w⟩

end
end D0.M1Test
