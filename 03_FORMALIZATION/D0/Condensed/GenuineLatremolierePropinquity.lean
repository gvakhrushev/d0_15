import Mathlib.Topology.MetricSpace.Basic
import Mathlib.Data.Real.Basic
import Mathlib.Tactic
import D0.Bridge.GromovHausdorff

/-!
# Track 38. Finite torus grids, scalar states and fixed comparisons

On N⁴ sites the periodic sup metric has spacing at least 1/N between
distinct sites. The Lipschitz seminorm has scalar kernel and satisfies
the triangle, homogeneity and Leibniz laws. The Monge–Kantorovich
metric on probability weights bounds every coordinate difference
divided by N and is at most half the sum of the absolute differences.

We take the infimum of certified errors in the product comparison
class below. Both quotient lifts are exact. Nearest-site transfer gives
the upper bound max(1/(2N), 1/(2M)). A fixed state must answer every
test. Linear dependence forces error at least 1/(2 max(N,M)) when the
sizes differ. Identical grids admit arbitrarily small errors.

The explicit product comparison also has a subadditive, absolutely
homogeneous seminorm with one common scalar kernel. Restricting the
infimum to such comparisons preserves both bounds and the zero test.

The original identifiers are retained for traceability. The class only
requires the listed fields. Equality to the standard quantum propinquity,
the triangle inequality between grids and the curved matrix case remain
open here. The bridge record has caller-chosen predicates. Filling it
does not discharge ASSUMP-RIEFFEL-GHP. GR_closed=false.
-/

namespace D0.Condensed.GenuinePropinquity

open Finset

noncomputable section

/-! ### 1. Periodic Metric on `[0, 1)` and `[0, 1)⁴` -/

/-- Periodic circle distance on `[0, 1]`: `d(u, v) = min(|u - v|, 1 - |u - v|)`. -/
def circleDist (u v : ℝ) : ℝ := min |u - v| (1 - |u - v|)

theorem circleDist_nonneg {u v : ℝ} (hu0 : 0 ≤ u) (hu1 : u ≤ 1) (hv0 : 0 ≤ v) (hv1 : v ≤ 1) :
    0 ≤ circleDist u v := by
  unfold circleDist
  refine le_min (abs_nonneg _) ?_
  have habs : |u - v| ≤ 1 := by
    rw [abs_le]
    constructor <;> linarith
  linarith

theorem circleDist_le_half (u v : ℝ) : circleDist u v ≤ 1 / 2 := by
  unfold circleDist
  by_cases h : |u - v| ≤ 1 / 2
  · exact (min_le_left _ _).trans h
  · exact (min_le_right _ _).trans (by linarith)

theorem circleDist_self (u : ℝ) : circleDist u u = 0 := by
  unfold circleDist
  simp

theorem circleDist_symm (u v : ℝ) : circleDist u v = circleDist v u := by
  unfold circleDist
  rw [abs_sub_comm]

theorem circleDist_eq_zero_iff {u v : ℝ} (hu0 : 0 ≤ u) (hu1 : u < 1)
    (hv0 : 0 ≤ v) (hv1 : v < 1) :
    circleDist u v = 0 ↔ u = v := by
  constructor
  · intro h
    unfold circleDist at h
    have hlt : |u - v| < 1 := by
      rw [abs_lt]
      constructor <;> linarith
    have hpos : 0 < 1 - |u - v| := by linarith
    have hmin : min |u - v| (1 - |u - v|) = |u - v| ∨
        min |u - v| (1 - |u - v|) = 1 - |u - v| := min_choice _ _
    rcases hmin with hm | hm
    · rw [hm] at h
      exact sub_eq_zero.mp (abs_eq_zero.mp h)
    · linarith
  · rintro rfl
    exact circleDist_self u

/-- Triangle inequality for `circleDist` on `[0, 1]`. -/
theorem circleDist_triangle {u v w : ℝ}
    (hu0 : 0 ≤ u) (hu1 : u ≤ 1) (hv0 : 0 ≤ v) (hv1 : v ≤ 1) (hw0 : 0 ≤ w) (hw1 : w ≤ 1) :
    circleDist u w ≤ circleDist u v + circleDist v w := by
  unfold circleDist
  have h1 : |u - w| ≤ |u - v| + |v - w| := abs_sub_le u v w
  have h2 : |v - w| ≤ |u - v| + |u - w| := by
    simpa [abs_sub_comm] using abs_sub_le v u w
  have h3 : |u - v| ≤ |v - w| + |u - w| := by
    simpa [abs_sub_comm, add_comm] using abs_sub_le u w v
  have ha1 : |u - v| ≤ 1 := by rw [abs_le]; constructor <;> linarith
  have hb1 : |v - w| ≤ 1 := by rw [abs_le]; constructor <;> linarith
  rcases min_choice |u - v| (1 - |u - v|) with ha | ha <;>
    rcases min_choice |v - w| (1 - |v - w|) with hb | hb
  · rw [ha, hb]
    exact (min_le_left _ _).trans h1
  · rw [ha, hb]
    exact (min_le_right _ _).trans (by linarith)
  · rw [ha, hb]
    exact (min_le_right _ _).trans (by linarith)
  · rw [ha, hb]
    -- Both |u-v| ≥ 1/2 and |v-w| ≥ 1/2: either u, w lie on the same side of v (so |u-w| = ||u-v|-|v-w||)
    -- or on opposite sides (so |u-v| + |v-w| = |u-w| ≤ 1, making (1-|u-v|)+(1-|v-w|) ≥ 1 ≥ 1/2).
    by_cases huv : u ≤ v
    · by_cases hvw : v ≤ w
      · have : |u - v| + |v - w| ≤ 1 := by
          rw [abs_of_nonpos (by linarith), abs_of_nonpos (by linarith)]
          linarith
        exact (circleDist_le_half u w).trans (by linarith)
      · have hcuw : |u - w| ≤ (1 - |u - v|) + (1 - |v - w|) := by
          rw [abs_of_nonpos (by linarith : u - v ≤ 0),
              abs_of_nonneg (by linarith : 0 ≤ v - w), abs_le]
          constructor <;> linarith
        exact (min_le_left _ _).trans hcuw
    · by_cases hvw : v ≤ w
      · have hcuw : |u - w| ≤ (1 - |u - v|) + (1 - |v - w|) := by
          rw [abs_of_nonneg (by linarith : 0 ≤ u - v),
              abs_of_nonpos (by linarith : v - w ≤ 0), abs_le]
          constructor <;> linarith
        exact (min_le_left _ _).trans hcuw
      · have : |u - v| + |v - w| ≤ 1 := by
          rw [abs_of_nonneg (by linarith), abs_of_nonneg (by linarith)]
          linarith
        exact (circleDist_le_half u w).trans (by linarith)

/-- Grid embedding of `Fin N` into `[0, 1)`: `k ↦ k / N`. -/
def gridCoord (N : ℕ) (k : Fin N) : ℝ := (k.val : ℝ) / (N : ℝ)

theorem gridCoord_nonneg (N : ℕ) (k : Fin N) : 0 ≤ gridCoord N k := by
  unfold gridCoord; positivity

theorem gridCoord_lt_one (N : ℕ) (k : Fin N) : gridCoord N k < 1 := by
  unfold gridCoord
  have hN : (0 : ℝ) < (N : ℝ) := by exact_mod_cast (Nat.zero_lt_of_lt k.isLt)
  rw [div_lt_one hN]
  exact_mod_cast k.isLt

/-- Every `u ∈ [0, 1)` is within `circleDist ≤ 1 / (2 N)` of some grid point `k / N`. -/
theorem exists_gridCoord_close (N : ℕ) (hN : 0 < N) (u : ℝ) (hu0 : 0 ≤ u) (_hu1 : u < 1) :
    ∃ k : Fin N, circleDist u (gridCoord N k) ≤ 1 / (2 * (N : ℝ)) := by
  have hNr : (0 : ℝ) < (N : ℝ) := by exact_mod_cast hN
  let q : ℕ := Nat.floor (N * u + 1 / 2)
  have hq_nonneg : (0 : ℝ) ≤ (N : ℝ) * u + 1 / 2 := by positivity
  have hq_le : (q : ℝ) ≤ (N : ℝ) * u + 1 / 2 := Nat.floor_le hq_nonneg
  have hq_gt : (N : ℝ) * u + 1 / 2 < (q : ℝ) + 1 := Nat.lt_floor_add_one _
  by_cases hlt : q < N
  · refine ⟨⟨q, hlt⟩, ?_⟩
    unfold circleDist gridCoord
    refine (min_le_left _ _).trans ?_
    rw [abs_le]
    have h1 : (-(1 / (2 * (N : ℝ))) + (q : ℝ) / (N : ℝ)) * (N : ℝ) = (q : ℝ) - 1 / 2 := by
      field_simp; ring
    have h2 : (1 / (2 * (N : ℝ)) + (q : ℝ) / (N : ℝ)) * (N : ℝ) = (q : ℝ) + 1 / 2 := by
      field_simp; ring
    constructor
    · nlinarith
    · nlinarith
  · refine ⟨⟨0, hN⟩, ?_⟩
    unfold circleDist gridCoord
    simp only [Nat.cast_zero, zero_div, sub_zero, abs_of_nonneg hu0]
    refine (min_le_right _ _).trans ?_
    have hNq : (N : ℝ) ≤ (q : ℝ) := by exact_mod_cast Nat.le_of_not_lt hlt
    have hNu : (N : ℝ) - 1 / 2 ≤ (N : ℝ) * u := by linarith
    have hmul : (1 - u) * (2 * (N : ℝ)) ≤ 1 := by linarith
    rw [le_div_iff₀ (by positivity : (0 : ℝ) < 2 * (N : ℝ))]
    exact hmul

/-- Periodic sup-metric on the 4-torus `[0, 1)⁴`. -/
def torusDist (x y : Fin 4 → ℝ) : ℝ :=
  Finset.univ.sup' ⟨0, Finset.mem_univ 0⟩ (fun r : Fin 4 => circleDist (x r) (y r))

theorem circleDist_le_torusDist (x y : Fin 4 → ℝ) (r : Fin 4) :
    circleDist (x r) (y r) ≤ torusDist x y :=
  Finset.le_sup' (fun r : Fin 4 => circleDist (x r) (y r)) (Finset.mem_univ r)

theorem torusDist_le_iff {x y : Fin 4 → ℝ} {c : ℝ} :
    torusDist x y ≤ c ↔ ∀ r : Fin 4, circleDist (x r) (y r) ≤ c := by
  unfold torusDist
  simp [Finset.sup'_le_iff]

theorem torusDist_nonneg {x y : Fin 4 → ℝ}
    (hx : ∀ r, 0 ≤ x r ∧ x r ≤ 1) (hy : ∀ r, 0 ≤ y r ∧ y r ≤ 1) :
    0 ≤ torusDist x y :=
  (circleDist_nonneg (hx 0).1 (hx 0).2 (hy 0).1 (hy 0).2).trans (circleDist_le_torusDist x y 0)

theorem torusDist_le_half (x y : Fin 4 → ℝ) : torusDist x y ≤ 1 / 2 :=
  torusDist_le_iff.mpr fun r => circleDist_le_half (x r) (y r)

theorem torusDist_self (x : Fin 4 → ℝ) : torusDist x x = 0 := by
  apply le_antisymm
  · exact torusDist_le_iff.mpr fun r => by simp [circleDist_self]
  · exact (circleDist_self (x 0)).symm.le.trans (circleDist_le_torusDist x x 0)

theorem torusDist_symm (x y : Fin 4 → ℝ) : torusDist x y = torusDist y x := by
  apply le_antisymm
  · exact torusDist_le_iff.mpr fun r => by
      rw [circleDist_symm]; exact circleDist_le_torusDist y x r
  · exact torusDist_le_iff.mpr fun r => by
      rw [circleDist_symm]; exact circleDist_le_torusDist x y r

theorem torusDist_triangle {x y z : Fin 4 → ℝ}
    (hx : ∀ r, 0 ≤ x r ∧ x r ≤ 1)
    (hy : ∀ r, 0 ≤ y r ∧ y r ≤ 1)
    (hz : ∀ r, 0 ≤ z r ∧ z r ≤ 1) :
    torusDist x z ≤ torusDist x y + torusDist y z := by
  rw [torusDist_le_iff]
  intro r
  exact (circleDist_triangle (hx r).1 (hx r).2 (hy r).1 (hy r).2 (hz r).1 (hz r).2).trans
    (add_le_add (circleDist_le_torusDist x y r) (circleDist_le_torusDist y z r))

theorem torusDist_eq_zero_iff {x y : Fin 4 → ℝ}
    (hx : ∀ r, 0 ≤ x r ∧ x r < 1) (hy : ∀ r, 0 ≤ y r ∧ y r < 1) :
    torusDist x y = 0 ↔ x = y := by
  constructor
  · intro h
    funext r
    have hle : circleDist (x r) (y r) ≤ 0 := h ▸ circleDist_le_torusDist x y r
    have hge : 0 ≤ circleDist (x r) (y r) :=
      circleDist_nonneg (hx r).1 (le_of_lt (hx r).2) (hy r).1 (le_of_lt (hy r).2)
    exact (circleDist_eq_zero_iff (hx r).1 (hx r).2 (hy r).1 (hy r).2).mp (le_antisymm hle hge)
  · rintro rfl
    exact torusDist_self x

/-! ### 2. Finite 4-Torus Stage Algebra `A_N`, Genuine Lip-Norm `L_N`, & Leibniz Axiom -/

/-- Site space of the `N`-grid 4-torus stage `X_N = (Fin 4 → Fin N)`. -/
abbrev GridSite (N : ℕ) := Fin 4 → Fin N

/-- Real commutative `C*`-algebra of functions on `X_N`. -/
abbrev StageAlg (N : ℕ) := GridSite N → ℝ

/-- Canonical embedding `ι_N : X_N → [0, 1)⁴`. -/
def embedGrid (N : ℕ) (x : GridSite N) : Fin 4 → ℝ := fun r => gridCoord N (x r)

theorem embedGrid_bounds (N : ℕ) (x : GridSite N) (r : Fin 4) :
    0 ≤ embedGrid N x r ∧ embedGrid N x r < 1 :=
  ⟨gridCoord_nonneg N (x r), gridCoord_lt_one N (x r)⟩

theorem embedGrid_bounds_le (N : ℕ) (x : GridSite N) (r : Fin 4) :
    0 ≤ embedGrid N x r ∧ embedGrid N x r ≤ 1 :=
  ⟨gridCoord_nonneg N (x r), le_of_lt (gridCoord_lt_one N (x r))⟩

theorem embedGrid_injective {N : ℕ} : Function.Injective (embedGrid N) := by
  intro x y h
  funext r
  have hr : (x r : ℝ) / (N : ℝ) = (y r : ℝ) / (N : ℝ) := congrFun h r
  have hN : (0 : ℝ) < (N : ℝ) := by exact_mod_cast (Nat.zero_lt_of_lt (x r).isLt)
  have hval : (x r : ℝ) = (y r : ℝ) := (div_left_inj' (ne_of_gt hN)).mp hr
  exact Fin.ext (by exact_mod_cast hval)

/-- Every point of `[0, 1)⁴` is within `1 / (2 N)` of a grid site in `X_N`. -/
theorem exists_gridSite_close (N : ℕ) (hN : 0 < N) (x : Fin 4 → ℝ)
    (hx : ∀ r, 0 ≤ x r ∧ x r < 1) :
    ∃ k : GridSite N, torusDist x (embedGrid N k) ≤ 1 / (2 * (N : ℝ)) := by
  have hcoord : ∀ r : Fin 4, ∃ k : Fin N, circleDist (x r) (gridCoord N k) ≤ 1 / (2 * (N : ℝ)) :=
    fun r => exists_gridCoord_close N hN (x r) (hx r).1 (hx r).2
  choose k hk using hcoord
  exact ⟨k, torusDist_le_iff.mpr hk⟩

/-- Stage `C*`-norm `‖f‖_∞ = sup_x |f(x)|` for `N > 0`. -/
def stageSupNorm {N : ℕ} (hN : 0 < N) (f : StageAlg N) : ℝ :=
  Finset.univ.sup' ⟨fun _ => ⟨0, hN⟩, Finset.mem_univ _⟩ (fun x => |f x|)

theorem abs_le_stageSupNorm {N : ℕ} (hN : 0 < N) (f : StageAlg N) (x : GridSite N) :
    |f x| ≤ stageSupNorm hN f :=
  Finset.le_sup' (fun x => |f x|) (Finset.mem_univ x)

theorem stageSupNorm_nonneg {N : ℕ} (hN : 0 < N) (f : StageAlg N) :
    0 ≤ stageSupNorm hN f :=
  (abs_nonneg (f (fun _ => ⟨0, hN⟩))).trans (abs_le_stageSupNorm hN f _)

/-- Pairwise difference quotient on `X_N`. -/
def gridSlope {N : ℕ} (f : StageAlg N) (p : GridSite N × GridSite N) : ℝ :=
  if p.1 = p.2 then 0 else |f p.1 - f p.2| / torusDist (embedGrid N p.1) (embedGrid N p.2)

/-- Genuine Rieffel–Latrémolière Lipschitz seminorm `L_N(f)` on `A_N`. -/
def stageLipNorm {N : ℕ} (hN : 0 < N) (f : StageAlg N) : ℝ :=
  Finset.univ.sup' ⟨(fun _ => ⟨0, hN⟩, fun _ => ⟨0, hN⟩), Finset.mem_univ _⟩ (gridSlope f)

theorem gridSlope_nonneg {N : ℕ} (f : StageAlg N) (p : GridSite N × GridSite N) :
    0 ≤ gridSlope f p := by
  unfold gridSlope
  split_ifs
  · exact le_rfl
  · exact div_nonneg (abs_nonneg _)
      (torusDist_nonneg (embedGrid_bounds_le N p.1) (embedGrid_bounds_le N p.2))

theorem stageLipNorm_nonneg {N : ℕ} (hN : 0 < N) (f : StageAlg N) :
    0 ≤ stageLipNorm hN f := by
  let p₀ : GridSite N × GridSite N := (fun _ => ⟨0, hN⟩, fun _ => ⟨0, hN⟩)
  exact (gridSlope_nonneg f p₀).trans (Finset.le_sup' (gridSlope f) (Finset.mem_univ p₀))

theorem abs_sub_le_stageLipNorm {N : ℕ} (hN : 0 < N) (f : StageAlg N) (x y : GridSite N) :
    |f x - f y| ≤ stageLipNorm hN f * torusDist (embedGrid N x) (embedGrid N y) := by
  by_cases hxy : x = y
  · subst hxy
    simp [torusDist_self]
  · have hpos : 0 < torusDist (embedGrid N x) (embedGrid N y) := by
      have hne : torusDist (embedGrid N x) (embedGrid N y) ≠ 0 := by
        intro hz
        exact hxy (embedGrid_injective
          ((torusDist_eq_zero_iff (embedGrid_bounds N x) (embedGrid_bounds N y)).mp hz))
      exact lt_of_le_of_ne
        (torusDist_nonneg (embedGrid_bounds_le N x) (embedGrid_bounds_le N y)) (Ne.symm hne)
    have hle : gridSlope f (x, y) ≤ stageLipNorm hN f :=
      Finset.le_sup' (gridSlope f) (Finset.mem_univ (x, y))
    unfold gridSlope at hle
    simp only [hxy, ↓reduceIte] at hle
    exact (div_le_iff₀ hpos).mp hle

theorem stageLipNorm_le_of_bound {N : ℕ} (hN : 0 < N) (f : StageAlg N) {K : ℝ} (hK : 0 ≤ K)
    (h : ∀ x y : GridSite N, |f x - f y| ≤ K * torusDist (embedGrid N x) (embedGrid N y)) :
    stageLipNorm hN f ≤ K := by
  unfold stageLipNorm
  rw [Finset.sup'_le_iff]
  rintro ⟨x, y⟩ _
  unfold gridSlope
  split_ifs with hxy
  · exact hK
  · have hpos : 0 < torusDist (embedGrid N x) (embedGrid N y) := by
      have hne : torusDist (embedGrid N x) (embedGrid N y) ≠ 0 := by
        intro hz
        exact hxy (embedGrid_injective
          ((torusDist_eq_zero_iff (embedGrid_bounds N x) (embedGrid_bounds N y)).mp hz))
      exact lt_of_le_of_ne
        (torusDist_nonneg (embedGrid_bounds_le N x) (embedGrid_bounds_le N y)) (Ne.symm hne)
    exact (div_le_iff₀ hpos).mpr (h x y)

/-- **Rieffel Axiom 1 (Exact Scalar Kernel)**: `L_N(f) = 0 ↔ f` is constant. -/
theorem stageLipNorm_eq_zero_iff_const {N : ℕ} (hN : 0 < N) (f : StageAlg N) :
    stageLipNorm hN f = 0 ↔ ∃ c : ℝ, ∀ x : GridSite N, f x = c := by
  constructor
  · intro h0
    refine ⟨f (fun _ => ⟨0, hN⟩), fun x => ?_⟩
    have hle := abs_sub_le_stageLipNorm hN f x (fun _ => ⟨0, hN⟩)
    rw [h0, zero_mul] at hle
    exact sub_eq_zero.mp (abs_eq_zero.mp (le_antisymm hle (abs_nonneg _)))
  · rintro ⟨c, hc⟩
    apply le_antisymm _ (stageLipNorm_nonneg hN f)
    refine stageLipNorm_le_of_bound hN f le_rfl fun x y => ?_
    rw [hc x, hc y, sub_self, abs_zero, zero_mul]

/-- **Rieffel Axiom 2 (Subadditivity)**: `L_N(f + g) ≤ L_N(f) + L_N(g)`. -/
theorem stageLipNorm_add_le {N : ℕ} (hN : 0 < N) (f g : StageAlg N) :
    stageLipNorm hN (fun x => f x + g x) ≤ stageLipNorm hN f + stageLipNorm hN g := by
  refine stageLipNorm_le_of_bound hN _
    (add_nonneg (stageLipNorm_nonneg hN f) (stageLipNorm_nonneg hN g)) fun x y => ?_
  have h1 := abs_sub_le_stageLipNorm hN f x y
  have h2 := abs_sub_le_stageLipNorm hN g x y
  have htri : |(f x + g x) - (f y + g y)| ≤ |f x - f y| + |g x - g y| := by
    have : (f x + g x) - (f y + g y) = (f x - f y) + (g x - g y) := by ring
    rw [this]
    exact abs_add_le _ _
  nlinarith

/-- **Rieffel–Latrémolière Axiom 3 (Exact Leibniz Inequality)**:
`L_N(f · g) ≤ ‖f‖_∞ L_N(g) + L_N(f) ‖g‖_∞`. -/
theorem stageLipNorm_leibniz {N : ℕ} (hN : 0 < N) (f g : StageAlg N) :
    stageLipNorm hN (fun x => f x * g x) ≤
      stageSupNorm hN f * stageLipNorm hN g + stageLipNorm hN f * stageSupNorm hN g := by
  refine stageLipNorm_le_of_bound hN _
    (add_nonneg (mul_nonneg (stageSupNorm_nonneg hN f) (stageLipNorm_nonneg hN g))
      (mul_nonneg (stageLipNorm_nonneg hN f) (stageSupNorm_nonneg hN g))) fun x y => ?_
  have hsplit : f x * g x - f y * g y = f x * (g x - g y) + (f x - f y) * g y := by ring
  have htri : |f x * g x - f y * g y| ≤ |f x| * |g x - g y| + |f x - f y| * |g y| := by
    rw [hsplit]
    exact (abs_add_le _ _).trans (by rw [abs_mul, abs_mul])
  have hfx : |f x| ≤ stageSupNorm hN f := abs_le_stageSupNorm hN f x
  have hgy : |g y| ≤ stageSupNorm hN g := abs_le_stageSupNorm hN g y
  have hdg : |g x - g y| ≤ stageLipNorm hN g * torusDist (embedGrid N x) (embedGrid N y) :=
    abs_sub_le_stageLipNorm hN g x y
  have hdf : |f x - f y| ≤ stageLipNorm hN f * torusDist (embedGrid N x) (embedGrid N y) :=
    abs_sub_le_stageLipNorm hN f x y
  have h1 : |f x| * |g x - g y| ≤
      stageSupNorm hN f * (stageLipNorm hN g * torusDist (embedGrid N x) (embedGrid N y)) :=
    mul_le_mul hfx hdg (abs_nonneg _) (stageSupNorm_nonneg hN f)
  have h2 : |f x - f y| * |g y| ≤
      (stageLipNorm hN f * torusDist (embedGrid N x) (embedGrid N y)) * stageSupNorm hN g :=
    mul_le_mul hdf hgy (abs_nonneg _)
      (mul_nonneg (stageLipNorm_nonneg hN f)
        (torusDist_nonneg (embedGrid_bounds_le N x) (embedGrid_bounds_le N y)))
  linarith

/-! ### 3. Scalar State Space `S(A_N)` & Rieffel Monge–Kantorovich Metricization -/

/-- Full scalar state space `S(A_N)`: probability measures on `X_N`. -/
structure ScalarState (N : ℕ) where
  w : GridSite N → ℝ
  w_nonneg : ∀ x, 0 ≤ w x
  sum_w : ∑ x : GridSite N, w x = 1

/-- Scalar pairing `⟨μ, f⟩ = ∑_x μ(x) f(x) ∈ ℝ`. -/
def statePair {N : ℕ} (μ : ScalarState N) (f : StageAlg N) : ℝ :=
  ∑ x : GridSite N, μ.w x * f x

/-- Any `L_N(f) ≤ 1` observable varies by at most `1/2` between any two states. -/
theorem statePair_sub_le_half {N : ℕ} (hN : 0 < N) (μ ν : ScalarState N) (f : StageAlg N)
    (hf : stageLipNorm hN f ≤ 1) :
    |statePair μ f - statePair ν f| ≤ 1 / 2 := by
  have hrepr : statePair μ f - statePair ν f =
      ∑ x : GridSite N, ∑ y : GridSite N, μ.w x * ν.w y * (f x - f y) := by
    unfold statePair
    have h1 : ∑ x : GridSite N, μ.w x * f x =
        ∑ x : GridSite N, ∑ y : GridSite N, μ.w x * ν.w y * f x := by
      refine Finset.sum_congr rfl fun x _ => ?_
      rw [← Finset.sum_mul, ← Finset.mul_sum, ν.sum_w, mul_one]
    have h2 : ∑ y : GridSite N, ν.w y * f y =
        ∑ x : GridSite N, ∑ y : GridSite N, μ.w x * ν.w y * f y := by
      rw [Finset.sum_comm]
      refine Finset.sum_congr rfl fun y _ => ?_
      rw [← Finset.sum_mul, ← Finset.sum_mul, μ.sum_w, one_mul]
    rw [h1, h2, ← Finset.sum_sub_distrib]
    refine Finset.sum_congr rfl fun x _ => ?_
    rw [← Finset.sum_sub_distrib]
    refine Finset.sum_congr rfl fun y _ => ?_
    ring
  rw [hrepr]
  refine (Finset.abs_sum_le_sum_abs _ _).trans ?_
  calc ∑ x : GridSite N, |∑ y : GridSite N, μ.w x * ν.w y * (f x - f y)|
      ≤ ∑ x : GridSite N, ∑ y : GridSite N, |μ.w x * ν.w y * (f x - f y)| :=
        Finset.sum_le_sum fun x _ => Finset.abs_sum_le_sum_abs _ _
    _ ≤ ∑ x : GridSite N, ∑ y : GridSite N, μ.w x * ν.w y * (1 / 2) := by
        refine Finset.sum_le_sum fun x _ => Finset.sum_le_sum fun y _ => ?_
        rw [abs_mul, abs_mul, abs_of_nonneg (μ.w_nonneg x), abs_of_nonneg (ν.w_nonneg y)]
        have hdiff : |f x - f y| ≤ 1 / 2 := by
          have hd := abs_sub_le_stageLipNorm hN f x y
          have hdh := torusDist_le_half (embedGrid N x) (embedGrid N y)
          have hdn := torusDist_nonneg (embedGrid_bounds_le N x) (embedGrid_bounds_le N y)
          nlinarith
        exact mul_le_mul_of_nonneg_left hdiff (mul_nonneg (μ.w_nonneg x) (ν.w_nonneg y))
    _ = 1 / 2 := by
        have : ∑ x : GridSite N, ∑ y : GridSite N, μ.w x * ν.w y * (1 / 2 : ℝ) =
            (∑ x : GridSite N, μ.w x) * (∑ y : GridSite N, ν.w y) * (1 / 2) := by
          rw [Finset.sum_mul, Finset.sum_mul]
          refine Finset.sum_congr rfl fun x _ => ?_
          rw [Finset.mul_sum, Finset.sum_mul]
        rw [this, μ.sum_w, ν.sum_w]
        ring

/-- **Rieffel's Monge–Kantorovich Metric** on the scalar state space `S(A_N)`:
`mk_{L_N}(μ, ν) = sup { |⟨μ, f⟩ - ⟨ν, f⟩| : L_N(f) ≤ 1 }`. -/
def mkDist {N : ℕ} (hN : 0 < N) (μ ν : ScalarState N) : ℝ :=
  sSup { r : ℝ | ∃ f : StageAlg N, stageLipNorm hN f ≤ 1 ∧ r = |statePair μ f - statePair ν f| }

theorem mkDist_bddAbove {N : ℕ} (hN : 0 < N) (μ ν : ScalarState N) :
    BddAbove { r : ℝ | ∃ f : StageAlg N, stageLipNorm hN f ≤ 1 ∧
      r = |statePair μ f - statePair ν f| } :=
  ⟨1 / 2, by rintro r ⟨f, hf, rfl⟩; exact statePair_sub_le_half hN μ ν f hf⟩

theorem mkDist_nonempty {N : ℕ} (hN : 0 < N) (μ ν : ScalarState N) :
    { r : ℝ | ∃ f : StageAlg N, stageLipNorm hN f ≤ 1 ∧
      r = |statePair μ f - statePair ν f| }.Nonempty := by
  refine ⟨0, fun _ => 0, ?_, ?_⟩
  · have h0 : stageLipNorm hN (fun _ => 0) = 0 :=
      (stageLipNorm_eq_zero_iff_const hN _).mpr ⟨0, fun _ => rfl⟩
    linarith
  · simp [statePair]

theorem mkDist_le_half {N : ℕ} (hN : 0 < N) (μ ν : ScalarState N) :
    mkDist hN μ ν ≤ 1 / 2 :=
  csSup_le (mkDist_nonempty hN μ ν) (by rintro r ⟨f, hf, rfl⟩; exact statePair_sub_le_half hN μ ν f hf)

theorem mkDist_nonneg {N : ℕ} (hN : 0 < N) (μ ν : ScalarState N) :
    0 ≤ mkDist hN μ ν := by
  refine le_csSup (mkDist_bddAbove hN μ ν) ?_
  refine ⟨fun _ => 0, ?_, ?_⟩
  · have h0 : stageLipNorm hN (fun _ => 0) = 0 :=
      (stageLipNorm_eq_zero_iff_const hN _).mpr ⟨0, fun _ => rfl⟩
    linarith
  · simp [statePair]

theorem mkDist_self {N : ℕ} (hN : 0 < N) (μ : ScalarState N) :
    mkDist hN μ μ = 0 := by
  apply le_antisymm _ (mkDist_nonneg hN μ μ)
  refine csSup_le (mkDist_nonempty hN μ μ) ?_
  rintro r ⟨f, _, rfl⟩
  simp

theorem mkDist_symm {N : ℕ} (hN : 0 < N) (μ ν : ScalarState N) :
    mkDist hN μ ν = mkDist hN ν μ := by
  unfold mkDist
  congr 1
  ext r
  simp [abs_sub_comm]

theorem mkDist_triangle {N : ℕ} (hN : 0 < N) (μ ρ ν : ScalarState N) :
    mkDist hN μ ν ≤ mkDist hN μ ρ + mkDist hN ρ ν := by
  refine csSup_le (mkDist_nonempty hN μ ν) ?_
  rintro r ⟨f, hf, rfl⟩
  have h1 : |statePair μ f - statePair ρ f| ≤ mkDist hN μ ρ :=
    le_csSup (mkDist_bddAbove hN μ ρ) ⟨f, hf, rfl⟩
  have h2 : |statePair ρ f - statePair ν f| ≤ mkDist hN ρ ν :=
    le_csSup (mkDist_bddAbove hN ρ ν) ⟨f, hf, rfl⟩
  exact (abs_sub_le _ _ _).trans (add_le_add h1 h2)

theorem grid_spacing {N : ℕ} (hN : 0 < N) (x y : GridSite N) (hxy : x ≠ y) :
    1 / (N : ℝ) ≤ torusDist (embedGrid N x) (embedGrid N y) := by
  have hNr : (0 : ℝ) < (N : ℝ) := by exact_mod_cast hN
  have hex : ∃ r : Fin 4, x r ≠ y r := by
    by_contra hall
    push Not at hall
    exact hxy (funext hall)
  obtain ⟨r, hr⟩ := hex
  refine le_trans ?_ (circleDist_le_torusDist (embedGrid N x) (embedGrid N y) r)
  unfold circleDist embedGrid gridCoord
  have hdiff_int : (1 : ℝ) ≤ |(x r : ℝ) - (y r : ℝ)| := by
    have hne : (x r : ℤ) ≠ (y r : ℤ) := by
      intro heq
      exact hr (Fin.ext (by exact_mod_cast heq))
    have h1 : (1 : ℤ) ≤ |(x r : ℤ) - (y r : ℤ)| :=
      Int.one_le_abs (sub_ne_zero.mpr hne)
    exact_mod_cast h1
  have hdiff_le : |(x r : ℝ) - (y r : ℝ)| ≤ (N : ℝ) - 1 := by
    have hx1 : (x r : ℝ) ≤ (N : ℝ) - 1 := by
      have : (x r).val + 1 ≤ N := (x r).isLt
      have : ((x r).val : ℝ) + 1 ≤ (N : ℝ) := by exact_mod_cast this
      linarith
    have hy1 : (y r : ℝ) ≤ (N : ℝ) - 1 := by
      have : (y r).val + 1 ≤ N := (y r).isLt
      have : ((y r).val : ℝ) + 1 ≤ (N : ℝ) := by exact_mod_cast this
      linarith
    have hx0 : (0 : ℝ) ≤ (x r : ℝ) := Nat.cast_nonneg _
    have hy0 : (0 : ℝ) ≤ (y r : ℝ) := Nat.cast_nonneg _
    rw [abs_le]
    constructor <;> linarith
  have hdiv : |(x r : ℝ) / (N : ℝ) - (y r : ℝ) / (N : ℝ)| =
      |(x r : ℝ) - (y r : ℝ)| / (N : ℝ) := by
    rw [← sub_div, abs_div, abs_of_pos hNr]
  rw [hdiv]
  refine le_min ?_ ?_
  · exact div_le_div_of_nonneg_right hdiff_int hNr.le
  · have : 1 - |(x r : ℝ) - (y r : ℝ)| / (N : ℝ) =
        ((N : ℝ) - |(x r : ℝ) - (y r : ℝ)|) / (N : ℝ) := by field_simp
    rw [this]
    exact div_le_div_of_nonneg_right (by linarith) hNr.le

/-- **Weak-* Metricization Lower Bound**: for every grid site `x₀`,
`|μ(x₀) - ν(x₀)| / N ≤ mk_{L_N}(μ, ν)`. In particular, `mk_{L_N}(μ, ν) = 0 ↔ μ = ν`! -/
theorem mkDist_separates_states {N : ℕ} (hN : 0 < N) (μ ν : ScalarState N) (x₀ : GridSite N) :
    |μ.w x₀ - ν.w x₀| / (N : ℝ) ≤ mkDist hN μ ν := by
  have hNr : (0 : ℝ) < (N : ℝ) := by exact_mod_cast hN
  let f : StageAlg N := fun x => if x = x₀ then 1 / (N : ℝ) else 0
  have hf_lip : stageLipNorm hN f ≤ 1 := by
    refine stageLipNorm_le_of_bound hN f zero_le_one fun x y => ?_
    by_cases hxy : x = y
    · subst hxy; simp [torusDist_self]
    · have hsep : 1 / (N : ℝ) ≤ torusDist (embedGrid N x) (embedGrid N y) := by
        exact grid_spacing hN x y hxy
      have hfg : |f x - f y| ≤ 1 / (N : ℝ) := by
        dsimp only [f]
        split_ifs <;> simp
      linarith
  have hval : |statePair μ f - statePair ν f| = |μ.w x₀ - ν.w x₀| / (N : ℝ) := by
    have hμ : statePair μ f = μ.w x₀ * (1 / (N : ℝ)) := by
      simp [statePair, f]
    have hν : statePair ν f = ν.w x₀ * (1 / (N : ℝ)) := by
      simp [statePair, f]
    rw [hμ, hν, ← sub_mul, abs_mul, abs_of_pos (div_pos one_pos hNr), mul_one_div]
  rw [← hval]
  exact le_csSup (mkDist_bddAbove hN μ ν) ⟨f, hf_lip, rfl⟩

/-- `mk_{L_N}` is a genuine metric on `S(A_N)`: `mk_{L_N}(μ, ν) = 0 ↔ μ = ν`. -/
theorem mkDist_eq_zero_iff {N : ℕ} (hN : 0 < N) (μ ν : ScalarState N) :
    mkDist hN μ ν = 0 ↔ μ.w = ν.w := by
  constructor
  · intro h0
    funext x₀
    have hle := mkDist_separates_states hN μ ν x₀
    rw [h0] at hle
    have hNr : (0 : ℝ) < (N : ℝ) := by exact_mod_cast hN
    have habs : |μ.w x₀ - ν.w x₀| ≤ 0 := by
      have := (div_le_iff₀ hNr).mp hle
      linarith
    exact sub_eq_zero.mp (abs_eq_zero.mp (le_antisymm habs (abs_nonneg _)))
  · intro heq
    have : μ = ν := by
      cases μ; cases ν; simp only [ScalarState.mk.injEq]; exact heq
    subst this
    exact mkDist_self hN μ

theorem stageLipNorm_smul {N : ℕ} (hN : 0 < N) (a : ℝ) (f : StageAlg N) :
    stageLipNorm hN (fun x => a * f x) = |a| * stageLipNorm hN f := by
  apply le_antisymm
  · refine stageLipNorm_le_of_bound hN _
      (mul_nonneg (abs_nonneg _) (stageLipNorm_nonneg hN f)) fun x y => ?_
    rw [← mul_sub, abs_mul, mul_assoc]
    exact mul_le_mul_of_nonneg_left (abs_sub_le_stageLipNorm hN f x y) (abs_nonneg a)
  · obtain ⟨p, _, hp⟩ := Finset.exists_mem_eq_sup' (s := Finset.univ)
      ⟨(fun _ => ⟨0, hN⟩, fun _ => ⟨0, hN⟩), Finset.mem_univ _⟩ (gridSlope f)
    refine le_trans ?_ (Finset.le_sup' (gridSlope (fun x => a * f x)) (Finset.mem_univ p))
    unfold stageLipNorm
    rw [hp]
    unfold gridSlope
    split_ifs
    · simp
    · rw [← mul_sub, abs_mul, mul_div_assoc]

/-- Subtracting a single reference reading removes the arbitrary constant
in each observable. Together with the site test this controls both directions
of convergence on every fixed finite probability simplex. -/
theorem mkDist_le_half_l1 {N : ℕ} (hN : 0 < N) (μ ν : ScalarState N) :
    mkDist hN μ ν ≤ (∑ x, |μ.w x - ν.w x|) * (1 / 2) := by
  refine csSup_le (mkDist_nonempty hN μ ν) ?_
  rintro _ ⟨f, hf, rfl⟩
  let z : GridSite N := fun _ => ⟨0, hN⟩
  have hrepr : statePair μ f - statePair ν f =
      ∑ x, (μ.w x - ν.w x) * (f x - f z) := by
    simp only [statePair, mul_sub, sub_mul, Finset.sum_sub_distrib, ← Finset.sum_mul,
      μ.sum_w, ν.sum_w, sub_self, sub_zero]
  rw [hrepr, Finset.sum_mul]
  refine (Finset.abs_sum_le_sum_abs _ _).trans (Finset.sum_le_sum fun x _ => ?_)
  rw [abs_mul]
  apply mul_le_mul_of_nonneg_left _ (abs_nonneg _)
  refine (abs_sub_le_stageLipNorm hN f x z).trans ?_
  exact (mul_le_of_le_one_left
    (torusDist_nonneg (embedGrid_bounds_le N x) (embedGrid_bounds_le N z)) hf).trans
      (torusDist_le_half _ _)

/-! ### 4. Product comparisons and McShane–Whitney lifts -/

/-- State on the direct-sum tunnel algebra `D = A_N × A_M`. -/
structure TunnelState (N M : ℕ) where
  w1 : GridSite N → ℝ
  w2 : GridSite M → ℝ
  w1_nonneg : ∀ x, 0 ≤ w1 x
  w2_nonneg : ∀ y, 0 ≤ w2 y
  sum_eq_one : (∑ x : GridSite N, w1 x) + (∑ y : GridSite M, w2 y) = 1

/-- Pairing of a tunnel state `ρ ∈ S(A_N × A_M)` with `(f, g) ∈ A_N × A_M`. -/
def tunnelPair {N M : ℕ} (ρ : TunnelState N M) (f : StageAlg N) (g : StageAlg M) : ℝ :=
  (∑ x : GridSite N, ρ.w1 x * f x) + (∑ y : GridSite M, ρ.w2 y * g y)

/-- Pullback of a state `μ ∈ S(A_N)` along `π₁ : A_N × A_M → A_N`. -/
def pullbackLeft {N M : ℕ} (μ : ScalarState N) : TunnelState N M where
  w1 := μ.w
  w2 := fun _ => 0
  w1_nonneg := μ.w_nonneg
  w2_nonneg := fun _ => le_rfl
  sum_eq_one := by simp [μ.sum_w]

/-- Pullback of a state `ν ∈ S(A_M)` along `π₂ : A_N × A_M → A_M`. -/
def pullbackRight {N M : ℕ} (ν : ScalarState M) : TunnelState N M where
  w1 := fun _ => 0
  w2 := ν.w
  w1_nonneg := fun _ => le_rfl
  w2_nonneg := ν.w_nonneg
  sum_eq_one := by simp [ν.sum_w]

/-- A product comparison with a nonnegative Leibniz bound, exact
projection quotients and a common error bound for both state transfers.
The state on the receiving side must be fixed before choosing f and g.
No extra regularity of an arbitrary lipD is assumed. -/
structure AdmissibleLatremoliereTunnel {N M : ℕ} (hN : 0 < N) (hM : 0 < M) where
  lipD : StageAlg N → StageAlg M → ℝ
  lipD_nonneg : ∀ f g, 0 ≤ lipD f g
  lipD_leibniz : ∀ f1 g1 f2 g2,
    lipD (fun x => f1 x * f2 x) (fun y => g1 y * g2 y) ≤
      max (stageSupNorm hN f1) (stageSupNorm hM g1) * lipD f2 g2 +
      lipD f1 g1 * max (stageSupNorm hN f2) (stageSupNorm hM g2)
  quotient_left_ge : ∀ f g, stageLipNorm hN f ≤ lipD f g
  quotient_right_ge : ∀ f g, stageLipNorm hM g ≤ lipD f g
  quotient_left_lift : ∀ f : StageAlg N, ∃ g : StageAlg M, lipD f g = stageLipNorm hN f
  quotient_right_lift : ∀ g : StageAlg M, ∃ f : StageAlg N, lipD f g = stageLipNorm hM g
  extent : ℝ
  extent_nonneg : 0 ≤ extent
  reach_left : ∀ ρ : TunnelState N M, ∃ μ : ScalarState N,
    ∀ f g, lipD f g ≤ 1 → |tunnelPair ρ f g - tunnelPair (pullbackLeft μ) f g| ≤ extent
  reach_right : ∀ ρ : TunnelState N M, ∃ ν : ScalarState M,
    ∀ f g, lipD f g ≤ 1 → |tunnelPair ρ f g - tunnelPair (pullbackRight ν) f g| ≤ extent

/-- Infimum of the declared error bounds for the comparison class above. -/
def latremolierePropinquity {N M : ℕ} (hN : 0 < N) (hM : 0 < M) : ℝ :=
  sInf { r : ℝ | ∃ τ : AdmissibleLatremoliereTunnel hN hM, r = τ.extent }

theorem latremolierePropinquity_nonneg {N M : ℕ} (hN : 0 < N) (hM : 0 < M) :
    0 ≤ latremolierePropinquity hN hM := by
  refine Real.sInf_nonneg ?_
  rintro r ⟨τ, rfl⟩
  exact τ.extent_nonneg

theorem latremolierePropinquity_le_of_tunnel {N M : ℕ} (hN : 0 < N) (hM : 0 < M)
    (τ : AdmissibleLatremoliereTunnel hN hM) :
    latremolierePropinquity hN hM ≤ τ.extent := by
  refine csInf_le ⟨0, ?_⟩ ⟨τ, rfl⟩
  rintro r ⟨σ, rfl⟩
  exact σ.extent_nonneg

/-! ### 5. Explicit McShane–Whitney Tunnel Construction & Exact `1 / min(N, M)` Bound -/

/-- Cross-stage slope `(f(x) - g(y)) / (d_{𝕋⁴}(ι_N(x), ι_M(y)) + ε)`. -/
def crossSlope {N M : ℕ} (ε : ℝ) (f : StageAlg N) (g : StageAlg M)
    (p : GridSite N × GridSite M) : ℝ :=
  |f p.1 - g p.2| / (torusDist (embedGrid N p.1) (embedGrid M p.2) + ε)

/-- Explicit tunnel Lip-norm `L_D^ε(f, g)` on `A_N × A_M`. -/
def explicitTunnelLip {N M : ℕ} (hN : 0 < N) (hM : 0 < M) (ε : ℝ)
    (f : StageAlg N) (g : StageAlg M) : ℝ :=
  max (max (stageLipNorm hN f) (stageLipNorm hM g))
    (Finset.univ.sup' ⟨(fun _ => ⟨0, hN⟩, fun _ => ⟨0, hM⟩), Finset.mem_univ _⟩
      (crossSlope ε f g))

/-- Finite McShane–Whitney extension of `f : X_N → ℝ` to `X_M`:
`g_f(y) = inf_{x ∈ X_N} (f(x) + L_N(f) · d_{𝕋⁴}(ι_N(x), ι_M(y)))`. -/
def mcShaneRight {N M : ℕ} (hN : 0 < N) (f : StageAlg N) : StageAlg M :=
  fun y => Finset.univ.inf' ⟨fun _ => ⟨0, hN⟩, Finset.mem_univ _⟩
    (fun x : GridSite N => f x + stageLipNorm hN f * torusDist (embedGrid N x) (embedGrid M y))

/-- Symmetric McShane–Whitney extension of `g : X_M → ℝ` to `X_N`. -/
def mcShaneLeft {N M : ℕ} (hM : 0 < M) (g : StageAlg M) : StageAlg N :=
  fun x => Finset.univ.inf' ⟨fun _ => ⟨0, hM⟩, Finset.mem_univ _⟩
    (fun y : GridSite M => g y + stageLipNorm hM g * torusDist (embedGrid N x) (embedGrid M y))

theorem mcShaneRight_lip_le {N M : ℕ} (hN : 0 < N) (hM : 0 < M) (f : StageAlg N) :
    stageLipNorm hM (mcShaneRight hN f) ≤ stageLipNorm hN f := by
  refine stageLipNorm_le_of_bound hM _ (stageLipNorm_nonneg hN f) fun y1 y2 => ?_
  have hbound : ∀ a b : GridSite M,
      mcShaneRight hN f a - mcShaneRight hN f b ≤
        stageLipNorm hN f * torusDist (embedGrid M a) (embedGrid M b) := by
    intro a b
    rw [sub_le_iff_le_add]
    have hinf : ∀ x : GridSite N,
        mcShaneRight hN f a ≤
          f x + stageLipNorm hN f * torusDist (embedGrid N x) (embedGrid M b) +
          stageLipNorm hN f * torusDist (embedGrid M a) (embedGrid M b) := by
      intro x
      have h1 : mcShaneRight hN f a ≤
          f x + stageLipNorm hN f * torusDist (embedGrid N x) (embedGrid M a) :=
        Finset.inf'_le _ (Finset.mem_univ x)
      have htri := torusDist_triangle (embedGrid_bounds_le N x)
        (embedGrid_bounds_le M b) (embedGrid_bounds_le M a)
      rw [torusDist_symm (embedGrid M b) (embedGrid M a)] at htri
      have hL := stageLipNorm_nonneg hN f
      nlinarith
    have hle_inf : mcShaneRight hN f a - stageLipNorm hN f * torusDist (embedGrid M a) (embedGrid M b) ≤
        mcShaneRight hN f b := by
      unfold mcShaneRight
      refine Finset.le_inf' ⟨fun _ => ⟨0, hN⟩, Finset.mem_univ _⟩ _ fun x _ => ?_
      have := hinf x
      unfold mcShaneRight at this
      linarith
    linarith
  rw [abs_le]
  constructor
  · have := hbound y2 y1
    rw [torusDist_symm] at this
    linarith
  · exact hbound y1 y2

theorem mcShaneRight_cross_le {N M : ℕ} (hN : 0 < N) (f : StageAlg N)
    (x : GridSite N) (y : GridSite M) :
    |f x - mcShaneRight hN f y| ≤
      stageLipNorm hN f * torusDist (embedGrid N x) (embedGrid M y) := by
  rw [abs_le]
  constructor
  · have h1 : mcShaneRight hN f y ≤
        f x + stageLipNorm hN f * torusDist (embedGrid N x) (embedGrid M y) :=
      Finset.inf'_le _ (Finset.mem_univ x)
    linarith
  · have h2 : ∀ x' : GridSite N,
        f x - stageLipNorm hN f * torusDist (embedGrid N x) (embedGrid M y) ≤
          f x' + stageLipNorm hN f * torusDist (embedGrid N x') (embedGrid M y) := by
      intro x'
      have hlip := abs_sub_le_stageLipNorm hN f x x'
      have htri := torusDist_triangle (embedGrid_bounds_le N x)
        (embedGrid_bounds_le M y) (embedGrid_bounds_le N x')
      rw [torusDist_symm (embedGrid M y) (embedGrid N x')] at htri
      have hL := stageLipNorm_nonneg hN f
      have hfxx' : f x - f x' ≤ stageLipNorm hN f * torusDist (embedGrid N x) (embedGrid N x') :=
        (le_abs_self _).trans hlip
      nlinarith
    have hle_inf : f x - stageLipNorm hN f * torusDist (embedGrid N x) (embedGrid M y) ≤
        mcShaneRight hN f y := by
      unfold mcShaneRight
      exact Finset.le_inf' ⟨fun _ => ⟨0, hN⟩, Finset.mem_univ _⟩ _ fun x' _ => h2 x'
    linarith

theorem mcShaneLeft_lip_le {N M : ℕ} (hN : 0 < N) (hM : 0 < M) (g : StageAlg M) :
    stageLipNorm hN (mcShaneLeft hM g) ≤ stageLipNorm hM g := by
  refine stageLipNorm_le_of_bound hN _ (stageLipNorm_nonneg hM g) fun x1 x2 => ?_
  have hbound : ∀ a b : GridSite N,
      mcShaneLeft hM g a - mcShaneLeft hM g b ≤
        stageLipNorm hM g * torusDist (embedGrid N a) (embedGrid N b) := by
    intro a b
    rw [sub_le_iff_le_add]
    have hinf : ∀ y : GridSite M,
        mcShaneLeft hM g a ≤
          g y + stageLipNorm hM g * torusDist (embedGrid N b) (embedGrid M y) +
          stageLipNorm hM g * torusDist (embedGrid N a) (embedGrid N b) := by
      intro y
      have h1 : mcShaneLeft hM g a ≤
          g y + stageLipNorm hM g * torusDist (embedGrid N a) (embedGrid M y) :=
        Finset.inf'_le _ (Finset.mem_univ y)
      have htri := torusDist_triangle (embedGrid_bounds_le N a)
        (embedGrid_bounds_le N b) (embedGrid_bounds_le M y)
      have hL := stageLipNorm_nonneg hM g
      nlinarith
    have hle_inf : mcShaneLeft hM g a - stageLipNorm hM g * torusDist (embedGrid N a) (embedGrid N b) ≤
        mcShaneLeft hM g b := by
      unfold mcShaneLeft
      refine Finset.le_inf' ⟨fun _ => ⟨0, hM⟩, Finset.mem_univ _⟩ _ fun y _ => ?_
      have := hinf y
      unfold mcShaneLeft at this
      linarith
    linarith
  rw [abs_le]
  constructor
  · have := hbound x2 x1
    rw [torusDist_symm] at this
    linarith
  · exact hbound x1 x2

theorem mcShaneLeft_cross_le {N M : ℕ} (hM : 0 < M) (g : StageAlg M)
    (x : GridSite N) (y : GridSite M) :
    |mcShaneLeft hM g x - g y| ≤
      stageLipNorm hM g * torusDist (embedGrid N x) (embedGrid M y) := by
  rw [abs_le]
  constructor
  · have h2 : ∀ y' : GridSite M,
        g y - stageLipNorm hM g * torusDist (embedGrid N x) (embedGrid M y) ≤
          g y' + stageLipNorm hM g * torusDist (embedGrid N x) (embedGrid M y') := by
      intro y'
      have hlip := abs_sub_le_stageLipNorm hM g y y'
      have htri := torusDist_triangle (embedGrid_bounds_le M y)
        (embedGrid_bounds_le N x) (embedGrid_bounds_le M y')
      rw [torusDist_symm (embedGrid M y) (embedGrid N x)] at htri
      have hL := stageLipNorm_nonneg hM g
      have hgyy' : g y - g y' ≤ stageLipNorm hM g * torusDist (embedGrid M y) (embedGrid M y') :=
        (le_abs_self _).trans hlip
      nlinarith
    have hle_inf : g y - stageLipNorm hM g * torusDist (embedGrid N x) (embedGrid M y) ≤
        mcShaneLeft hM g x := by
      unfold mcShaneLeft
      exact Finset.le_inf' ⟨fun _ => ⟨0, hM⟩, Finset.mem_univ _⟩ _ fun y' _ => h2 y'
    linarith
  · have h1 : mcShaneLeft hM g x ≤
        g y + stageLipNorm hM g * torusDist (embedGrid N x) (embedGrid M y) :=
      Finset.inf'_le _ (Finset.mem_univ y)
    linarith

/-- Use any certified covering radii. On identical grids these can both be zero. -/
def tunnelOfCover {N M : ℕ} (hN : 0 < N) (hM : 0 < M) (ε : ℝ) (hε : 0 < ε)
    (a b : ℝ) (ha : 0 ≤ a) (hb : 0 ≤ b)
    (nearp : ∀ y : GridSite M, ∃ x : GridSite N, torusDist (embedGrid M y) (embedGrid N x) ≤ a)
    (nearq : ∀ x : GridSite N, ∃ y : GridSite M, torusDist (embedGrid N x) (embedGrid M y) ≤ b) :
    AdmissibleLatremoliereTunnel hN hM where
  lipD := explicitTunnelLip hN hM ε
  lipD_nonneg f g := (stageLipNorm_nonneg hN f).trans ((le_max_left _ _).trans (le_max_left _ _))
  lipD_leibniz f1 g1 f2 g2 := by
    let M1 := max (stageSupNorm hN f1) (stageSupNorm hM g1)
    let M2 := max (stageSupNorm hN f2) (stageSupNorm hM g2)
    have hM1_nn : 0 ≤ M1 := (stageSupNorm_nonneg hN f1).trans (le_max_left _ _)
    have hM2_nn : 0 ≤ M2 := (stageSupNorm_nonneg hN f2).trans (le_max_left _ _)
    have hL1_nn : 0 ≤ explicitTunnelLip hN hM ε f1 g1 :=
      (stageLipNorm_nonneg hN f1).trans ((le_max_left _ _).trans (le_max_left _ _))
    have hL2_nn : 0 ≤ explicitTunnelLip hN hM ε f2 g2 :=
      (stageLipNorm_nonneg hN f2).trans ((le_max_left _ _).trans (le_max_left _ _))
    unfold explicitTunnelLip
    refine max_le (max_le ?_ ?_) ?_
    · refine (stageLipNorm_leibniz hN f1 f2).trans ?_
      have hf1 : stageSupNorm hN f1 ≤ M1 := le_max_left _ _
      have hf2 : stageSupNorm hN f2 ≤ M2 := le_max_left _ _
      have hLf1 : stageLipNorm hN f1 ≤ explicitTunnelLip hN hM ε f1 g1 :=
        (le_max_left _ _).trans (le_max_left _ _)
      have hLf2 : stageLipNorm hN f2 ≤ explicitTunnelLip hN hM ε f2 g2 :=
        (le_max_left _ _).trans (le_max_left _ _)
      exact add_le_add
        (mul_le_mul hf1 hLf2 (stageLipNorm_nonneg hN f2) hM1_nn)
        (mul_le_mul hLf1 hf2 (stageSupNorm_nonneg hN f2) hL1_nn)
    · refine (stageLipNorm_leibniz hM g1 g2).trans ?_
      have hg1 : stageSupNorm hM g1 ≤ M1 := le_max_right _ _
      have hg2 : stageSupNorm hM g2 ≤ M2 := le_max_right _ _
      have hLg1 : stageLipNorm hM g1 ≤ explicitTunnelLip hN hM ε f1 g1 :=
        (le_max_right _ _).trans (le_max_left _ _)
      have hLg2 : stageLipNorm hM g2 ≤ explicitTunnelLip hN hM ε f2 g2 :=
        (le_max_right _ _).trans (le_max_left _ _)
      exact add_le_add
        (mul_le_mul hg1 hLg2 (stageLipNorm_nonneg hM g2) hM1_nn)
        (mul_le_mul hLg1 hg2 (stageSupNorm_nonneg hM g2) hL1_nn)
    · rw [Finset.sup'_le_iff]
      rintro ⟨x, y⟩ _
      unfold crossSlope
      have hden : 0 < torusDist (embedGrid N x) (embedGrid M y) + ε :=
        add_pos_of_nonneg_of_pos
          (torusDist_nonneg (embedGrid_bounds_le N x) (embedGrid_bounds_le M y)) hε
      rw [div_le_iff₀ hden]
      have hsplit : f1 x * f2 x - g1 y * g2 y =
          f1 x * (f2 x - g2 y) + (f1 x - g1 y) * g2 y := by ring
      have htri : |f1 x * f2 x - g1 y * g2 y| ≤
          |f1 x| * |f2 x - g2 y| + |f1 x - g1 y| * |g2 y| := by
        rw [hsplit]
        exact (abs_add_le _ _).trans (by rw [abs_mul, abs_mul])
      have hc1 : |f1 x - g1 y| ≤
          explicitTunnelLip hN hM ε f1 g1 * (torusDist (embedGrid N x) (embedGrid M y) + ε) := by
        have hle : crossSlope ε f1 g1 (x, y) ≤ explicitTunnelLip hN hM ε f1 g1 :=
          (Finset.le_sup' (crossSlope ε f1 g1) (Finset.mem_univ (x, y))).trans (le_max_right _ _)
        exact (div_le_iff₀ hden).mp hle
      have hc2 : |f2 x - g2 y| ≤
          explicitTunnelLip hN hM ε f2 g2 * (torusDist (embedGrid N x) (embedGrid M y) + ε) := by
        have hle : crossSlope ε f2 g2 (x, y) ≤ explicitTunnelLip hN hM ε f2 g2 :=
          (Finset.le_sup' (crossSlope ε f2 g2) (Finset.mem_univ (x, y))).trans (le_max_right _ _)
        exact (div_le_iff₀ hden).mp hle
      have hfx1 : |f1 x| ≤ M1 := (abs_le_stageSupNorm hN f1 x).trans (le_max_left _ _)
      have hgy2 : |g2 y| ≤ M2 := (abs_le_stageSupNorm hM g2 y).trans (le_max_right _ _)
      have h1 : |f1 x| * |f2 x - g2 y| ≤
          M1 * (explicitTunnelLip hN hM ε f2 g2 *
            (torusDist (embedGrid N x) (embedGrid M y) + ε)) :=
        mul_le_mul hfx1 hc2 (abs_nonneg _) hM1_nn
      have h2 : |f1 x - g1 y| * |g2 y| ≤
          (explicitTunnelLip hN hM ε f1 g1 *
            (torusDist (embedGrid N x) (embedGrid M y) + ε)) * M2 :=
        mul_le_mul hc1 hgy2 (abs_nonneg _) (mul_nonneg hL1_nn hden.le)
      change |f1 x * f2 x - g1 y * g2 y| ≤
        (M1 * explicitTunnelLip hN hM ε f2 g2 + explicitTunnelLip hN hM ε f1 g1 * M2) *
          (torusDist (embedGrid N x) (embedGrid M y) + ε)
      linarith
  quotient_left_ge f g := (le_max_left _ _).trans (le_max_left _ _)
  quotient_right_ge f g := (le_max_right _ _).trans (le_max_left _ _)
  quotient_left_lift f := by
    refine ⟨mcShaneRight hN f, le_antisymm ?_ ((le_max_left _ _).trans (le_max_left _ _))⟩
    unfold explicitTunnelLip
    refine max_le (max_le le_rfl (mcShaneRight_lip_le hN hM f)) ?_
    rw [Finset.sup'_le_iff]
    rintro ⟨x, y⟩ _
    unfold crossSlope
    have hden : 0 < torusDist (embedGrid N x) (embedGrid M y) + ε :=
      add_pos_of_nonneg_of_pos
        (torusDist_nonneg (embedGrid_bounds_le N x) (embedGrid_bounds_le M y)) hε
    rw [div_le_iff₀ hden]
    exact (mcShaneRight_cross_le hN f x y).trans
      (mul_le_mul_of_nonneg_left (by linarith) (stageLipNorm_nonneg hN f))
  quotient_right_lift g := by
    refine ⟨mcShaneLeft hM g, le_antisymm ?_ ((le_max_right _ _).trans (le_max_left _ _))⟩
    unfold explicitTunnelLip
    refine max_le (max_le (mcShaneLeft_lip_le hN hM g) le_rfl) ?_
    rw [Finset.sup'_le_iff]
    rintro ⟨x, y⟩ _
    unfold crossSlope
    have hden : 0 < torusDist (embedGrid N x) (embedGrid M y) + ε :=
      add_pos_of_nonneg_of_pos
        (torusDist_nonneg (embedGrid_bounds_le N x) (embedGrid_bounds_le M y)) hε
    rw [div_le_iff₀ hden]
    exact (mcShaneLeft_cross_le hM g x y).trans
      (mul_le_mul_of_nonneg_left (by linarith) (stageLipNorm_nonneg hM g))
  extent := max a b + ε
  extent_nonneg := by positivity
  reach_left ρ := by
    choose p hp using nearp
    let μ : ScalarState N :=
      { w := fun x => ρ.w1 x + ∑ y : GridSite M, if p y = x then ρ.w2 y else 0
        w_nonneg := fun x => add_nonneg (ρ.w1_nonneg x)
          (Finset.sum_nonneg fun y _ => by split_ifs; exacts [ρ.w2_nonneg y, le_rfl])
        sum_w := by
          rw [Finset.sum_add_distrib, Finset.sum_comm]
          simp [ρ.sum_eq_one] }
    refine ⟨μ, fun f g hfg => ?_⟩
    have hdiff : tunnelPair ρ f g - tunnelPair (pullbackLeft μ) f g =
        ∑ y : GridSite M, ρ.w2 y * (g y - f (p y)) := by
      unfold tunnelPair pullbackLeft
      simp only [μ, zero_mul, Finset.sum_const_zero, add_zero, add_mul, Finset.sum_add_distrib]
      have hswap : ∑ x : GridSite N, (∑ y : GridSite M, if p y = x then ρ.w2 y else 0) * f x =
          ∑ y : GridSite M, ρ.w2 y * f (p y) := by
        simp_rw [Finset.sum_mul, ite_mul, zero_mul]
        rw [Finset.sum_comm]
        simp
      rw [hswap]
      have : (∑ x : GridSite N, ρ.w1 x * f x) + (∑ y : GridSite M, ρ.w2 y * g y) -
          ((∑ x : GridSite N, ρ.w1 x * f x) + (∑ y : GridSite M, ρ.w2 y * f (p y))) =
          (∑ y : GridSite M, ρ.w2 y * g y) - (∑ y : GridSite M, ρ.w2 y * f (p y)) := by ring
      rw [this, ← Finset.sum_sub_distrib]
      refine Finset.sum_congr rfl fun y _ => by ring
    rw [hdiff]
    refine (Finset.abs_sum_le_sum_abs _ _).trans ?_
    have hw2_sum : ∑ y : GridSite M, ρ.w2 y ≤ 1 := by
      have hw1_nn : 0 ≤ ∑ x : GridSite N, ρ.w1 x := Finset.sum_nonneg fun x _ => ρ.w1_nonneg x
      linarith [ρ.sum_eq_one]
    calc ∑ y : GridSite M, |ρ.w2 y * (g y - f (p y))|
        ≤ ∑ y : GridSite M, ρ.w2 y * (a + ε) := by
          refine Finset.sum_le_sum fun y _ => ?_
          rw [abs_mul, abs_of_nonneg (ρ.w2_nonneg y), abs_sub_comm]
          have hden : 0 < torusDist (embedGrid N (p y)) (embedGrid M y) + ε :=
            add_pos_of_nonneg_of_pos
              (torusDist_nonneg (embedGrid_bounds_le N (p y)) (embedGrid_bounds_le M y)) hε
          have hcs : crossSlope ε f g (p y, y) ≤ 1 :=
            ((Finset.le_sup' (crossSlope ε f g) (Finset.mem_univ (p y, y))).trans
              (le_max_right _ _)).trans hfg
          have hfg_y : |f (p y) - g y| ≤ torusDist (embedGrid N (p y)) (embedGrid M y) + ε := by
            have := (div_le_iff₀ hden).mp hcs
            linarith
          have hpy : torusDist (embedGrid N (p y)) (embedGrid M y) ≤ a := by
            rw [torusDist_symm]; exact hp y
          exact mul_le_mul_of_nonneg_left (by linarith) (ρ.w2_nonneg y)
      _ = (∑ y : GridSite M, ρ.w2 y) * (a + ε) := by rw [← Finset.sum_mul]
      _ ≤ 1 * (a + ε) :=
          mul_le_mul_of_nonneg_right hw2_sum (by positivity)
      _ ≤ max a b + ε := by
          rw [one_mul]; linarith [le_max_left a b]
  reach_right ρ := by
    choose q hq using nearq
    let ν : ScalarState M :=
      { w := fun y => ρ.w2 y + ∑ x : GridSite N, if q x = y then ρ.w1 x else 0
        w_nonneg := fun y => add_nonneg (ρ.w2_nonneg y)
          (Finset.sum_nonneg fun x _ => by split_ifs; exacts [ρ.w1_nonneg x, le_rfl])
        sum_w := by
          rw [Finset.sum_add_distrib, Finset.sum_comm]
          simp [add_comm, ρ.sum_eq_one] }
    refine ⟨ν, fun f g hfg => ?_⟩
    have hdiff : tunnelPair ρ f g - tunnelPair (pullbackRight ν) f g =
        ∑ x : GridSite N, ρ.w1 x * (f x - g (q x)) := by
      unfold tunnelPair pullbackRight
      simp only [ν, zero_mul, Finset.sum_const_zero, zero_add, add_mul, Finset.sum_add_distrib]
      have hswap : ∑ y : GridSite M, (∑ x : GridSite N, if q x = y then ρ.w1 x else 0) * g y =
          ∑ x : GridSite N, ρ.w1 x * g (q x) := by
        simp_rw [Finset.sum_mul, ite_mul, zero_mul]
        rw [Finset.sum_comm]
        simp
      rw [hswap]
      have : (∑ x : GridSite N, ρ.w1 x * f x) + (∑ y : GridSite M, ρ.w2 y * g y) -
          ((∑ y : GridSite M, ρ.w2 y * g y) + (∑ x : GridSite N, ρ.w1 x * g (q x))) =
          (∑ x : GridSite N, ρ.w1 x * f x) - (∑ x : GridSite N, ρ.w1 x * g (q x)) := by ring
      rw [this, ← Finset.sum_sub_distrib]
      refine Finset.sum_congr rfl fun x _ => by ring
    rw [hdiff]
    refine (Finset.abs_sum_le_sum_abs _ _).trans ?_
    have hw1_sum : ∑ x : GridSite N, ρ.w1 x ≤ 1 := by
      have hw2_nn : 0 ≤ ∑ y : GridSite M, ρ.w2 y := Finset.sum_nonneg fun y _ => ρ.w2_nonneg y
      linarith [ρ.sum_eq_one]
    calc ∑ x : GridSite N, |ρ.w1 x * (f x - g (q x))|
        ≤ ∑ x : GridSite N, ρ.w1 x * (b + ε) := by
          refine Finset.sum_le_sum fun x _ => ?_
          rw [abs_mul, abs_of_nonneg (ρ.w1_nonneg x)]
          have hden : 0 < torusDist (embedGrid N x) (embedGrid M (q x)) + ε :=
            add_pos_of_nonneg_of_pos
              (torusDist_nonneg (embedGrid_bounds_le N x) (embedGrid_bounds_le M (q x))) hε
          have hcs : crossSlope ε f g (x, q x) ≤ 1 :=
            ((Finset.le_sup' (crossSlope ε f g) (Finset.mem_univ (x, q x))).trans
              (le_max_right _ _)).trans hfg
          have hfg_x : |f x - g (q x)| ≤ torusDist (embedGrid N x) (embedGrid M (q x)) + ε := by
            have := (div_le_iff₀ hden).mp hcs
            linarith
          exact mul_le_mul_of_nonneg_left (by linarith [hq x]) (ρ.w1_nonneg x)
      _ = (∑ x : GridSite N, ρ.w1 x) * (b + ε) := by rw [← Finset.sum_mul]
      _ ≤ 1 * (b + ε) :=
          mul_le_mul_of_nonneg_right hw1_sum (by positivity)
      _ ≤ max a b + ε := by
          rw [one_mul]; linarith [le_max_right a b]

/-- Explicit product comparison between `(A_N, L_N)` and
`(A_M, L_M)` for any `ε > 0`, with extent `max(1 / (2 N), 1 / (2 M)) + ε`. -/
def constructToricTunnel {N M : ℕ} (hN : 0 < N) (hM : 0 < M) (ε : ℝ) (hε : 0 < ε) :
    AdmissibleLatremoliereTunnel hN hM :=
  tunnelOfCover hN hM ε hε (1 / (2 * (N : ℝ))) (1 / (2 * (M : ℝ)))
    (by positivity) (by positivity)
    (fun y => exists_gridSite_close N hN (embedGrid M y) (embedGrid_bounds M y))
    (fun x => exists_gridSite_close M hM (embedGrid N x) (embedGrid_bounds N x))

/-- Each site must be represented by one state before the observable is
chosen. If there are fewer target sites, a linear dependence gives a
single admissible test on which these representations cannot all agree. -/
theorem fixed_readout_error {N M : ℕ} (hN : 0 < N) (hlt : M < N)
    (v : GridSite N → ScalarState M) (err : ℝ)
    (fit : ∀ f : StageAlg N, stageLipNorm hN f ≤ 1 →
      ∃ g : StageAlg M, ∀ x, |f x - statePair (v x) g| ≤ err) :
    1 / (2 * (N : ℝ)) ≤ err := by
  have hdep : ¬LinearIndependent ℝ (fun x => (v x).w) := by
    intro h
    have hc := h.fintype_card_le_finrank
    simp [GridSite] at hc
    exact (Nat.pow_lt_pow_left hlt (by decide : 4 ≠ 0)).not_ge hc
  obtain ⟨c, hsum, z, hz⟩ := Fintype.not_linearIndependent_iff.mp hdep
  let r := 1 / (2 * (N : ℝ))
  let f : StageAlg N := fun x => if 0 ≤ c x then r else -r
  have hLip : stageLipNorm hN f ≤ 1 := by
    refine stageLipNorm_le_of_bound hN f zero_le_one fun x y => ?_
    by_cases hxy : x = y
    · simp [hxy, torusDist_self]
    rw [one_mul]
    apply le_trans _ (grid_spacing hN x y hxy)
    have hr : 0 < r := by unfold r; positivity
    have htwo : 1 / (N : ℝ) = r + r := by unfold r; ring
    rw [htwo, abs_le]
    dsimp only [f]
    split_ifs <;> constructor <;> linarith
  obtain ⟨g, hg⟩ := fit f hLip
  have hzero : ∑ x, c x * statePair (v x) g = 0 := by
    simp only [statePair, Finset.mul_sum, ← mul_assoc]
    rw [Finset.sum_comm]
    refine Finset.sum_eq_zero fun y _ => ?_
    have hy := congrFun hsum y
    simp only [Finset.sum_apply, Pi.smul_apply, smul_eq_mul, Pi.zero_apply] at hy
    rw [← Finset.sum_mul, hy, zero_mul]
  by_contra! hsmall
  change err < r at hsmall
  have hsign (x) (hne : c x ≠ 0) : 0 < c x * statePair (v x) g := by
    have hx := abs_le.mp (hg x)
    rcases lt_or_gt_of_ne hne with hn | hp
    · rw [show f x = -r from if_neg hn.not_ge] at hx
      exact mul_pos_of_neg_of_neg hn (by linarith)
    · rw [show f x = r from if_pos hp.le] at hx
      exact mul_pos hp (by linarith)
  apply (ne_of_gt _) hzero
  refine Finset.sum_pos' (fun x _ => ?_) ⟨z, Finset.mem_univ _, hsign z hz⟩
  by_cases hx : c x = 0
  · simp [hx]
  · exact (hsign x hx).le

def pointMass {N : ℕ} (x : GridSite N) : ScalarState N where
  w y := if y = x then 1 else 0
  w_nonneg y := by split <;> simp
  sum_w := by simp

/-- A restriction on the whole product. Quotient lifts and a product
inequality alone do not supply these three laws. -/
structure ProductLaws {N M : ℕ} (L : StageAlg N → StageAlg M → ℝ) : Prop where
  add_le : ∀ f g u v, L (f + u) (g + v) ≤ L f g + L u v
  homogeneous : ∀ (a : ℝ) f g, L (a • f) (a • g) = |a| * L f g
  kernel : ∀ f g, L f g = 0 ↔ ∃ c, (∀ x, f x = c) ∧ (∀ y, g y = c)

/-- The explicit cross slope controls differences with no choice of additive
constants on either side. -/
theorem explicit_product_laws {N M : ℕ} (hN : 0 < N) (hM : 0 < M) {ε : ℝ} (hε : 0 < ε) :
    ProductLaws (explicitTunnelLip hN hM ε) := by
  let L := explicitTunnelLip hN hM ε
  have left (f g) : stageLipNorm hN f ≤ L f g := (le_max_left _ _).trans (le_max_left _ _)
  have right (f g) : stageLipNorm hM g ≤ L f g := (le_max_right _ _).trans (le_max_left _ _)
  have cross (f g) (p : GridSite N × GridSite M) : crossSlope ε f g p ≤ L f g :=
    (Finset.le_sup' (crossSlope ε f g) (Finset.mem_univ p)).trans (le_max_right _ _)
  have hpos (x : GridSite N) (y : GridSite M) :
      0 < torusDist (embedGrid N x) (embedGrid M y) + ε :=
    add_pos_of_nonneg_of_pos
      (torusDist_nonneg (embedGrid_bounds_le N x) (embedGrid_bounds_le M y)) hε
  have scale (a : ℝ) (f : StageAlg N) (g : StageAlg M) :
      L (a • f) (a • g) ≤ |a| * L f g := by
    refine max_le (max_le ?_ ?_) ?_
    · exact (stageLipNorm_smul hN a f).trans_le
        (mul_le_mul_of_nonneg_left (left f g) (abs_nonneg _))
    · exact (stageLipNorm_smul hM a g).trans_le
        (mul_le_mul_of_nonneg_left (right f g) (abs_nonneg _))
    · rw [Finset.sup'_le_iff]
      intro p _
      refine le_trans ?_ (mul_le_mul_of_nonneg_left (cross f g p) (abs_nonneg _))
      simp only [crossSlope, Pi.smul_apply, smul_eq_mul, ← mul_sub, abs_mul, mul_div_assoc, le_refl]
  refine ⟨fun f g u v => ?_, fun a f g => le_antisymm (scale a f g) ?_, fun f g => ?_⟩
  · refine max_le (max_le ?_ ?_) ?_
    · exact (stageLipNorm_add_le hN f u).trans (add_le_add (left f g) (left u v))
    · exact (stageLipNorm_add_le hM g v).trans (add_le_add (right f g) (right u v))
    · rw [Finset.sup'_le_iff]
      rintro ⟨x, y⟩ _
      refine le_trans ?_ (add_le_add (cross f g (x, y)) (cross u v (x, y)))
      simp only [crossSlope, Pi.add_apply, ← add_div]
      rw [show f x + u x - (g y + v y) = f x - g y + (u x - v y) by ring]
      exact div_le_div_of_nonneg_right (abs_add_le _ _) (hpos x y).le
  · by_cases ha : a = 0
    · rw [ha, abs_zero, zero_mul]
      exact (stageLipNorm_nonneg _ _).trans (left _ _)
    have h := scale a⁻¹ (a • f) (a • g)
    rw [inv_smul_smul₀ ha, inv_smul_smul₀ ha, abs_inv] at h
    exact (le_inv_mul_iff₀ (abs_pos.mpr ha)).mp h
  · constructor
    · intro hz
      obtain ⟨c, hf⟩ := (stageLipNorm_eq_zero_iff_const hN f).mp
        (le_antisymm ((left f g).trans hz.le) (stageLipNorm_nonneg _ _))
      let x : GridSite N := fun _ => ⟨0, hN⟩
      refine ⟨c, hf, fun y => ?_⟩
      have h := (div_le_iff₀ (hpos x y)).mp ((cross f g (x, y)).trans hz.le)
      change |f x - g y| ≤ _ at h
      rw [zero_mul, hf x] at h
      exact (sub_eq_zero.mp (abs_nonpos_iff.mp h)).symm
    · rintro ⟨c, hf, hg⟩
      refine le_antisymm (max_le (max_le ?_ ?_) ?_)
        ((stageLipNorm_nonneg _ _).trans (left f g))
      · exact ((stageLipNorm_eq_zero_iff_const hN f).mpr ⟨c, hf⟩).le
      · exact ((stageLipNorm_eq_zero_iff_const hM g).mpr ⟨c, hg⟩).le
      · rw [Finset.sup'_le_iff]
        intro p _
        simp [crossSlope, hf, hg]

/-- Only comparisons satisfying ProductLaws enter this second infimum. -/
def seminormComparison {N M : ℕ} (hN : 0 < N) (hM : 0 < M) : ℝ :=
  sInf {r | ∃ τ : AdmissibleLatremoliereTunnel hN hM, ProductLaws τ.lipD ∧ r = τ.extent}

theorem seminorm_comparison_bounds {N M : ℕ} (hN : 0 < N) (hM : 0 < M) :
    latremolierePropinquity hN hM ≤ seminormComparison hN hM ∧
    seminormComparison hN hM ≤
      if N = M then 0 else max (1 / (2 * (N : ℝ))) (1 / (2 * (M : ℝ))) := by
  constructor
  · let T := constructToricTunnel hN hM 1 one_pos
    refine le_csInf ⟨T.extent, T, explicit_product_laws hN hM one_pos, rfl⟩ ?_
    rintro _ ⟨τ, _, rfl⟩
    exact latremolierePropinquity_le_of_tunnel hN hM τ
  · let B := if N = M then (0 : ℝ) else max (1 / (2 * (N : ℝ))) (1 / (2 * (M : ℝ)))
    change seminormComparison hN hM ≤ B
    by_contra! h
    let ε := (seminormComparison hN hM - B) / 2
    have hε : 0 < ε := half_pos (sub_pos.mpr h)
    have hle : seminormComparison hN hM ≤ B + ε := by
      refine csInf_le ⟨0, ?_⟩ ?_
      · rintro _ ⟨τ, _, rfl⟩
        exact τ.extent_nonneg
      · by_cases he : N = M
        · subst M
          have hid : ∀ x : GridSite N, ∃ y : GridSite N,
              torusDist (embedGrid N x) (embedGrid N y) ≤ 0 :=
            fun x => ⟨x, (torusDist_self _).le⟩
          refine ⟨tunnelOfCover hN hN ε hε 0 0 le_rfl le_rfl hid hid,
            explicit_product_laws hN hN hε, ?_⟩
          change B + ε = max (0 : ℝ) 0 + ε
          simp [B]
        · refine ⟨constructToricTunnel hN hM ε hε, explicit_product_laws hN hM hε, ?_⟩
          dsimp only [B, constructToricTunnel, tunnelOfCover]
          rw [if_neg he]
    unfold ε at hle
    linarith

/-- The lower bound holds for every comparison in the declared class,
even if its two lifting choices are nonlinear. -/
theorem different_grids_lower_bound {N M : ℕ} (hN : 0 < N) (hM : 0 < M) (hne : N ≠ M) :
    1 / (2 * (max N M : ℕ) : ℝ) ≤ latremolierePropinquity hN hM := by
  let T := constructToricTunnel hN hM 1 one_pos
  refine le_csInf ⟨T.extent, T, rfl⟩ ?_
  rintro _ ⟨τ, rfl⟩
  rcases lt_or_gt_of_ne hne with hlt | hgt
  · rw [max_eq_right hlt.le]
    choose v hv using fun y => τ.reach_left (pullbackRight (pointMass y))
    refine fixed_readout_error hM hlt v _ fun g hg => ?_
    obtain ⟨f, hf⟩ := τ.quotient_right_lift g
    refine ⟨f, fun y => ?_⟩
    simpa [statePair, tunnelPair, pullbackLeft, pullbackRight, pointMass] using
      hv y f g (hf.trans_le hg)
  · rw [max_eq_left hgt.le]
    choose v hv using fun x => τ.reach_right (pullbackLeft (pointMass x))
    refine fixed_readout_error hN hgt v _ fun f hf => ?_
    obtain ⟨g, hg⟩ := τ.quotient_left_lift f
    refine ⟨g, fun x => ?_⟩
    simpa [statePair, tunnelPair, pullbackLeft, pullbackRight, pointMass] using
      hv x f g (hg.trans_le hf)

theorem grid_comparison_zero_iff {N M : ℕ} (hN : 0 < N) (hM : 0 < M) :
    latremolierePropinquity hN hM = 0 ↔ N = M := by
  constructor
  · intro heq
    by_contra hne
    have h := different_grids_lower_bound hN hM hne
    rw [heq] at h
    exact (not_le_of_gt (by positivity)) h
  · intro heq
    obtain ⟨lo, hi⟩ := seminorm_comparison_bounds hN hM
    rw [if_pos heq] at hi
    exact le_antisymm (lo.trans hi) (latremolierePropinquity_nonneg _ _)

theorem seminorm_comparison_zero_iff {N M : ℕ} (hN : 0 < N) (hM : 0 < M) :
    seminormComparison hN hM = 0 ↔ N = M := by
  obtain ⟨lo, hi⟩ := seminorm_comparison_bounds hN hM
  have hn := latremolierePropinquity_nonneg hN hM
  constructor
  · intro h
    exact (grid_comparison_zero_iff hN hM).mp (le_antisymm (lo.trans h.le) hn)
  · intro heq
    rw [if_pos heq] at hi
    exact le_antisymm hi (hn.trans lo)

/-- Upper bound for the infimum over these product comparisons. -/
theorem torus_latremoliere_propinquity_le_inv_min {N M : ℕ} (hN : 0 < N) (hM : 0 < M) :
    latremolierePropinquity hN hM ≤ max (1 / (2 * (N : ℝ))) (1 / (2 * (M : ℝ))) := by
  obtain ⟨lo, hi⟩ := seminorm_comparison_bounds hN hM
  refine (lo.trans hi).trans ?_
  split
  · positivity
  · exact le_rfl

/-- Golden-step propinquity bound on the `N_k = 10^k` 4-torus tower:
`Λ(A_{10^k}, A_{10^{k+1}}) ≤ goldenMetricStep 1 k = δ₀^k`. -/
theorem torus_tower_10_golden_step (k : ℕ) :
    latremolierePropinquity (by positivity : 0 < 10 ^ k) (by positivity : 0 < 10 ^ (k + 1)) ≤
      D0.Bridge.GromovHausdorff.goldenMetricStep 1 k := by
  have hle := torus_latremoliere_propinquity_le_inv_min
    (by positivity : 0 < 10 ^ k) (by positivity : 0 < 10 ^ (k + 1))
  have hpow : (10 : ℝ) ^ k ≤ (10 : ℝ) ^ (k + 1) := by
    have : (10 : ℝ) ^ (k + 1) = (10 : ℝ) ^ k * 10 := pow_succ _ _
    have hpos : (0 : ℝ) < (10 : ℝ) ^ k := by positivity
    linarith
  have hmax : max (1 / (2 * ((10 ^ k : ℕ) : ℝ))) (1 / (2 * ((10 ^ (k + 1) : ℕ) : ℝ))) =
      1 / (2 * ((10 ^ k : ℕ) : ℝ)) := by
    refine max_eq_left ?_
    push_cast
    exact one_div_le_one_div_of_le (by positivity) (by linarith)
  rw [hmax] at hle
  refine hle.trans ?_
  unfold D0.Bridge.GromovHausdorff.goldenMetricStep
  rw [one_mul]
  have hdelta : (1 / 10 : ℝ) ≤ D0.delta0 := by
    rw [D0.delta_phi_cubed]
    have hsqrt : Real.sqrt 5 ≤ 2.24 := by
      refine Real.sqrt_le_iff.mpr ⟨by norm_num, by norm_num⟩
    have hphi_pos : (0 : ℝ) < D0.phi := by unfold D0.phi; positivity
    have hphi_le : D0.phi ≤ 1.62 := by unfold D0.phi; linarith
    have hcube : 2 * D0.phi ^ 3 ≤ 10 := by nlinarith [sq_nonneg D0.phi]
    exact one_div_le_one_div_of_le (by positivity) hcube
  have hinv : 1 / (2 * ((10 ^ k : ℕ) : ℝ)) ≤ (1 / 10 : ℝ) ^ k := by
    push_cast
    rw [one_div_pow]
    have hpos : (0 : ℝ) < (10 : ℝ) ^ k := by positivity
    exact one_div_le_one_div_of_le hpos (by linarith)
  exact hinv.trans (pow_le_pow_left₀ (by norm_num) hdelta k)

/-- Source-compatible example of the bridge interface. Its first
predicate records scalar kernel, Leibniz and state separation. Its second
predicate records only the upper estimate. Neither predicate identifies
a distance with an externally specified metric. See grid_comparison_zero_iff
for the separate argument excluding a constant zero comparison. -/
def genuineToricPropinquityTarget :
    D0.Bridge.GromovHausdorff.LatremoliereQuantumPropinquityTarget where
  Stage n := StageAlg (10 ^ n)
  LipNorm n := stageLipNorm (by positivity : 0 < 10 ^ n)
  lip_nonneg n := stageLipNorm_nonneg (by positivity : 0 < 10 ^ n)
  isRieffelLipNorm :=
    ∀ n : ℕ,
      (∀ f, stageLipNorm (by positivity : 0 < 10 ^ n) f = 0 ↔ ∃ c, ∀ x, f x = c) ∧
      (∀ f g, stageLipNorm (by positivity : 0 < 10 ^ n) (fun x => f x * g x) ≤
        stageSupNorm (by positivity : 0 < 10 ^ n) f * stageLipNorm (by positivity : 0 < 10 ^ n) g +
        stageLipNorm (by positivity : 0 < 10 ^ n) f * stageSupNorm (by positivity : 0 < 10 ^ n) g) ∧
      (∀ μ ν : ScalarState (10 ^ n), mkDist (by positivity : 0 < 10 ^ n) μ ν = 0 ↔ μ.w = ν.w)
  StateSpace n := ScalarState (10 ^ n)
  propinquity m n := latremolierePropinquity (by positivity : 0 < 10 ^ m) (by positivity : 0 < 10 ^ n)
  propinquity_nonneg m n := latremolierePropinquity_nonneg _ _
  isActualQuantumPropinquity :=
    ∀ m n : ℕ,
      latremolierePropinquity (by positivity : 0 < 10 ^ m) (by positivity : 0 < 10 ^ n) ≤
        max (1 / (2 * ((10 ^ m : ℕ) : ℝ))) (1 / (2 * ((10 ^ n : ℕ) : ℝ)))
  stage_step_estimate := ⟨1, torus_tower_10_golden_step⟩

/-- The two local predicates above hold for the specified grids. -/
theorem genuineToricPropinquityTarget_closed :
    genuineToricPropinquityTarget.isRieffelLipNorm ∧
    genuineToricPropinquityTarget.isActualQuantumPropinquity := by
  refine ⟨fun n => ⟨stageLipNorm_eq_zero_iff_const _, stageLipNorm_leibniz _,
    mkDist_eq_zero_iff _⟩, fun m n => torus_latremoliere_propinquity_le_inv_min _ _⟩

end

end D0.Condensed.GenuinePropinquity
