import D0PhiAddress
import D0PhysicalLimit

/-! The largest recoverable prefix up to stage j is a finite calculation.
Every prefix need only become recoverable eventually. There is no prescribed
detection rate. On n = 4^j even the smallest golden cylinder is wider
than the consistency error on a regular solution at sufficiently late stages. -/
namespace D0.PhiTest
open Filter Topology D0.Physical

def stretch {n : ℕ} (u : Fin n → Bool) : Path :=
  fun i => if h : i < n then u ⟨i,h⟩ else false

theorem back {n : ℕ} (x : Path) {m : ℕ} (mn : m ≤ n) :
    front m (stretch (front n x)) = front m x := by
  funext i
  have hi : i.val < n := lt_of_lt_of_le i.isLt mn
  simp [front,stretch,hi]

def finiteTest (a : Log) (k r : ℕ) :=
  ∀ u v : Fin (max (a.depth k) r) → Bool,
    seen a k (stretch u) = seen a k (stretch v) →
    front r (stretch u) = front r (stretch v)

instance decFiniteTest (a : Log) (k r : ℕ) : Decidable (finiteTest a k r) := by
  unfold finiteTest
  infer_instance

theorem finite_iff (a : Log) (k r : ℕ) : finiteTest a k r ↔ knows a k r := by
  constructor
  · intro h x y e
    specialize h (front (max (a.depth k) r) x) (front (max (a.depth k) r) y)
    simp only [seen,back _ (le_max_left (a.depth k) r),
      back _ (le_max_right (a.depth k) r)] at h
    exact h e
  · intro h u v
    exact h _ _

def count (a : Log) (k : ℕ) := Nat.findGreatest (finiteTest a k) k

theorem bounded (a : Log) (k : ℕ) : count a k ≤ k := Nat.findGreatest_le _

theorem counted (a : Log) (k : ℕ) : knows a k (count a k) := by
  apply (finite_iff _ _ _).mp
  refine Nat.findGreatest_spec (Nat.zero_le k) ?_
  exact (finite_iff _ _ _).mpr fun _ _ _ => Subsingleton.elim _ _

theorem count_mono (a : Log) : Monotone (count a) := by
  intro i j h
  apply Nat.findGreatest_mono _ h
  intro r known
  exact (finite_iff _ _ _).mpr fun x y e =>
    (finite_iff _ _ _).mp known x y (old a h x y e)

theorem count_iff (a : Log) : separates a ↔ Tendsto (count a) atTop atTop := by
  constructor
  · intro h
    apply tendsto_atTop.2
    intro r
    filter_upwards [(separation_iff a).mp h r,eventually_ge_atTop r] with k test hk
    exact Nat.le_findGreatest hk ((finite_iff _ _ _).mpr test)
  · intro h x y e
    funext i
    obtain ⟨k,hk⟩ := (h.eventually (eventually_gt_atTop i)).exists
    exact congrFun (counted a k x y (e k)) ⟨i,hk⟩

noncomputable section

/-- Fraction of origin ranks in a block containing the chosen starts.
This fraction is measured by counting entries, not by conditioning away
unsuccessful words of the complete clock. -/
def fraction (N b : ℕ) : ℝ := b / (N : ℝ)

def quota (N : ℕ) (w : ℝ) : ℕ := ⌈(N : ℝ) * w⌉₊

theorem rounded {N : ℕ} {w : ℝ} (large : 1 ≤ (N : ℝ)*w) (unit : w ≤ 1) :
    quota N w ≤ N ∧ w ≤ fraction N (quota N w) ∧ fraction N (quota N w) ≤ 2*w := by
  have nz : (0:ℝ) < N := by
    by_contra! h
    have z : (N : ℝ) = 0 := le_antisymm h (by positivity)
    rw [z,zero_mul] at large
    norm_num at large
  refine ⟨Nat.ceil_le.mpr (by nlinarith),?_,?_⟩
  · rw [fraction,le_div_iff₀ nz,mul_comm]
    exact Nat.le_ceil _
  · rw [fraction,div_le_iff₀ nz,quota]
    linarith [Nat.ceil_lt_add_one (by linarith : 0 ≤ (N:ℝ)*w)]

def ratio := (1/4 : ℝ) / p^2

theorem ratio_bounds : 0 < ratio ∧ ratio < 1 := by
  have t := p_pos
  refine ⟨by unfold ratio; positivity,?_⟩
  rw [ratio,div_lt_iff₀ (by positivity : 0 < p^2)]
  nlinarith [p_bounds.1]

/-- Works uniformly for *every* path. The upper bound can decay
arbitrarily slowly. The lower bound is what makes recovery possible. -/
theorem cylinder (a : Log) (j : ℕ) (x : Path) :
    (p^2)^j ≤ mass x (count a j) ∧ mass x (count a j) ≤ p^(count a j) ∧
    mass x (count a j) ≤ 1 := by
  have t := p_pos
  have u := p_bounds.2
  have b := mass_bounds x (count a j)
  exact ⟨le_trans (pow_le_pow_of_le_one (sq_nonneg _) (by nlinarith) (bounded a j)) b.1,
    b.2,b.2.trans (pow_le_one₀ t.le u.le)⟩

def ceilingRate (a : Log) (J k : ℕ) := 2 * p ^ (count a (J+k))
def floorRate (J k : ℕ) := (p^2)^(J+k)

theorem between (a : Log) (J k : ℕ) (x : Path) (N : ℕ)
    (room : 1 ≤ (N:ℝ) * floorRate J k) :
    let b := quota N (mass x (count a (J+k)))
    b ≤ N ∧ floorRate J k ≤ fraction N b ∧ fraction N b ≤ ceilingRate a J k := by
  have t := cylinder a (J+k) x
  have z := rounded (le_trans room (mul_le_mul_of_nonneg_left t.1
    (by positivity : (0:ℝ) ≤ N))) t.2.2
  exact ⟨z.1,t.1.trans z.2.1,z.2.2.trans (by unfold ceilingRate; linarith [t.2.1])⟩

theorem rate_zero (a : Log) (sep : separates a) (J : ℕ) :
    Tendsto (ceilingRate a J) atTop (𝓝 0) := by
  have grow := ((count_iff a).mp sep).comp
    (tendsto_atTop_mono (fun k => show k ≤ J+k by omega) tendsto_id)
  simpa [ceilingRate,Function.comp_def] using
    ((tendsto_pow_atTop_nhds_zero_of_lt_one p_pos.le p_bounds.2).comp grow).const_mul (2:ℝ)

/-- A single start for all signs, all prefixes, all admitted profiles
with the stated common consistency constant, and any minimum collar. -/
theorem eventual_start (A V : ℝ) (v : 0 < V) (J₀ : ℕ) :
    ∃ j₀ ≥ J₀, ∀ J ≥ j₀, ∀ k, A * standardMesh J k ≤ V * floorRate J k := by
  have conv : Tendsto (fun j : ℕ => A * ratio^j) atTop (𝓝 0) := by
    simpa using (tendsto_pow_atTop_nhds_zero_of_lt_one
      ratio_bounds.1.le ratio_bounds.2).const_mul A
  obtain ⟨i,hi⟩ := eventually_atTop.1 (conv.eventually (gt_mem_nhds v))
  refine ⟨max J₀ i,le_max_left _ _,?_⟩
  intro J h k
  have e : A * ratio^(J+k) < V := hi (J+k) (by omega)
  rw [ratio,div_pow,← mul_div_assoc,div_lt_iff₀ (by have := p_pos; positivity)] at e
  exact e.le

end
end D0.PhiTest
