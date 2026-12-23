import D0.Core.Phi
import D0M1Detector

/-!
Book 01, §§01.4 and 01.6.2. Full separation of the infinite binary
support is stronger than independent comparison of the retained record.
The two statements use different domains. Finite tests below need not
be coordinate projections or be ordered in the same way as the letters.
-/
namespace D0.PhiTest
open Filter Topology D0.M1Test

noncomputable section

abbrev Path := ℕ → Bool
def front (r : ℕ) (x : Path) : Fin r → Bool := fun i => x i.val

theorem front_continuous (r : ℕ) : Continuous (front r) :=
  continuous_pi (fun i => continuous_apply i.val)

structure Log where
  size : ℕ → ℕ
  depth : ℕ → ℕ
  read : ∀ k, (Fin (depth k) → Bool) → Fin (size k + 1)
  keep : ∀ k (x y : Path),
    read (k+1) (front (depth (k+1)) x) = read (k+1) (front (depth (k+1)) y) →
    read k (front (depth k) x) = read k (front (depth k) y)

def seen (a : Log) (k : ℕ) (x : Path) := a.read k (front (a.depth k) x)

def separates (a : Log) :=
  ∀ x y, (∀ k, seen a k x = seen a k y) → x = y

def knows (a : Log) (k r : ℕ) :=
  ∀ x y, seen a k x = seen a k y → front r x = front r y

theorem old (a : Log) {i j : ℕ} (ij : i ≤ j) (x y : Path)
    (e : seen a j x = seen a j y) : seen a i x = seen a i y := by
  induction ij with
  | refl => assumption
  | @step k _ ih => exact ih (a.keep k x y e)

/-- If no common stage works for an old prefix, compactness supplies
two whole paths with different prefixes and identical records forever. -/
theorem separation_iff (a : Log) :
    separates a ↔ ∀ r, ∀ᶠ k in atTop, knows a k r := by
  constructor
  · intro sep r
    let bad := {z : Path × Path | front r z.1 ≠ front r z.2}
    have compact : IsCompact bad := by
      have co : Continuous (fun z : Path × Path => (front r z.1, front r z.2)) :=
        ((front_continuous r).comp continuous_fst).prodMk
          ((front_continuous r).comp continuous_snd)
      exact (IsClosed.preimage co (isClosed_discrete
        {v : (Fin r → Bool) × (Fin r → Bool) | v.1 ≠ v.2})).isCompact
    let good (k : ℕ) := {z : Path × Path | seen a k z.1 ≠ seen a k z.2}
    have opened (k) : IsOpen (good k) := by
      have cs : Continuous (seen a k) :=
        (continuous_of_discreteTopology (f := a.read k)).comp (front_continuous _)
      exact (isClosed_eq (cs.comp continuous_fst) (cs.comp continuous_snd)).isOpen_compl
    have cover : bad ⊆ ⋃ k, good k := by
      rintro ⟨x,y⟩ diff
      refine Set.mem_iUnion.mpr ?_
      by_contra h
      apply diff
      exact congrArg (front r) (sep x y fun k => by
        by_contra u
        exact h ⟨k,u⟩)
    have mono : Monotone good :=
      fun _ _ ij z b eq => b (old a ij z.1 z.2 eq)
    obtain ⟨k,hk⟩ := compact.elim_directed_cover good opened cover mono.directed_le
    filter_upwards [eventually_ge_atTop k] with j hj
    intro x y e
    by_contra u
    exact hk (show (x,y) ∈ bad from u) (old a hj x y e)
  · intro all x y e
    funext i
    obtain ⟨k,hk⟩ := (all (i+1)).exists
    exact congrFun (hk x y (e k)) ⟨i, Nat.lt_succ_self _⟩

theorem no_cap (a : Log) (h : separates a) : Tendsto a.depth atTop atTop := by
  apply tendsto_atTop.2
  intro r
  filter_upwards [(separation_iff a).mp h (r+1)] with k hk
  by_contra! small
  let x : Path := fun _ => false
  let y : Path := fun i => decide (i = r)
  have oldEqual : front (a.depth k) x = front (a.depth k) y := by
    funext i
    have ne : i.val ≠ r := by omega
    simp [x,y,front,ne]
  have tie := hk x y (congrArg (a.read k) oldEqual)
  have clash := congrFun tie ⟨r, Nat.lt_succ_self _⟩
  simp [front,x,y] at clash

/-- A pair of independent lines may both check a shorter, perfectly
faithful finite record. Here all letters after the first are invisible. -/
def firstOnly : Log where
  size _ := 1
  depth _ := 1
  read _ x := if x 0 then 1 else 0
  keep _ _ _ e := e

theorem comparison_is_not_separation :
    (∀ x y, seen firstOnly 0 x = seen firstOnly 0 y ↔ x 0 = y 0) ∧
    ¬ separates firstOnly := by
  constructor
  · intro x y
    cases hx : x 0 <;> cases hy : y 0 <;> simp [seen,firstOnly,front,hx,hy]
  · intro h
    obtain ⟨k,hk⟩ := ((no_cap _ h).eventually (eventually_ge_atTop 2)).exists
    exact absurd hk (by change ¬ (2:ℕ) ≤ 1; decide)

def p := primitiveRoot

theorem split : p + p^2 = 1 := primitive_root_satisfies
theorem p_pos : 0 < p := by
  have nn := Real.sqrt_nonneg 5
  unfold p primitiveRoot
  nlinarith [sqrt_five_sq]

theorem p_bounds : 1/2 < p ∧ p < 1 := by
  have := p_pos
  constructor <;> nlinarith [split]

def mass (x : Path) (j : ℕ) := ∏ i ∈ Finset.range j, letterWeight p (x i)

theorem mass_step (x : Path) (j : ℕ) :
    mass x (j+1) = mass x j * letterWeight p (x j) :=
  Finset.prod_range_succ _ _

theorem both_children (a : ℝ) : a * letterWeight p false + a * letterWeight p true = a := by
  simp only [letterWeight,Bool.false_eq_true,if_false,if_true,← mul_add,split,mul_one]

theorem mass_bounds (x : Path) (j : ℕ) :
    (p^2)^j ≤ mass x j ∧ mass x j ≤ p^j := by
  have t := p_pos
  have u := p_bounds.2
  induction j with
  | zero => simp [mass]
  | succ j ih =>
    have low : p^2 ≤ letterWeight p (x j) := by
      cases x j <;> simp [letterWeight]; nlinarith
    have high : letterWeight p (x j) ≤ p := by
      cases x j <;> simp [letterWeight]; nlinarith
    rw [mass_step, pow_succ, pow_succ p j]
    exact ⟨mul_le_mul ih.1 low (sq_nonneg _) ((show 0 ≤ (p^2)^j by positivity).trans ih.1),
      mul_le_mul ih.2 high ((sq_nonneg p).trans low) (by positivity)⟩

theorem mass_shrinks (x : Path) : Tendsto (mass x) atTop (𝓝 0) := by
  have := p_pos
  exact tendsto_of_tendsto_of_tendsto_of_le_of_le tendsto_const_nhds
    (tendsto_pow_atTop_nhds_zero_of_lt_one p_pos.le p_bounds.2)
    (fun j => (show 0 ≤ (p^2)^j by positivity).trans (mass_bounds x j).1)
    (fun j => (mass_bounds x j).2)

def delta := (p - p^2)/2

theorem delta_shrinks : delta = (Real.sqrt 5 - 2)/2 ∧
    Tendsto (fun j : ℕ => delta^(j+1)) atTop (𝓝 0) := by
  constructor
  · unfold delta p primitiveRoot
    nlinarith [sqrt_five_sq]
  · have b : 0 ≤ delta ∧ delta < 1 := by
      unfold delta
      constructor <;> nlinarith [split,p_bounds.1,p_bounds.2]
    exact (tendsto_pow_atTop_nhds_zero_of_lt_one b.1 b.2).comp
      (tendsto_atTop_mono (fun k => Nat.le_succ k) tendsto_id)

end
end D0.PhiTest
