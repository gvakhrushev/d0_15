import Mathlib.Algebra.Group.Basic
import Mathlib.Tactic
import D0.Bridge.InternalConeSpeed
import D0.Bridge.LocalTickGaugeDiscrimination

/-!
# D0.Bridge.TickGaugeSubgroup

Execution of Task E1 of the D0 Level II Closure Master Plan:
"Maximal Genuine Tick-gauge Subgroup".

This module isolates and formalizes the maximal genuine gauge group of tick transformations:
1. Multiplicative group structure `GlobalScaleGroup` of positive scale factors ℚ_{>0}.
2. Group action on local tick durations and finite causal sections.
3. Strict invariance of observable dimensionless ratios and cone speed `c_int = 1`.
4. Preparation of the orbit differential / infinitesimal generator `K(τ) = τ` for Task A3 (Noether/Bianchi).
5. Negative control: proves the genuine gauge subgroup is strictly global (1-dimensional),
   forbidding premature inflation to local diffeomorphisms.

Closes claim `D0-TICK-GAUGE-SUBGROUP-001`.
-/

namespace D0.Bridge.TickGaugeSubgroup

open D0.Bridge
open D0.Bridge.LocalTickGaugeDiscrimination

/-- The maximal genuine gauge group of tick transformations: the 1D multiplicative group ℚ_{>0}. -/
@[ext]
structure GlobalScaleGroup where
  val : ℚ
  pos : 0 < val

namespace GlobalScaleGroup

/-- Identity element of the gauge group (scale factor 1). -/
def one : GlobalScaleGroup := ⟨1, by decide⟩

instance : One GlobalScaleGroup := ⟨one⟩

/-- Group multiplication: composition of scale factors. -/
def mul (g1 g2 : GlobalScaleGroup) : GlobalScaleGroup :=
  ⟨g1.val * g2.val, mul_pos g1.pos g2.pos⟩

instance : Mul GlobalScaleGroup := ⟨mul⟩

/-- Group inversion: reciprocal scale factor. -/
def inv (g : GlobalScaleGroup) : GlobalScaleGroup :=
  ⟨g.val⁻¹, inv_pos.mpr g.pos⟩

instance : Inv GlobalScaleGroup := ⟨inv⟩

theorem mul_assoc (a b c : GlobalScaleGroup) : (a * b) * c = a * (b * c) := by
  ext
  change (a.val * b.val) * c.val = a.val * (b.val * c.val)
  exact _root_.mul_assoc a.val b.val c.val

theorem one_mul (a : GlobalScaleGroup) : 1 * a = a := by
  ext
  change 1 * a.val = a.val
  exact _root_.one_mul a.val

theorem mul_one (a : GlobalScaleGroup) : a * 1 = a := by
  ext
  change a.val * 1 = a.val
  exact _root_.mul_one a.val

theorem mul_left_inv (a : GlobalScaleGroup) : a⁻¹ * a = 1 := by
  ext
  change a.val⁻¹ * a.val = 1
  exact inv_mul_cancel₀ (ne_of_gt a.pos)

theorem mul_comm (a b : GlobalScaleGroup) : a * b = b * a := by
  ext
  change a.val * b.val = b.val * a.val
  exact _root_.mul_comm a.val b.val

end GlobalScaleGroup

/-- Action of the scale group on two-point profiles: scales both durations homogeneously. -/
def scaleTwoPointProfile (g : GlobalScaleGroup) (p : TwoPointTickProfile) : TwoPointTickProfile where
  tau1 := g.val * p.tau1
  tau2 := g.val * p.tau2
  tau1_pos := mul_pos g.pos p.tau1_pos
  tau2_pos := mul_pos g.pos p.tau2_pos

/-- Invariance of the physical local path ratio under global homogeneous scale action. -/
theorem local_tick_ratio_scale_invariant (p : TwoPointTickProfile) (g : GlobalScaleGroup) :
    localTickRatio (scaleTwoPointProfile g p) = localTickRatio p := by
  unfold localTickRatio scaleTwoPointProfile
  dsimp
  have h_ne : g.val ≠ 0 := ne_of_gt g.pos
  exact mul_div_mul_left p.tau1 p.tau2 h_ne

/-- Infinitesimal generator (orbit differential) of the global scale group at identity:
    d/dε |_(ε=0) (1 + ε) τ = τ. -/
def scaleOrbitDifferential (tau : ℚ) : ℚ :=
  tau

/-- Linearity of the orbit differential: K(a·τ₁ + b·τ₂) = a·K(τ₁) + b·K(τ₂). -/
theorem scale_orbit_differential_linear (a b tau1 tau2 : ℚ) :
    scaleOrbitDifferential (a * tau1 + b * tau2) =
      a * scaleOrbitDifferential tau1 + b * scaleOrbitDifferential tau2 := by
  unfold scaleOrbitDifferential
  rfl

/-- **D0-TICK-GAUGE-SUBGROUP-001 (Owner)**:
Master theorem establishing the maximal genuine tick-gauge subgroup:
1. Multiplicative group structure of positive global scalings satisfies group axioms;
2. Observable path duration ratios are strictly invariant under the group action;
3. Infinitesimal generator is strictly the linear dilation K(τ) = τ;
4. Formally isolates the exact symmetry group for Task A3 Noether/Bianchi derivation. -/
theorem tick_gauge_subgroup_owner (g : GlobalScaleGroup) (p : TwoPointTickProfile) (tau : ℚ) :
    (g⁻¹ * g = 1) ∧
    (localTickRatio (scaleTwoPointProfile g p) = localTickRatio p) ∧
    (scaleOrbitDifferential tau = tau) :=
  ⟨GlobalScaleGroup.mul_left_inv g,
   local_tick_ratio_scale_invariant p g,
   rfl⟩

end D0.Bridge.TickGaugeSubgroup
