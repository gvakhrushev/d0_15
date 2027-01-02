import Mathlib.Tactic
import D0.Geometry.SignlessSignedCommonCarrier
import D0.Matter.HyperchargeGraphFlowOwner
import D0.Matter.SMHyperchargeRowOwner

/-!
# D0.Matter.HodgeHyperchargeGraphBridge

Cross-book formal bridge attacking `D0-HODGE-LINKS-001` (Books 04/07 §07.41)
and `D0-HYPERCHARGE-GRAPH-FLOW-OWNER-001` (Book 04 §04.11).

## What is proved (zero `sorry`, zero custom `axiom`, zero `native_decide`)

1. **Exact typed equivalence between Books 04 and 07 on `K(9,11,13)`**:
   - `vertexEquiv : SceneVertex ≃ Fin 33` preserves the `9 | 11 | 13` zones.
   - `cochainToFlow` / `flowToCochain` embed the 359-dimensional cochain space
     `EdgeCochain = SceneC1` into antisymmetric edge currents on `Fin 33`.
   - `cochainToFlow_divergence_eq_neg_BMinus` proves that Kirchhoff current
     conservation (`∑ j, flow i j = 0`) is literally `BMinus X = 0`.
   - `flowToCochain_invariantCycle_eq_smul_omega_scene` and
     `cochainToFlow_smul_omega_scene` prove that the unique equivariant
     hypercharge cycle `invariantCycle t` (weights `(13t, -11t, 9t)`) of Book 04
     is literally `t • omega_scene` — the unique mode responsible for the
     Hodge kernel dimension split `finrank ker BMinus - finrank ker BPlus = 327 - 326 = 1`
     of Book 07.

2. **Exact Hodge-Pythagoras identity on `ker BMinusLin`**:
   - `hodge_pythagoras_ker_BMinus` proves for every `Y ∈ ker BMinusLin`:
     `inner1 Y Y = inner1 (U (Pmg Y)) (U (Pmg Y)) + (inner1 Y omega_scene)^2 / 42471`,
     linking the Euclidean energy of any conserved current to its isometric
     image `U (Pmg Y) ∈ ker BPlusLin` (326-dim unsigned sector) plus its
     projection onto `omega_scene`.
   - `Pmg_eq_zero_iff_span_omega` characterizes the 1D equivariant line inside
     `ker BMinusLin` as `Pmg Y = 0`.

3. **Strengthened Affine-Kirchhoff No-Go (beyond `no_odd_charge_readout`)**:
   - `no_symmetric_plus_kirchhoff_equivariant_sm_readout` proves that even when
     an arbitrary `S_9 × S_11 × S_13`-equivariant *symmetric* edge shift `S` is
     added to the conserved equivariant current `invariantCycle t`, the 6-value
     directed readout `{s01 ± 13t, s02 ∓ 11t, s12 ± 9t}` can NEVER contain the
     5 nonzero Standard Model hypercharges `{1/6, -2/3, 1/3, -1/2, 1}`.
   - Proof mechanism (pure number theory, no brute-force enumeration):
     covering 5 distinct values with 3 pairs forces at least 2 full pairs in `Y5`,
     which forces `12 * t ∈ ℤ`; if `t = 0` at most 3 values occur, while if
     `t ≠ 0` then `|12 * t| ≥ 1`, so one of the `(9,11)` or `(9,13)` pair
     differences satisfies `|6 * (x - y)| ≥ 11`, contradicting the exact spread
     bound `|6 * (x - y)| ≤ 10` on `Y5`.

4. **Constructive SM witness in `ker BMinusLin` and forced 326D unsigned excitation**:
   - `smWitnessCochain` is an explicit sum of 5 vertex-disjoint elementary
     triangle cycles in `K(9,11,13)` satisfying `BMinus smWitnessCochain = 0`,
     whose directed flow realizes all 6 SM Weyl hypercharges
     `{1/6, -2/3, 1/3, -1/2, 1, 0}`, has exact projection
     `inner1 smWitnessCochain omega_scene = 11`, and has non-zero isometric
     projection `U (Pmg smWitnessCochain) ∈ ker BPlusLin \ {0}`.
   - `hodge_hypercharge_cross_book_bridge` packages the full cross-book bridge
     with `SMHyperchargeRowOwner.sm_hypercharge_row_owner`.

Epistemic boundary: `GR_closed=false` (unchanged).
-/

namespace D0.Matter.HodgeHyperchargeGraphBridge

open BigOperators Matrix
open D0.Geometry.SceneCochainComplex
open D0.Geometry.SceneHodgeDecomposition
open D0.Geometry.SceneSourceStratification
open D0.Geometry.SignlessSignedCommonCarrier
open D0.Spectral.DarkArchiveStructure
open D0.Synthesis.EquivariantSeamNoGo
open D0.Synthesis.EquivariantHyperchargeCarrier
open D0.Matter
open D0.Matter.SMHyperchargeRowOwner

/-! ## Part 1: Exact Vertex Bijection `SceneVertex ≃ Fin 33` and Cochain-Current Bridge -/

/-- Explicit bijection between `SceneVertex = Fin 9 ⊕ (Fin 11 ⊕ Fin 13)` and `Fin 33`. -/
def vertexToFin33 : SceneVertex → Fin 33
  | Sum.inl a => ⟨a.val, by omega⟩
  | Sum.inr (Sum.inl b) => ⟨9 + b.val, by omega⟩
  | Sum.inr (Sum.inr c) => ⟨20 + c.val, by omega⟩

/-- Inverse map from `Fin 33` to `SceneVertex`. -/
def fin33ToVertex (i : Fin 33) : SceneVertex :=
  if h1 : i.val < 9 then
    Sum.inl ⟨i.val, h1⟩
  else if h2 : i.val < 20 then
    Sum.inr (Sum.inl ⟨i.val - 9, by omega⟩)
  else
    Sum.inr (Sum.inr ⟨i.val - 20, by omega⟩)

/-- The canonical equivalence `SceneVertex ≃ Fin 33`. -/
def vertexEquiv : SceneVertex ≃ Fin 33 where
  toFun := vertexToFin33
  invFun := fin33ToVertex
  left_inv v := by
    rcases v with a | b | c
    · simp only [vertexToFin33, fin33ToVertex]
      have ha : a.val < 9 := a.isLt
      simp [ha]
    · simp only [vertexToFin33, fin33ToVertex]
      have hb1 : ¬ (9 + b.val < 9) := by omega
      have hb2 : 9 + b.val < 20 := by omega
      simp [hb1, hb2]
    · simp only [vertexToFin33, fin33ToVertex]
      have hc1 : ¬ (20 + c.val < 9) := by omega
      have hc2 : ¬ (20 + c.val < 20) := by omega
      simp [hc1, hc2]
  right_inv i := by
    unfold fin33ToVertex
    split_ifs with h1 h2
    · ext; simp [vertexToFin33]
    · ext; simp [vertexToFin33]; omega
    · ext; simp [vertexToFin33]; omega

theorem zone_vertexToFin33_A (a : V9) : zone (vertexToFin33 (Sum.inl a)) = 0 := by
  simp [zone, vertexToFin33, a.isLt]

theorem zone_vertexToFin33_B (b : V11) : zone (vertexToFin33 (Sum.inr (Sum.inl b))) = 1 := by
  have h1 : ¬ (9 + b.val < 9) := by omega
  have h2 : 9 + b.val < 20 := by omega
  simp [zone, vertexToFin33, h1, h2]

theorem zone_vertexToFin33_C (c : V13) : zone (vertexToFin33 (Sum.inr (Sum.inr c))) = 2 := by
  have h1 : ¬ (20 + c.val < 9) := by omega
  have h2 : ¬ (20 + c.val < 20) := by omega
  simp [zone, vertexToFin33, h1, h2]

theorem sum_fin33_eq_sum_zones (f : Fin 33 → ℚ) :
    (∑ j : Fin 33, f j) =
      (∑ a : V9, f (vertexToFin33 (Sum.inl a))) +
      (∑ b : V11, f (vertexToFin33 (Sum.inr (Sum.inl b)))) +
      (∑ c : V13, f (vertexToFin33 (Sum.inr (Sum.inr c)))) := by
  rw [← Equiv.sum_comp vertexEquiv f]
  simp only [vertexEquiv, Equiv.coe_fn_mk, Fintype.sum_sum_type]
  ring

/-- Convert a literal `EdgeCochain` on `K(9,11,13)` into an antisymmetric directed edge flow on `Fin 33`. -/
def cochainToFlow (X : EdgeCochain) (i j : Fin 33) : ℚ :=
  match fin33ToVertex i, fin33ToVertex j with
  | Sum.inl a, Sum.inr (Sum.inl b) => X (Sum.inl (a, b))
  | Sum.inr (Sum.inl b), Sum.inl a => -X (Sum.inl (a, b))
  | Sum.inl a, Sum.inr (Sum.inr c) => X (Sum.inr (Sum.inl (a, c)))
  | Sum.inr (Sum.inr c), Sum.inl a => -X (Sum.inr (Sum.inl (a, c)))
  | Sum.inr (Sum.inl b), Sum.inr (Sum.inr c) => X (Sum.inr (Sum.inr (b, c)))
  | Sum.inr (Sum.inr c), Sum.inr (Sum.inl b) => -X (Sum.inr (Sum.inr (b, c)))
  | _, _ => 0

/-- Extract an `EdgeCochain` from a directed edge function on `Fin 33`. -/
def flowToCochain (F : Fin 33 → Fin 33 → ℚ) : EdgeCochain
  | Sum.inl (a, b) => F (vertexToFin33 (Sum.inl a)) (vertexToFin33 (Sum.inr (Sum.inl b)))
  | Sum.inr (Sum.inl (a, c)) => F (vertexToFin33 (Sum.inl a)) (vertexToFin33 (Sum.inr (Sum.inr c)))
  | Sum.inr (Sum.inr (b, c)) => F (vertexToFin33 (Sum.inr (Sum.inl b))) (vertexToFin33 (Sum.inr (Sum.inr c)))

private lemma fin33ToVertex_vertexToFin33 (v : SceneVertex) :
    fin33ToVertex (vertexToFin33 v) = v :=
  vertexEquiv.left_inv v

theorem flowToCochain_cochainToFlow (X : EdgeCochain) :
    flowToCochain (cochainToFlow X) = X := by
  funext e
  rcases e with ⟨a, b⟩ | ⟨a, c⟩ | ⟨b, c⟩ <;>
    simp [flowToCochain, cochainToFlow, fin33ToVertex_vertexToFin33]

theorem cochainToFlow_reversed (X : EdgeCochain) (i j : Fin 33) :
    cochainToFlow X j i = -cochainToFlow X i j := by
  unfold cochainToFlow
  cases fin33ToVertex i with
  | inl a =>
      cases fin33ToVertex j with
      | inl a' => simp
      | inr bc' =>
          cases bc' with
          | inl b' => simp
          | inr c' => simp
  | inr bc =>
      cases bc with
      | inl b =>
          cases fin33ToVertex j with
          | inl a' => simp
          | inr bc' =>
              cases bc' with
              | inl b' => simp
              | inr c' => simp
      | inr c =>
          cases fin33ToVertex j with
          | inl a' => simp
          | inr bc' =>
              cases bc' with
              | inl b' => simp
              | inr c' => simp

theorem cochainToFlow_support (X : EdgeCochain) (i j : Fin 33) (h : zone i = zone j) :
    cochainToFlow X i j = 0 := by
  have hi : i = vertexToFin33 (fin33ToVertex i) := (vertexEquiv.right_inv i).symm
  have hj : j = vertexToFin33 (fin33ToVertex j) := (vertexEquiv.right_inv j).symm
  unfold cochainToFlow
  generalize hvi : fin33ToVertex i = vi
  generalize hvj : fin33ToVertex j = vj
  rw [hvi] at hi
  rw [hvj] at hj
  rcases vi with a | b | c <;> rcases vj with a' | b' | c'
  · rfl
  · exfalso; rw [hi, hj, zone_vertexToFin33_A, zone_vertexToFin33_B] at h; exact absurd h (by decide)
  · exfalso; rw [hi, hj, zone_vertexToFin33_A, zone_vertexToFin33_C] at h; exact absurd h (by decide)
  · exfalso; rw [hi, hj, zone_vertexToFin33_B, zone_vertexToFin33_A] at h; exact absurd h (by decide)
  · rfl
  · exfalso; rw [hi, hj, zone_vertexToFin33_B, zone_vertexToFin33_C] at h; exact absurd h (by decide)
  · exfalso; rw [hi, hj, zone_vertexToFin33_C, zone_vertexToFin33_A] at h; exact absurd h (by decide)
  · exfalso; rw [hi, hj, zone_vertexToFin33_C, zone_vertexToFin33_B] at h; exact absurd h (by decide)
  · rfl

/-- Exact sign-matched identity between Kirchhoff divergence on `Fin 33` and `BMinus` on `SceneVertex`. -/
theorem cochainToFlow_divergence_eq_neg_BMinus (X : EdgeCochain) (v : SceneVertex) :
    (∑ j : Fin 33, cochainToFlow X (vertexToFin33 v) j) = -BMinus X v := by
  rw [sum_fin33_eq_sum_zones]
  rcases v with a | b | c
  · simp [cochainToFlow, BMinus, fin33ToVertex_vertexToFin33]
    ring
  · simp [cochainToFlow, BMinus, fin33ToVertex_vertexToFin33, Finset.sum_neg_distrib]
    ring
  · simp [cochainToFlow, BMinus, fin33ToVertex_vertexToFin33, Finset.sum_neg_distrib]
    ring

/-- **Kirchhoff conservation = Signed Hodge kernel**: `BMinus X = 0` iff `cochainToFlow X` is divergence-free. -/
theorem BMinus_eq_zero_iff_divergenceFree (X : EdgeCochain) :
    BMinus X = 0 ↔ ∀ i : Fin 33, ∑ j : Fin 33, cochainToFlow X i j = 0 := by
  constructor
  · intro hB i
    have hi : i = vertexToFin33 (fin33ToVertex i) := (vertexEquiv.right_inv i).symm
    rw [hi, cochainToFlow_divergence_eq_neg_BMinus, hB]
    simp
  · intro hdiv
    funext v
    have h := hdiv (vertexToFin33 v)
    rw [cochainToFlow_divergence_eq_neg_BMinus] at h
    linarith

/-- Package any `X ∈ ker BMinusLin` as a literal `EdgeCurrent` in Book 04. -/
def kerBMinusToEdgeCurrent (X : EdgeCochain) (hB : BMinus X = 0) : EdgeCurrent where
  flow := cochainToFlow X
  support := cochainToFlow_support X
  reversed := cochainToFlow_reversed X
  divergenceFree := (BMinus_eq_zero_iff_divergenceFree X).mp hB

/-- **Cross-book mode identity (Book 04 → Book 07)**:
`invariantCycle t` maps under `flowToCochain` directly to `t • omega_scene`. -/
theorem flowToCochain_invariantCycle_eq_smul_omega_scene (t : ℚ) :
    flowToCochain (invariantCycle t).flow = t • omega_scene := by
  funext e
  rcases e with ⟨a, b⟩ | ⟨a, c⟩ | ⟨b, c⟩
  · simp [flowToCochain, invariantCycle, zone_vertexToFin33_A, zone_vertexToFin33_B,
      zoneCycle, omega_scene, mul_comm]
  · simp [flowToCochain, invariantCycle, zone_vertexToFin33_A, zone_vertexToFin33_C,
      zoneCycle, omega_scene, mul_comm]
  · simp [flowToCochain, invariantCycle, zone_vertexToFin33_B, zone_vertexToFin33_C,
      zoneCycle, omega_scene, mul_comm]

/-- **Cross-book mode identity (Book 07 → Book 04)**:
`t • omega_scene` maps under `cochainToFlow` directly to `(invariantCycle t).flow`. -/
theorem cochainToFlow_smul_omega_scene (t : ℚ) :
    cochainToFlow (t • omega_scene) = (invariantCycle t).flow := by
  funext i j
  have hi : i = vertexToFin33 (fin33ToVertex i) := (vertexEquiv.right_inv i).symm
  have hj : j = vertexToFin33 (fin33ToVertex j) := (vertexEquiv.right_inv j).symm
  unfold cochainToFlow
  generalize hvi : fin33ToVertex i = vi
  generalize hvj : fin33ToVertex j = vj
  rw [hvi] at hi
  rw [hvj] at hj
  rcases vi with a | b | c <;> rcases vj with a' | b' | c'
  · simp [hi, hj, invariantCycle, zone_vertexToFin33_A, zoneCycle]
  · simp [hi, hj, invariantCycle, zone_vertexToFin33_A, zone_vertexToFin33_B,
      zoneCycle, omega_scene, mul_comm]
  · simp [hi, hj, invariantCycle, zone_vertexToFin33_A, zone_vertexToFin33_C,
      zoneCycle, omega_scene, mul_comm]
  · simp [hi, hj, invariantCycle, zone_vertexToFin33_B, zone_vertexToFin33_A,
      zoneCycle, omega_scene, mul_comm]
  · simp [hi, hj, invariantCycle, zone_vertexToFin33_B, zoneCycle]
  · simp [hi, hj, invariantCycle, zone_vertexToFin33_B, zone_vertexToFin33_C,
      zoneCycle, omega_scene, mul_comm]
  · simp [hi, hj, invariantCycle, zone_vertexToFin33_C, zone_vertexToFin33_A,
      zoneCycle, omega_scene, mul_comm]
  · simp [hi, hj, invariantCycle, zone_vertexToFin33_C, zone_vertexToFin33_B,
      zoneCycle, omega_scene, mul_comm]
  · simp [hi, hj, invariantCycle, zone_vertexToFin33_C, zoneCycle]

/-! ## Part 2: Hodge-Pythagoras Identity on `ker BMinusLin` and 326D Unsigned Sector -/

private lemma inner1_add_left (X Y Z : EdgeCochain) :
    inner1 (X + Y) Z = inner1 X Z + inner1 Y Z := by
  simp only [inner1, Pi.add_apply, add_mul, Finset.sum_add_distrib]

private lemma inner1_add_right (X Y Z : EdgeCochain) :
    inner1 X (Y + Z) = inner1 X Y + inner1 X Z := by
  simp only [inner1, Pi.add_apply, mul_add, Finset.sum_add_distrib]

private lemma inner1_smul_left (c : ℚ) (X Y : EdgeCochain) :
    inner1 (c • X) Y = c * inner1 X Y := by
  simp only [inner1, Pi.smul_apply, smul_eq_mul, mul_assoc, Finset.mul_sum]

private lemma inner1_smul_right (c : ℚ) (X Y : EdgeCochain) :
    inner1 X (c • Y) = c * inner1 X Y := by
  simp only [inner1, Pi.smul_apply, smul_eq_mul]
  rw [Finset.mul_sum]
  apply Finset.sum_congr rfl
  intro e _
  ring

private lemma inner1_comm (X Y : EdgeCochain) :
    inner1 X Y = inner1 Y X := by
  simp only [inner1]
  apply Finset.sum_congr rfl
  intro e _
  ring

/-- **Hodge-Pythagoras energy identity**: for every edge cochain `Y`, its squared norm splits
orthogonally into the squared norm of its isometric `U`-image `U (Pmg Y)` and the squared
`omega_scene` projection. When `Y ∈ ker BMinusLin`, `U (Pmg Y) ∈ ker BPlusLin` (326D sector). -/
theorem hodge_pythagoras_ker_BMinus (Y : EdgeCochain) :
    inner1 Y Y =
      inner1 (U (Pmg Y)) (U (Pmg Y)) + (inner1 Y omega_scene) ^ 2 / 42471 := by
  set c : ℚ := inner1 Y omega_scene / 42471
  have hdecomp : Y = Pmg Y + c • omega_scene := by
    simp [Pmg, c]
  have horth : inner1 (Pmg Y) omega_scene = 0 := Pmg_omega_perp Y
  have hnorm : inner1 omega_scene omega_scene = 42471 := omega_scene_norm
  calc
    inner1 Y Y
        = inner1 (Pmg Y + c • omega_scene) (Pmg Y + c • omega_scene) := by
          conv_lhs => rw [hdecomp]
    _ = inner1 (Pmg Y) (Pmg Y) +
          c * inner1 (Pmg Y) omega_scene +
          c * inner1 omega_scene (Pmg Y) +
          c * (c * inner1 omega_scene omega_scene) := by
          rw [inner1_add_left, inner1_add_right, inner1_add_right,
            inner1_smul_right, inner1_smul_left, inner1_smul_left, inner1_smul_right]
          ring
    _ = inner1 (Pmg Y) (Pmg Y) + c * (c * 42471) := by
          rw [inner1_comm omega_scene (Pmg Y), horth, hnorm]
          ring
    _ = inner1 (U (Pmg Y)) (U (Pmg Y)) + (inner1 Y omega_scene) ^ 2 / 42471 := by
          rw [U_isometry (Pmg Y) (Pmg Y)]
          simp only [c]
          ring

/-- Characterization of the 1D equivariant line: `Pmg Y = 0` iff `Y` is a scalar multiple of `omega_scene`. -/
theorem Pmg_eq_zero_iff_span_omega (Y : EdgeCochain) :
    Pmg Y = 0 ↔ ∃ t : ℚ, Y = t • omega_scene := by
  constructor
  · intro h
    refine ⟨inner1 Y omega_scene / 42471, ?_⟩
    have hsub : Y - (inner1 Y omega_scene / 42471) • omega_scene = 0 := h
    exact sub_eq_zero.mp hsub
  · rintro ⟨t, rfl⟩
    unfold Pmg
    rw [inner1_smul_left, omega_scene_norm]
    have hcoef : t * 42471 / 42471 = t := by ring
    rw [hcoef, sub_self]

/-! ## Part 3: Strengthened No-Go for `Symmetric Equivariant + Kirchhoff Invariant` Readouts -/

/-- The 5 nonzero Standard Model hypercharges of one generation. -/
def smHyperchargeSet5 : Finset ℚ := {1 / 6, -2 / 3, 1 / 3, -1 / 2, 1}

/-- The 6-field Standard Model hypercharge set (including `ν_R^c` with `Y = 0`). -/
def smHyperchargeSet6 : Finset ℚ := {1 / 6, -2 / 3, 1 / 3, -1 / 2, 1, 0}

/-- Every element `x ∈ smHyperchargeSet6` satisfies `6 * x ∈ ℤ` and `-4 ≤ 6 * x ≤ 6`. -/
theorem smHyperchargeSet6_six_int_bounds {x : ℚ} (hx : x ∈ smHyperchargeSet6) :
    (∃ n : ℤ, 6 * x = (n : ℚ)) ∧ (-4 : ℚ) ≤ 6 * x ∧ 6 * x ≤ 6 := by
  simp only [smHyperchargeSet6, Finset.mem_insert, Finset.mem_singleton] at hx
  rcases hx with rfl | rfl | rfl | rfl | rfl | rfl
  · exact ⟨⟨1, by norm_num⟩, by norm_num, by norm_num⟩
  · exact ⟨⟨-4, by norm_num⟩, by norm_num, by norm_num⟩
  · exact ⟨⟨2, by norm_num⟩, by norm_num, by norm_num⟩
  · exact ⟨⟨-3, by norm_num⟩, by norm_num, by norm_num⟩
  · exact ⟨⟨6, by norm_num⟩, by norm_num, by norm_num⟩
  · exact ⟨⟨0, by norm_num⟩, by norm_num, by norm_num⟩

theorem smHyperchargeSet5_subset_6 : smHyperchargeSet5 ⊆ smHyperchargeSet6 := by
  intro x hx
  simp only [smHyperchargeSet5, smHyperchargeSet6, Finset.mem_insert, Finset.mem_singleton] at hx ⊢
  rcases hx with rfl | rfl | rfl | rfl | rfl <;> simp

/-- Exact spread bound: any two elements `x, y ∈ smHyperchargeSet6` satisfy `|6*(x - y)| ≤ 10`. -/
theorem smHyperchargeSet6_diff_bound {x y : ℚ}
    (hx : x ∈ smHyperchargeSet6) (hy : y ∈ smHyperchargeSet6) :
    |6 * (x - y)| ≤ 10 := by
  have ⟨_, hxl, hxu⟩ := smHyperchargeSet6_six_int_bounds hx
  have ⟨_, hyl, hyu⟩ := smHyperchargeSet6_six_int_bounds hy
  rw [abs_le]
  constructor <;> linarith

/-- Exact integrality of `6*(x - y)` for any `x, y ∈ smHyperchargeSet6`. -/
theorem smHyperchargeSet6_diff_int {x y : ℚ}
    (hx : x ∈ smHyperchargeSet6) (hy : y ∈ smHyperchargeSet6) :
    ∃ n : ℤ, 6 * (x - y) = (n : ℚ) := by
  obtain ⟨⟨nx, hnx⟩, _, _⟩ := smHyperchargeSet6_six_int_bounds hx
  obtain ⟨⟨ny, hny⟩, _, _⟩ := smHyperchargeSet6_six_int_bounds hy
  refine ⟨nx - ny, ?_⟩
  push_cast
  linarith

/-- The 6-value directed readout of `S + invariantCycle t`, where `S` is an arbitrary
`S_9 × S_11 × S_13`-equivariant symmetric edge shift `(s01, s02, s12)` and `t ∈ ℚ`. -/
def affineKirchhoffImage (s01 s02 s12 t : ℚ) : Finset ℚ :=
  {s01 + 13 * t, s01 - 13 * t, s02 - 11 * t, s02 + 11 * t, s12 + 9 * t, s12 - 9 * t}

private lemma card_pair_le_two (a b : ℚ) : ({a, b} : Finset ℚ).card ≤ 2 := by
  have h1 := Finset.card_insert_le a ({b} : Finset ℚ)
  rw [Finset.card_singleton] at h1
  exact h1

private lemma card_inter_pair_le_one_of_not_subset {A : Finset ℚ} {a b : ℚ}
    (h : ¬ (a ∈ A ∧ b ∈ A)) : (A ∩ {a, b}).card ≤ 1 := by
  by_cases ha : a ∈ A
  · have hb : b ∉ A := fun hb => h ⟨ha, hb⟩
    have hsub : A ∩ {a, b} ⊆ {a} := by
      intro x hx
      rcases Finset.mem_inter.mp hx with ⟨hxA, hxp⟩
      simp only [Finset.mem_insert, Finset.mem_singleton] at hxp ⊢
      rcases hxp with rfl | rfl
      · rfl
      · exact absurd hxA hb
    exact (Finset.card_le_card hsub).trans (by simp)
  · have hsub : A ∩ {a, b} ⊆ {b} := by
      intro x hx
      rcases Finset.mem_inter.mp hx with ⟨hxA, hxp⟩
      simp only [Finset.mem_insert, Finset.mem_singleton] at hxp ⊢
      rcases hxp with rfl | rfl
      · exact absurd hxA ha
      · rfl
    exact (Finset.card_le_card hsub).trans (by simp)

/-- **Strengthened Affine-Kirchhoff No-Go Theorem**:
For ANY symmetric equivariant edge shift `(s01, s02, s12)` and ANY conserved
equivariant current amplitude `t ∈ ℚ`, the 6-value directed image
`{s01 ± 13t, s02 ∓ 11t, s12 ± 9t}` CANNOT contain the 5 nonzero Standard Model
hypercharges `{1/6, -2/3, 1/3, -1/2, 1}` (and hence cannot equal `smHyperchargeSet6`). -/
theorem no_symmetric_plus_kirchhoff_equivariant_sm_readout (s01 s02 s12 t : ℚ) :
    ¬ (smHyperchargeSet5 ⊆ affineKirchhoffImage s01 s02 s12 t) := by
  intro hsub
  by_cases ht0 : t = 0
  · subst ht0
    have hcoll : affineKirchhoffImage s01 s02 s12 0 ⊆ ({s01, s02, s12} : Finset ℚ) := by
      intro x hx
      simp only [affineKirchhoffImage, mul_zero, add_zero, sub_zero,
        Finset.mem_insert, Finset.mem_singleton] at hx ⊢
      rcases hx with rfl | rfl | rfl | rfl | rfl | rfl <;> simp
    have hcard3 : ({s01, s02, s12} : Finset ℚ).card ≤ 3 := by
      have c1 : ({s12} : Finset ℚ).card = 1 := Finset.card_singleton _
      have c2 := Finset.card_insert_le s02 ({s12} : Finset ℚ)
      have c3 := Finset.card_insert_le s01 ({s02, s12} : Finset ℚ)
      omega
    have hcard5 : smHyperchargeSet5.card = 5 := by
      simpa [smHyperchargeSet5] using hypercharge_row_five
    have hle := (Finset.card_le_card hsub).trans (Finset.card_le_card hcoll)
    omega
  let P1 : Finset ℚ := {s01 + 13 * t, s01 - 13 * t}
  let P2 : Finset ℚ := {s02 - 11 * t, s02 + 11 * t}
  let P3 : Finset ℚ := {s12 + 9 * t, s12 - 9 * t}
  have hunion : affineKirchhoffImage s01 s02 s12 t = P1 ∪ (P2 ∪ P3) := by
    ext x
    simp [affineKirchhoffImage, P1, P2, P3, or_assoc]
  have hY5_card : smHyperchargeSet5.card = 5 := by
    simpa [smHyperchargeSet5] using hypercharge_row_five
  have hcov : smHyperchargeSet5 ⊆
      (smHyperchargeSet5 ∩ P1) ∪ ((smHyperchargeSet5 ∩ P2) ∪ (smHyperchargeSet5 ∩ P3)) := by
    intro x hx
    have hmem := hsub hx
    rw [hunion] at hmem
    simp only [Finset.mem_union, Finset.mem_inter] at hmem ⊢
    rcases hmem with h1 | h2 | h3
    · exact Or.inl ⟨hx, h1⟩
    · exact Or.inr (Or.inl ⟨hx, h2⟩)
    · exact Or.inr (Or.inr ⟨hx, h3⟩)
  have hsum_card :
      5 ≤ (smHyperchargeSet5 ∩ P1).card + (smHyperchargeSet5 ∩ P2).card +
          (smHyperchargeSet5 ∩ P3).card := by
    have h1 := Finset.card_le_card hcov
    have h2 := Finset.card_union_le (smHyperchargeSet5 ∩ P1)
      ((smHyperchargeSet5 ∩ P2) ∪ (smHyperchargeSet5 ∩ P3))
    have h3 := Finset.card_union_le (smHyperchargeSet5 ∩ P2) (smHyperchargeSet5 ∩ P3)
    omega
  have hc1 : (smHyperchargeSet5 ∩ P1).card ≤ 2 :=
    (Finset.card_le_card Finset.inter_subset_right).trans (card_pair_le_two _ _)
  have hc2 : (smHyperchargeSet5 ∩ P2).card ≤ 2 :=
    (Finset.card_le_card Finset.inter_subset_right).trans (card_pair_le_two _ _)
  have hc3 : (smHyperchargeSet5 ∩ P3).card ≤ 2 :=
    (Finset.card_le_card Finset.inter_subset_right).trans (card_pair_le_two _ _)
  by_cases hP1 : s01 + 13 * t ∈ smHyperchargeSet5 ∧ s01 - 13 * t ∈ smHyperchargeSet5
  · have hP1_6a : s01 + 13 * t ∈ smHyperchargeSet6 := smHyperchargeSet5_subset_6 hP1.1
    have hP1_6b : s01 - 13 * t ∈ smHyperchargeSet6 := smHyperchargeSet5_subset_6 hP1.2
    have hbd1 : |156 * t| ≤ 10 := by
      have h := smHyperchargeSet6_diff_bound hP1_6a hP1_6b
      have heq : 6 * ((s01 + 13 * t) - (s01 - 13 * t)) = 156 * t := by ring
      rwa [heq] at h
    obtain ⟨n1, hn1⟩ := smHyperchargeSet6_diff_int hP1_6a hP1_6b
    have hn1' : 156 * t = (n1 : ℚ) := by
      have heq : 6 * ((s01 + 13 * t) - (s01 - 13 * t)) = 156 * t := by ring
      rwa [heq] at hn1
    by_cases hP2 : s02 - 11 * t ∈ smHyperchargeSet5 ∧ s02 + 11 * t ∈ smHyperchargeSet5
    · obtain ⟨n2, hn2⟩ := smHyperchargeSet6_diff_int
        (smHyperchargeSet5_subset_6 hP2.2) (smHyperchargeSet5_subset_6 hP2.1)
      have hn2' : 132 * t = (n2 : ℚ) := by
        have heq : 6 * ((s02 + 11 * t) - (s02 - 11 * t)) = 132 * t := by ring
        rwa [heq] at hn2
      have hk : 12 * t = ((6 * n2 - 5 * n1 : ℤ) : ℚ) := by
        push_cast; linarith
      set k : ℤ := 6 * n2 - 5 * n1
      have hk_ne : k ≠ 0 := by
        intro hk0
        rw [hk0] at hk
        simp at hk
        exact ht0 hk
      have hk_abs : (1 : ℚ) ≤ |(k : ℚ)| := by
        have h1 : (1 : ℤ) ≤ |k| := Int.one_le_abs hk_ne
        exact_mod_cast h1
      have h13 : (13 : ℚ) ≤ |156 * t| := by
        have hmul : 156 * t = 13 * (k : ℚ) := by linarith
        rw [hmul, abs_mul, abs_of_nonneg (by norm_num : (0 : ℚ) ≤ 13)]
        linarith
      linarith
    · have hP2_le := card_inter_pair_le_one_of_not_subset hP2
      have hP3 : s12 + 9 * t ∈ smHyperchargeSet5 ∧ s12 - 9 * t ∈ smHyperchargeSet5 := by
        by_contra hP3
        have hP3_le := card_inter_pair_le_one_of_not_subset hP3
        omega
      obtain ⟨n3, hn3⟩ := smHyperchargeSet6_diff_int
        (smHyperchargeSet5_subset_6 hP3.1) (smHyperchargeSet5_subset_6 hP3.2)
      have hn3' : 108 * t = (n3 : ℚ) := by
        have heq : 6 * ((s12 + 9 * t) - (s12 - 9 * t)) = 108 * t := by ring
        rwa [heq] at hn3
      have hk : 12 * t = ((3 * n3 - 2 * n1 : ℤ) : ℚ) := by
        push_cast; linarith
      set k : ℤ := 3 * n3 - 2 * n1
      have hk_ne : k ≠ 0 := by
        intro hk0
        rw [hk0] at hk
        simp at hk
        exact ht0 hk
      have hk_abs : (1 : ℚ) ≤ |(k : ℚ)| := by
        have h1 : (1 : ℤ) ≤ |k| := Int.one_le_abs hk_ne
        exact_mod_cast h1
      have h13 : (13 : ℚ) ≤ |156 * t| := by
        have hmul : 156 * t = 13 * (k : ℚ) := by linarith
        rw [hmul, abs_mul, abs_of_nonneg (by norm_num : (0 : ℚ) ≤ 13)]
        linarith
      linarith
  · have hP1_le := card_inter_pair_le_one_of_not_subset hP1
    have hP2 : s02 - 11 * t ∈ smHyperchargeSet5 ∧ s02 + 11 * t ∈ smHyperchargeSet5 := by
      by_contra hP2
      have hP2_le := card_inter_pair_le_one_of_not_subset hP2
      omega
    have hP3 : s12 + 9 * t ∈ smHyperchargeSet5 ∧ s12 - 9 * t ∈ smHyperchargeSet5 := by
      by_contra hP3
      have hP3_le := card_inter_pair_le_one_of_not_subset hP3
      omega
    have hP2_6a : s02 + 11 * t ∈ smHyperchargeSet6 := smHyperchargeSet5_subset_6 hP2.2
    have hP2_6b : s02 - 11 * t ∈ smHyperchargeSet6 := smHyperchargeSet5_subset_6 hP2.1
    have hbd2 : |132 * t| ≤ 10 := by
      have h := smHyperchargeSet6_diff_bound hP2_6a hP2_6b
      have heq : 6 * ((s02 + 11 * t) - (s02 - 11 * t)) = 132 * t := by ring
      rwa [heq] at h
    obtain ⟨n2, hn2⟩ := smHyperchargeSet6_diff_int hP2_6a hP2_6b
    have hn2' : 132 * t = (n2 : ℚ) := by
      have heq : 6 * ((s02 + 11 * t) - (s02 - 11 * t)) = 132 * t := by ring
      rwa [heq] at hn2
    obtain ⟨n3, hn3⟩ := smHyperchargeSet6_diff_int
      (smHyperchargeSet5_subset_6 hP3.1) (smHyperchargeSet5_subset_6 hP3.2)
    have hn3' : 108 * t = (n3 : ℚ) := by
      have heq : 6 * ((s12 + 9 * t) - (s12 - 9 * t)) = 108 * t := by ring
      rwa [heq] at hn3
    have hk : 12 * t = ((5 * n3 - 4 * n2 : ℤ) : ℚ) := by
      push_cast; linarith
    set k : ℤ := 5 * n3 - 4 * n2
    have hk_ne : k ≠ 0 := by
      intro hk0
      rw [hk0] at hk
      simp at hk
      exact ht0 hk
    have hk_abs : (1 : ℚ) ≤ |(k : ℚ)| := by
      have h1 : (1 : ℤ) ≤ |k| := Int.one_le_abs hk_ne
      exact_mod_cast h1
    have h11 : (11 : ℚ) ≤ |132 * t| := by
      have hmul : 132 * t = 11 * (k : ℚ) := by linarith
      rw [hmul, abs_mul, abs_of_nonneg (by norm_num : (0 : ℚ) ≤ 11)]
      linarith
    linarith

/-! ## Part 4: Constructive SM Witness in `ker BMinusLin` and Forced 326D Unsigned Component -/

/-- Elementary oriented triangle cycle on `(a, b, c) ∈ V9 × V11 × V13` with weight `w ∈ ℚ`. -/
def triCycle (a : V9) (b : V11) (c : V13) (w : ℚ) : EdgeCochain
  | Sum.inl (a', b') => if a' = a ∧ b' = b then w else 0
  | Sum.inr (Sum.inl (a', c')) => if a' = a ∧ c' = c then -w else 0
  | Sum.inr (Sum.inr (b', c')) => if b' = b ∧ c' = c then w else 0

/-- Every elementary triangle cycle is divergence-free (`∈ ker BMinusLin`). -/
theorem BMinus_triCycle (a : V9) (b : V11) (c : V13) (w : ℚ) :
    BMinus (triCycle a b c w) = 0 := by
  funext v
  rcases v with x | y | z
  · change -(∑ y : V11, if x = a ∧ y = b then w else 0) -
        (∑ z : V13, if x = a ∧ z = c then -w else 0) = 0
    by_cases hx : x = a
    · subst hx
      simp only [true_and, Finset.sum_ite_eq', Finset.mem_univ, ↓reduceIte]
      ring
    · simp [hx]
  · change (∑ x : V9, if x = a ∧ y = b then w else 0) -
        (∑ z : V13, if y = b ∧ z = c then w else 0) = 0
    by_cases hy : y = b
    · subst hy
      simp only [and_true, true_and, Finset.sum_ite_eq', Finset.mem_univ, ↓reduceIte]
      ring
    · simp [hy]
  · change (∑ x : V9, if x = a ∧ z = c then -w else 0) +
        (∑ y : V11, if y = b ∧ z = c then w else 0) = 0
    by_cases hz : z = c
    · subst hz
      simp only [and_true, Finset.sum_ite_eq', Finset.mem_univ, ↓reduceIte]
      ring
    · simp [hz]

/-- Exact projection of an elementary triangle cycle onto `omega_scene`: `⟨T, ω⟩ = 33 w`. -/
theorem inner1_triCycle_omega (a : V9) (b : V11) (c : V13) (w : ℚ) :
    inner1 (triCycle a b c w) omega_scene = 33 * w := by
  simp only [inner1, triCycle, omega_scene, Fintype.sum_sum_type, Fintype.sum_prod_type]
  have hAB : (∑ x : V9, ∑ y : V11, (if x = a ∧ y = b then w else 0) * (13 : ℚ)) = 13 * w := by
    have h1 : ∀ x : V9,
        (∑ y : V11, (if x = a ∧ y = b then w else 0) * (13 : ℚ)) =
          if x = a then w * 13 else 0 := by
      intro x
      by_cases hx : x = a
      · subst hx
        simp only [true_and, ite_mul, zero_mul, Finset.sum_ite_eq', Finset.mem_univ, ↓reduceIte]
      · simp [hx]
    simp_rw [h1]
    simp only [Finset.sum_ite_eq', Finset.mem_univ, ↓reduceIte]
    ring
  have hAC : (∑ x : V9, ∑ z : V13, (if x = a ∧ z = c then -w else 0) * (-11 : ℚ)) = 11 * w := by
    have h1 : ∀ x : V9,
        (∑ z : V13, (if x = a ∧ z = c then -w else 0) * (-11 : ℚ)) =
          if x = a then (-w) * (-11) else 0 := by
      intro x
      by_cases hx : x = a
      · subst hx
        simp only [true_and, ite_mul, zero_mul, Finset.sum_ite_eq', Finset.mem_univ, ↓reduceIte]
      · simp [hx]
    simp_rw [h1]
    simp only [Finset.sum_ite_eq', Finset.mem_univ, ↓reduceIte]
    ring
  have hBC : (∑ y : V11, ∑ z : V13, (if y = b ∧ z = c then w else 0) * (9 : ℚ)) = 9 * w := by
    have h1 : ∀ y : V11,
        (∑ z : V13, (if y = b ∧ z = c then w else 0) * (9 : ℚ)) =
          if y = b then w * 9 else 0 := by
      intro y
      by_cases hy : y = b
      · subst hy
        simp only [true_and, ite_mul, zero_mul, Finset.sum_ite_eq', Finset.mem_univ, ↓reduceIte]
      · simp [hy]
    simp_rw [h1]
    simp only [Finset.sum_ite_eq', Finset.mem_univ, ↓reduceIte]
    ring
  rw [hAB, hAC, hBC]
  ring

/-- Constructive conserved current in `ker BMinusLin` built from 5 vertex-disjoint
triangle cycles carrying the 5 nonzero Standard Model hypercharges
`(1/6, -2/3, 1/3, -1/2, 1)` (with `0` on the remaining edges for `ν_R^c`). -/
def smWitnessCochain : EdgeCochain :=
  triCycle 0 0 0 (1 / 6) +
  triCycle 1 1 1 (-2 / 3) +
  triCycle 2 2 2 (1 / 3) +
  triCycle 3 3 3 (-1 / 2) +
  triCycle 4 4 4 1

/-- `smWitnessCochain` lies in the 327-dimensional signed Hodge kernel `ker BMinusLin`. -/
theorem smWitnessCochain_mem_ker_BMinus :
    smWitnessCochain ∈ LinearMap.ker BMinusLin := by
  have htri : ∀ (a : V9) (b : V11) (c : V13) (w : ℚ),
      triCycle a b c w ∈ LinearMap.ker BMinusLin := by
    intro a b c w
    rw [LinearMap.mem_ker, BMinusLin_apply]
    exact BMinus_triCycle a b c w
  unfold smWitnessCochain
  exact Submodule.add_mem _ (Submodule.add_mem _ (Submodule.add_mem _
    (Submodule.add_mem _ (htri 0 0 0 _) (htri 1 1 1 _)) (htri 2 2 2 _)) (htri 3 3 3 _))
    (htri 4 4 4 _)

theorem BMinus_smWitnessCochain : BMinus smWitnessCochain = 0 := by
  rw [← BMinusLin_apply]
  exact LinearMap.mem_ker.mp smWitnessCochain_mem_ker_BMinus

/-- Exact `omega_scene` projection of `smWitnessCochain`: `⟨J_SM, ω⟩ = 33 · (1/3) = 11`. -/
theorem inner1_smWitnessCochain_omega :
    inner1 smWitnessCochain omega_scene = 11 := by
  unfold smWitnessCochain
  rw [inner1_add_left, inner1_add_left, inner1_add_left, inner1_add_left,
    inner1_triCycle_omega, inner1_triCycle_omega, inner1_triCycle_omega,
    inner1_triCycle_omega, inner1_triCycle_omega]
  norm_num

/-- `smWitnessCochain` realizes all 6 Standard Model Weyl hypercharges on concrete `(A, B)` edges. -/
theorem smWitnessCochain_realizes_all_six_sm_hypercharges :
    smWitnessCochain (Sum.inl (0, 0)) = 1 / 6 ∧
    smWitnessCochain (Sum.inl (1, 1)) = -2 / 3 ∧
    smWitnessCochain (Sum.inl (2, 2)) = 1 / 3 ∧
    smWitnessCochain (Sum.inl (3, 3)) = -1 / 2 ∧
    smWitnessCochain (Sum.inl (4, 4)) = 1 ∧
    smWitnessCochain (Sum.inl (5, 5)) = 0 := by
  refine ⟨?_, ?_, ?_, ?_, ?_, ?_⟩ <;>
    simp [smWitnessCochain, triCycle]

/-- `smWitnessCochain` necessarily excites a non-zero mode in the 326-dimensional
unsigned Hodge kernel `ker BPlusLin` via the isometry `U`. -/
theorem smWitnessCochain_nonzero_unsigned_projection :
    U (Pmg smWitnessCochain) ∈ LinearMap.ker BPlusLin ∧
    U (Pmg smWitnessCochain) ≠ 0 := by
  have hmem : Pmg smWitnessCochain ∈ SignedOmegaPerp :=
    (signed_kernel_decomposition smWitnessCochain smWitnessCochain_mem_ker_BMinus).2
  have hBPlus : U (Pmg smWitnessCochain) ∈ LinearMap.ker BPlusLin := by
    rw [LinearMap.mem_ker, BPlusLin_apply]
    have hBM : BMinus (Pmg smWitnessCochain) = 0 := by
      rw [← BMinusLin_apply]
      exact LinearMap.mem_ker.mp hmem.1
    exact U_maps_ker_BMinus_to_ker_BPlus hBM hmem.2
  have hPmg_ne : Pmg smWitnessCochain ≠ 0 := by
    intro h0
    have hval := congrFun h0 (Sum.inl ((5 : V9), (5 : V11)))
    have h55 : smWitnessCochain (Sum.inl (5, 5)) = 0 :=
      smWitnessCochain_realizes_all_six_sm_hypercharges.2.2.2.2.2
    simp only [Pmg, Pi.sub_apply, Pi.smul_apply, smul_eq_mul, Pi.zero_apply,
      inner1_smWitnessCochain_omega, h55, omega_scene] at hval
    norm_num at hval
  have hU_ne : U (Pmg smWitnessCochain) ≠ 0 := by
    intro h0
    have hinv := U_involutive (Pmg smWitnessCochain)
    rw [h0] at hinv
    have hU0 : U 0 = 0 := ULin.map_zero
    rw [hU0] at hinv
    exact hPmg_ne hinv.symm
  exact ⟨hBPlus, hU_ne⟩

/-- **Cross-Book Master Bridge (`D0-HODGE-LINKS-001` × `D0-HYPERCHARGE-GRAPH-FLOW-OWNER-001`)**:
Unifies:
1. Exact kernel dimension split `327` vs `326` and Kirchhoff-`BMinus` equivalence.
2. Literal identity of the unique equivariant cycle `invariantCycle t` with `t • omega_scene`.
3. Exact Hodge-Pythagoras norm decomposition across `ker BPlusLin` and `omega_scene`.
4. Strengthened Affine-Kirchhoff No-Go (even with arbitrary symmetric equivariant shift `S`,
   the 1D `omega_scene` line cannot carry the 5 SM hypercharges).
5. Constructive conserved witness `smWitnessCochain ∈ ker BMinusLin` realizing all 6 SM
   hypercharges with forced non-zero excitation `U (Pmg smWitnessCochain) ∈ ker BPlusLin \ {0}`,
   matched to the unique anomaly-free 5-field SM row of `SMHyperchargeRowOwner`. -/
theorem hodge_hypercharge_cross_book_bridge :
    (Module.finrank ℚ (LinearMap.ker BMinusLin) = 327 ∧
      Module.finrank ℚ (LinearMap.ker BPlusLin) = 326) ∧
    (∀ X : EdgeCochain, BMinus X = 0 ↔ ∀ i : Fin 33, ∑ j : Fin 33, cochainToFlow X i j = 0) ∧
    (∀ t : ℚ, flowToCochain (invariantCycle t).flow = t • omega_scene) ∧
    (∀ Y : EdgeCochain,
      inner1 Y Y = inner1 (U (Pmg Y)) (U (Pmg Y)) + (inner1 Y omega_scene) ^ 2 / 42471) ∧
    (∀ s01 s02 s12 t : ℚ, ¬ (smHyperchargeSet5 ⊆ affineKirchhoffImage s01 s02 s12 t)) ∧
    (smWitnessCochain ∈ LinearMap.ker BMinusLin ∧
      U (Pmg smWitnessCochain) ∈ LinearMap.ker BPlusLin ∧
      U (Pmg smWitnessCochain) ≠ 0 ∧
      inner1 smWitnessCochain omega_scene = 11) ∧
    ((smWitnessCochain (Sum.inl (0, 0)),
      smWitnessCochain (Sum.inl (1, 1)),
      smWitnessCochain (Sum.inl (2, 2)),
      smWitnessCochain (Sum.inl (3, 3)),
      smWitnessCochain (Sum.inl (4, 4))) =
      (YQ (1/6) (-(1/2)), YU (1/6) (-(1/2)), YD (1/6) (-(1/2)),
       YL (1/6) (-(1/2)), YE (1/6) (-(1/2)))) := by
  refine ⟨⟨BMinus_kernel_finrank, BPlus_kernel_finrank⟩,
    BMinus_eq_zero_iff_divergenceFree,
    flowToCochain_invariantCycle_eq_smul_omega_scene,
    hodge_pythagoras_ker_BMinus,
    no_symmetric_plus_kirchhoff_equivariant_sm_readout,
    ⟨smWitnessCochain_mem_ker_BMinus,
      smWitnessCochain_nonzero_unsigned_projection.1,
      smWitnessCochain_nonzero_unsigned_projection.2,
      inner1_smWitnessCochain_omega⟩, ?_⟩
  have hw := smWitnessCochain_realizes_all_six_sm_hypercharges
  have hsm := sm_hypercharge_row_owner.2.2
  simp only [Prod.mk.injEq] at hsm ⊢
  exact ⟨hw.1.trans hsm.1.symm, hw.2.1.trans hsm.2.1.symm, hw.2.2.1.trans hsm.2.2.1.symm,
    hw.2.2.2.1.trans hsm.2.2.2.1.symm, hw.2.2.2.2.1.trans hsm.2.2.2.2.1.symm⟩

end D0.Matter.HodgeHyperchargeGraphBridge
