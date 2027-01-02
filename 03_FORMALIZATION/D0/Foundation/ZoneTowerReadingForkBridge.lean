import D0.Core.FiniteTypes
import D0.Foundation.EquivariantM1
import Mathlib.Tactic

/-!
# D0-ZONE-TOWER-READING-FORK-001 — Metric Embeddings & Reading Fork over V₉

Resolves the structural reading fork between `V11 = V9 ⊕ Dyad` and
`V13 = V9 ⊕ Role` over the common base `V9` (`BOOK_01 §01.20`):

1. **Family of `V9`-fixing embeddings** `embedV11ToV13 f : V11 → V13` induced
   by `f : Dyad → Role`. Injectivity of the lifted map is equivalent to
   injectivity of `f`. There are exactly `12` ordered injections `Dyad ↪ Role`.
2. **Exact Hamming-metric classification**:
   - Using `roleHamming` on `Role = Dyad × Dyad` and `dyadDist` on `Dyad`,
     extended over `V9` with any cross-sector weight `w : ℕ`:
     `embedV11ToV13 f` is an exact isometry iff `roleHamming (f 0) (f 1) = 1`.
   - Exactly **8** injections are Hamming isometries (edge embeddings, `d_H = 1`).
   - Exactly **4** injections are non-isometric diagonal/antipodal embeddings
     (`d_H = 2`), including the coordinate presentation `antiDiag d = (d, 1 - d)`.
   - Thus `antiDiag` is **not** a Hamming isometry; it stretches the added
     summand by factor `2`.
3. **Symmetry & Reading-Fork No-Go** under `Aut(Role) ≅ (ℤ₂ × ℤ₂) ⋊ S₂` (order 8):
   - Every element of `RoleAut` preserves `roleHamming` and acts bijectively.
   - No injection `f : Dyad → Role` is fixed by all of `RoleAut`.
   - By `D0.Foundation.EquivariantM1.no_m1_forced_of_pointwise_movable`, no
     `RoleAut`-invariant predicate can M1-force a unique embedding `V11 → V13`
     over `V9`.
   - Exact image-stabilizer counts: an edge embedding image has stabilizer of
     order `2` (flipping the unused bit), whereas the `antiDiag` image
     `{(0,1), (1,0)}` has stabilizer of order `4`.
4. **Tagged 33-vertex carrier vs collapsed 13-vertex union**:
   - On `TaggedScene := V9 ⊕ (V11 ⊕ V13)` (`card = 33`), collapsing the shared
     `V9` base into `V13` (`card = 13`) is surjective but strictly non-injective,
     losing `20` vertices. Hence `V11 ↪ V13` over `V9` does **not** constitute a
     literal inclusion of graph parts of `K(9,11,13)`.

Hygiene: `0 sorry`, `0 custom axiom`, `0 native_decide`.
Epistemic boundary: `GR_closed=false` (0/16 externally accepted obligations).
-/

namespace D0.Foundation.ZoneTowerReadingForkBridge

open D0
open D0.Foundation
open D0.Foundation.EquivariantM1

/-! ## 1. Base-preserving embeddings `V11 → V13` over `V9` -/

/-- Lift a map on the added summands `f : Dyad → Role` to a map `V11 → V13`
that acts as the identity on the shared base `V9`. -/
def embedV11ToV13 (f : Dyad → Role) : V11 → V13
  | Sum.inl v => Sum.inl v
  | Sum.inr d => Sum.inr (f d)

theorem embedV11ToV13_fixes_base (f : Dyad → Role) (v : V9) :
    embedV11ToV13 f (Sum.inl v) = Sum.inl v := rfl

theorem embedV11ToV13_summand (f : Dyad → Role) (d : Dyad) :
    embedV11ToV13 f (Sum.inr d) = Sum.inr (f d) := rfl

theorem embedV11ToV13_injective_iff (f : Dyad → Role) :
    Function.Injective (embedV11ToV13 f) ↔ Function.Injective f := by
  constructor
  · intro h d1 d2 hd
    have := h (by simp [embedV11ToV13, hd] : embedV11ToV13 f (Sum.inr d1) = embedV11ToV13 f (Sum.inr d2))
    exact Sum.inr.inj this
  · intro h x1 x2 hx
    cases x1 with
    | inl v1 =>
      cases x2 with
      | inl v2 =>
        exact congrArg Sum.inl (Sum.inl.inj hx)
      | inr d2 =>
        simp [embedV11ToV13] at hx
    | inr d1 =>
      cases x2 with
      | inl v2 =>
        simp [embedV11ToV13] at hx
      | inr d2 =>
        exact congrArg Sum.inr (h (Sum.inr.inj hx))

/-- The anti-diagonal coordinate presentation from `BOOK_01 §01.20`:
`d ↦ (d, 1 - d)` on `Dyad = Fin 2`. -/
def antiDiag : Dyad → Role
  | 0 => (0, 1)
  | 1 => (1, 0)

theorem antiDiag_eq_sub (d : Dyad) : antiDiag d = (d, 1 - d) := by
  fin_cases d <;> rfl

theorem antiDiag_injective : Function.Injective antiDiag := by
  intro a b h
  fin_cases a <;> fin_cases b <;> simp_all [antiDiag]

/-- A canonical Hamming-isometric edge embedding: `d ↦ (0, d)`. -/
def edgeEmbed0 : Dyad → Role
  | d => (0, d)

theorem edgeEmbed0_injective : Function.Injective edgeEmbed0 := by
  intro a b h
  exact (Prod.mk.inj h).2

/-- A map `Dyad → Role` is determined by the ordered pair `(f 0, f 1)`. -/
def dyadRoleEquivPair : (Dyad → Role) ≃ (Role × Role) where
  toFun f := (f 0, f 1)
  invFun p d := if d = 0 then p.1 else p.2
  left_inv f := by
    funext d
    fin_cases d <;> rfl
  right_inv p := by
    cases p
    rfl

theorem card_dyad_to_role : Fintype.card (Dyad → Role) = 16 := by
  rw [Fintype.card_congr dyadRoleEquivPair]
  simp [Role, Dyad]

theorem injective_dyad_to_role_iff (f : Dyad → Role) :
    Function.Injective f ↔ f 0 ≠ f 1 := by
  constructor
  · intro h heq
    have : (0 : Dyad) = 1 := h heq
    exact absurd this (by decide)
  · intro hne a b hab
    fin_cases a <;> fin_cases b
    · rfl
    · exact absurd hab hne
    · exact absurd hab.symm hne
    · rfl

/-- Ordered count of injections `Dyad → Role` is `4 × 3 = 12`. -/
theorem card_injective_dyad_to_role :
    (Finset.univ.filter (fun p : Role × Role => p.1 ≠ p.2)).card = 12 := by
  decide

/-! ## 2. Hamming metrics over `V₉` and exact isometry classification -/

/-- Discrete metric on `Dyad = Fin 2`. -/
def dyadDist (a b : Dyad) : ℕ :=
  if a = b then 0 else 1

/-- Hamming distance on `Role = Dyad × Dyad`. -/
def roleHamming (p q : Role) : ℕ :=
  dyadDist p.1 q.1 + dyadDist p.2 q.2

theorem dyadDist_self (a : Dyad) : dyadDist a a = 0 := by
  simp [dyadDist]

theorem dyadDist_symm (a b : Dyad) : dyadDist a b = dyadDist b a := by
  fin_cases a <;> fin_cases b <;> decide

theorem dyadDist_eq_zero_iff (a b : Dyad) : dyadDist a b = 0 ↔ a = b := by
  fin_cases a <;> fin_cases b <;> decide

theorem dyadDist_triangle (a b c : Dyad) :
    dyadDist a c ≤ dyadDist a b + dyadDist b c := by
  fin_cases a <;> fin_cases b <;> fin_cases c <;> decide

theorem roleHamming_self (p : Role) : roleHamming p p = 0 := by
  simp [roleHamming, dyadDist_self]

theorem roleHamming_symm (p q : Role) : roleHamming p q = roleHamming q p := by
  simp [roleHamming, dyadDist_symm]

theorem roleHamming_eq_zero_iff (p q : Role) : roleHamming p q = 0 ↔ p = q := by
  cases p; cases q
  simp [roleHamming, dyadDist_eq_zero_iff]

theorem roleHamming_triangle (p q r : Role) :
    roleHamming p r ≤ roleHamming p q + roleHamming q r := by
  simp only [roleHamming]
  have h1 := dyadDist_triangle p.1 q.1 r.1
  have h2 := dyadDist_triangle p.2 q.2 r.2
  omega

/-- Metric on `V11 = V9 ⊕ Dyad` with base discrete metric and cross-sector weight `w`. -/
def v11Dist (w : ℕ) : V11 → V11 → ℕ
  | Sum.inl v1, Sum.inl v2 => if v1 = v2 then 0 else 1
  | Sum.inl _,  Sum.inr _  => w
  | Sum.inr _,  Sum.inl _  => w
  | Sum.inr d1, Sum.inr d2 => dyadDist d1 d2

/-- Metric on `V13 = V9 ⊕ Role` with base discrete metric and cross-sector weight `w`. -/
def v13Dist (w : ℕ) : V13 → V13 → ℕ
  | Sum.inl v1, Sum.inl v2 => if v1 = v2 then 0 else 1
  | Sum.inl _,  Sum.inr _  => w
  | Sum.inr _,  Sum.inl _  => w
  | Sum.inr r1, Sum.inr r2 => roleHamming r1 r2

/-- **Exact Isometry Characterization**: A `V9`-fixing lift `embedV11ToV13 f`
preserves the metric over `V9` (for any cross-sector weight `w`) if and only if
`f` maps `Dyad` to a Hamming edge (`roleHamming (f 0) (f 1) = 1`). -/
theorem embedV11ToV13_isometric_iff (w : ℕ) (f : Dyad → Role) :
    (∀ x y : V11, v13Dist w (embedV11ToV13 f x) (embedV11ToV13 f y) = v11Dist w x y)
      ↔ roleHamming (f 0) (f 1) = 1 := by
  constructor
  · intro h
    have := h (Sum.inr 0) (Sum.inr 1)
    simpa [embedV11ToV13, v13Dist, v11Dist, dyadDist] using this
  · intro h1 x y
    cases x with
    | inl v1 =>
      cases y with
      | inl v2 => rfl
      | inr d2 => rfl
    | inr d1 =>
      cases y with
      | inl v2 => rfl
      | inr d2 =>
        fin_cases d1 <;> fin_cases d2
        · simp [embedV11ToV13, v13Dist, v11Dist, roleHamming_self, dyadDist_self]
        · simpa [embedV11ToV13, v13Dist, v11Dist, dyadDist] using h1
        · rw [show v13Dist w (embedV11ToV13 f (Sum.inr 1)) (embedV11ToV13 f (Sum.inr 0))
                = roleHamming (f 1) (f 0) from rfl,
              roleHamming_symm]
          simpa [v11Dist, dyadDist] using h1
        · simp [embedV11ToV13, v13Dist, v11Dist, roleHamming_self, dyadDist_self]

/-- `edgeEmbed0` (`d ↦ (0, d)`) is a genuine Hamming isometry over `V9`. -/
theorem edgeEmbed0_isometric (w : ℕ) :
    ∀ x y : V11, v13Dist w (embedV11ToV13 edgeEmbed0 x) (embedV11ToV13 edgeEmbed0 y) = v11Dist w x y :=
  (embedV11ToV13_isometric_iff w edgeEmbed0).mpr (by decide)

/-- The `BOOK_01 §01.20` coordinate presentation `antiDiag` (`d ↦ (d, 1 - d)`)
has Hamming distance `2` between its two endpoints, so it is **not** a Hamming
isometry over `V9`. -/
theorem antiDiag_hamming_two : roleHamming (antiDiag 0) (antiDiag 1) = 2 := by
  decide

theorem antiDiag_not_isometric (w : ℕ) :
    ¬ (∀ x y : V11, v13Dist w (embedV11ToV13 antiDiag x) (embedV11ToV13 antiDiag y) = v11Dist w x y) := by
  rw [embedV11ToV13_isometric_iff, antiDiag_hamming_two]
  decide

/-- Instead, `antiDiag` is a **scale-2 homothety** on the added summand. -/
theorem antiDiag_homothety_two (d1 d2 : Dyad) :
    roleHamming (antiDiag d1) (antiDiag d2) = 2 * dyadDist d1 d2 := by
  fin_cases d1 <;> fin_cases d2 <;> decide

/-- Exact split of the 12 ordered injections into `8` edge isometries (`d_H = 1`)
and `4` antipodal/diagonal embeddings (`d_H = 2`). -/
theorem card_edge_isometries :
    (Finset.univ.filter (fun p : Role × Role => roleHamming p.1 p.2 = 1)).card = 8 := by
  decide

theorem card_diagonal_embeddings :
    (Finset.univ.filter (fun p : Role × Role => roleHamming p.1 p.2 = 2)).card = 4 := by
  decide

theorem embedding_fork_partition :
    (Finset.univ.filter (fun p : Role × Role => roleHamming p.1 p.2 = 1)).card +
    (Finset.univ.filter (fun p : Role × Role => roleHamming p.1 p.2 = 2)).card =
    (Finset.univ.filter (fun p : Role × Role => p.1 ≠ p.2)).card := by
  rw [card_edge_isometries, card_diagonal_embeddings, card_injective_dyad_to_role]

/-! ## 3. Naturality under `Aut(Role) = (ℤ₂ × ℤ₂) ⋊ S₂` and Reading-Fork No-Go -/

/-- The 8-element automorphism group of the Hamming square `Role = Dyad × Dyad`:
bit flips `(flip1, flip2)` and an optional coordinate swap `swap`. -/
structure RoleAut where
  flip1 : Dyad
  flip2 : Dyad
  swap  : Bool
  deriving DecidableEq, Repr

instance : Fintype RoleAut :=
  Fintype.ofEquiv (Dyad × Dyad × Bool)
    { toFun := fun ⟨a, b, s⟩ => ⟨a, b, s⟩
      invFun := fun g => ⟨g.flip1, g.flip2, g.swap⟩
      left_inv := fun _ => rfl
      right_inv := fun _ => rfl }

theorem card_roleAut : Fintype.card RoleAut = 8 := by
  decide

/-- Action of `RoleAut` on `Role = Dyad × Dyad`. -/
def actRoleAut (g : RoleAut) (p : Role) : Role :=
  let a := p.1 + g.flip1
  let b := p.2 + g.flip2
  if g.swap then (b, a) else (a, b)

/-- Every `g : RoleAut` preserves the Hamming distance on `Role`. -/
theorem actRoleAut_preserves_hamming (g : RoleAut) (p q : Role) :
    roleHamming (actRoleAut g p) (actRoleAut g q) = roleHamming p q := by
  rcases g with ⟨f1, f2, s⟩
  rcases p with ⟨p1, p2⟩
  rcases q with ⟨q1, q2⟩
  fin_cases f1 <;> fin_cases f2 <;> cases s <;>
    fin_cases p1 <;> fin_cases p2 <;> fin_cases q1 <;> fin_cases q2 <;> decide

/-- Induced action of `RoleAut` on embeddings `f : Dyad → Role`. -/
def actEmbed (g : RoleAut) (f : Dyad → Role) : Dyad → Role :=
  fun d => actRoleAut g (f d)

/-- `actEmbed` preserves Hamming isometry (and distance class) identically. -/
theorem actEmbed_preserves_distance (g : RoleAut) (f : Dyad → Role) :
    roleHamming (actEmbed g f 0) (actEmbed g f 1) = roleHamming (f 0) (f 1) :=
  actRoleAut_preserves_hamming g (f 0) (f 1)

/-- Action on ordered pairs `Role × Role` (representing `(f 0, f 1)`). -/
def actPair (g : RoleAut) (p : Role × Role) : Role × Role :=
  (actRoleAut g p.1, actRoleAut g p.2)

/-- **Pointwise Movability**: Every candidate embedding pair `(r0, r1)` is moved
by the uniform flip `(1, 1, false)`. -/
theorem flipAll_moves_every_pair (p : Role × Role) :
    actPair ⟨1, 1, false⟩ p ≠ p := by
  rcases p with ⟨⟨a, b⟩, ⟨c, d⟩⟩
  fin_cases a <;> fin_cases b <;> fin_cases c <;> fin_cases d <;> decide

/-- **Reading-Fork No-Go** (via `D0.Foundation.EquivariantM1`):
No `RoleAut`-invariant predicate can M1-force a unique embedding
`V11 → V13` over `V9` (represented by `(f 0, f 1)`). -/
theorem no_m1_forced_canonical_embedding
    (Forced : Role × Role → Prop)
    (hInv : SymmetryInvariant actPair Forced) :
    ¬ ∃ p, M1Forced Forced p :=
  no_m1_forced_of_pointwise_movable actPair
    (fun p => ⟨⟨1, 1, false⟩, flipAll_moves_every_pair p⟩)
    Forced hInv

/-- **Image-stabilizer asymmetry**: the unordered image of an edge embedding
`{(0,0), (0,1)}` has stabilizer of order `2`, whereas the unordered image of
`antiDiag` `{(0,1), (1,0)}` has stabilizer of order `4`. -/
def stabilizesPairUnordered (g : RoleAut) (p : Role × Role) : Bool :=
  decide ((actRoleAut g p.1 = p.1 ∧ actRoleAut g p.2 = p.2) ∨
          (actRoleAut g p.1 = p.2 ∧ actRoleAut g p.2 = p.1))

theorem edgeEmbed0_image_stabilizer_card :
    (Finset.univ.filter (fun g : RoleAut => stabilizesPairUnordered g ((0, 0), (0, 1)) = true)).card = 2 := by
  decide

theorem antiDiag_image_stabilizer_card :
    (Finset.univ.filter (fun g : RoleAut => stabilizesPairUnordered g ((0, 1), (1, 0)) = true)).card = 4 := by
  decide

/-! ## 4. Tagged 33-vertex carrier vs collapsed 13-vertex union -/

/-- The tagged disjoint union of the three scene parts `V9`, `V11`, `V13`. -/
abbrev TaggedScene := Sum V9 (Sum V11 V13)

theorem card_taggedScene : Fintype.card TaggedScene = 33 := by
  simp [TaggedScene, card_v9, card_v11, card_v13]

/-- Collapsing the shared base `V9` across the three parts maps the 33-vertex
`TaggedScene` into `V13` (13 vertices) via any embedding `f : Dyad → Role`. -/
def collapseScene (f : Dyad → Role) : TaggedScene → V13
  | Sum.inl v => Sum.inl v
  | Sum.inr (Sum.inl x) => embedV11ToV13 f x
  | Sum.inr (Sum.inr r) => r

theorem collapseScene_surjective (f : Dyad → Role) :
    Function.Surjective (collapseScene f) := by
  intro r
  exact ⟨Sum.inr (Sum.inr r), rfl⟩

/-- **Carrier-collapse obstruction**: collapsing shared `V9` addresses across
`V9`, `V11`, `V13` is strictly non-injective and reduces the carrier from `33`
to `13` vertices (`20` lost addresses). -/
theorem collapseScene_not_injective (f : Dyad → Role) :
    ¬ Function.Injective (collapseScene f) := by
  intro hinj
  let v0 : V9 := Sum.inr PUnit.unit
  have heq : collapseScene f (Sum.inl v0) = collapseScene f (Sum.inr (Sum.inl (Sum.inl v0))) := rfl
  have := hinj heq
  simp at this

theorem collapsed_carrier_drops_twenty :
    Fintype.card TaggedScene - Fintype.card V13 = 20 := by
  rw [card_taggedScene, card_v13]

/-! ## 5. Master Synthesis Theorem -/

/-- **Master theorem for `D0-ZONE-TOWER-READING-FORK-001`**:
Packages the exact metric-isometry characterization, the 8-vs-4 embedding fork,
the `antiDiag` scale-2 homothety, the `Aut(Role)` M1 no-go, the image-stabilizer
asymmetry (2 vs 4), and the `33 ↦ 13` carrier-collapse obstruction. -/
theorem zone_tower_reading_fork_master (w : ℕ) :
    (∀ f : Dyad → Role,
      (∀ x y : V11, v13Dist w (embedV11ToV13 f x) (embedV11ToV13 f y) = v11Dist w x y)
        ↔ roleHamming (f 0) (f 1) = 1) ∧
    (Finset.univ.filter (fun p : Role × Role => roleHamming p.1 p.2 = 1)).card = 8 ∧
    (Finset.univ.filter (fun p : Role × Role => roleHamming p.1 p.2 = 2)).card = 4 ∧
    (∀ d1 d2 : Dyad, roleHamming (antiDiag d1) (antiDiag d2) = 2 * dyadDist d1 d2) ∧
    (∀ Forced : Role × Role → Prop,
      SymmetryInvariant actPair Forced → ¬ ∃ p, M1Forced Forced p) ∧
    (Finset.univ.filter (fun g : RoleAut => stabilizesPairUnordered g ((0, 0), (0, 1)) = true)).card = 2 ∧
    (Finset.univ.filter (fun g : RoleAut => stabilizesPairUnordered g ((0, 1), (1, 0)) = true)).card = 4 ∧
    Fintype.card TaggedScene = 33 ∧
    Fintype.card V13 = 13 ∧
    (∀ f : Dyad → Role, ¬ Function.Injective (collapseScene f)) :=
  ⟨embedV11ToV13_isometric_iff w,
   card_edge_isometries,
   card_diagonal_embeddings,
   antiDiag_homothety_two,
   no_m1_forced_canonical_embedding,
   edgeEmbed0_image_stabilizer_card,
   antiDiag_image_stabilizer_card,
   card_taggedScene,
   card_v13,
   collapseScene_not_injective⟩

end D0.Foundation.ZoneTowerReadingForkBridge
