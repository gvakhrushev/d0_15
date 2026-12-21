import D0.Foundation.Q8Anisotropy
import Mathlib.LinearAlgebra.Trace
import D0.Representation.Omega8Q8TypedBridge
import Mathlib.Tactic
import D0.SelfReading.TypedCapacityRawScene
import D0.Representation.CompatibleInvolutionClassification

/-! The orientation flip on Ω₈ fixes the added points of V9, V11 and V13.
It acts trivially on the three-zone quotient. On the pointed shell itself
the four projectors survive sign changes. The last section specifies the
coordinates and the residual freedom. -/

namespace D0.Representation.OrientationZoneDescentNoGo

open D0.SelfReading.TypedCapacityRawScene
open D0.Representation.CompatibleInvolutionClassification

abbrev M3 := Matrix (Fin 3) (Fin 3) ℚ

/-- Pointwise owned orientation flip on Omega8 = Role x Bool. -/
def flipOmegaPoint (x : D0.Omega8) : D0.Omega8 :=
  (x.1, !x.2)

/-- Extend orientation through V9 = Omega8 + Witness. -/
def flipV9 : D0.V9 → D0.V9
  | Sum.inl x => Sum.inl (flipOmegaPoint x)
  | Sum.inr w => Sum.inr w

/-- Extend through V11 = V9 + Dyad, fixing the added dyad. -/
def flipV11 : D0.V11 → D0.V11
  | Sum.inl x => Sum.inl (flipV9 x)
  | Sum.inr d => Sum.inr d

/-- Extend through V13 = V9 + Role, fixing the added role block. -/
def flipV13 : D0.V13 → D0.V13
  | Sum.inl x => Sum.inl (flipV9 x)
  | Sum.inr r => Sum.inr r

/-- Canonical orientation extension to the typed 33-vertex carrier. -/
def flipTyped : TypedVertex → TypedVertex
  | .zone9 x => .zone9 (flipV9 x)
  | .zone11 x => .zone11 (flipV11 x)
  | .zone13 x => .zone13 (flipV13 x)

theorem flipOmegaPoint_involutive (x : D0.Omega8) :
    flipOmegaPoint (flipOmegaPoint x) = x := by
  rcases x with ⟨r, o⟩
  cases o <;> rfl

theorem flipV9_involutive (x : D0.V9) :
    flipV9 (flipV9 x) = x := by
  rcases x with x | w
  · simp [flipV9, flipOmegaPoint_involutive]
  · rfl

theorem flipV11_involutive (x : D0.V11) :
    flipV11 (flipV11 x) = x := by
  rcases x with x | d
  · simp [flipV11, flipV9_involutive]
  · rfl

theorem flipV13_involutive (x : D0.V13) :
    flipV13 (flipV13 x) = x := by
  rcases x with x | r
  · simp [flipV13, flipV9_involutive]
  · rfl

theorem flipTyped_involutive (x : TypedVertex) :
    flipTyped (flipTyped x) = x := by
  rcases x with x | x | x
  · simp [flipTyped, flipV9_involutive]
  · simp [flipTyped, flipV11_involutive]
  · simp [flipTyped, flipV13_involutive]

/-- A concrete upstream point on which orientation acts nontrivially. -/
def omegaPlus : D0.Omega8 := ((0, 0), false)

theorem orientation_is_nontrivial_upstairs :
    flipOmegaPoint omegaPlus ≠ omegaPlus := by
  native_decide

/-- Crucial descent fact: orientation never changes the scene zone. -/
theorem flipTyped_preserves_zone (x : TypedVertex) :
    typedZone (flipTyped x) = typedZone x := by
  rcases x with x | x | x <;> rfl

/-- Hence the complete-tripartite graph itself is unchanged. -/
theorem flipTyped_preserves_adjacency (i j : TypedVertex) :
    typedAdj (flipTyped i) (flipTyped j) = typedAdj i j := by
  unfold typedAdj
  rw [flipTyped_preserves_zone i, flipTyped_preserves_zone j]

/-- Any purported action on the three zone labels induced by the pointwise
orientation extension is forced to be the identity. -/
theorem induced_zone_action_eq_id
    (τ : Fin 3 → Fin 3)
    (hτ : ∀ x : TypedVertex,
      typedZone (flipTyped x) = τ (typedZone x)) :
    τ = id := by
  funext z
  fin_cases z
  · have h := hτ (.zone9 (Sum.inr PUnit.unit))
    simpa [flipTyped, typedZone] using h.symm
  · have h := hτ (.zone11 (Sum.inr (0 : D0.Dyad)))
    simpa [flipTyped, typedZone] using h.symm
  · have h := hτ (.zone13 (Sum.inr ((0, 0) : D0.Role)))
    simpa [flipTyped, typedZone] using h.symm

/-- The ordinary linear quotient action is therefore scalar +I. -/
def directZoneOrientation : M3 := (1 : M3)

theorem direct_zone_orientation_scalar :
    directZoneOrientation = (1 : M3) := rfl

/-- Scalar descent lands on the nc=12 branch, not the non-scalar nc=8 branch. -/
theorem direct_zone_orientation_nc_twelve :
    ncReadout directZoneOrientation = 12 := by
  native_decide

/-- Concrete graph-level loss of the terminal subset: an Omega8 point and the
halt witness live in the same zone and have identical adjacency rows. -/
def omegaAsV9 : D0.V9 := Sum.inl omegaPlus
def haltAsV9 : D0.V9 := Sum.inr PUnit.unit

theorem omega_and_halt_same_graph_row :
    ∀ y : TypedVertex,
      typedAdj (.zone9 omegaAsV9) y =
        typedAdj (.zone9 haltAsV9) y := by
  intro y
  rcases y with y | y | y <;> rfl

/-- Capstone no-go: orientation is nontrivial on the typed terminal carrier,
but ordinary descent through the scene/generation quotient is necessarily
trivial and scalar. -/
theorem orientation_zone_descent_nogo :
    flipOmegaPoint omegaPlus ≠ omegaPlus ∧
    (∀ x : TypedVertex, typedZone (flipTyped x) = typedZone x) ∧
    (∀ i j : TypedVertex,
      typedAdj (flipTyped i) (flipTyped j) = typedAdj i j) ∧
    (∀ (τ : Fin 3 → Fin 3),
      (∀ x : TypedVertex,
        typedZone (flipTyped x) = τ (typedZone x)) →
      τ = id) ∧
    ncReadout directZoneOrientation = 12 :=
  ⟨orientation_is_nontrivial_upstairs,
    flipTyped_preserves_zone,
    flipTyped_preserves_adjacency,
    induced_zone_action_eq_id,
    direct_zone_orientation_nc_twelve⟩

end D0.Representation.OrientationZoneDescentNoGo

/-! Pointed shell of Book 01 §01.7.1A and Book 05 §05.8.V. The order
of the axes in the typed cocycle is D,C,B. The book uses B,C,D. -/

namespace D0.Representation.PointedShell

open D0.Claims (Q8)
open D0.Representation.Omega8Q8TypedBridge
open D0.Representation.Omega8OrientationDecomposition
open Matrix

abbrev Shell : Type := V9
abbrev Flips := Bool × Bool × Bool

def bit (s : Flips) (r : Role) : Bool :=
  if r = B then s.1 else if r = C then s.2.1 else if r = D then s.2.2 else false

def change (s : Flips) (x : Omega8) : Omega8 :=
  (x.1, x.2 ^^ bit s x.1)

def change9 (s : Flips) : Shell → Shell := Sum.map (change s) id

theorem change9_involutive (s : Flips) : Function.Involutive (change9 s) := by
  rintro (⟨r,b⟩|w) <;> simp [change9, change]

def bookIndex (x : Omega8) : Fin 8 :=
  ![0,1,6,7,4,5,2,3] (omegaToDedekind x)

def axisMap : Fin 8 → Fin 8 := ![0,1,6,7,4,5,3,2]

def respectsProduct (f : Fin 8 → Fin 8) : Prop :=
  ∀ i j, f (Q8.mul i j) = Q8.mul (f i) (f j)

theorem role_conventions :
    bookIndex (B,false) = 2 ∧ bookIndex (C,false) = 4 ∧ bookIndex (D,false) = 6 ∧
    (∀ x, axisMap (bookIndex x) = omegaToDedekind (change (false,false,true) x)) ∧
    respectsProduct axisMap ∧
    Q8.mul (omegaToDedekind (B,false)) (omegaToDedekind (C,false)) ≠
      omegaToDedekind (D,false) := by
  unfold respectsProduct
  decide +kernel

/-- The multiplication sign in the typed coordinates. -/
theorem cocycle_product (x y : Omega8) :
    Q8.mul (omegaToDedekind x) (omegaToDedekind y) =
    omegaToDedekind (x.1 + y.1, (x.2 ^^ y.2) ^^ (q8Cocycle x.1 y.1 == 1)) := by
  revert x y
  decide +kernel

/-- The squaring sign in this table is precisely the anisotropic form
of Book 01. This checks the convention on both lifts of every role. -/
theorem typed_square (x : Omega8) :
    Q8.mul (omegaToDedekind x) (omegaToDedekind x) =
      omegaToDedekind (A, D0.Foundation.Q8Anisotropy.qMinus
        ![(x.1.1.val : ZMod 2), (x.1.2.val : ZMod 2)] == 1) := by
  rw [cocycle_product]
  revert x
  decide +kernel

def permutePair (s : Flips) (x : Fin 8) : Fin 8 :=
  if x < 2 then x else
    if (if x < 4 then s.1 else if x < 6 then s.2.1 else s.2.2) then
      if x.val % 2 = 0 then x + 1 else x - 1
    else x

theorem extends_pair_action :
    ∀ s x, bookIndex (change s x) = permutePair s (bookIndex x) := by
  decide +kernel

theorem table_iff_even : ∀ s, respectsProduct (permutePair s) ↔ s.2.2 = (s.1 ^^ s.2.1) := by
  unfold respectsProduct
  decide +kernel

theorem exponent_four (x : Fin 8) : Q8.mul (Q8.mul x x) (Q8.mul x x) = 0 := by
  revert x
  decide +kernel

theorem no_invariant_label {α : Type*} (f : Shell → α) (hf : Function.Injective f)
    (s : Flips) (hne : s ≠ (false,false,false)) :
    ¬ ∀ x, f (change9 s x) = f x := by
  intro h
  have fixed : ∀ x, change9 s x = x := fun x => hf (h x)
  exact hne ((show ∀ t, (∀ x, change9 t x = x) → t = (false,false,false) by
    decide +kernel) s fixed)

theorem label_maps_bijective : Function.Bijective bookIndex ∧ Function.Bijective axisMap := by
  unfold Function.Bijective Function.Injective Function.Surjective
  decide +kernel

/-- A relabelling preserving all four pair names and the positive identity
can only change the other three signs. -/
theorem classify_changes (p : Equiv.Perm Omega8)
    (hrole : ∀ x, (p x).1 = x.1) (ha : p (A,false) = (A,false)) :
    ∃! s, ∀ x, p x = change s x := by
  let s : Flips := ((p (B,false)).2, (p (C,false)).2, (p (D,false)).2)
  have low (r : Role) : (p (r,false)).2 = bit s r := by
    have roles : ∀ t : Role, t = A ∨ t = B ∨ t = C ∨ t = D := by decide
    rcases roles r with rfl|rfl|rfl|rfl
    · rw [ha]; rfl
    · rfl
    · rfl
    · rfl
  refine ⟨s, ?_, ?_⟩
  · rintro ⟨r,b⟩
    refine Prod.ext (hrole _) ?_
    cases b
    · simpa [change] using low r
    · have hne : (p (r,true)).2 ≠ (p (r,false)).2 := by
        intro he
        have h := p.injective (show p (r,true) = p (r,false) from
          Prod.ext ((hrole (r,true)).trans (hrole (r,false)).symm) he)
        simp at h
      rw [low] at hne
      change _ = (true ^^ bit s r)
      revert hne
      cases (p (r,true)).2 <;> cases bit s r <;> decide
  · intro t ht
    unfold s
    rw [ht,ht,ht]
    simp [change, bit, B, C, D]

theorem full_and_middle_change_counts :
    Fintype.card Flips = 8 ∧
    (Finset.univ.filter fun s : Flips => s.2.2 = (s.1 ^^ s.2.1)).card = 4 ∧
    (∀ s : Flips, (∀ r, change s (r,false) = (r,false)) ↔ s = (false,false,false)) := by
  decide +kernel

abbrev M9 := Matrix Shell Shell ℚ

def ext8 (P : MOmega) : M9 := fromBlocks P 0 0 0

def atPoint : M9 := fromBlocks 0 0 0 1

def avg : M9 := fun _ _ => 1/9

def contrast : M9 := atPoint + ext8 typedE0 - avg

/-- Every role sign change preserves these projectors. The vectors inside a
block can still change. -/
theorem labels_independent :
    ∀ s x y, let i := change9 s x
             let j := change9 s y
             atPoint i j = atPoint x y ∧
             ext8 typedE0 i j = ext8 typedE0 x y ∧
             ext8 typedE4 i j = ext8 typedE4 x y ∧
             ext8 typedE3 i j = ext8 typedE3 x y ∧
             contrast i j = contrast x y := by
  decide +kernel

theorem pointed_blocks :
    atPoint + ext8 typedE0 + ext8 typedE4 + ext8 typedE3 = 1 ∧
    avg + contrast + ext8 typedE4 + ext8 typedE3 = 1 := by
  have h : atPoint + ext8 typedE0 + ext8 typedE4 + ext8 typedE3 = 1 := by
    simp only [atPoint, ext8, fromBlocks_add, zero_add, add_zero, typed_projectors_sum,
      fromBlocks_one]
  exact ⟨h, by rwa [contrast, add_sub_cancel]⟩

theorem projector_products :
    atPoint*atPoint = atPoint ∧ ext8 typedE0 * ext8 typedE0 = ext8 typedE0 ∧
    ext8 typedE4 * ext8 typedE4 = ext8 typedE4 ∧
    ext8 typedE3 * ext8 typedE3 = ext8 typedE3 ∧
    avg*avg = avg ∧ contrast*contrast = contrast := by
  refine ⟨?_, ?_, ?_, ?_, ?_, ?_⟩
  · simp [atPoint, fromBlocks_multiply]
  · simp [ext8, fromBlocks_multiply, typedE0_idempotent]
  · change ext8 oddProjector * ext8 oddProjector = ext8 oddProjector
    simp [ext8, fromBlocks_multiply, oddProjector_idempotent]
  · simp [ext8, fromBlocks_multiply, typedE3_idempotent]
  · decide +kernel
  · decide +kernel

theorem traces :
    atPoint.trace = 1 ∧ (ext8 typedE0).trace = 1 ∧ (ext8 typedE4).trace = 4 ∧
    (ext8 typedE3).trace = 3 ∧ avg.trace = 1 ∧ contrast.trace = 1 := by
  decide +kernel

private theorem rank_of (P : M9) (k : ℕ) (hp : P * P = P) (h : P.trace = k) :
    Module.finrank ℚ (LinearMap.range (Matrix.toLin' P)) = k := by
  have hi := (LinearMap.isProj_range_iff_isIdempotentElem (Matrix.toLin' P)).mpr
    (show IsIdempotentElem (Matrix.toLin' P) from by
      change Matrix.toLin' P ∘ₗ Matrix.toLin' P = _
      rw [← Matrix.toLin'_mul, hp])
  rw [← Matrix.trace_toLin'_eq, hi.trace] at h
  exact_mod_cast h

theorem pointed_ranks :
    Module.finrank ℚ (LinearMap.range (Matrix.toLin' atPoint)) = 1 ∧
    Module.finrank ℚ (LinearMap.range (Matrix.toLin' (ext8 typedE0))) = 1 ∧
    Module.finrank ℚ (LinearMap.range (Matrix.toLin' (ext8 typedE4))) = 4 ∧
    Module.finrank ℚ (LinearMap.range (Matrix.toLin' (ext8 typedE3))) = 3 ∧
    Module.finrank ℚ (LinearMap.range (Matrix.toLin' avg)) = 1 ∧
    Module.finrank ℚ (LinearMap.range (Matrix.toLin' contrast)) = 1 := by
  obtain ⟨a,b,c,d,e,f⟩ := projector_products
  obtain ⟨ha,hb,hc,hd,he,hf⟩ := traces
  exact ⟨rank_of _ _ a (by norm_num [ha]), rank_of _ _ b (by norm_num [hb]),
    rank_of _ _ c (by norm_num [hc]), rank_of _ _ d (by norm_num [hd]),
    rank_of _ _ e (by norm_num [he]), rank_of _ _ f (by norm_num [hf])⟩

theorem average_kernel (v : Shell → ℚ) :
    avg *ᵥ v = 0 ↔ ∑ i, v i = 0 := by
  simp [funext_iff, avg, Matrix.mulVec, dotProduct, ← Finset.mul_sum]

theorem pointed_orthogonal :
    atPoint * ext8 typedE0 = 0 ∧
    avg * contrast = 0 ∧ avg * ext8 typedE3 = 0 ∧ avg * ext8 typedE4 = 0 ∧
    contrast * ext8 typedE3 = 0 ∧ contrast * ext8 typedE4 = 0 ∧
    ext8 typedE4 * ext8 typedE3 = 0 ∧
    avgᵀ = avg ∧ atPointᵀ = atPoint ∧ contrastᵀ = contrast ∧
    (ext8 typedE0)ᵀ = ext8 typedE0 ∧ (ext8 typedE4)ᵀ = ext8 typedE4 ∧
    (ext8 typedE3)ᵀ = ext8 typedE3 := by
  refine ⟨?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_⟩ <;> decide +kernel

end D0.Representation.PointedShell
