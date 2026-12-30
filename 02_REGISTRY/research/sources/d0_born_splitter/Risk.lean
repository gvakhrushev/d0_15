import Depth

/-! Finite tolerance on the original four comparisons. No asymptotic
assumption about the decoder and no numerical calibration of a label. -/
set_option autoImplicit false
noncomputable section
open Finset MeasureTheory D0.Foundation.VerifiabilityNecessity
namespace D0Audit.Splitter.Board
variable {H Ω : Type} {D : Device Addr H} {t p ε : ℝ}
  {P : VerificationProtocol} {code : Bool → P.State}

def riskSum (D : Device Addr H) (f : Test) (h g : H) :=
  error D f h h false + error D f h g true + error D f g h true + error D f g g false

theorem four_errors (D : Device Addr H) (f : Test) (h g : H) :
    2*(1 - (1 - shared D h g)^2) ≤ riskSum D f h g := by
  let u (i : Addr) := D.out h i + D.out g i
  let v (i : Addr) := |D.out h i - D.out g i|
  have tot : ∑ i, u i = 2 := by simp [u,sum_add_distrib,D.one]; norm_num
  have dist : ∑ i, v i = 2*(1-shared D h g) := by
    unfold shared v
    rw [mass_formula _ _ (D.one h) (D.one g)]
    ring
  have bound : ∑ i, ∑ j, (u i*u j - v i*v j) ≤ 2 * riskSum D f h g := by
    unfold riskSum error
    simp_rw [mul_sum]
    simp only [← sum_add_distrib]
    rw [mul_sum]
    refine sum_le_sum fun i _ => ?_
    rw [mul_sum]
    refine sum_le_sum fun j _ => ?_
    dsimp [u,v]
    rw [← abs_mul]
    have a := le_abs_self ((D.out h i-D.out g i)*(D.out h j-D.out g j))
    have b := neg_le_abs ((D.out h i-D.out g i)*(D.out h j-D.out g j))
    cases f i j <;> simp only [Bool.false_eq_true,Bool.true_eq_false,↓reduceIte] <;> linarith
  simp_rw [sum_sub_distrib, ← mul_sum] at bound
  rw [← sum_mul, ← sum_mul, tot, dist] at bound
  linarith

theorem four_cases (V : VerificationContract P) (diff : code false ≠ code true)
    (pass : Carries D P code ε) :
    ∃ h g, 1-2*ε ≤ (1-shared D h g)^2 := by
  obtain ⟨l,_,_⟩ := V.line_nontrivial.exists_pair_ne
  obtain ⟨c⟩ := V.catalogue_nonempty
  obtain ⟨w,r,ok⟩ := pass
  let f : Test := fun i j => P.compare l c (r i) (r j)
  have good (a b : Bool) : error D f (w a) (w b) (decide (a ≠ b)) ≤ ε := by
    have obs := ok l c a b
    rw [V.correct] at obs
    cases a <;> cases b <;> simpa [diff,diff.symm,f] using obs
  refine ⟨w false,w true,?_⟩
  have bound := four_errors D f (w false) (w true)
  unfold riskSum at bound
  have a := good false false
  have b := good false true
  have d := good true false
  have e := good true true
  norm_num at a b d e
  linarith

namespace BoardControl
variable (B : BoardControl D t p) {s : H}

theorem contrast (initial : D.amp s = start) (atStart : D.Reads s)
    (mid : D.Reads (B.mixed s)) (V : VerificationContract P) (diff : code false ≠ code true)
    (pass : Carries D P code ε) : 1-2*ε ≤ (B.gain s)^2 := by
  obtain ⟨h,g,lo⟩ := four_cases V diff pass
  have a : 0 ≤ 1 - shared D h g := by
    have upper := sum_le_sum (s := (univ : Finset Addr))
      (fun i _ => min_le_left (D.out h i) (D.out g i))
    exact sub_nonneg.mpr (upper.trans_eq (D.one h))
  have b := B.gap initial atStart mid h g
  have c := pow_le_pow_left₀ a (show 1 - shared D h g ≤ |B.gain s| by linarith) 2
  rw [sq_abs] at c
  exact lo.trans c

theorem event (initial : D.amp s = start) (atStart : D.Reads s)
    (mid : D.Reads (B.mixed s)) (h : H) (E : Finset Addr) :
    |(∑ i ∈ E, D.out h i) - ∑ i ∈ E, ‖D.amp h i‖ ^ 2| ≤ 1-B.gain s := by
  have pos (i : Addr) : 0 ≤ B.offset s i := by
    unfold offset
    split
    · exact B.first_floor initial atStart mid
    exact (D.prob _ _).1
  have bounds : ∑ i ∈ E, B.offset s i ≤ 1 - B.gain s :=
    (sum_le_sum_of_subset_of_nonneg (subset_univ E)
      (fun i _ _ => pos i)).trans_eq (B.offset_sum s)
  have mass : ∑ i ∈ E, sq (D.amp h i) ≤ 1 :=
    (sum_le_sum_of_subset_of_nonneg (subset_univ E)
      (fun i _ _ => sq_nonnegative (D.amp h i))).trans_eq (D.unit h)
  have formula (i : Addr) : D.out h i = B.offset s i + B.gain s*sq (D.amp h i) :=
    B.affine initial atStart mid h i
  have c := sub_nonneg.mpr (B.gain_bounds initial atStart mid).2
  have lo := mul_nonneg c (sum_nonneg (s := E) (fun i _ => sq_nonnegative (D.amp h i)))
  have hi := mul_le_mul_of_nonneg_left mass c
  change |(∑ i ∈ E, D.out h i) - ∑ i ∈ E, sq (D.amp h i)| ≤ _
  simp_rw [formula]
  rw [sum_add_distrib,← mul_sum]
  have positive := sum_nonneg (s := E) (fun i _ => pos i)
  rw [abs_le]
  constructor <;> linarith

end BoardControl

variable [MeasurableSpace Ω] {μ : Measure Ω} [IsProbabilityMeasure μ] {s : H}

/-- Bounds every event on every execution from one finite tolerance.
The threshold excludes the negative-gain branch. -/
theorem Bench.stability (A : Bench D t p) (V : VerificationContract P)
    (diff : code false ≠ code true) (R : D.Protocol μ) (initial : D.amp s = start)
    (firstRead : R.Finishes s) (secondRead : R.Finishes (A.mixed s))
    (silent : ¬ A.Channel) (pass : Carries D P code ε) (small : ε < 4/9)
    (h : H) (E : Finset Addr) :
    |(∑ i ∈ E, D.out h i) - ∑ i ∈ E, ‖D.amp h i‖ ^ 2| ≤ 1 - Real.sqrt (1-2*ε) := by
  have quiet : A.Quiet := by by_contra bad; exact silent (A.channel_iff.mpr bad)
  let B : BoardControl D t p := ⟨A,quiet⟩
  have u := R.reads firstRead (B.regular initial).1
  have v := R.reads secondRead (B.regular initial).2
  have bound := B.contrast initial u v V diff pass
  have lower := (B.gain_bounds initial u v).1
  have pos : 0 ≤ B.gain s := by
    by_contra! neg
    nlinarith [mul_nonpos_of_nonneg_of_nonpos (sub_nonneg.mpr lower) neg.le]
  exact (B.event initial u v h E).trans
    (sub_le_sub_left (Real.sqrt_le_iff.mpr ⟨pos,bound⟩) 1)

/-- Strengthen the two-error bound for a common test on all four cases. -/
theorem Cost.risk_floor (A : Bench D t p) (R : D.Protocol μ)
    (initial : D.amp s = start) (firstRead : R.Finishes s)
    (secondRead : R.Finishes (A.mixed s)) (silent : ¬ A.Channel)
    {h g : H} {m : ℕ} (left : Cost.Budget D t p m h) (right : Cost.Budget D t p m g)
    (f : Test) :
    2*(1 - (1 - Cost.lower p m)^2) ≤ riskSum D f h g := by
  have quiet : A.Quiet := by by_contra bad; exact silent (A.channel_iff.mpr bad)
  let B : BoardControl D t p := ⟨A,quiet⟩
  have u := R.reads firstRead (B.regular initial).1
  have v := R.reads secondRead (B.regular initial).2
  have lo := (Cost.floor A.ht A.hp A.root A.square left right).trans
    (B.no_better initial u v h g)
  have hi : shared D h g ≤ 1 :=
    (sum_le_sum (s := (univ : Finset Addr)) (fun i _ =>
      min_le_left (D.out h i) (D.out g i))).trans_eq (D.one h)
  have b := pow_le_pow_left₀ (sub_nonneg.mpr hi) (sub_le_sub_left lo 1) 2
  linarith [four_errors D f h g]

end D0Audit.Splitter.Board
