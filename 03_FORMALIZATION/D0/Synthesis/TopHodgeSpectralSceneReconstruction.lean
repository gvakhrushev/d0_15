import D0.Topology.GenericTripartiteTopHodgeSpectrum
import D0.Synthesis.CarrierTopologicalScenePassport
import D0.Synthesis.SceneInvariantOverdetermination
import Mathlib.Tactic

/-!
# D0-TOP-HODGE-SPECTRAL-SCENE-RECONSTRUCTION-001

For the canonical complete-tripartite clique complex with zone sizes

```
a = p + 1,  b = q + 1,  c = r + 1,
```

the already-proved complete eigenbasis of the actual upper Hodge Laplacian
`Δ₂ = ∂₂ᵀ∂₂` supplies three intrinsic spectral coordinates:

* `D = dim C₂ = abc`;
* `H = dim ker Δ₂ = (a-1)(b-1)(c-1)`;
* `M₂ = Σ λᵢ² = D(a+b+c+6)`.

Consequently these data recover the elementary symmetric invariants

```
T = D,
V = M₂ / D - 6,
E = T + V - 1 - H.
```

Thus the top-Hodge spectrum recovers the unordered tripartite partition through
the root multiset of `X³ - V X² + E X - T`.  The scene instance is

```
(D,H,M₂) = (1287,960,50193)
```

and reconstructs the unordered zone multiset `{9,11,13}` without an ordering
hypothesis or externally supplied search bounds.

The control pair `K(2,6,6)` / `K(3,3,8)` has the same `D=72` and the same
second moment `M₂=1440`, but harmonic multiplicities `25` and `28`.
Thus dropping H fails in general. At the specific value 50193 the second
moment alone determines the partition. No spectral value is derived from M1.

Formal scope: the generic Lean theorem reconstructs the three elementary
symmetric invariants `V,E,T`; the unordered root-multiset conclusion is
packaged here for the scene values.  A separate generic polynomial-roots
injectivity theorem is not claimed by this module.
-/

namespace D0.Synthesis.TopHodgeSpectralSceneReconstruction

open scoped BigOperators
open D0.SelfReading.TypedIncidenceCarriers
open D0.Synthesis.SceneInvariantReconstruction
open D0.Topology.GenericTripartiteHomology
open D0.Topology.GenericTripartiteTopHodgeSpectrum
open D0.Synthesis.CarrierTopologicalScenePassport

/-- Dimension of the actual top-chain carrier on which `topHodgeLaplacian`
acts. -/
def topHodgeTriangleDimension (p q r : ℕ) : ℕ :=
  Fintype.card (HodgeModeIndex p q r)

/-- Harmonic multiplicity defined as the finrank of the actual Hodge kernel,
not as a declared sector count. -/
noncomputable def topHodgeHarmonicMultiplicity (p q r : ℕ) : ℕ :=
  Module.finrank ℚ
    (LinearMap.ker
      (topHodgeLaplacian (p := p) (q := q) (r := r)).mulVecLin)

/-- Second spectral moment of the actual complete eigenbasis. -/
def topHodgeSecondMoment (p q r : ℕ) : ℚ :=
  ∑ i : HodgeModeIndex p q r,
    triangleModeEigenvalue i ^ 2

/-- The mode family used in `topHodgeSecondMoment` is the already-proved
complete eigenbasis of the actual Hodge matrix. -/
theorem topHodgeSecondMoment_basis_owner
    (p q r : ℕ) (i : HodgeModeIndex p q r) :
    (topHodgeLaplacian (p := p) (q := q) (r := r)).mulVec
        (triangleModeBasis i) =
      triangleModeEigenvalue i • triangleModeBasis i :=
  topHodge_triangleModeBasis i

theorem topHodgeTriangleDimension_formula (p q r : ℕ) :
    topHodgeTriangleDimension p q r =
      (p + 1) * (q + 1) * (r + 1) := by
  simp [topHodgeTriangleDimension, HodgeModeIndex, GenericTriangle,
    TripartiteTriangle]
  ring

/-- The harmonic multiplicity is actual top homology: first identify the
Hodge kernel with `ker ∂₂`, then use the proved generic finrank theorem. -/
theorem topHodgeHarmonicMultiplicity_formula (p q r : ℕ) :
    topHodgeHarmonicMultiplicity p q r = p * q * r := by
  unfold topHodgeHarmonicMultiplicity
  rw [topHodge_kernel_eq_topKernel]
  exact boundary2_kernel_finrank

/-- Exact generic second spectral moment of the complete top-Hodge
eigenbasis.  The first moment is always `3D`; this is the first moment that
contains the vertex count. -/
theorem topHodgeSecondMoment_formula (p q r : ℕ) :
    topHodgeSecondMoment p q r =
      (((p + 1) * (q + 1) * (r + 1) : ℕ) : ℚ) *
        (((p + 1) + (q + 1) + (r + 1) + 6 : ℕ) : ℚ) := by
  simp [topHodgeSecondMoment, HodgeModeIndex, GenericTriangle,
    TripartiteTriangle, triangleModeEigenvalue, factorEigenvalue,
    Fintype.sum_prod_type, Fin.sum_univ_succ]
  ring

/-- The top-chain dimension is exactly the triangle count `T`. -/
theorem triangleCount_from_topHodgeDimension (p q r : ℕ) :
    triangleCount (p + 1) (q + 1) (r + 1) =
      topHodgeTriangleDimension p q r := by
  rw [topHodgeTriangleDimension_formula]
  rfl

/-- The second moment recovers the vertex count after division by the
nonzero top-chain dimension. -/
theorem vertexCount_from_topHodgeSecondMoment (p q r : ℕ) :
    (vertexCount (p + 1) (q + 1) (r + 1) : ℚ) =
      topHodgeSecondMoment p q r /
        topHodgeTriangleDimension p q r - 6 := by
  rw [topHodgeSecondMoment_formula, topHodgeTriangleDimension_formula]
  simp only [vertexCount]
  push_cast
  have hne :
      (((p + 1) * (q + 1) * (r + 1) : ℕ) : ℚ) ≠ 0 := by
    positivity
  field_simp
  ring

/-- The harmonic multiplicity is the Euler defect
`H = T - E + V - 1`; hence `D,H,M₂` recover the edge count `E`. -/
theorem edgeCount_from_topHodgeData (p q r : ℕ) :
    (edgeCount (p + 1) (q + 1) (r + 1) : ℤ) =
      (topHodgeTriangleDimension p q r : ℤ) +
        (vertexCount (p + 1) (q + 1) (r + 1) : ℤ) - 1 -
          (topHodgeHarmonicMultiplicity p q r : ℤ) := by
  rw [topHodgeTriangleDimension_formula,
    topHodgeHarmonicMultiplicity_formula]
  simp only [edgeCount, vertexCount]
  push_cast
  ring

/-- Generic moment-to-elementary-symmetric reconstruction bundle. -/
theorem topHodge_spectral_data_recovers_VET (p q r : ℕ) :
    triangleCount (p + 1) (q + 1) (r + 1) =
        topHodgeTriangleDimension p q r ∧
      (vertexCount (p + 1) (q + 1) (r + 1) : ℚ) =
        topHodgeSecondMoment p q r /
          topHodgeTriangleDimension p q r - 6 ∧
      (edgeCount (p + 1) (q + 1) (r + 1) : ℤ) =
        (topHodgeTriangleDimension p q r : ℤ) +
          (vertexCount (p + 1) (q + 1) (r + 1) : ℤ) - 1 -
            (topHodgeHarmonicMultiplicity p q r : ℤ) :=
  ⟨triangleCount_from_topHodgeDimension p q r,
    vertexCount_from_topHodgeSecondMoment p q r,
    edgeCount_from_topHodgeData p q r⟩

private theorem sort_three (a b c : ℕ) :
    ∃ x y z : ℕ, x ≤ y ∧ y ≤ z ∧
      ((a = x ∧ b = y ∧ c = z) ∨ (a = x ∧ b = z ∧ c = y) ∨
       (a = y ∧ b = x ∧ c = z) ∨ (a = y ∧ b = z ∧ c = x) ∨
       (a = z ∧ b = x ∧ c = y) ∨ (a = z ∧ b = y ∧ c = x)) := by
  have cases : (a ≤ b ∧ b ≤ c) ∨ (a ≤ c ∧ c ≤ b) ∨
      (b ≤ a ∧ a ≤ c) ∨ (b ≤ c ∧ c ≤ a) ∨
      (c ≤ a ∧ a ≤ b) ∨ (c ≤ b ∧ b ≤ a) := by omega
  rcases cases with h | h | h | h | h | h
  · exact ⟨a,b,c, by omega⟩
  · exact ⟨a,c,b, by omega⟩
  · exact ⟨b,a,c, by omega⟩
  · exact ⟨b,c,a, by omega⟩
  · exact ⟨c,a,b, by omega⟩
  · exact ⟨c,b,a, by omega⟩

/-- Arithmetic classification behind the unordered scene theorem: the only
labelled reduced triples are the six permutations of `(8,10,12)`.  Numeric
upper bounds are not hypotheses; ordering is used only internally to invoke
the already-proved ordered representative theorem. -/
theorem reduced_scene_six_permutations
    (p q r : ℕ)
    (hV : vertexCount (p + 1) (q + 1) (r + 1) = 33)
    (hB : p * q * r = 960) :
    (p = 8 ∧ q = 10 ∧ r = 12) ∨
    (p = 8 ∧ q = 12 ∧ r = 10) ∨
    (p = 10 ∧ q = 8 ∧ r = 12) ∨
    (p = 10 ∧ q = 12 ∧ r = 8) ∨
    (p = 12 ∧ q = 8 ∧ r = 10) ∨
    (p = 12 ∧ q = 10 ∧ r = 8) := by
  obtain ⟨x, y, z, hxy, hyz, perm⟩ := sort_three p q r
  have data : vertexCount (x + 1) (y + 1) (z + 1) = 33 ∧ x * y * z = 960 := by
    rcases perm with h | h | h | h | h | h <;>
      rcases h with ⟨rfl, rfl, rfl⟩ <;>
      simpa only [vertexCount, add_comm, add_left_comm, add_assoc,
        mul_comm, mul_left_comm, mul_assoc] using And.intro hV hB
  have he : (x + 1, y + 1, z + 1) = (9, 11, 13) := by
    exact reconstruct_from_vertices_reduced_product _ _ _
      (Nat.succ_pos _) (Nat.succ_le_succ hxy) (Nat.succ_le_succ hyz) data.1 data.2
  simp only [Prod.mk.injEq] at he
  obtain ⟨hx, hy, hz⟩ : x = 8 ∧ y = 10 ∧ z = 12 := by clear perm; omega
  rwa [hx, hy, hz] at perm

/-- Unordered arithmetic scene reconstruction. -/
theorem reduced_scene_unordered
    (p q r : ℕ)
    (hV : vertexCount (p + 1) (q + 1) (r + 1) = 33)
    (hB : p * q * r = 960) :
    ({p + 1, q + 1, r + 1} : Multiset ℕ) =
      ({9, 11, 13} : Multiset ℕ) := by
  rcases reduced_scene_six_permutations p q r hV hB with
    h | h | h | h | h | h
  all_goals
    rcases h with ⟨rfl, rfl, rfl⟩
    decide

/-- Exact source-scene spectral coordinates. -/
theorem scene_topHodge_spectral_coordinates :
    topHodgeTriangleDimension 8 10 12 = 1287 ∧
      topHodgeHarmonicMultiplicity 8 10 12 = 960 ∧
      topHodgeSecondMoment 8 10 12 = 50193 := by
  rw [topHodgeTriangleDimension_formula,
    topHodgeHarmonicMultiplicity_formula,
    topHodgeSecondMoment_formula]
  norm_num

/-- A unit part would give `bc(b+c) = 3` modulo 7, which is impossible. -/
private lemma no_unit (b c : ℕ) (h : 1 * b * c * (1 + b + c + 6) = 50193) :
    False := by
  have bad : ∀ i j : Fin 7, ¬ (i.val * j.val * (i.val + j.val) ≡ 3 [MOD 7]) := by decide
  have hb := Nat.mod_modEq b 7
  have hc := Nat.mod_modEq c 7
  apply bad ⟨b%7, by omega⟩ ⟨c%7, by omega⟩
  refine ((hb.mul hc).mul (hb.add hc)).trans ?_
  rw [show (3 : ℕ) = 50193 % 7 from rfl, ← h, one_mul,
    show 1 + b + c + 6 = b + c + 7 by omega]
  exact ((Nat.ModEq.mul_left (b*c) (Nat.left_modEq_add_iff.mpr (dvd_refl 7)))).trans
    (Nat.mod_modEq _ _).symm

/-- For ordered parts the only possible divisor `V + 6` is 39. Below 39
AM–GM bounds the product. The next divisor 99 already requires a unit
or even part. -/
private theorem ordered_moment (a b c : ℕ) (ha : 0 < a) (hab : a ≤ b) (hbc : b ≤ c)
    (h : a * b * c * (a + b + c + 6) = 50193) :
    (a, b, c) = (9, 11, 13) := by
  set d := a + b + c + 6 with hd
  have low : 39 ≤ d := by
    by_contra! small
    have hsum : b + c ≤ 32 - a := by omega
    have hmax : a * (32 - a) ^ 2 ≤ 4854 := by
      have : a ≤ 10 := by omega
      interval_cases a <;> decide
    have hp := Nat.mul_le_mul_left a
      ((four_mul_le_sq_add b c).trans (Nat.pow_le_pow_left hsum 2))
    have hx : a * b * c ≤ 1213 := by nlinarith only [hmax, hp]
    have := Nat.mul_le_mul hx (show d ≤ 38 by omega)
    omega
  have high : d < 99 := by
    by_contra! big
    have small : a * b * c ≤ 507 := by
      have := Nat.mul_le_mul_left (a*b*c) big
      omega
    have ha3 : 3 ≤ a := by
      have advd : a ∣ 50193 := by
        rw [← h, mul_assoc, mul_assoc]
        exact dvd_mul_right _ _
      by_contra! lt
      interval_cases a
      · rw [hd] at h
        exact no_unit b c h
      · exact (by decide : ¬ (2 : ℕ) ∣ 50193) advd
    have hc := Nat.mul_le_mul_right c (Nat.mul_le_mul ha3 (ha3.trans hab))
    have hb : 19 ≤ b := by omega
    have := Nat.mul_le_mul (Nat.mul_le_mul ha3 hb) (hb.trans hbc)
    omega
  have dvd : d ∣ 50193 := by rw [← h]; exact dvd_mul_left _ _
  have gap : ∀ n : Fin 99, 39 ≤ n.val → n.val ∣ 50193 → n.val = 39 := by decide
  have eq : d = 39 := gap ⟨d, high⟩ low dvd
  rw [eq] at h
  exact D0.Synthesis.SceneInvariantOverdetermination.vertex_triangle_selective
    a b c hab hbc (by unfold D0.Synthesis.TransportSpectrumBlindness.V; omega)
      (by unfold D0.Synthesis.TransportSpectrumBlindness.T; omega)

/-- One scalar suffices at this particular value. The complete tripartite
model and positive integral part sizes are essential to the inference. -/
theorem reconstruct_scene_from_second_moment (p q r : ℕ)
    (hM2 : topHodgeSecondMoment p q r = 50193) :
    ({p + 1, q + 1, r + 1} : Multiset ℕ) = {9, 11, 13} := by
  rw [topHodgeSecondMoment_formula] at hM2
  obtain ⟨x,y,z,hxy,hyz,perm⟩ := sort_three (p + 1) (q + 1) (r + 1)
  have h : (p+1)*(q+1)*(r+1)*((p+1)+(q+1)+(r+1)+6) = 50193 := by exact_mod_cast hM2
  have hs : x*y*z*(x+y+z+6) = 50193 := by
    rcases perm with h' | h' | h' | h' | h' | h' <;>
      rcases h' with ⟨rfl,rfl,rfl⟩ <;>
      simpa only [add_comm, add_assoc, add_left_comm, mul_comm, mul_assoc, mul_left_comm] using h
  have he := ordered_moment x y z (by omega) hxy hyz hs
  simp only [Prod.mk.injEq] at he
  rcases perm with h' | h' | h' | h' | h' | h'
  all_goals
    obtain ⟨hx,hy,hz⟩ := h'
    rw [hx, hy, hz, he.1, he.2.1, he.2.2] <;> decide

/-- **Compatibility form.** Any canonical complete-tripartite top-Hodge operator
with the scene's top-chain dimension, actual harmonic multiplicity and second
spectral moment has the unordered zone multiset `{9,11,13}`.  There is no
ordering assumption and no externally supplied search bound. -/
theorem reconstruct_scene_unordered_from_topHodge_spectral_data
    (p q r : ℕ)
    (_hD : topHodgeTriangleDimension p q r = 1287)
    (_hH : topHodgeHarmonicMultiplicity p q r = 960)
    (hM2 : topHodgeSecondMoment p q r = 50193) :
    ({p + 1, q + 1, r + 1} : Multiset ℕ) =
      ({9, 11, 13} : Multiset ℕ) :=
  reconstruct_scene_from_second_moment p q r hM2

/-- Load-bearing control: equal top-chain dimension and equal second moment do
not determine the partition without the actual harmonic multiplicity. -/
theorem harmonic_multiplicity_is_load_bearing :
    topHodgeTriangleDimension 1 5 5 = 72 ∧
      topHodgeTriangleDimension 2 2 7 = 72 ∧
      topHodgeSecondMoment 1 5 5 = 1440 ∧
      topHodgeSecondMoment 2 2 7 = 1440 ∧
      topHodgeHarmonicMultiplicity 1 5 5 = 25 ∧
      topHodgeHarmonicMultiplicity 2 2 7 = 28 ∧
      ({2, 6, 6} : Multiset ℕ) ≠
        ({3, 3, 8} : Multiset ℕ) := by
  rw [topHodgeTriangleDimension_formula,
    topHodgeTriangleDimension_formula,
    topHodgeSecondMoment_formula,
    topHodgeSecondMoment_formula,
    topHodgeHarmonicMultiplicity_formula,
    topHodgeHarmonicMultiplicity_formula]
  norm_num
  decide

end D0.Synthesis.TopHodgeSpectralSceneReconstruction
