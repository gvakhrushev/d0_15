import TailOne

/-!
Two advances of the running maximum within a fixed distance
are separated by a positive gap. Use only the integrality of the
actual payment and the three prescribed zones.
-/
noncomputable section
namespace D0.Origin.Path
open D0.ScenePrice D0.Stationary D0.Far D0.Bias D0.JointTest D0.Origin.Competition
open D0.Foundation.VerifiabilityNecessity D0.Foundation.EndogenousActionQuantum
open D0.Meter D0.Shared Filter Serial
open scoped Classical Topology

variable {p r k : ℝ} {i j n l d t M N c : ℕ} {s u : Zone}
  {y : ℕ → Vertex} {f : ℕ → ℕ} {F : ∀ d, D0.Bias.Stream d ℕ}
  {P : VerificationProtocol} {R : Type} {emit : R → List Bool} {work : Expenses ℕ}

def nextInteger (x : ℝ) := (⌊x⌋ : ℝ)+1-x

theorem nextInteger_pos (x : ℝ) : 0 < nextInteger x :=
  sub_pos.mpr (Int.lt_floor_add_one x)

theorem positive_gap {x : ℝ} (m : ℕ) (high : x < m) :
    nextInteger x ≤ (m:ℝ)-x := by
  have l : (⌊x⌋:ℝ) < (m:ℝ) := (Int.floor_le _).trans_lt high
  have a : ⌊x⌋ < (m:ℤ) := by exact_mod_cast l
  have b : ⌊x⌋+1 ≤ (m:ℤ) := by omega
  unfold nextInteger
  have less : (⌊x⌋:ℝ) + 1 ≤ (m:ℝ) := by exact_mod_cast b
  linarith

def separatesAdvances (p r k : ℝ) (d : ℕ) (ε : ℝ) :=
  0 < ε ∧ ∀ s u : Zone, ∀ l ≤ d, ∀ m : ℕ, baseline p r k s u l < m →
    ε ≤ (m:ℝ) - baseline p r k s u l

theorem fixed_spacing (p r k : ℝ) (d : ℕ) :
    ∃ ε, separatesAdvances p r k d ε := by
  let gap (x : Zone × Zone × Fin (d+1)) :=
    nextInteger (baseline p r k x.1 x.2.1 x.2.2)
  have nonempty : (Finset.univ : Finset (Zone × Zone × Fin (d+1))).Nonempty :=
    ⟨(.a,.a,0),Finset.mem_univ _⟩
  obtain ⟨a,_,lo⟩ := Finset.exists_min_image Finset.univ gap nonempty
  refine ⟨gap a,nextInteger_pos _,?_⟩
  intro s u l le m more
  exact (lo (s,u,⟨l,by omega⟩) (Finset.mem_univ _)).trans (positive_gap _ more)

theorem one_advance (fund : Funded y f) {ε : ℝ} (gap : separatesAdvances p r k d ε)
    (le : i ≤ j) (span : j ≤ i+d) (high : height p r k y f i < height p r k y f j) :
    ε ≤ height p r k y f j - height p r k y f i := by
  obtain ⟨l,rfl⟩ := Nat.exists_eq_add_of_le le
  have id : height p r k y f (i+l) - height p r k y f i =
      ((f (i+l)-f i:ℕ):ℝ) - baseline p r k (y i).1 (y (i+l)).1 l := by
    rw [Nat.cast_sub (funded_mono fund (Nat.le_add_right i l))]
    unfold height baseline
    linarith [score_delta (p:=p) (r:=r) (k:=k) (y:=y) i l]
  rw [id]
  exact gap.2 _ _ _ (by omega) _ (by linarith)

#print axioms D0.Origin.Path.nextInteger_pos
#print axioms D0.Origin.Path.positive_gap
#print axioms D0.Origin.Path.fixed_spacing
#print axioms D0.Origin.Path.one_advance
end D0.Origin.Path
