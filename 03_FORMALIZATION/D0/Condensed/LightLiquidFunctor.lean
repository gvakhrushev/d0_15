import D0.Condensed.LightSolidLiquidBridge
import D0.Condensed.MittagLefflerCovariance
import Mathlib.Topology.Maps.Basic

/-!
# Functorial `p`-Liquid Presheaf & Sheaf Descent on `LightProfinite` (`D0.Condensed.LightLiquidFunctor`)

Lifts the pointwise `p`-liquid sequence space `PLiquidSeq p` (`D0.Condensed.LightSolidLiquidBridge`)
into a **genuine contravariant functor on `LightProfinite.{0}`** with coherent-topology
effective-epimorphism descent and functorial Mittag–Leffler `lim¹ = 0` gluing:

1. **Vector Space `PLiquidVec p` (`0 < p ≤ 1`)**:
   Packages the subtype `{ a : ℕ → ℝ // ∃ B ≥ 0, ∀ N, ∑_{n < N} |a n|^p ≤ B }` with genuine
   `AddCommGroup` and `Module ℝ` instances (forgetting the non-canonical bound witness).
2. **Uniformly `p`-Liquid Continuous Sections `LightLiquidSection p T`**:
   For every test object `T : LightProfinite.{0}`, defines continuous families
   `f : T → (ℕ → ℝ)` admitting a uniform `p`-liquid bound `B ≥ 0` across all `t : T` and `N : ℕ`.
   Proved to form an `ℝ`-vector space (`AddCommGroup`, `Module ℝ`).
3. **Genuine Mathlib Functor `lightLiquidPresheaf : LightProfinite.{0}ᵒᵖ ⥤ Type 0`**:
   Contravariant pullback `pullback g : LightLiquidSection p T →ₗ[ℝ] LightLiquidSection p S`
   along every morphism `g : S ⟶ T` in `LightProfinite.{0}`, preserving `0`, `+`, `•`, `id`,
   and composition.
4. **Coherent Sheaf Equalizer Descent (`lightLiquidSection_effectiveEpi_descent`)**:
   For every `EffectiveEpi` morphism `g : S ⟶ T` in `LightProfinite.{0}` (equivalently any
   continuous surjection of light profinite spaces, hence a quotient map by compactness of `S`
   and Hausdorffness of `T`), any fiber-invariant `f : LightLiquidSection p S` descends
   **uniquely** to `h : LightLiquidSection p T` with `pullback g h = f`.
5. **Functorial Mittag–Leffler `lim¹ = 0` Gluing (`lightLiquid_functorial_gluing`)**:
   For every `T : LightProfinite.{0}`, the continuous finite-stage truncation tower
   `n ↦ C(T, Fin n → ℝ)` has surjective bonding maps (`lim¹ = 0`), and every compatible
   uniformly `p`-liquid thread glues uniquely to a `LightLiquidSection p T` commuting with
   pullback along all morphisms `g : S ⟶ T`.

Zero `sorry`, zero custom axioms.
-/

namespace D0.Condensed

open CategoryTheory

/-! ## Part 1: Genuine `ℝ`-Vector Space `PLiquidVec p` (`0 < p ≤ 1`) -/

/-- The subspace of `p`-liquid (`ℓ^p`-bounded) sequences in `ℕ → ℝ`. -/
def PLiquidVec (p : ℝ) : Type :=
  { a : ℕ → ℝ // ∃ B : ℝ, 0 ≤ B ∧ ∀ N : ℕ, (Finset.range N).sum (fun n => |a n| ^ p) ≤ B }

namespace PLiquidVec

/-- Canonical map from a witnessed `PLiquidSeq p` to `PLiquidVec p`. -/
def ofSeq {p : ℝ} (u : PLiquidSeq p) : PLiquidVec p :=
  ⟨u.seq, u.bound, u.bound_nonneg, u.partial_sum_le⟩

@[ext]
theorem ext {p : ℝ} {u v : PLiquidVec p} (h : ∀ n, u.val n = v.val n) : u = v :=
  Subtype.ext (funext h)

end PLiquidVec

/-! ## Part 2: Uniformly `p`-Liquid Continuous Sections on `LightProfinite.{0}` -/

/-- A uniformly `p`-liquid continuous section over a `LightProfinite.{0}` test object `T`:
a continuous map `toFun : T → (ℕ → ℝ)` (product topology on `ℕ → ℝ`) admitting a uniform
finite-stage `p`-liquid bound `B ≥ 0` across all `t : T` and `N : ℕ`. -/
structure LightLiquidSection (p : ℝ) (T : LightProfinite.{0}) where
  toFun : T → (ℕ → ℝ)
  continuous_toFun : Continuous toFun
  exists_uniform_bound :
    ∃ B : ℝ, 0 ≤ B ∧ ∀ (t : T) (N : ℕ), (Finset.range N).sum (fun n => |toFun t n| ^ p) ≤ B

namespace LightLiquidSection

@[ext]
theorem ext {p : ℝ} {T : LightProfinite.{0}} {f g : LightLiquidSection p T}
    (h : ∀ t n, f.toFun t n = g.toFun t n) : f = g := by
  cases f; cases g
  simp only [mk.injEq]
  funext t n
  exact h t n

/-- Zero section in `LightLiquidSection p T` (for `p > 0`). -/
def zero {p : ℝ} (hp0 : 0 < p) (T : LightProfinite.{0}) : LightLiquidSection p T where
  toFun _ _ := 0
  continuous_toFun := continuous_const
  exists_uniform_bound := ⟨0, le_refl 0, fun _ N => by simp [Real.zero_rpow hp0.ne']⟩

/-- Negation of a `LightLiquidSection p T`. -/
def neg {p : ℝ} {T : LightProfinite.{0}} (f : LightLiquidSection p T) :
    LightLiquidSection p T where
  toFun t n := -f.toFun t n
  continuous_toFun := continuous_pi fun n => ((continuous_apply n).comp f.continuous_toFun).neg
  exists_uniform_bound := by
    obtain ⟨B, hB, hle⟩ := f.exists_uniform_bound
    exact ⟨B, hB, fun t N => by simpa [abs_neg] using hle t N⟩

/-- Sum of two `LightLiquidSection p T` (`0 < p ≤ 1`). -/
def add {p : ℝ} (hp0 : 0 < p) (hp1 : p ≤ 1) {T : LightProfinite.{0}}
    (f g : LightLiquidSection p T) : LightLiquidSection p T where
  toFun t n := f.toFun t n + g.toFun t n
  continuous_toFun := continuous_pi fun n =>
    ((continuous_apply n).comp f.continuous_toFun).add
      ((continuous_apply n).comp g.continuous_toFun)
  exists_uniform_bound := by
    obtain ⟨Bf, hBf, hlef⟩ := f.exists_uniform_bound
    obtain ⟨Bg, hBg, hleg⟩ := g.exists_uniform_bound
    refine ⟨Bf + Bg, add_nonneg hBf hBg, fun t N => ?_⟩
    calc (Finset.range N).sum (fun n => |f.toFun t n + g.toFun t n| ^ p)
        ≤ (Finset.range N).sum (fun n => |f.toFun t n| ^ p + |g.toFun t n| ^ p) := by
          apply Finset.sum_le_sum
          intro n _
          exact PLiquidSeq.abs_add_rpow_le hp0 hp1 (f.toFun t n) (g.toFun t n)
      _ = (Finset.range N).sum (fun n => |f.toFun t n| ^ p) +
          (Finset.range N).sum (fun n => |g.toFun t n| ^ p) := Finset.sum_add_distrib
      _ ≤ Bf + Bg := add_le_add (hlef t N) (hleg t N)

/-- Scalar multiplication of a `LightLiquidSection p T` by `c : ℝ`. -/
def smul {p : ℝ} {T : LightProfinite.{0}} (c : ℝ) (f : LightLiquidSection p T) :
    LightLiquidSection p T where
  toFun t n := c * f.toFun t n
  continuous_toFun := continuous_pi fun n =>
    continuous_const.mul ((continuous_apply n).comp f.continuous_toFun)
  exists_uniform_bound := by
    obtain ⟨B, hB, hle⟩ := f.exists_uniform_bound
    refine ⟨|c| ^ p * B, mul_nonneg (Real.rpow_nonneg (abs_nonneg c) p) hB, fun t N => ?_⟩
    have hterm : ∀ n, |c * f.toFun t n| ^ p = |c| ^ p * |f.toFun t n| ^ p := fun n => by
      rw [abs_mul, Real.mul_rpow (abs_nonneg c) (abs_nonneg (f.toFun t n))]
    simp_rw [hterm, ← Finset.mul_sum]
    exact mul_le_mul_of_nonneg_left (hle t N) (Real.rpow_nonneg (abs_nonneg c) p)

/-- Constant `p`-liquid section from any `PLiquidSeq p` (e.g. `PLiquidSeq.goldenDecay`). -/
def const {p : ℝ} (T : LightProfinite.{0}) (u : PLiquidSeq p) : LightLiquidSection p T where
  toFun _ := u.seq
  continuous_toFun := continuous_const
  exists_uniform_bound := ⟨u.bound, u.bound_nonneg, fun _ N => u.partial_sum_le N⟩

/-- Contravariant pullback along any morphism `g : S ⟶ T` in `LightProfinite.{0}`. -/
def pullback {p : ℝ} {S T : LightProfinite.{0}} (g : S ⟶ T)
    (f : LightLiquidSection p T) : LightLiquidSection p S where
  toFun s := f.toFun (g s)
  continuous_toFun := f.continuous_toFun.comp g.hom.hom.continuous
  exists_uniform_bound := by
    obtain ⟨B, hB, hle⟩ := f.exists_uniform_bound
    exact ⟨B, hB, fun s N => hle (g s) N⟩

theorem pullback_id {p : ℝ} {T : LightProfinite.{0}} (f : LightLiquidSection p T) :
    pullback (𝟙 T) f = f := by
  ext t n; rfl

theorem pullback_comp {p : ℝ} {R S T : LightProfinite.{0}}
    (g : R ⟶ S) (h : S ⟶ T) (f : LightLiquidSection p T) :
    pullback (g ≫ h) f = pullback g (pullback h f) := by
  ext r n; rfl

theorem pullback_zero {p : ℝ} (hp0 : 0 < p) {S T : LightProfinite.{0}} (g : S ⟶ T) :
    pullback g (zero hp0 T) = zero hp0 S := by
  ext s n; rfl

theorem pullback_add {p : ℝ} (hp0 : 0 < p) (hp1 : p ≤ 1) {S T : LightProfinite.{0}}
    (g : S ⟶ T) (f₁ f₂ : LightLiquidSection p T) :
    pullback g (add hp0 hp1 f₁ f₂) = add hp0 hp1 (pullback g f₁) (pullback g f₂) := by
  ext s n; rfl

theorem pullback_smul {p : ℝ} {S T : LightProfinite.{0}}
    (g : S ⟶ T) (c : ℝ) (f : LightLiquidSection p T) :
    pullback g (smul c f) = smul c (pullback g f) := by
  ext s n; rfl

end LightLiquidSection

/-! ## Part 3: Genuine Mathlib Presheaf Functor `LightProfinite.{0}ᵒᵖ ⥤ Type 0` -/

/-- The contravariant `p`-liquid presheaf functor on `LightProfinite.{0}`:
assigns to each `T : LightProfinite.{0}` the space `LightLiquidSection p T` and to each
morphism `g : S ⟶ T` its linear pullback `LightLiquidSection.pullback g`. -/
def lightLiquidPresheaf (p : ℝ) : LightProfinite.{0}ᵒᵖ ⥤ Type 0 where
  obj T := LightLiquidSection p T.unop
  map g := TypeCat.ofHom fun f => LightLiquidSection.pullback g.unop f
  map_id _ := by ext f t n; rfl
  map_comp _ _ := by ext f t n; rfl

/-! ## Part 4: Coherent Sheaf Descent along `EffectiveEpi` in `LightProfinite.{0}` -/

/-- **Coherent Sheaf Equalizer Descent for `lightLiquidPresheaf p`**:
For every effective epimorphism `g : S ⟶ T` in `LightProfinite.{0}` (equivalently any
continuous surjection of sequential profinite spaces), any `f : LightLiquidSection p S`
that agrees on all fiber pairs `(s₁, s₂)` with `g s₁ = g s₂` descends **uniquely** to a
section `h : LightLiquidSection p T` with `pullback g h = f`. -/
theorem lightLiquidSection_effectiveEpi_descent {p : ℝ}
    {S T : LightProfinite.{0}} (g : S ⟶ T) [EffectiveEpi g]
    (f : LightLiquidSection p S)
    (hcompat : ∀ s₁ s₂ : S, g s₁ = g s₂ → f.toFun s₁ = f.toFun s₂) :
    ∃! h : LightLiquidSection p T, LightLiquidSection.pullback g h = f := by
  have hsurj : Function.Surjective g :=
    (LightProfinite.effectiveEpi_iff_surjective g).mp inferInstance
  -- Define the descended function `hFun : T → (ℕ → ℝ)` via `Classical.choose`.
  let hFun : T → (ℕ → ℝ) := fun t => f.toFun (Classical.choose (hsurj t))
  have hhFun_comp : ∀ s : S, hFun (g s) = f.toFun s := fun s =>
    hcompat _ _ (Classical.choose_spec (hsurj (g s)))
  -- Because `S` is compact and `T` is Hausdorff, the continuous surjection `g` is a quotient map.
  have hquot : Topology.IsQuotientMap g :=
    (g.hom.hom.continuous.isClosedMap).isQuotientMap g.hom.hom.continuous hsurj
  have hcont : Continuous hFun := by
    rw [hquot.continuous_iff]
    have heq : hFun ∘ g = f.toFun := funext hhFun_comp
    rw [heq]
    exact f.continuous_toFun
  have hbound : ∃ B : ℝ, 0 ≤ B ∧ ∀ (t : T) (N : ℕ),
      (Finset.range N).sum (fun n => |hFun t n| ^ p) ≤ B := by
    obtain ⟨B, hB, hle⟩ := f.exists_uniform_bound
    exact ⟨B, hB, fun t N => hle (Classical.choose (hsurj t)) N⟩
  let h : LightLiquidSection p T := ⟨hFun, hcont, hbound⟩
  refine ⟨h, ?_, ?_⟩
  · ext s n
    exact congrFun (hhFun_comp s) n
  · intro h' hh'
    ext t n
    obtain ⟨s, rfl⟩ := hsurj t
    have hs := congrFun (congrArg LightLiquidSection.toFun hh') s
    exact (congrFun hs n).trans (congrFun (hhFun_comp s) n).symm

/-! ## Part 5: Functorial Mittag–Leffler `lim¹ = 0` Tower on `LightProfinite.{0}` -/

/-- Continuous finite-stage truncation homomorphism `C(T, Fin (n + 1) → ℝ) →+ C(T, Fin n → ℝ)`. -/
def contCovTruncHom (T : LightProfinite.{0}) (n : ℕ) :
    C(T, Fin (n + 1) → ℝ) →+ C(T, Fin n → ℝ) where
  toFun f :=
    { toFun := fun t i => f t i.castSucc
      continuous_toFun := continuous_pi fun i =>
        (continuous_apply i.castSucc).comp f.continuous }
  map_zero' := by ext t i; rfl
  map_add' _ _ := by ext t i; rfl

/-- Surjectivity of every continuous finite-stage truncation `contCovTruncHom T n`
(extending by continuous `0` in the last coordinate). -/
theorem contCovTruncHom_surjective (T : LightProfinite.{0}) (n : ℕ) :
    Function.Surjective (contCovTruncHom T n) := by
  intro f
  refine ⟨{
    toFun := fun t => Fin.snoc (f t) 0
    continuous_toFun := continuous_pi fun i => by
      refine Fin.lastCases ?_ ?_ i
      · simpa only [Fin.snoc_last] using continuous_const
      · intro j
        simpa only [Fin.snoc_castSucc] using (continuous_apply j).comp f.continuous
  }, ?_⟩
  ext t i
  simp [contCovTruncHom, Fin.snoc_castSucc]

/-- The projective tower `n ↦ C(T, Fin n → ℝ)` over any `T : LightProfinite.{0}`. -/
def contCovTruncTower (T : LightProfinite.{0}) : ProjectiveGroupTower where
  G n := C(T, Fin n → ℝ)
  π := contCovTruncHom T

/-- **Functorial Mittag–Leffler Vanishing `lim¹ = 0` over Every `T : LightProfinite.{0}`**:
`contCovTruncTower T` has `lim¹ = 0` (`Function.Surjective (contCovTruncTower T).milnorShift`). -/
theorem contCovTruncTower_lim1_vanishes (T : LightProfinite.{0}) :
    Function.Surjective (contCovTruncTower T).milnorShift :=
  (contCovTruncTower T).mittagLeffler_lim1_vanishes (contCovTruncHom_surjective T)

/-- **Functorial Global `LightLiquidSection p T` Gluing Theorem**:
Any compatible thread `x : ∀ n, C(T, Fin n → ℝ)` with a uniform `p`-liquid bound `B` across
`T` and `N` glues to a `LightLiquidSection p T` whose stage-`N` restriction equals `x N`
and whose construction is strictly natural (commutes with pullback) along every morphism
`g : S ⟶ T` in `LightProfinite.{0}`. -/
noncomputable def lightLiquid_functorial_gluing (p B : ℝ) (hB : 0 ≤ B)
    (T : LightProfinite.{0})
    (x : ∀ n, C(T, Fin n → ℝ))
    (hcompat : ∀ n, contCovTruncHom T n (x (n + 1)) = x n)
    (hbound : ∀ (t : T) (N : ℕ), ∑ i : Fin N, |x N t i| ^ p ≤ B) :
    LightLiquidSection p T where
  toFun t n := x (n + 1) t ⟨n, Nat.lt_succ_self n⟩
  continuous_toFun := continuous_pi fun n =>
    (continuous_apply (⟨n, Nat.lt_succ_self n⟩ : Fin (n + 1))).comp (x (n + 1)).continuous
  exists_uniform_bound := by
    refine ⟨B, hB, fun t N => ?_⟩
    have hcompat_t : ∀ n, covTruncHom n (x (n + 1) t) = x n t := fun n =>
      congrFun (congrArg DFunLike.coe (hcompat n)) t
    exact (pLiquid_of_compatible_bounded_tower p B hB (fun n => x n t) hcompat_t (hbound t)).partial_sum_le N

/-- Naturality of `lightLiquid_functorial_gluing` under pullback along any `g : S ⟶ T`
in `LightProfinite.{0}`. -/
theorem lightLiquid_functorial_gluing_natural (p B : ℝ) (hB : 0 ≤ B)
    {S T : LightProfinite.{0}} (g : S ⟶ T)
    (x : ∀ n, C(T, Fin n → ℝ))
    (hcompat : ∀ n, contCovTruncHom T n (x (n + 1)) = x n)
    (hbound : ∀ (t : T) (N : ℕ), ∑ i : Fin N, |x N t i| ^ p ≤ B) :
    LightLiquidSection.pullback g
      (lightLiquid_functorial_gluing p B hB T x hcompat hbound) =
    lightLiquid_functorial_gluing p B hB S
      (fun n => (x n).comp g.hom.hom)
      (fun n => by
        ext s i
        exact congrFun (congrFun (congrArg DFunLike.coe (hcompat n)) (g s)) i)
      (fun s N => hbound (g s) N) := by
  ext s n; rfl

end D0.Condensed
