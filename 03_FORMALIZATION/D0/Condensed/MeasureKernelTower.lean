import D0.Condensed.LightLiquidFunctor

/-!
# Measures on the finite quotients of a convergent sequence

A stage has n isolated cells and one tail cell. The tail has its own
continuous mass. Coarsening and one uniform bound are imposed before
passing to the kernel of total mass.
-/

noncomputable section

namespace D0.Condensed.MeasureKernel

open CategoryTheory

abbrev Stage (n : ℕ) := (Fin n → ℝ) × ℝ

def coarsen {n : ℕ} (v : Stage (n+1)) : Stage n :=
  (covTruncHom n v.1, v.1 (Fin.last n) + v.2)

def cost (p : ℝ) {n : ℕ} (v : Stage n) : ℝ :=
  (∑ i, |v.1 i| ^ p) + |v.2| ^ p

variable {p B : ℝ} {S T : LightProfinite.{0}}

theorem cost_coarsen (hp : 0 < p) (h1 : p ≤ 1) {n : ℕ} (v : Stage (n+1)) :
    cost p (coarsen v) ≤ cost p v := by
  unfold cost
  rw [Fin.sum_univ_castSucc (n := n), add_assoc]
  exact add_le_add le_rfl (PLiquidSeq.abs_add_rpow_le hp h1 _ _)

/-- The bound is a proposition. No choice of radius belongs to the data. -/
structure Tower (p : ℝ) (T : LightProfinite.{0}) where
  cell : ∀ n : ℕ, C(T, Fin n → ℝ)
  star : ℕ → C(T, ℝ)
  truncate : ∀ n, contCovTruncHom T n (cell (n+1)) = cell n
  join : ∀ n t, cell (n+1) t (Fin.last n) + star (n+1) t = star n t
  bounded : ∃ B : ℝ, 0 ≤ B ∧ ∀ (t : T) n, cost p (cell n t, star n t) ≤ B

namespace Tower

def stage (μ : Tower p T) (t : T) (n : ℕ) : Stage n := (μ.cell n t, μ.star n t)

def mass (μ : Tower p T) : C(T, ℝ) := μ.star 0

theorem keep (μ : Tower p T) (n : ℕ) (t : T) (i : Fin n) :
    μ.cell (n+1) t i.castSucc = μ.cell n t i :=
  congrFun (congrFun (congrArg DFunLike.coe (μ.truncate n)) t) i

theorem compatible (μ : Tower p T) (t : T) (n : ℕ) :
    coarsen (μ.stage t (n+1)) = μ.stage t n :=
  Prod.ext (funext (μ.keep n t)) (μ.join n t)

/-- The mass seen on the indiscrete quotient is the sum at every level. -/
theorem total (μ : Tower p T) (t : T) (n : ℕ) :
    (∑ i, μ.cell n t i) + μ.star n t = μ.mass t := by
  induction n with
  | zero => simp [mass]
  | succ n ih =>
    rw [Fin.sum_univ_castSucc, add_assoc, μ.join]
    simp_rw [μ.keep]
    exact ih

theorem tail_eq (μ : Tower p T) (t : T) (n : ℕ) :
    μ.star n t = μ.mass t - ∑ i, μ.cell n t i := by
  rw [← μ.total t n, add_sub_cancel_left]

theorem ext_mass {μ ν : Tower p T} (hm : μ.mass = ν.mass)
    (hc : ∀ n t i, μ.cell n t i = ν.cell n t i) : μ = ν := by
  have hcell : μ.cell = ν.cell := funext fun n =>
    ContinuousMap.ext fun t => funext (hc n t)
  have hstar : μ.star = ν.star := by
    funext n
    apply ContinuousMap.ext
    intro t
    rw [μ.tail_eq, ν.tail_eq, hm, hcell]
  cases μ
  cases ν
  congr

theorem cell_bound (μ : Tower p T) {t : T} {n : ℕ} (h : cost p (μ.stage t n) ≤ B) :
    ∑ i, |μ.cell n t i| ^ p ≤ B :=
  (le_add_of_nonneg_right (Real.rpow_nonneg (abs_nonneg (μ.star n t)) p)).trans h

def pullback (g : S ⟶ T) (μ : Tower p T) : Tower p S where
  cell n := (μ.cell n).comp g.hom.hom
  star n := (μ.star n).comp g.hom.hom
  truncate n := ContinuousMap.ext fun s => funext (μ.keep n (g s))
  join n s := μ.join n (g s)
  bounded := by
    obtain ⟨B, hB, h⟩ := μ.bounded
    exact ⟨B, hB, fun s n => h (g s) n⟩

def add (hp : 0 < p) (h1 : p ≤ 1) (μ ν : Tower p T) : Tower p T where
  cell n := μ.cell n + ν.cell n
  star n := μ.star n + ν.star n
  truncate n := by rw [map_add, μ.truncate, ν.truncate]
  join n t := by
    change μ.cell _ _ _ + ν.cell _ _ _ + (μ.star _ _ + ν.star _ _) =
      μ.star n t + ν.star n t
    rw [add_add_add_comm, μ.join, ν.join]
  bounded := by
    obtain ⟨B, hB, hμ⟩ := μ.bounded
    obtain ⟨D, hD, hν⟩ := ν.bounded
    refine ⟨B+D, add_nonneg hB hD, fun t n => ?_⟩
    apply le_trans _ (add_le_add (hμ t n) (hν t n))
    unfold cost
    dsimp only
    rw [add_add_add_comm (∑ i, |μ.cell n t i| ^ p), ← Finset.sum_add_distrib]
    exact add_le_add
      (Finset.sum_le_sum fun i _ => PLiquidSeq.abs_add_rpow_le hp h1 _ _)
      (PLiquidSeq.abs_add_rpow_le hp h1 _ _)

def smul (c : ℝ) (μ : Tower p T) : Tower p T where
  cell n := c • μ.cell n
  star n := c • μ.star n
  truncate n := by
    ext t i
    exact congrArg (c * ·) (μ.keep n t i)
  join n t := by
    change c * μ.cell (n+1) t (Fin.last n) + c * μ.star (n+1) t = c * μ.star n t
    rw [← mul_add, μ.join]
  bounded := by
    obtain ⟨B, hB, hμ⟩ := μ.bounded
    have hc := Real.rpow_nonneg (abs_nonneg c) p
    refine ⟨|c| ^ p * B, mul_nonneg hc hB, fun t n => ?_⟩
    change (∑ i, |c * μ.cell n t i| ^ p) + |c * μ.star n t| ^ p ≤ _
    have hmul (a : ℝ) : |c * a| ^ p = |c| ^ p * |a| ^ p := by
      rw [abs_mul, Real.mul_rpow (abs_nonneg _) (abs_nonneg _)]
    simp_rw [hmul, ← Finset.mul_sum, ← mul_add]
    exact mul_le_mul_of_nonneg_left (hμ t n) hc

end Tower

def Kernel (p : ℝ) (T : LightProfinite.{0}) := { μ : Tower p T // μ.mass = 0 }

namespace Kernel

theorem zero_iff (μ : Tower p T) :
    μ.mass = 0 ↔ ∀ t n, (∑ i, μ.cell n t i) + μ.star n t = 0 := by
  constructor
  · intro h t n
    rw [μ.total, h]
    rfl
  · intro h
    exact ContinuousMap.ext fun t => (μ.total t 0).symm.trans (h t 0)

theorem star_eq (μ : Kernel p T) (t : T) (n : ℕ) :
    μ.val.star n t = -(∑ i, μ.val.cell n t i) := by
  rw [μ.val.tail_eq, μ.property, ContinuousMap.zero_apply, zero_sub]

@[ext] theorem ext {μ ν : Kernel p T}
    (hc : ∀ n t i, μ.val.cell n t i = ν.val.cell n t i) : μ = ν :=
  Subtype.ext (Tower.ext_mass (μ.property.trans ν.property.symm) hc)

def pullback (g : S ⟶ T) (μ : Kernel p T) : Kernel p S :=
  ⟨μ.val.pullback g, ContinuousMap.ext fun s =>
    congrFun (congrArg DFunLike.coe μ.property) (g s)⟩

def add (hp : 0 < p) (h1 : p ≤ 1) (μ ν : Kernel p T) : Kernel p T :=
  ⟨μ.val.add hp h1 ν.val, by
    change μ.val.mass + ν.val.mass = 0
    rw [μ.property, ν.property, add_zero]⟩

def smul (c : ℝ) (μ : Kernel p T) : Kernel p T :=
  ⟨μ.val.smul c, by
    change c • μ.val.mass = 0
    rw [μ.property, smul_zero]⟩

end Kernel

def kernelPresheaf (p : ℝ) : LightProfinite.{0}ᵒᵖ ⥤ Type 0 where
  obj U := Kernel p U.unop
  map g := TypeCat.ofHom fun μ => Kernel.pullback g.unop μ
  map_id _ := by ext μ n t i; rfl
  map_comp _ _ := by ext μ n t i; rfl

end D0.Condensed.MeasureKernel
