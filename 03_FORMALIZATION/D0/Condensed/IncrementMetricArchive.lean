import D0.Condensed.IncrementMetricSharp
import D0.Condensed.RecordArchive

/-!
# Centred responses to actual D0 letters

One fixed symmetric response A i and its negative are available at i,
according to the existing binary readout. The record that realizes a
requested finite sign pattern is constructed with Records.embed. All
coordinates of a prefix factor through one actual archive projection.
-/

noncomputable section

namespace D0.Condensed.IncrementMetric.Archive

open D0.Foundation Records SectionOperator Matrix Filter Topology

def sign (b : Bool) : ℝ := if b then 1 else -1

theorem abs_sign (b : Bool) : |sign b| = 1 := by cases b <;> norm_num [sign]

def changeAt (A : ℕ → Mat) (x : D0Continuum) (i : ℕ) : Mat :=
  sign (beta x i) • A i

def deviation (A : ℕ → Mat) (n : ℕ) (x : D0Continuum) : Mat :=
  ∑ i ∈ Finset.range n, changeAt A x i

def observed (A : ℕ → Mat) (n : ℕ) (x : D0Continuum) : Mat :=
  minkowski4 + deviation A n x

theorem observed_reads (A : ℕ → Mat) (n : ℕ) :
    ReadsAt (Records.stage n) (observed A n) := by
  let f : History → Mat := fun s => minkowski4 + ∑ i ∈ Finset.range n, sign (s i) • A i
  apply read_of_prefix (f := f) n
  intro s t h
  exact congrArg (minkowski4 + ·) (Finset.sum_congr rfl fun i hi => by
    rw [h i (Finset.mem_range.mp hi)])

theorem deviation_apply (A : ℕ → Mat) (n : ℕ) (x : D0Continuum) (a b : Fin 4) :
    deviation A n x a b = ∑ i ∈ Finset.range n, sign (beta x i) * A i a b := by
  simp only [deviation, Matrix.sum_apply, changeAt, smul_apply, smul_eq_mul]

theorem deviation_symm {A : ℕ → Mat} (hs : ∀ i, (A i).IsSymm)
    (n : ℕ) (x : D0Continuum) : (deviation A n x).IsSymm := by
  ext a b
  rw [transpose_apply, deviation_apply, deviation_apply]
  exact Finset.sum_congr rfl fun i _ => by rw [(hs i).apply a b]

def opposite (x : D0Continuum) : D0Continuum := embed (fun i => !(beta x i))

theorem opposite_read (A : ℕ → Mat) (n : ℕ) (x : D0Continuum) :
    observed A n (opposite x) = minkowski4 - deviation A n x := by
  have h : deviation A n (opposite x) = -deviation A n x := by
    ext a b
    rw [neg_apply, deviation_apply, deviation_apply, ← Finset.sum_neg_distrib]
    apply Finset.sum_congr rfl
    intro i _
    rw [opposite, beta_embed]
    cases beta x i <;> simp [sign]
  rw [observed, h, sub_eq_add_neg]

/-- A coordinate can be maximized simultaneously for all lengths by a
single thread. Different coordinates can require different threads. -/
def aligned (A : ℕ → Mat) (a b : Fin 4) : D0Continuum :=
  embed (fun i => decide (0 ≤ A i a b))

theorem aligned_read (A : ℕ → Mat) (a b : Fin 4) (n : ℕ) :
    deviation A n (aligned A a b) a b = ∑ i ∈ Finset.range n, |A i a b| := by
  rw [deviation_apply, aligned, beta_embed]
  apply Finset.sum_congr rfl
  intro i _
  by_cases h : 0 ≤ A i a b
  · simp [sign, h, abs_of_nonneg h]
  · simp [sign, h, abs_of_neg (lt_of_not_ge h)]

/-- No common estimate is assumed on the left. If even one component
fails absolute summability, its aligned thread has no bounded prefixes. -/
theorem bounded_iff (A : ℕ → Mat) :
    (∀ x : D0Continuum, ∀ a b, ∃ M : ℝ, ∀ n, deviation A n x a b ≤ M) ↔
    ∀ a b, Summable (fun i => |A i a b|) := by
  constructor
  · intro h a b
    obtain ⟨M, hM⟩ := h (aligned A a b) a b
    exact summable_of_sum_range_le (fun i => abs_nonneg _) (fun n => by
      rw [← aligned_read]; exact hM n)
  · intro h x a b
    refine ⟨∑' i, |A i a b|, fun n => ?_⟩
    rw [deviation_apply]
    refine (Finset.sum_le_sum ?_).trans
      ((h a b).sum_le_tsum (Finset.range n) (fun i _ => abs_nonneg _))
    intro i _
    apply le_trans (le_abs_self _)
    rw [abs_mul, abs_sign, one_mul]

/-- At p = 1 the entrywise budget is exactly the uniform finite comparison. -/
theorem budget_iff (A : ℕ → Mat) (B : ℝ) :
    (∀ n x, Near (observed A n x) B) ↔ ∀ a b, Bound 1 B (fun i => A i a b) := by
  constructor
  · intro h a b n
    have he := h n (aligned A a b) a b
    rw [observed, add_apply, add_sub_cancel_left, aligned_read] at he
    simpa only [Real.rpow_one] using (le_abs_self _).trans he
  · intro h n x a b
    rw [observed, add_apply, add_sub_cancel_left, deviation_apply]
    refine (Finset.abs_sum_le_sum_abs _ _).trans ?_
    simpa only [abs_mul, abs_sign, one_mul, Real.rpow_one] using h a b n

variable {B : ℝ} {A : ℕ → Mat}

lemma slot (c : Fin 10) : ∃ a b, ∀ G : Mat, vecOfSym4 G c = G a b := by
  fin_cases c
  · exact ⟨0,0,fun _ => rfl⟩
  · exact ⟨0,1,fun _ => rfl⟩
  · exact ⟨0,2,fun _ => rfl⟩
  · exact ⟨0,3,fun _ => rfl⟩
  · exact ⟨1,1,fun _ => rfl⟩
  · exact ⟨1,2,fun _ => rfl⟩
  · exact ⟨1,3,fun _ => rfl⟩
  · exact ⟨2,2,fun _ => rfl⟩
  · exact ⟨2,3,fun _ => rfl⟩
  · exact ⟨3,3,fun _ => rfl⟩

/-- Slice the measured responses on the original archive. -/
def tower (hB : 0 ≤ B) (hb : ∀ a b, Bound 1 B (fun i => A i a b)) :
    Data 1 B D0Continuum :=
  Data.ofStreams hB (fun x i => vecOfSym4 (changeAt A x i))
    (fun i c => by
      obtain ⟨a,b,e⟩ := slot c
      simp only [e, changeAt, smul_apply, smul_eq_mul]
      have h : Continuous sign := continuous_of_discreteTopology
      exact (h.comp ((continuous_apply i).comp continuous_beta)).mul continuous_const)
    (fun x c n => by
      obtain ⟨a,b,e⟩ := slot c
      simp only [e, changeAt, smul_apply, smul_eq_mul, abs_mul, abs_sign, one_mul]
      exact hb a b n)

theorem tower_stage (hB : 0 ≤ B) (hb : ∀ a b, Bound 1 B (fun i => A i a b))
    (hs : ∀ i, (A i).IsSymm) (n : ℕ) (x : D0Continuum) :
    (tower hB hb).stage n x = observed A n x := by
  unfold Data.stage observed deviation
  apply congrArg (minkowski4 + ·)
  exact Finset.sum_congr rfl fun i _ =>
    sym4OfVec_vecOfSym4 _ ((hs i).smul (sign (beta x i)))

theorem tower_uniform (hB : 0 ≤ B) (hb : ∀ a b, Bound 1 B (fun i => A i a b)) :
    (tower hB hb).UniformTails := by
  rw [Data.uniform_iff_total_continuous _ zero_lt_one]
  intro c
  obtain ⟨a,b,e⟩ := slot c
  change Continuous (fun x => ∑' i, |vecOfSym4 (changeAt A x i) c| ^ (1 : ℝ))
  simp only [e, changeAt, smul_apply, smul_eq_mul, abs_mul, abs_sign, one_mul]
  exact continuous_const

end D0.Condensed.IncrementMetric.Archive
