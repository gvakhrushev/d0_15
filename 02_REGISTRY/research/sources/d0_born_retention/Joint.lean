import Criterion

/-! Changing the pairing of the two trials. Use exactly the same public reader on every pairing. -/
set_option autoImplicit false
noncomputable section
open Relation Finset Filter Topology MeasureTheory
namespace D0Audit.Splitter.Board.Retention

open D0.Foundation.VerifiabilityNecessity

abbrev Dist := Addr → ℝ
abbrev Table := Addr → Addr → ℝ

structure Matches (u v : Dist) (J : Table) : Prop where
  positive : ∀ i j, 0 ≤ J i j
  left : ∀ i, ∑ j, J i j = u i
  right : ∀ j, ∑ i, J i j = v j

def loss (J : Table) (f : Test) (b : Bool) :=
  ∑ i, ∑ j, if f i j = b then 0 else J i j

def prodLaw (u v : Dist) : Table := fun i j => u i * v j

variable {H : Type} {D : Device Addr H} {u v : Dist} {J : Table}
    {P : VerificationProtocol} {code : Bool → P.State} {ε : ℝ}

theorem independent (D : Device Addr H) (h g : H) :
    Matches (D.out h) (D.out g) (prodLaw (D.out h) (D.out g)) := by
  constructor
  · exact fun i j => mul_nonneg (D.prob h i).1 (D.prob g j).1
  · intro i
    unfold prodLaw
    rw [← mul_sum,D.one,mul_one]
  intro j
  unfold prodLaw
  rw [← sum_mul,D.one,one_mul]

theorem independent_loss (D : Device Addr H) (h g : H) (f : Test) (b : Bool) :
    loss (prodLaw (D.out h) (D.out g)) f b = error D f h g b := by
  unfold loss error prodLaw
  apply sum_congr rfl
  intro i _
  rw [mul_sum]
  apply sum_congr rfl
  intro j _
  split <;> simp

theorem loss_nonnegative (ok : Matches u v J) (f : Test) (b : Bool) : 0 ≤ loss J f b := by
  refine sum_nonneg fun i _ => sum_nonneg fun j _ => ?_
  split
  · exact le_rfl
  exact ok.positive _ _

/-- Any error mass in row i is at most both the row mass and the total
second-label mass of the errors in that row. There are four rows. -/
theorem change_pairing {h g : H} (ok : Matches (D.out h) (D.out g) J)
    (f : Test) (b : Bool) : loss J f b ^ 2 ≤ 4 * error D f h g b := by
  let r (i : Addr) := ∑ j, if f i j = b then 0 else J i j
  have row (i : Addr) :
      r i ^ 2 ≤ D.out h i * ∑ j, if f i j = b then 0 else D.out g j := by
    have p : 0 ≤ r i := by
      refine sum_nonneg fun j _ => ?_
      split
      · exact le_rfl
      exact ok.positive _ _
    have l : r i ≤ D.out h i := by
      rw [← ok.left]
      apply sum_le_sum
      intro j _
      split
      · exact ok.positive _ _
      exact le_rfl
    have right : r i ≤ ∑ j, if f i j = b then 0 else D.out g j := by
      apply sum_le_sum
      intro j _
      split
      · exact le_rfl
      rw [← ok.right]
      exact single_le_sum (f := fun a => J a j) (fun _ _ => ok.positive _ _) (mem_univ i)
    rw [pow_two]
    exact mul_le_mul l right p (D.prob h i).1
  have small : ∑ i, r i ^ 2 ≤ error D f h g b := sum_le_sum fun i _ => row i
  apply le_trans _ (mul_le_mul_of_nonneg_left small (by norm_num : (0:ℝ) ≤ 4))
  change (∑ i, r i)^2 ≤ _
  rw [Fin.sum_univ_four,Fin.sum_univ_four]
  linarith [sq_nonneg (r 0 - r 1),sq_nonneg (r 0 - r 2),sq_nonneg (r 0 - r 3),
    sq_nonneg (r 1 - r 2),sq_nonneg (r 1 - r 3),sq_nonneg (r 2 - r 3)]

def Robust (D : Device Addr H) (P : VerificationProtocol) (code : Bool → P.State) (ε : ℝ) :=
  ∃ write : Bool → H, ∃ read : Addr → P.Record, ∀ l c (a b : Bool) (J : Table),
    Matches (D.out (write a)) (D.out (write b)) J →
    loss J (fun i j => P.compare l c (read i) (read j))
      (P.compare l c (P.record (code a)) (P.record (code b))) ≤ ε

def AnyPairing (D : Device Addr H) (P : VerificationProtocol) (code : Bool → P.State) :=
  ∀ ε : ℝ, 0 < ε → Robust D P code ε

theorem ordinary (ok : Robust D P code ε) : Carries D P code ε := by
  obtain ⟨w,r,all⟩ := ok
  refine ⟨w,r,fun l c a b => ?_⟩
  rw [← independent_loss]
  exact all l c a b _ (independent _ _ _)

theorem unchanged_reader (pos : 0 ≤ ε) (ok : Carries D P code (ε^2/4)) :
    Robust D P code ε := by
  obtain ⟨w,r,all⟩ := ok
  refine ⟨w,r,fun l c a b J marg => ?_⟩
  have bnd := change_pairing marg (fun i j => P.compare l c (r i) (r j))
    (P.compare l c (P.record (code a)) (P.record (code b)))
  nlinarith [all l c a b]

theorem any_iff_keep : AnyPairing D P code ↔ CanKeep D P code :=
  ⟨fun all ε pos => ordinary (all ε pos),fun all ε pos =>
    unchanged_reader pos.le (all _ (by positivity))⟩

theorem any_zero : Robust D P code 0 ↔ Carries D P code 0 := by
  refine ⟨ordinary,fun ok => unchanged_reader le_rfl ?_⟩
  simpa using ok

theorem pairs_and_pairing {t p : ℝ} (A : Bench D t p) (V : VerificationContract P)
    (diff : code false ≠ code true) {s : H} (init : D.amp s = start) :
    (∀ h i, D.out h i = ‖D.amp h i‖ ^ 2) ↔ Pairs A s ∧ AnyPairing D P code := by
  rw [any_iff_keep,square_iff_pairs A V diff init]

end D0Audit.Splitter.Board.Retention
