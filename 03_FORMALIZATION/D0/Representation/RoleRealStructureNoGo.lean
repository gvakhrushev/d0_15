import D0.Claims.Q8DedekindMinimality
import Mathlib.Tactic

/-!
# Which right translations can be left convolutions?

The table is ordered 1, −1, i, −i, j, −j, k, −k. The common scalar
convolutions have five independent coefficients. On the regular carrier
with any nontrivial multiplicity space, a surjection sending R_i into
the left algebra cannot also take R_i to R_i or R_i⁻¹. This tests a
specific interpretation of preserving the axis. It makes no assumption
that every physical pairing must preserve that axis.
-/

namespace D0.Representation.RoleRealStructureNoGo

open D0.Claims
abbrev Site := Fin 8

def orbit : Site → Fin 5 := ![0, 1, 2, 2, 3, 3, 4, 4]
def rep : Fin 5 → Site := ![0, 1, 2, 4, 6]

private theorem orbit_product : ∀ x y, orbit (Q8.mul x y) = orbit (Q8.mul y x) := by
  decide

variable {K : Type} [Field K]

/-- The coefficient at x in the left convolution of a point mass at y
is c(x y⁻¹). For right convolution it is c(y⁻¹ x). -/
def sharedCoefficients (K : Type) [Field K] : Submodule K (Site → K) where
  carrier := {c | ∀ x y, c (Q8.mul x (Q8.inv y)) = c (Q8.mul (Q8.inv y) x)}
  add_mem' ha hb x y := by simp only [Pi.add_apply, ha x y, hb x y]
  zero_mem' _ _ := rfl
  smul_mem' r _ h x y := by simp only [Pi.smul_apply, h x y]

omit [Field K] in
theorem common_forces_equal (c d : Site → K)
    (h : ∀ x y, c (Q8.mul x (Q8.inv y)) = d (Q8.mul (Q8.inv y) x)) : c = d := by
  have e : ∀ x, Q8.mul x (Q8.inv 0) = x ∧ Q8.mul (Q8.inv 0) x = x := by decide
  funext x
  simpa only [(e x).1, (e x).2] using h x 0

private theorem constant_on_orbit (c : sharedCoefficients K) (x : Site) :
    c.val (rep (orbit x)) = c.val x := by
  have h : ∀ i j, c.val (Q8.mul i (Q8.inv j)) = c.val (Q8.mul (Q8.inv j) i) := c.property
  fin_cases x
  · rfl
  · rfl
  · rfl
  · exact h 4 7
  · rfl
  · exact h 6 3
  · rfl
  · exact h 2 5

def centreEquiv (K : Type) [Field K] : sharedCoefficients K ≃ₗ[K] (Fin 5 → K) where
  toFun c i := c.val (rep i)
  invFun a := ⟨a ∘ orbit, fun x y => congrArg a (orbit_product x (Q8.inv y))⟩
  left_inv c := Subtype.ext (funext (constant_on_orbit c))
  right_inv a := by funext i; fin_cases i <;> rfl
  map_add' _ _ := rfl
  map_smul' _ _ := rfl

theorem residual_is_centre_gap (K : Type) [Field K] :
    Module.finrank K (sharedCoefficients K) = 5 := by
  simpa using (centreEquiv K).finrank_eq

def rightB_central : Prop := ∀ g, Q8.mul 2 g = Q8.mul g 2

theorem rightB_not_central : ¬ rightB_central := fun h => by
  have ne : Q8.mul 2 4 ≠ Q8.mul 4 2 := by decide
  exact ne (h 4)

variable {V : Type} [AddCommMonoid V] [Nontrivial V]

def right (g : Site) (v : Site → V) (x : Site) := v (Q8.mul x g)

/-- Allow arbitrary block coefficients. This includes the two-dimensional
complex multiplicity space and the scalar left regular algebra. -/
def leftSum (L : Site → V → V) (v : Site → V) (x : Site) :=
  ∑ g, L g (v (Q8.mul (Q8.inv g) x))

omit [Nontrivial V] in
private theorem commute_j (L : Site → V → V) (v : Site → V) :
    leftSum L (right 4 v) = right 4 (leftSum L v) := by
  have h : ∀ g x, Q8.mul (Q8.mul g x) 4 = Q8.mul g (Q8.mul x 4) := by decide
  funext x
  simp only [leftSum, right, h]

/-- No linearity assumption on J is needed. In particular, replacing an
invertible linear J by an antiunitary J cannot remove this obstruction. -/
theorem role_real_structure_nogo (J : (Site → V) → (Site → V)) (onto : Function.Surjective J)
    (L : Site → V → V) (swap : ∀ v, J (right 2 v) = leftSum L (J v))
    (g : Site) (axis : g = 2 ∨ g = Q8.inv 2)
    (keep : ∀ v, J (right 2 v) = right g (J v)) : False := by
  have eq (w : Site → V) : leftSum L w = right g w := by
    obtain ⟨v, rfl⟩ := onto w
    exact (swap v).symm.trans (keep v)
  have neq : Q8.mul (Q8.mul 0 g) 4 ≠ Q8.mul (Q8.mul 0 4) g := by
    rcases axis with rfl | rfl <;> decide
  obtain ⟨a, b, ne⟩ := exists_pair_ne V
  let w : Site → V := fun k => if k = Q8.mul (Q8.mul 0 4) g then a else b
  have hc := commute_j L w
  rw [eq, eq] at hc
  exact ne (by simpa [right, w, neq] using (congrFun hc 0).symm)

end D0.Representation.RoleRealStructureNoGo
