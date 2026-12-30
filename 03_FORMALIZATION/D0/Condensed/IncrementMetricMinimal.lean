import D0.Condensed.IncrementMetricProbes
import Mathlib.LinearAlgebra.Dimension.StrongRankCondition

/-!
# Necessity for fixed linear measurements and for a scale comparison

A detector with a kernel misses an entire run, not just a single matrix.
Even all uncalibrated quadratic signs miss a collapse of the common scale.
-/

noncomputable section

namespace D0.Condensed.IncrementMetric.Archive

open D0.Foundation Records Matrix Filter Topology

/-- Each comparison is against one fixed linear functional of the entries. -/
def observations (G : Mat) : Sym4Vec :=
  ![G 0 0,
    q G (beam 1 2 1 1), q G (beam 1 2 1 (-1)), q G (beam 1 2 (-1) (-1)),
    q G (beam 2 3 1 1), q G (beam 2 3 1 (-1)), q G (beam 2 3 (-1) (-1)),
    q G (beam 3 1 1 1), q G (beam 3 1 1 (-1)), q G (beam 3 1 (-1) (-1))]

theorem q_add (G H : Mat) (v : Vec) : q (G+H) v = q G v + q H v := by
  simp only [q, add_mulVec, dotProduct_add]

theorem q_smul (G : Mat) (a : ℝ) (v : Vec) : q (a • G) v = a * q G v := by
  simp only [q, smul_mulVec, dotProduct_smul, smul_eq_mul]

def instrument : Sym4Vec →ₗ[ℝ] Sym4Vec where
  toFun v := observations (sym4OfVec v)
  map_add' v w := by
    have he : sym4OfVec (v+w) = sym4OfVec v + sym4OfVec w := by ext; rfl
    rw [he]
    funext i
    fin_cases i <;> first | rfl | exact q_add _ _ _
  map_smul' a v := by
    have he : sym4OfVec (a • v) = a • sym4OfVec v := by ext; rfl
    rw [he]
    funext i
    fin_cases i <;> first | rfl | exact q_smul _ _ _

def accept (v : Sym4Vec) : Prop :=
  4*v 0 < -3 ∧ 0 < v 1 ∧ 0 < v 2 ∧ 0 < v 3 ∧ 0 < v 4 ∧ 0 < v 5 ∧
    0 < v 6 ∧ 0 < v 7 ∧ 0 < v 8 ∧ 0 < v 9

theorem pass_iff {G : Mat} (hs : G.IsSymm) :
    Pass G ↔ accept (instrument (vecOfSym4 G)) := by
  change Pass G ↔ accept (observations (sym4OfVec (vecOfSym4 G)))
  rw [sym4OfVec_vecOfSym4 _ hs]
  simp only [Pass, nine, rays, and_assoc]
  rfl

theorem observed_succ (A : ℕ → Mat) (n : ℕ) (x : D0Continuum) :
    observed A (n+1) x = observed A n x + sign (beta x n) • A n := by
  simp only [observed, deviation, Finset.sum_range_succ, changeAt, add_assoc]

lemma vec_step (M : Mat) (a : ℝ) (v : Sym4Vec) :
    vecOfSym4 (M + a • sym4OfVec v) = vecOfSym4 M + a • v := by
  funext c
  fin_cases c <;> rfl

/-- The actual recording of every prefix of every history coincides with
the background under L. The constant positive letter witnesses divergence. -/
theorem blind_direction {m : ℕ} (L : Sym4Vec →ₗ[ℝ] (Fin m → ℝ))
    (v : Sym4Vec) (hv : v ≠ 0) (hz : L v = 0) :
    ∃ A : ℕ → Mat, (∀ i, (A i).IsSymm) ∧
      (∀ n x, L (vecOfSym4 (observed A n x)) = L (vecOfSym4 minkowski4)) ∧
      ∃ x : D0Continuum, ¬ ∃ G : Mat, ∀ i j,
        Tendsto (fun n => observed A n x i j) atTop (𝓝 (G i j)) := by
  let A : ℕ → Mat := fun _ => sym4OfVec v
  refine ⟨A, fun _ => sym4OfVec_isSymm _, ?_, embed (fun _ => true), ?_⟩
  · intro n x
    induction n with
    | zero => simp [observed, deviation]
    | succ n ih =>
      rw [observed_succ, show A n = sym4OfVec v from rfl, vec_step, map_add, map_smul,
        hz, smul_zero, add_zero, ih]
  · rintro ⟨G, hg⟩
    have hzero : sym4OfVec v = 0 := by
      ext i j
      have h := ((hg i j).comp (tendsto_add_atTop_nat 1)).sub (hg i j)
      have he (n : ℕ) : observed A (n+1) (embed (fun _ => true)) i j -
          observed A n (embed (fun _ => true)) i j = sym4OfVec v i j := by
        rw [observed_succ, beta_embed]
        simp [sign, A]
      simp only [Function.comp_def, he, sub_self] at h
      exact tendsto_nhds_unique tendsto_const_nhds h
    apply hv
    rw [← vecOfSym4_sym4OfVec v, hzero]
    funext c
    fin_cases c <;> rfl

/-- Any smaller fixed family of scalar linear measurements has this
obstruction, even if the decoder processes its whole transcript nonlinearly. -/
theorem fewer_than_ten {m : ℕ} (hm : m < 10) (L : Sym4Vec →ₗ[ℝ] (Fin m → ℝ)) :
    ∃ A : ℕ → Mat, (∀ i, (A i).IsSymm) ∧
      (∀ n x, L (vecOfSym4 (observed A n x)) = L (vecOfSym4 minkowski4)) ∧
      ∃ x : D0Continuum, ¬ ∃ G : Mat, ∀ i j,
        Tendsto (fun n => observed A n x i j) atTop (𝓝 (G i j)) := by
  have h : ¬ Function.Injective L := by
    intro hi
    have hr := LinearMap.finrank_le_finrank_of_injective hi
    simp only [Sym4Vec, Module.finrank_pi, Fintype.card_fin] at hr
    omega
  unfold Function.Injective at h
  push Not at h
  obtain ⟨a, b, he, hn⟩ := h
  exact blind_direction L (a-b) (sub_ne_zero.mpr hn) (by rw [map_sub, he, sub_self])

/-- Dyadic slices of the unit interval. -/
def weight (i : ℕ) : ℝ := (1/2 : ℝ)^(i+1)

def amount (n : ℕ) (x : D0Continuum) :=
  ∑ i ∈ Finset.range n, sign (beta x i) * weight i

theorem weight_sum (n : ℕ) :
    ∑ i ∈ Finset.range n, weight i = 1 - (1/2 : ℝ)^n := by
  induction n with
  | zero => simp
  | succ n ih =>
    rw [Finset.sum_range_succ, ih, weight, pow_succ]
    ring

theorem amount_bound (n : ℕ) (x : D0Continuum) :
    |amount n x| ≤ 1 - (1/2 : ℝ)^n := by
  rw [← weight_sum]
  refine (Finset.abs_sum_le_sum_abs _ _).trans_eq ?_
  apply Finset.sum_congr rfl
  intro i _
  rw [abs_mul, abs_sign, one_mul, abs_of_nonneg (by unfold weight; positivity : 0 ≤ weight i)]

theorem amount_small (n : ℕ) (x : D0Continuum) : |amount n x| < 1 :=
  (amount_bound n x).trans_lt (sub_lt_self _ (by positivity))

def allA : D0Continuum := embed (fun _ => true)

theorem amount_allA (n : ℕ) : amount n allA = 1 - (1/2 : ℝ)^n := by
  simp only [amount, allA, beta_embed, sign, if_true, one_mul, weight_sum]

theorem observed_dyadic (M : Mat) (n : ℕ) (x : D0Continuum) :
    observed (fun i => weight i • M) n x = minkowski4 + amount n x • M := by
  simp only [observed, deviation, amount, changeAt, smul_smul, Finset.sum_smul]

/-- Even the signs of every quadratic reading on every finite realization
are blind to a conformal collapse. -/
theorem uncalibrated :
    ∃ A : ℕ → Mat, (∀ i, (A i).IsSymm) ∧
      (∀ n x, ∃ t : ℝ, 0 < t ∧ observed A n x = t • minkowski4 ∧
        ∀ v, q (observed A n x) v = t * q minkowski4 v) ∧
      (∀ i j, Tendsto (fun n => observed A n allA i j) atTop (𝓝 0)) ∧
      ¬ Pass (observed A 1 allA) := by
  let A : ℕ → Mat := fun i => weight i • (-minkowski4)
  have he (n : ℕ) (x : D0Continuum) :
      observed A n x = (1 - amount n x) • minkowski4 := by
    unfold A
    rw [observed_dyadic, sub_smul, one_smul, smul_neg, sub_eq_add_neg]
  refine ⟨A, fun i => minkowski4_isSymm.neg.smul _, ?_, ?_, ?_⟩
  · intro n x
    refine ⟨_, sub_pos.mpr ((le_abs_self _).trans_lt (amount_small n x)), he n x, fun v => ?_⟩
    rw [he, q, smul_mulVec, dotProduct_smul, smul_eq_mul, q]
  · intro i j
    simp only [he, amount_allA, sub_sub_cancel, smul_apply, smul_eq_mul]
    simpa using (tendsto_pow_atTop_nhds_zero_of_lt_one
      (by norm_num : (0 : ℝ) ≤ 1/2) (by norm_num)).mul_const (minkowski4 i j)
  · intro h
    have hc := h.1
    rw [he, amount_allA, smul_apply, smul_eq_mul, show minkowski4 0 0 = -1 by rfl] at hc
    norm_num at hc

end D0.Condensed.IncrementMetric.Archive
