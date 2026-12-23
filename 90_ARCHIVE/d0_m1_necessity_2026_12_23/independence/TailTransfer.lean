import Coherence

/-! Keep the actual finite distributions and every recoding at every
deadline. No optimizing or reselecting a future reader. A summable
change of the answer along ONE old question preserves its tail. -/
namespace D0.Independent.TailTransfer
open Guess Cut Filter Topology Finset
noncomputable section

variable {X Y : Type} [Fintype Y]

def valid (f : X → ℝ) := ∀ x, f x ∈ Set.Icc (0:ℝ) 1

theorem stays (a : Law X Y) {f : Y → ℝ} (h : valid f) :
    valid (view a f) := by
  intro x
  constructor
  · exact sum_nonneg fun y _ => mul_nonneg (a.pos _ _) (h y).1
  apply le_trans _ (le_of_eq (a.unit x))
  exact sum_le_sum fun y _ => mul_le_of_le_one_right (a.pos _ _) (h y).2

theorem small (a : Law X Y) (f g : Y → ℝ) {d : ℝ} (e : ∀ y, |f y-g y| ≤ d) (x : X) :
    |view a f x - view a g x| ≤ d := by
  rw [view,view,← sum_sub_distrib]
  refine (abs_sum_le_sum_abs _ _).trans (le_trans (sum_le_sum (g := fun i => a.p x i * d) (fun y _ => ?_)) ?_)
  ·
    rw [← mul_sub,abs_mul,abs_of_nonneg (a.pos _ _)]
    exact mul_le_mul_of_nonneg_left (e y) (a.pos x y)
  rw [← sum_mul,a.unit,one_mul]

variable {S : ℕ → Type} [∀ n, Fintype (S n)]

abbrev Table (S : ℕ → Type) := ∀ n, S n → ℝ
abbrev Gates (S : ℕ → Type) [∀ n, Fintype (S n)] := ∀ n, Law (S n) (S (n+1))

def same (f g : Table S) :=
  ∀ ε > (0:ℝ), ∀ᶠ k in atTop, ∀ x, |f k x-g k x| < ε

structure Compatible (a : Gates S) (f : Table S) : Prop where
  bounded : ∀ n, valid (f n)
  step : ∀ n, f n = view (a n) (f (n+1))

variable (b : Gates S) (f : Table S)

def through : ℕ → Table S
  | 0 => f
  | n+1 => fun k => view (b k) (through n (k+1))

theorem bounded (h : ∀ k, valid (f k)) (n k : ℕ) : valid (through b f n k) := by
  induction n generalizing k with
  | zero => exact h k
  | succ _ ih => exact stays (b k) (ih _)

variable (e : ℕ → ℝ)

def changed := ∀ k x, |f k x - view (b k) (f (k+1)) x| ≤ e k

theorem diff (h : changed b f e) (n k : ℕ) (x : S k) :
    dist (through b f n k x) (through b f (n+1) k x) ≤ e (n+k) := by
  rw [Real.dist_eq]
  induction n generalizing k with
  | zero => rw [zero_add k]; exact h k x
  | succ n ih =>
    rw [show n+1+k = n+(k+1) by omega]
    exact small (b k) _ _ (ih (k+1)) x

theorem keep (bound : ∀ k, valid (f k)) (h : changed b f e) (s : Summable e) :
    ∃ g, Compatible b g ∧ same f g ∧
      ∀ k x, |f k x-g k x| ≤ ∑' n, e (n+k) := by
  have sm (k) (x : S k) :
      Summable fun n => dist (through b f n k x) (through b f (n+1) k x) :=
    Summable.of_nonneg_of_le (fun _ => dist_nonneg)
      (fun n => diff b f e h n k x) ((summable_nat_add_iff k).mpr s)
  have c (k) (x : S k) : ∃ y, Tendsto (fun n => through b f n k x) atTop (𝓝 y) :=
    cauchySeq_tendsto_of_complete (cauchySeq_of_summable_dist (sm k x))
  choose g lim using c
  have dist0 (k) (x : S k) : |f k x-g k x| ≤ ∑' n, e (n+k) := by
    have z := dist_le_tsum_dist_of_tendsto (sm k x) (lim k x) 0
    simp only [zero_add,Real.dist_eq] at z
    exact z.trans (Summable.tsum_le_tsum (fun n => by
        simpa only [Real.dist_eq] using diff b f e h n k x)
      (by simpa only [Real.dist_eq] using sm k x) ((summable_nat_add_iff k).mpr s))
  refine ⟨g,⟨fun k x => isClosed_Icc.mem_of_tendsto (lim k x)
    (Eventually.of_forall fun n => bounded b f bound n k x),?_⟩,?_,dist0⟩
  · intro k
    funext x
    have nxt : Tendsto (fun n => through b f (n+1) k x) atTop (𝓝 (g k x)) :=
      (lim k x).comp (tendsto_add_atTop_nat 1)
    exact tendsto_nhds_unique nxt
      (tendsto_finsetSum univ fun y _ => (lim (k+1) y).const_mul ((b k).p x y))
  intro ε pos
  exact ((tendsto_sum_nat_add e).eventually (gt_mem_nhds pos)).mono
    fun k hk x => (dist0 k x).trans_lt hk

end
end D0.Independent.TailTransfer
