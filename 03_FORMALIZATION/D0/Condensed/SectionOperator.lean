import D0.Condensed.SectionGolden
import D0.Condensed.SectionChannels

/-!
# Golden operators on glued sections

Theorems here use the original compatible tower, the original two matrices
and their forced natural extensions. Pullback is unrestricted. Exact
prefix readout for either operator is possible precisely at even lengths.
-/

noncomputable section

namespace D0.Condensed.SectionOperator

open CategoryTheory LightLiquidSection
open ColFinMat (goldenShiftSolidOp goldenShiftSolidOpInv)

variable {p B : ℝ} {S T : LightProfinite.{0}}

/-- The unique forward map on the section presheaf. -/
def forward (hp : 0 < p) (h1 : p ≤ 1) : Family p :=
  (golden_admissible hp).1.lift hp h1

/-- The unique inverse map on the same presheaf. -/
def backward (hp : 0 < p) (h1 : p ≤ 1) : Family p :=
  (golden_admissible hp).2.lift hp h1

theorem forward_spec (hp : 0 < p) (h1 : p ≤ 1) :
    IsExtension hp h1 (coeff goldenShiftSolidOp) (forward hp h1) :=
  (golden_admissible hp).1.isExtension hp h1

theorem backward_spec (hp : 0 < p) (h1 : p ≤ 1) :
    IsExtension hp h1 (coeff goldenShiftSolidOpInv) (backward hp h1) :=
  (golden_admissible hp).2.isExtension hp h1

/-- The inverse witnesses live on sections over each T, including empty probes. -/
theorem golden_inverse (hp : 0 < p) (h1 : p ≤ 1) (x : LightLiquidSection p T) :
    forward hp h1 T (backward hp h1 T x) = x ∧ backward hp h1 T (forward hp h1 T x) = x :=
  golden_compositions (forward_spec hp h1) (backward_spec hp h1) x

theorem golden_finite (hp : 0 < p) (h1 : p ≤ 1) (T : LightProfinite.{0}) (v : ℕ →₀ ZPhi) :
    forward hp h1 T (finiteInput hp T v) =
        finiteInput hp T (goldenShiftSolidOp.applyFinsupp v) ∧
    backward hp h1 T (finiteInput hp T v) =
        finiteInput hp T (goldenShiftSolidOpInv.applyFinsupp v) :=
  ⟨(forward_spec hp h1).applyFinsupp T v, (backward_spec hp h1).applyFinsupp T v⟩

/-- The pair in the finite record, not obtained from a chosen infinite lift. -/
def stagePair {n : ℕ} (v : Fin (2*n) → ℝ) (k : ℕ) (hk : k < n) : ℝ × ℝ :=
  (v ⟨2*k, by omega⟩, v ⟨2*k+1, by omega⟩)

section Tower

variable (hB : 0 ≤ B) (x : ∀ n, C(T, Fin n → ℝ))
    (hcompat : ∀ n, contCovTruncHom T n (x (n+1)) = x n)
    (hbound : ∀ (t : T) (n : ℕ), ∑ i : Fin n, |x n t i| ^ p ≤ B)

/-- The original finite record is recovered at every length. -/
theorem glue_eval (t : T) (n : ℕ) (i : Fin n) :
    (lightLiquid_functorial_gluing p B hB T x hcompat hbound).toFun t i = x n t i :=
  pLiquid_of_compatible_bounded_tower_eval p B hB (fun m => x m t)
    (fun m => congrFun (congrArg DFunLike.coe (hcompat m)) t) (hbound t) n i

theorem glue_bound (t : T) :
    Bound p B ((lightLiquid_functorial_gluing p B hB T x hcompat hbound).toFun t) :=
  (pLiquid_of_compatible_bounded_tower p B hB (fun m => x m t)
    (fun m => congrFun (congrArg DFunLike.coe (hcompat m)) t) (hbound t)).partial_sum_le

/-- Pulling back after extension agrees with first changing every input stage,
then gluing and applying the same operation. -/
theorem IsExtension.glue_natural {hp : 0 < p} {h1 : p ≤ 1} {A : Coeff} {F : Family p}
    (h : IsExtension hp h1 A F) (g : S ⟶ T) :
    pullback g (F T (lightLiquid_functorial_gluing p B hB T x hcompat hbound)) =
      F S (lightLiquid_functorial_gluing p B hB S (fun n => (x n).comp g.hom.hom)
        (fun n => by
          ext s i
          exact congrFun (congrFun (congrArg DFunLike.coe (hcompat n)) (g s)) i)
        (fun s n => hbound (g s) n)) := by
  rw [← h.natural, lightLiquid_functorial_gluing_natural]

/-- For every even length, both output bounds and both readout diagrams
hold for the actual glued input. No family or estimates are required for the outputs. -/
theorem golden_gluing (hp : 0 < p) (h1 : p ≤ 1) (t : T) :
    let z := lightLiquid_functorial_gluing p B hB T x hcompat hbound
    Bound p (2*B) ((forward hp h1 T z).toFun t) ∧
    Bound p (2*B) ((backward hp h1 T z).toFun t) ∧
    ∀ (n k : ℕ) (hk : k < n),
      readPair ((forward hp h1 T z).toFun t) k =
        catMap (stagePair (x (2*n) t) k hk) ∧
      readPair ((backward hp h1 T z).toFun t) k =
        catMapInv (stagePair (x (2*n) t) k hk) := by
  intro z
  obtain ⟨hf, hg⟩ := golden_bounds (forward_spec hp h1) (backward_spec hp h1) z t
    (glue_bound hB x hcompat hbound t)
  refine ⟨hf, hg, fun n k hk => ?_⟩
  have hz : readPair (z.toFun t) k = stagePair (x (2*n) t) k hk :=
    Prod.ext (glue_eval hB x hcompat hbound t (2*n) ⟨2*k, by omega⟩)
      (glue_eval hB x hcompat hbound t (2*n) ⟨2*k+1, by omega⟩)
  rw [(forward_spec hp h1).golden_pair, (backward_spec hp h1).inverse_pair, hz]
  exact ⟨rfl, rfl⟩

end Tower

/-- Same length on both sides. The input and output functions are tested
over all points of all probes. -/
def RespectsCut (F : Family p) (n : ℕ) : Prop :=
  ∀ (T : LightProfinite.{0}) (x y : LightLiquidSection p T) (t : T),
    (∀ i < n, x.toFun t i = y.toFun t i) →
    ∀ i < n, (F T x).toFun t i = (F T y).toFun t i

private lemma even_cut {F : Family p} (g : ℝ × ℝ → ℝ × ℝ)
    (h : ∀ (S : LightProfinite.{0}) (x : LightLiquidSection p S) (t : S) k,
      readPair ((F S x).toFun t) k = g (readPair (x.toFun t) k)) (n : ℕ) :
    RespectsCut F (2*n) := by
  intro T x y t hxy i hi
  obtain ⟨k, hk⟩ : ∃ k, i = 2*k ∨ i = 2*k+1 := ⟨i/2, by omega⟩
  have hz : readPair (x.toFun t) k = readPair (y.toFun t) k :=
    Prod.ext (hxy _ (by omega)) (hxy _ (by omega))
  have hr := (h T x t k).trans ((congrArg g hz).trans (h T y t k).symm)
  rcases hk with rfl | rfl
  · exact congrArg Prod.fst hr
  · exact congrArg Prod.snd hr

/-- At length 2k+1 the records 0 and e_(2k+1) have the same input
readout. In both directions their output at position 2k is 0 versus 1.
Taking k=0 tests the first projection. -/
theorem odd_cut_witness (hp : 0 < p) (h1 : p ≤ 1) (k : ℕ) :
    let x := zero hp pt
    let y := basis hp (2*k+1)
    (∀ i < 2*k+1, x.toFun () i = y.toFun () i) ∧
    (forward hp h1 pt x).toFun () (2*k) = 0 ∧
    (forward hp h1 pt y).toFun () (2*k) = 1 ∧
    (backward hp h1 pt x).toFun () (2*k) = 0 ∧
    (backward hp h1 pt y).toFun () (2*k) = 1 := by
  dsimp only
  rw [(forward_spec hp h1).map_zero, (backward_spec hp h1).map_zero,
    (forward_spec hp h1).on_basis, (backward_spec hp h1).on_basis]
  refine ⟨?_, rfl, ?_, rfl, ?_⟩
  · intro i hi
    simp [zero, basis, unitVec, hi.ne]
  · exact (block_entries 0 1 1 1 k).2.1.trans (map_one _)
  · exact (block_entries (-1) 1 1 0 k).2.1.trans (map_one _)

/-- The complete-block condition is exact for each direction. -/
theorem golden_cut_iff (hp : 0 < p) (h1 : p ≤ 1) (n : ℕ) :
    (RespectsCut (forward hp h1) n ↔ Even n) ∧
    (RespectsCut (backward hp h1) n ↔ Even n) := by
  obtain ⟨k, rfl | rfl⟩ : ∃ k, n = 2*k ∨ n = 2*k+1 := ⟨n/2, by omega⟩
  · have hEven : Even (2*k) := ⟨k, two_mul k⟩
    exact ⟨⟨fun _ => hEven, fun _ =>
        even_cut catMap (fun _ => (forward_spec hp h1).golden_pair) k⟩,
      ⟨fun _ => hEven, fun _ =>
        even_cut catMapInv (fun _ => (backward_spec hp h1).inverse_pair) k⟩⟩
  · obtain ⟨hxy, h0, h1', g0, g1⟩ := odd_cut_witness hp h1 k
    have hodd : ¬ Even (2*k+1) := by rintro ⟨m, hm⟩; omega
    have hbad (F : Family p) (hx : (F pt (zero hp pt)).toFun () (2*k) = 0)
        (hy : (F pt (basis hp (2*k+1))).toFun () (2*k) = 1) :
        ¬ RespectsCut F (2*k+1) := by
      intro h
      have hh := h pt (zero hp pt) (basis hp (2*k+1)) () hxy (2*k) (Nat.lt_succ_self _)
      exact zero_ne_one (hx.symm.trans (hh.trans hy))
    exact ⟨iff_of_false (hbad _ h0 h1') hodd, iff_of_false (hbad _ g0 g1) hodd⟩

end D0.Condensed.SectionOperator
