import Bound

/-! One presentation for the test of an untouched label. One further equivalence for a fixed known reference. -/
set_option autoImplicit false
noncomputable section
open Relation Finset Filter Topology MeasureTheory
namespace D0Audit.Splitter.Board.Retention

open D0.Foundation.VerifiabilityNecessity
variable {H : Type} {D : Device Addr H} {t p ε : ℝ} {s : H}
    {P : VerificationProtocol} {code : Bool → P.State}

/-- Equal prior on the two preparations. The probabilities of guessing
the first one are x on a hit and y on a miss. -/
def win (p q x y : ℝ) := (p*x + (1-p)*y + q*(1-x) + (1-q)*(1-y))/2

theorem best_guess (p q : ℝ) :
    IsGreatest {z | ∃ x ∈ Set.Icc (0:ℝ) 1, ∃ y ∈ Set.Icc (0:ℝ) 1, z = win p q x y}
      (1/2 + |p-q|/2) := by
  constructor
  · rcases le_total q p with a | a
    · exact ⟨1,⟨zero_le_one,le_rfl⟩,0,⟨le_rfl,zero_le_one⟩,by
        rw [abs_of_nonneg (sub_nonneg.mpr a),win]; ring⟩
    exact ⟨0,⟨le_rfl,zero_le_one⟩,1,⟨zero_le_one,le_rfl⟩,by
      rw [abs_of_nonpos (sub_nonpos.mpr a),win]; ring⟩
  rintro _ ⟨x,⟨x0,x1⟩,y,⟨y0,y1⟩,rfl⟩
  have u : |x-y| ≤ 1 := abs_le.mpr ⟨by linarith,by linarith⟩
  have m := mul_le_of_le_one_right (abs_nonneg (p-q)) u
  rw [← abs_mul] at m
  unfold win
  linarith [(le_abs_self _).trans m]

def Advantage (p q : ℝ) :=
  ∃ x ∈ Set.Icc (0:ℝ) 1, ∃ y ∈ Set.Icc (0:ℝ) 1, 1/2 < win p q x y

theorem advantage_iff (p q : ℝ) : Advantage p q ↔ p ≠ q := by
  constructor
  · rintro ⟨x,a,y,b,c⟩ rfl
    have e := (best_guess p p).2 (show win p p x y ∈ {z | ∃ x ∈ Set.Icc (0:ℝ) 1,
      ∃ y ∈ Set.Icc (0:ℝ) 1, z = win p p x y} from ⟨x,a,y,b,rfl⟩)
    rw [sub_self,abs_zero,zero_div,add_zero] at e
    exact c.not_ge e
  intro ne
  obtain ⟨x,a,y,b,e⟩ := (best_guess p q).1
  exact ⟨x,a,y,b,by rw [← e]; linarith [abs_pos.mpr (sub_ne_zero.mpr ne)]⟩

theorem one_trial (A : Bench D t p) : A.Channel ↔
    ∃ h i j b k, high i ≠ high j ∧ needed i j b ∧ k ≠ i ∧ k ≠ j ∧
      Advantage (D.out h k) (D.out (A.block h i j b) k) := by
  rw [A.channel_iff]
  constructor
  · intro no
    unfold Bench.Quiet at no
    push Not at no
    obtain ⟨h,i,j,edge,b,use,k,ki,kj,ne⟩ := no
    exact ⟨h,i,j,b,k,edge,use,ki,kj,(advantage_iff _ _).mpr ne.symm⟩
  rintro ⟨h,i,j,b,k,edge,use,ki,kj,win⟩ q
  exact (advantage_iff _ _).mp win (q h i j edge b use k ki kj).symm

/-- The sum of the two conditional errors of one observation.
The writer is free to choose two preparations before the secret is drawn. -/
def SingleBit (D : Device Addr H) :=
  ∀ δ : ℝ, 0 < δ → ∃ h g read, miss D read h false + miss D read g true ≤ δ

theorem detect (D : Device Addr H) (h g : H) :
    IsLeast {z | ∃ r, z = miss D r h false + miss D r g true} (shared D h g) := by
  constructor
  · refine ⟨fun i => decide (D.out h i < D.out g i),?_⟩
    unfold shared miss
    rw [← sum_add_distrib]
    apply sum_congr rfl
    intro i _
    by_cases a : D.out h i < D.out g i
    · simp [a,min_eq_left a.le]
    simp [a,min_eq_right (le_of_not_gt a)]
  rintro _ ⟨r,rfl⟩
  unfold shared miss
  rw [← sum_add_distrib]
  refine sum_le_sum fun i _ => ?_
  cases r i <;> simp

theorem miss_nonneg (D : Device Addr H) (r : Addr → Bool) (u : H) (a : Bool) :
    0 ≤ miss D r u a := by
  refine sum_nonneg fun i _ => ?_
  split
  · exact le_rfl
  exact (D.prob _ _).1

theorem single_bit_iff (V : VerificationContract P) (diff : code false ≠ code true) :
    SingleBit D ↔ CanKeep D P code := by
  constructor
  · intro all ε pos
    obtain ⟨h,g,r,b⟩ := all _ (half_pos pos)
    apply implement (write := fun x => if x then g else h) (read := r) _ P code
    intro x
    cases x <;> simp only [Bool.false_eq_true,↓reduceIte] <;>
      linarith [miss_nonneg D r h false,miss_nonneg D r g true]
  intro all δ pos
  obtain ⟨f,h,g,l,r⟩ := two_cases V diff (all _ (half_pos pos))
  obtain ⟨test,eq⟩ := (detect D h g).1
  exact ⟨h,g,test,by rw [← eq]; linarith [overlap D f h h g]⟩

theorem pairs_and_bit (A : Bench D t p) (V : VerificationContract P)
    (diff : code false ≠ code true) (init : D.amp s = start) :
    (∀ h i, D.out h i = ‖D.amp h i‖ ^ 2) ↔ Pairs A s ∧ SingleBit D := by
  rw [single_bit_iff V diff,square_iff_pairs A V diff init]

end D0Audit.Splitter.Board.Retention
