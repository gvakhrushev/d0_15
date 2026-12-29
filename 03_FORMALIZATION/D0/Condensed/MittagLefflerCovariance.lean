import Mathlib.Algebra.Group.Hom.Defs
import Mathlib.Data.Fin.VecNotation
import D0.Condensed.LightSolidLiquidBridge

/-!
# D0.Condensed.MittagLefflerCovariance

Homological `lim¹ = 0` (Mittag–Leffler exactness) for projective towers of finite-stage
observables and `p`-liquid covariances, targeting the Class A analytic bridge
`ASSUMP-SMOOTH-COVARIANCE` (`02_REGISTRY/ASSUMPTIONS_STRATIFICATION.md`):

1. `ProjectiveGroupTower`: a sequential inverse system of additive abelian groups
   `G : ℕ → Type*` with bonding homomorphisms `π : ∀ n, G (n + 1) →+ G n`.
2. `milnorShift`: the Milnor differential `Δ : (∀ n, G n) →+ (∀ n, G n)` given by
   `(Δ x) n = x n - π n (x (n + 1))`.
3. `mem_ker_milnorShift_iff`: `x ∈ ker Δ ↔ ∀ n, π n (x (n + 1)) = x n`
   (`ker Δ = lim ← G_n`, the group of globally compatible covariance threads).
4. `mittagLeffler_lim1_vanishes`: whenever every bonding map `π n` is surjective,
   `Function.Surjective T.milnorShift` — i.e., `coker Δ = lim¹ G_n = 0` (zero obstruction
   to gluing compatible finite-stage data across all scales).
5. `projectiveTower_lift_from_stage`: for any surjective projective tower of sets/spaces
   `π : ∀ n, X (n + 1) → X n`, every finite-stage datum `a : X N` extends to a globally
   compatible thread `x : ∀ n, X n` with `x N = a`.
6. **Concrete `PLiquidSeq p` Covariance Tower (`covTruncTower`)**:
   - Proves `lim¹ = 0` for the finite-stage covariance truncation tower `Fin n → ℝ`.
   - `pLiquid_of_compatible_bounded_tower`: every globally compatible thread of finite-stage
     covariances with a uniform `p`-liquid bound `∑_{i < N} |x_N i|^p ≤ B` glues uniquely to
     a global `PLiquidSeq p` whose stage-`N` truncation reproduces `x_N` identically.

Zero `sorry`, zero custom axioms.
-/

namespace D0.Condensed

/-- A sequential projective tower of additive abelian groups `… → G (n+1) → G n → … → G 0`. -/
structure ProjectiveGroupTower where
  G : ℕ → Type*
  [inst : ∀ n, AddCommGroup (G n)]
  π : ∀ n, G (n + 1) →+ G n

attribute [instance] ProjectiveGroupTower.inst

namespace ProjectiveGroupTower

/-- The Milnor exact-sequence shift homomorphism `Δ : (∀ n, G n) →+ (∀ n, G n)` defined by
`(Δ x) n = x n - π n (x (n + 1))`. Its kernel is `lim⁰ = lim ← G_n` and its cokernel is `lim¹`. -/
def milnorShift (T : ProjectiveGroupTower) : (∀ n, T.G n) →+ (∀ n, T.G n) where
  toFun x n := x n - T.π n (x (n + 1))
  map_zero' := by
    funext n
    simp
  map_add' x y := by
    funext n
    simp [sub_eq_add_neg, add_assoc, add_left_comm, add_comm]

/-- `x` lies in `ker (milnorShift)` if and only if `x` is a globally compatible thread
in the inverse limit `lim ← G_n`. -/
theorem mem_ker_milnorShift_iff (T : ProjectiveGroupTower) (x : ∀ n, T.G n) :
    T.milnorShift x = 0 ↔ ∀ n, T.π n (x (n + 1)) = x n := by
  constructor
  · intro h n
    have hn : x n - T.π n (x (n + 1)) = 0 := congrFun h n
    exact (sub_eq_zero.mp hn).symm
  · intro h
    funext n
    exact sub_eq_zero.mpr (h n).symm

/-- **Mittag–Leffler Vanishing of `lim¹` (Constructive Surjectivity of `Δ`)**:
if every bonding homomorphism `π n : G (n + 1) →+ G n` is surjective, then `milnorShift`
is surjective — hence `lim¹ G_n = coker Δ = 0`. -/
theorem mittagLeffler_lim1_vanishes (T : ProjectiveGroupTower)
    (hsurj : ∀ n, Function.Surjective (T.π n)) :
    Function.Surjective T.milnorShift := by
  intro y
  let lift : ∀ n, T.G n → T.G (n + 1) := fun n g => Classical.choose (hsurj n g)
  have hlift : ∀ n g, T.π n (lift n g) = g := fun n g => Classical.choose_spec (hsurj n g)
  let x : ∀ n, T.G n := Nat.rec 0 (fun n prev => lift n (prev - y n))
  refine ⟨x, ?_⟩
  funext n
  change x n - T.π n (lift n (x n - y n)) = y n
  rw [hlift n (x n - y n)]
  abel

end ProjectiveGroupTower

/-- Iterated projection `X N → X m` for any `m ≤ N` along a projective tower `π`. -/
def towerProj {X : ℕ → Type*} (π : ∀ n, X (n + 1) → X n) :
    ∀ {m N : ℕ}, m ≤ N → X N → X m
  | m, N, h =>
    if heq : m = N then heq ▸ id
    else fun a =>
      have hlt : m < N := lt_of_le_of_ne h heq
      have hpred : m ≤ N - 1 := Nat.le_sub_one_of_lt hlt
      have hN : N - 1 + 1 = N := Nat.sub_add_cancel (Nat.one_le_of_lt hlt)
      towerProj π hpred (π (N - 1) (hN ▸ a))
termination_by _ N _ => N

theorem towerProj_refl {X : ℕ → Type*} (π : ∀ n, X (n + 1) → X n) (N : ℕ) (a : X N) :
    towerProj π (le_refl N) a = a := by
  unfold towerProj
  simp

theorem towerProj_step_left {X : ℕ → Type*} (π : ∀ n, X (n + 1) → X n)
    {m N : ℕ} (h : m + 1 ≤ N) (a : X N) :
    π m (towerProj π h a) = towerProj π (Nat.le_of_succ_le h) a := by
  induction N, h using Nat.le_induction with
  | base =>
    rw [towerProj_refl]
    conv_rhs => unfold towerProj
    simp [towerProj_refl]
  | succ k hk ih =>
    conv_lhs => unfold towerProj
    conv_rhs => unfold towerProj
    have h1 : m + 1 ≠ k + 1 := by omega
    have h0 : m ≠ k + 1 := by omega
    simp only [h1, h0, dite_false]
    exact ih (π k a)

/-- Iterated upward lift `X N → X (N + k)` using a choice of right-inverse sections of `π`. -/
noncomputable def towerLiftUp {X : ℕ → Type*} (π : ∀ n, X (n + 1) → X n)
    (hsurj : ∀ n, Function.Surjective (π n)) (N : ℕ) (a : X N) : ∀ k : ℕ, X (N + k)
  | 0 => a
  | k + 1 => Classical.choose (hsurj (N + k) (towerLiftUp π hsurj N a k))

theorem towerLiftUp_step {X : ℕ → Type*} (π : ∀ n, X (n + 1) → X n)
    (hsurj : ∀ n, Function.Surjective (π n)) (N : ℕ) (a : X N) (k : ℕ) :
    π (N + k) (towerLiftUp π hsurj N a (k + 1)) = towerLiftUp π hsurj N a k :=
  Classical.choose_spec (hsurj (N + k) (towerLiftUp π hsurj N a k))

private lemma towerLiftUp_cast {X : ℕ → Type*} (π : ∀ n, X (n + 1) → X n)
    (hsurj : ∀ n, Function.Surjective (π n)) (N : ℕ) (a : X N)
    {k₁ k₂ m : ℕ} (hk : k₁ = k₂) (h1 : N + k₁ = m) (h2 : N + k₂ = m) :
    h1 ▸ towerLiftUp π hsurj N a k₁ = h2 ▸ towerLiftUp π hsurj N a k₂ := by
  subst hk; rfl

/-- **Compatible Section Lifting from Any Finite Stage**:
for any sequential projective tower `π : ∀ n, X (n + 1) → X n` with surjective bonding maps,
any finite-stage datum `a : X N` extends to a globally compatible thread `x : ∀ n, X n`
with `x N = a` and `∀ n, π n (x (n + 1)) = x n`. -/
theorem projectiveTower_lift_from_stage {X : ℕ → Type*} (π : ∀ n, X (n + 1) → X n)
    (hsurj : ∀ n, Function.Surjective (π n)) (N : ℕ) (a : X N) :
    ∃ x : ∀ n, X n, x N = a ∧ ∀ n, π n (x (n + 1)) = x n := by
  let x : ∀ n, X n := fun n =>
    if h : n ≤ N then
      towerProj π h a
    else
      (show N + (n - N) = n by omega) ▸ towerLiftUp π hsurj N a (n - N)
  have hxN : x N = a := by
    simp [x, towerProj_refl]
  refine ⟨x, hxN, ?_⟩
  intro n
  by_cases h1 : n + 1 ≤ N
  · have h0 : n ≤ N := Nat.le_of_succ_le h1
    simp only [x, h0, h1, dite_true]
    exact towerProj_step_left π h1 a
  · by_cases h0 : n ≤ N
    · have heq : n = N := by omega
      subst heq
      simp only [x, le_refl, dite_true, show ¬(n + 1 ≤ n) by omega, dite_false, towerProj_refl]
      rw [towerLiftUp_cast π hsurj n a (k₂ := 1) (by omega) _ rfl]
      exact towerLiftUp_step π hsurj n a 0
    · simp only [x, h0, h1, dite_false]
      have hge : N ≤ n := by omega
      obtain ⟨k, rfl⟩ := Nat.exists_eq_add_of_le hge
      rw [towerLiftUp_cast π hsurj N a (k₂ := k + 1) (by omega) _ rfl]
      rw [towerLiftUp_cast π hsurj N a (k₂ := k) (by omega) _ rfl]
      exact towerLiftUp_step π hsurj N a k

/-! ## Concrete `PLiquidSeq p` Covariance Truncation Tower & Global Gluing -/

/-- Truncation homomorphism on finite-stage real covariances `Fin (n + 1) → ℝ →+ Fin n → ℝ`. -/
def covTruncHom (n : ℕ) : (Fin (n + 1) → ℝ) →+ (Fin n → ℝ) where
  toFun v i := v i.castSucc
  map_zero' := rfl
  map_add' _ _ := rfl

/-- Every finite-stage covariance truncation is surjective (extending by `0`). -/
theorem covTruncHom_surjective (n : ℕ) : Function.Surjective (covTruncHom n) := by
  intro v
  refine ⟨Fin.snoc v 0, ?_⟩
  funext i
  simp [covTruncHom, Fin.snoc_castSucc]

/-- The projective tower of finite-stage real covariances. -/
def covTruncTower : ProjectiveGroupTower where
  G n := Fin n → ℝ
  π := covTruncHom

/-- **Zero `lim¹` Obstruction for Finite-Stage Real Covariances**:
`covTruncTower` has `lim¹ = 0` (`Function.Surjective covTruncTower.milnorShift`). -/
theorem covTruncTower_lim1_vanishes : Function.Surjective covTruncTower.milnorShift :=
  covTruncTower.mittagLeffler_lim1_vanishes covTruncHom_surjective

/-- Compatibility across arbitrary finite stages `m ≤ N` in `covTruncTower`:
if `x` is a compatible thread (`∀ n, covTruncHom n (x (n + 1)) = x n`), then for every
`i : Fin m` and `m ≤ N`, `x N ⟨i.val, ...⟩ = x m i`. -/
theorem covTrunc_compat_le (x : ∀ n, Fin n → ℝ)
    (hcompat : ∀ n, covTruncHom n (x (n + 1)) = x n)
    {m N : ℕ} (h : m ≤ N) (i : Fin m) :
    x N ⟨i.val, lt_of_lt_of_le i.isLt h⟩ = x m i := by
  induction N, h using Nat.le_induction with
  | base => rfl
  | succ k hk ih =>
    have hstep : x (k + 1) ⟨i.val, lt_of_lt_of_le i.isLt (Nat.le_succ_of_le hk)⟩ =
        x k ⟨i.val, lt_of_lt_of_le i.isLt hk⟩ :=
      congrFun (hcompat k) ⟨i.val, lt_of_lt_of_le i.isLt hk⟩
    exact hstep.trans ih

/-- **Global `PLiquidSeq p` Covariance Gluing Theorem**:
any globally compatible thread `x : ∀ n, Fin n → ℝ` of finite-stage covariances satisfying
a uniform `p`-liquid bound `∑ i : Fin N, |x N i|^p ≤ B` glues to a global `PLiquidSeq p`
whose stage-`N` restriction reproduces `x N` identically for every `N : ℕ`. -/
noncomputable def pLiquid_of_compatible_bounded_tower (p B : ℝ) (hB : 0 ≤ B)
    (x : ∀ n, Fin n → ℝ)
    (hcompat : ∀ n, covTruncHom n (x (n + 1)) = x n)
    (hbound : ∀ N : ℕ, ∑ i : Fin N, |x N i| ^ p ≤ B) :
    PLiquidSeq p where
  seq n := x (n + 1) ⟨n, Nat.lt_succ_self n⟩
  bound := B
  bound_nonneg := hB
  partial_sum_le N := by
    have hsum : (Finset.range N).sum (fun n => |x (n + 1) ⟨n, Nat.lt_succ_self n⟩| ^ p) =
        ∑ i : Fin N, |x N i| ^ p := by
      rw [← Fin.sum_univ_eq_sum_range (fun n => |x (n + 1) ⟨n, Nat.lt_succ_self n⟩| ^ p)]
      apply Finset.sum_congr rfl
      intro i _
      have hEq : x N i = x (i.val + 1) ⟨i.val, Nat.lt_succ_self i.val⟩ :=
        covTrunc_compat_le x hcompat (Nat.succ_le_of_lt i.isLt) ⟨i.val, Nat.lt_succ_self i.val⟩
      rw [hEq]
    rw [hsum]
    exact hbound N

/-- Exact stage-`N` readout agreement of the glued `PLiquidSeq p` covariance. -/
theorem pLiquid_of_compatible_bounded_tower_eval (p B : ℝ) (hB : 0 ≤ B)
    (x : ∀ n, Fin n → ℝ)
    (hcompat : ∀ n, covTruncHom n (x (n + 1)) = x n)
    (hbound : ∀ N : ℕ, ∑ i : Fin N, |x N i| ^ p ≤ B)
    (N : ℕ) (i : Fin N) :
    (pLiquid_of_compatible_bounded_tower p B hB x hcompat hbound).seq i.val = x N i := by
  change x (i.val + 1) ⟨i.val, Nat.lt_succ_self i.val⟩ = x N i
  exact (covTrunc_compat_le x hcompat (Nat.succ_le_of_lt i.isLt) ⟨i.val, Nat.lt_succ_self i.val⟩).symm

end D0.Condensed
