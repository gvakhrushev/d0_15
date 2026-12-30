import Coupling

/-! Finite tolerance for the original four comparisons under arbitrary pairing. -/
set_option autoImplicit false
noncomputable section
open Relation Finset Filter Topology MeasureTheory
namespace D0Audit.Splitter.Board.Retention

open D0.Foundation.VerifiabilityNecessity
variable {H : Type} {D : Device Addr H} {t p ε : ℝ}
    {P : VerificationProtocol} {code : Bool → P.State} {s : H}

def Tested (x y : Dist) (f : Test) (b : Bool) (ε : ℝ) : Prop :=
  ∀ J : Table, Matches x y J → loss J f b ≤ ε

def Four (D : Device Addr H) (h g : H) (f : Test) (ε : ℝ) : Prop :=
  Tested (D.out h) (D.out h) f false ε ∧ Tested (D.out h) (D.out g) f true ε ∧
  Tested (D.out g) (D.out h) f true ε ∧ Tested (D.out g) (D.out g) f false ε

theorem four_robust (V : VerificationContract P) (diff : code false ≠ code true)
    (pass : Robust D P code ε) : ∃ h g f, Four D h g f ε := by
  obtain ⟨l,_,_⟩ := V.line_nontrivial.exists_pair_ne
  obtain ⟨c⟩ := V.catalogue_nonempty
  obtain ⟨w,r,ok⟩ := pass
  let f : Test := fun i j => P.compare l c (r i) (r j)
  have good (a b : Bool) :
      Tested (D.out (w a)) (D.out (w b)) f (decide (a ≠ b)) ε := by
    intro J marg
    have obs := ok l c a b J marg
    rw [V.correct] at obs
    cases a <;> cases b <;> simpa [diff,diff.symm,f] using obs
  exact ⟨w false,w true,f,good false false,good false true,good true false,good true true⟩

theorem half_or_overlap {h g : H} {f : Test} (pass : Four D h g f ε) :
    min (shared D h g) (1/2) ≤ ε := by
  let θ := min (shared D h g) (1/2)
  obtain ⟨w,hi,total⟩ := extract_part D h g
  have small : θ ≤ 1/2 := min_le_right _ _
  have p : ∀ i, 0 ≤ w i := fun i => (hi i).1
  obtain ⟨u,l⟩ := decompose h small total (D := D) (fun i => (hi i).2.1)
  obtain ⟨v,r⟩ := decompose g small total (D := D) (fun i => (hi i).2.2)
  have a := pass.1 _ (hide_marginals small p total l l)
  have b := pass.2.1 _ (hide_marginals small p total l r)
  have c := pass.2.2.1 _ (hide_marginals small p total r l)
  have d := pass.2.2.2 _ (hide_marginals small p total r r)
  change θ ≤ ε
  linarith only [a,b,c,d,hidden_cost small total l r f]

theorem overlap_event (A : Bench D t p) (init : D.amp s = start) (all : Singles A s)
    {a b : H} (hi : shared D a b ≤ ε) (small : ε < 2/3) (h : H) (E : Finset Addr) :
    |(∑ i ∈ E, D.out h i) - ∑ i ∈ E, ‖D.amp h i‖ ^ 2| ≤ ε := by
  obtain ⟨Ω,m,μ,prob,R,first,second,_⟩ := all 0
  letI : IsProbabilityMeasure μ := prob
  let B : BoardControl D t p := ⟨A,quiet A all⟩
  have u := R.reads first (B.regular init).1
  have v := R.reads second (B.regular init).2
  have lo := B.gap init u v a b
  have c := (B.gain_bounds init u v).1
  apply (B.event init u v h E).trans
  rcases le_total 0 (B.gain s) with pos | neg
  · rw [abs_of_nonneg pos] at lo
    exact lo.trans hi
  rw [abs_of_nonpos neg] at lo
  linarith

theorem robust_event (A : Bench D t p) (V : VerificationContract P)
    (diff : code false ≠ code true) (init : D.amp s = start) (all : Singles A s)
    (pass : Robust D P code ε) (small : ε < 1/2) (h : H) (E : Finset Addr) :
    |(∑ i ∈ E, D.out h i) - ∑ i ∈ E, ‖D.amp h i‖ ^ 2| ≤ ε := by
  obtain ⟨a,b,f,ok⟩ := four_robust V diff pass
  have hi : shared D a b ≤ ε :=
    (min_le_iff.mp (half_or_overlap ok)).resolve_right (not_le.mpr small)
  exact overlap_event A init all hi (by linarith) h E

theorem robust_depth (A : Bench D t p) (init : D.amp s = start) (all : Singles A s)
    {h g : H} {f : Test} {n : ℕ} (left : Cost.Budget D t p n h)
    (right : Cost.Budget D t p n g) (ok : Four D h g f ε) :
    min (Cost.lower p n) (1/2) ≤ ε := by
  obtain ⟨Ω,m,μ,prob,R,first,second,_⟩ := all 0
  letI : IsProbabilityMeasure μ := prob
  let B : BoardControl D t p := ⟨A,quiet A all⟩
  have u := R.reads first (B.regular init).1
  have v := R.reads second (B.regular init).2
  have lo := (Cost.floor A.ht A.hp A.root A.square left right).trans
    (B.no_better init u v h g)
  exact (min_le_min_right _ lo).trans (half_or_overlap ok)

theorem impossible_at_zero (A : Bench D t p) (V : VerificationContract P)
    (diff : code false ≠ code true) (init : D.amp s = start) (all : Singles A s)
    (only : FromBlank D t p) : ¬ Robust D P code 0 :=
  fun h => zero_threshold A V diff init all only (ordinary h)

end D0Audit.Splitter.Board.Retention
