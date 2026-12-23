import D0PhiAddress

/-!
Two notions of refinement. Preservation of weight at *each letter*
of one ordered history forces identity. The conclusion fails for a
pair of registers refined together, even for a fixed mass-preserving
involution. The matrix test here is about this permutation itself.
-/
namespace D0.PhiTest
open D0.M1Test Matrix
noncomputable section

theorem single_rigid (x y : Path) (all : ∀ j, mass x j = mass y j) : x = y := by
  funext i
  have h := all (i+1)
  rw [mass_step,mass_step,all i] at h
  have hpos : 0 < mass y i := by
    have := p_pos
    exact lt_of_lt_of_le (by positivity) (mass_bounds y i).1
  have e := mul_left_cancel₀ hpos.ne' h
  have diff : p^2 < p := by nlinarith [split,p_bounds.1]
  cases hx : x i <;> cases hy : y i <;> simp [hx,hy,letterWeight,diff.ne,diff.ne'] at e ⊢

/-- No bijection or continuity of the map is needed. In particular this
applies to a compatible sequence of one-register bijections which
separately preserve the mass of every old prefix. -/
theorem one_register (f : Path → Path) :
    (∀ x j, mass (f x) j = mass x j) ↔ f = id := by
  exact ⟨fun h => funext fun x => single_rigid _ _ (h x), by rintro rfl x j; rfl⟩

abbrev Twin (X Z : Type) := (X × X) × Z

def cross {X Z : Type} (i : Twin X Z) : Twin X Z := ((i.1.2,i.1.1),i.2)

theorem cross_twice {X Z : Type} : Function.Involutive (@cross X Z) :=
  fun _ => rfl

theorem cross_commutes {X Y Z W : Type} (f : X → Y) (g : Z → W) (i : Twin X Z) :
    Prod.map (Prod.map f f) g (cross i) = cross (Prod.map (Prod.map f f) g i) := rfl

theorem two_registers :
    (∀ i : Twin Path Path, ∀ d e,
       mass (cross i).1.1 d * mass (cross i).1.2 d * mass (cross i).2 e =
       mass i.1.1 d * mass i.1.2 d * mass i.2 e) ∧
    (∃ i : Twin Path Path, (cross i).1.1 0 ≠ i.1.1 0) := by
  refine ⟨fun i _ _ => ?_, ⟨(((fun _ => false),fun _ => true),fun _ => false),by decide⟩⟩
  simp only [cross,mul_comm (mass i.1.2 _)]

variable {X Z Y W : Type} [Fintype X] [Fintype Z] [Fintype Y] [Fintype W]
  [DecidableEq X] [DecidableEq Z] [DecidableEq Y] [DecidableEq W]

def permD (X Z : Type) [DecidableEq X] [DecidableEq Z] :
    Matrix (Twin X Z) (Twin X Z) ℝ := fun i j => if cross i = j then 1 else 0

theorem cross_norm :
    (permD X Z)ᴴ * permD X Z = (1 : Matrix (Twin X Z) (Twin X Z) ℝ) := by
  ext i j
  simp only [mul_apply,conjTranspose_apply,permD,star_trivial,one_apply]
  have e (k : Twin X Z) : cross k = i ↔ k = cross i :=
    ⟨fun h => congrArg cross h,fun h => by rw [h]; rfl⟩
  simp only [e,ite_mul,one_mul,zero_mul]
  simp [cross]

/-- The same restriction on each of the two factors, with arbitrary
weights. This includes normalized conditional projections. -/
def project (P : Matrix Y X ℝ) (Q : Matrix W Z ℝ) : Matrix (Twin Y W) (Twin X Z) ℝ :=
  fun i j => P i.1.1 j.1.1 * P i.1.2 j.1.2 * Q i.2 j.2

theorem cross_natural (P : Matrix Y X ℝ) (Q : Matrix W Z ℝ) :
    project P Q * permD X Z = permD Y W * project P Q ∧
    project P Q * ((permD X Z)ᴴ * permD X Z) =
      ((permD Y W)ᴴ * permD Y W) * project P Q := by
  rw [cross_norm,cross_norm,Matrix.one_mul,Matrix.mul_one]
  refine ⟨?_,rfl⟩
  ext i j
  have e (k : Twin X Z) : cross k = j ↔ k = cross j :=
    ⟨fun h => congrArg cross h, fun h => by rw [h]; rfl⟩
  simp only [mul_apply,permD,e,ite_mul,mul_ite,one_mul,zero_mul,mul_one,mul_zero]
  simp [project,cross,mul_comm]

end
end D0.PhiTest
