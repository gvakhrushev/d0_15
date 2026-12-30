import D0.Condensed.MeasureKernelTower
import D0.Condensed.SectionOperator

/-!
# Splitting off total mass

The two independent coordinates of a bounded compatible tower are its
isolated cells, glued as in LightLiquidFunctor, and its total mass.
The zero-total-mass fiber is naturally isomorphic to lightLiquidPresheaf.
-/

noncomputable section

namespace D0.Condensed.MeasureKernel

open CategoryTheory SectionOperator

variable {p B : ℝ} {S T : LightProfinite.{0}}

namespace Tower

/-- Discard the tail cell at every stage, then use the original gluing. -/
def restore (μ : Tower p T) : LightLiquidSection p T :=
  lightLiquid_functorial_gluing p μ.bounded.choose μ.bounded.choose_spec.1 T
    μ.cell μ.truncate (fun t n => μ.cell_bound (μ.bounded.choose_spec.2 t n))

theorem restore_cell (μ : Tower p T) (t : T) (n : ℕ) (i : Fin n) :
    μ.restore.toFun t i = μ.cell n t i :=
  glue_eval μ.bounded.choose_spec.1 μ.cell μ.truncate
    (fun s m => μ.cell_bound (μ.bounded.choose_spec.2 s m)) t n i

/-- Every supplied bound survives gluing, independently of the chosen witness. -/
theorem restore_bound (μ : Tower p T) (t : T) (h : ∀ n, cost p (μ.stage t n) ≤ B) :
    Bound p B (μ.restore.toFun t) := by
  intro n
  rw [← Fin.sum_univ_eq_sum_range (fun i => |μ.restore.toFun t i| ^ p)]
  simp_rw [μ.restore_cell]
  exact μ.cell_bound (h n)

theorem restore_pullback (g : S ⟶ T) (μ : Tower p T) :
    (μ.pullback g).restore = LightLiquidSection.pullback g μ.restore := by
  ext s j
  rfl

end Tower

private def withMass (x : ℕ → ℝ) (a : ℝ) (n : ℕ) : Stage n :=
  (fun i => x i, a - ∑ j ∈ Finset.range n, x j)

private theorem withMass_bound (hp : 0 < p) (h1 : p ≤ 1) {x : ℕ → ℝ}
    (h : Bound p B x) (a : ℝ) (n : ℕ) : cost p (withMass x a n) ≤ 2*B + |a| ^ p := by
  simp only [cost, withMass]
  rw [Fin.sum_univ_eq_sum_range (fun j => |x j| ^ p) n]
  have htail : |a - ∑ j ∈ Finset.range n, x j| ^ p ≤ |a| ^ p + B := by
    rw [sub_eq_add_neg]
    apply (PLiquidSeq.abs_add_rpow_le hp h1 _ _).trans
    rw [abs_neg]
    exact add_le_add le_rfl ((abs_sum_rpow_le hp h1 _ _).trans (h n))
  calc
    _ ≤ B + (|a| ^ p + B) := add_le_add (h n) htail
    _ = 2*B + |a| ^ p := by ring

/-- The free scalar is the total mass on the indiscrete quotient. -/
def charge (hp : 0 < p) (h1 : p ≤ 1) (x : LightLiquidSection p T) (a : C(T, ℝ)) :
    Tower p T where
  cell n := ⟨fun t i => x.toFun t i, continuous_pi fun i =>
    (continuous_apply i.val).comp x.continuous_toFun⟩
  star n := ⟨fun t => a t - ∑ j ∈ Finset.range n, x.toFun t j,
    a.continuous.sub (continuous_finsetSum _ fun j _ =>
      (continuous_apply j).comp x.continuous_toFun)⟩
  truncate _ := by ext t i; rfl
  join n t := by
    change x.toFun t n + (a t - ∑ j ∈ Finset.range (n+1), x.toFun t j) =
      a t - ∑ j ∈ Finset.range n, x.toFun t j
    rw [Finset.sum_range_succ]
    ring
  bounded := by
    obtain ⟨B, hB, hx⟩ := x.exists_uniform_bound
    have hcont : Continuous (fun t => |a t| ^ p) :=
      a.continuous.abs.rpow_const fun _ => Or.inr hp.le
    obtain ⟨D, hD⟩ := (isCompact_range hcont).bddAbove
    refine ⟨2*B + max D 0, by positivity, fun t n => ?_⟩
    exact (withMass_bound hp h1 (hx t) (a t) n).trans
      (add_le_add le_rfl (le_max_of_le_left (hD (Set.mem_range_self t))))

theorem charge_mass (hp : 0 < p) (h1 : p ≤ 1) (x : LightLiquidSection p T) (a : C(T, ℝ)) :
    (charge hp h1 x a).mass = a := by
  ext t
  simp [Tower.mass, charge]

theorem charge_restore (hp : 0 < p) (h1 : p ≤ 1) (μ : Tower p T) :
    charge hp h1 μ.restore μ.mass = μ :=
  Tower.ext_mass (charge_mass hp h1 _ _) (fun n t i => μ.restore_cell t n i)

theorem restore_charge (hp : 0 < p) (h1 : p ≤ 1) (x : LightLiquidSection p T) (a : C(T, ℝ)) :
    (charge hp h1 x a).restore = x := by
  ext t j
  rfl

def splitMass (hp : 0 < p) (h1 : p ≤ 1) (T : LightProfinite.{0}) :
    Tower p T ≃ LightLiquidSection p T × C(T, ℝ) where
  toFun μ := (μ.restore, μ.mass)
  invFun z := charge hp h1 z.1 z.2
  left_inv := charge_restore hp h1
  right_inv z := Prod.ext (restore_charge hp h1 z.1 z.2) (charge_mass hp h1 z.1 z.2)

def pack (hp : 0 < p) (h1 : p ≤ 1) (x : LightLiquidSection p T) : Kernel p T :=
  ⟨charge hp h1 x 0, charge_mass hp h1 x 0⟩

def unpack (μ : Kernel p T) : LightLiquidSection p T := μ.val.restore

theorem pack_star (hp : 0 < p) (h1 : p ≤ 1) (x : LightLiquidSection p T) (t : T) (n : ℕ) :
    (pack hp h1 x).val.star n t = -∑ j ∈ Finset.range n, x.toFun t j :=
  zero_sub _

theorem pack_bound (hp : 0 < p) (h1 : p ≤ 1) {x : LightLiquidSection p T} {t : T}
    (h : Bound p B (x.toFun t)) (n : ℕ) :
    cost p ((pack hp h1 x).val.stage t n) ≤ 2*B := by
  have hc := withMass_bound hp h1 h 0 n
  rw [abs_zero, Real.zero_rpow hp.ne', add_zero] at hc
  exact hc

theorem unpack_bound (μ : Kernel p T) (t : T) (h : ∀ n, cost p (μ.val.stage t n) ≤ B) :
    Bound p B ((unpack μ).toFun t) :=
  μ.val.restore_bound t h

theorem unpack_pack (hp : 0 < p) (h1 : p ≤ 1) (x : LightLiquidSection p T) :
    unpack (pack hp h1 x) = x :=
  restore_charge hp h1 x 0

theorem pack_unpack (hp : 0 < p) (h1 : p ≤ 1) (μ : Kernel p T) :
    pack hp h1 (unpack μ) = μ :=
  Kernel.ext fun n t i => μ.val.restore_cell t n i

def equiv (hp : 0 < p) (h1 : p ≤ 1) (T : LightProfinite.{0}) :
    LightLiquidSection p T ≃ Kernel p T where
  toFun := pack hp h1
  invFun := unpack
  left_inv := unpack_pack hp h1
  right_inv := pack_unpack hp h1

theorem pack_add (hp : 0 < p) (h1 : p ≤ 1) (x y : LightLiquidSection p T) :
    pack hp h1 (LightLiquidSection.add hp h1 x y) =
      Kernel.add hp h1 (pack hp h1 x) (pack hp h1 y) := by
  ext n t i
  rfl

theorem pack_smul (hp : 0 < p) (h1 : p ≤ 1) (c : ℝ) (x : LightLiquidSection p T) :
    pack hp h1 (LightLiquidSection.smul c x) = Kernel.smul c (pack hp h1 x) := by
  ext n t i
  rfl

theorem unpack_add (hp : 0 < p) (h1 : p ≤ 1) (μ ν : Kernel p T) :
    unpack (Kernel.add hp h1 μ ν) = LightLiquidSection.add hp h1 (unpack μ) (unpack ν) := by
  ext t i
  rfl

theorem unpack_smul (c : ℝ) (μ : Kernel p T) :
    unpack (Kernel.smul c μ) = LightLiquidSection.smul c (unpack μ) := by
  ext t i
  rfl

theorem pack_pullback (hp : 0 < p) (h1 : p ≤ 1) (g : S ⟶ T) (x : LightLiquidSection p T) :
    pack hp h1 (LightLiquidSection.pullback g x) = Kernel.pullback g (pack hp h1 x) := by
  ext n s i
  rfl

theorem unpack_pullback (g : S ⟶ T) (μ : Kernel p T) :
    unpack (Kernel.pullback g μ) = LightLiquidSection.pullback g (unpack μ) :=
  μ.val.restore_pullback g

/-- The actual presheaf of sections, restricted to the same universe as #516. -/
def presheafIso (hp : 0 < p) (h1 : p ≤ 1) : lightLiquidPresheaf p ≅ kernelPresheaf p :=
  NatIso.ofComponents (fun U => (equiv hp h1 U.unop).toIso) (by
    intro U V g
    ext x
    exact pack_pullback hp h1 g.unop x)

end D0.Condensed.MeasureKernel
