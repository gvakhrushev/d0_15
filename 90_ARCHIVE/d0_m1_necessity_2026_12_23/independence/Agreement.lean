import TailTrials

/-! One binary agreement frequency, sampled on two sorts of paid words.
On a repeat the copy is shared. On a replacement the copy is redrawn.
The difference of the two *total* scores has either sign. -/
namespace D0.Independent
open Filter Topology Set
noncomputable section

/-- u is the mean sign across copies (as a function of question and site),
v is the spatial mean of the variance across copies. -/
structure Sample (X : Type) [NormedAddCommGroup X] where
  u : ℕ → X
  v : ℕ → ℝ
  pos : ∀ n, 0 ≤ v n

namespace Sample
variable {X : Type} [NormedAddCommGroup X] (s : Sample X)

def energy (n : ℕ) := ‖s.u n‖^2 + s.v n
def difference (n l : ℕ) := s.v n + s.v l + dist (s.u n) (s.u l)^2
def product (n l : ℕ) := (s.energy n + s.energy l - s.difference n l) / 2
def strong := (∃ z, Tendsto s.u atTop (𝓝 z)) ∧ Tendsto s.v atTop (𝓝 0)

theorem nonneg (n l : ℕ) : 0 ≤ s.difference n l :=
  add_nonneg (add_nonneg (s.pos n) (s.pos l)) (sq_nonneg _)

theorem almost_top (bound : ∀ n, s.energy n ≤ 1) (N : ℕ) {ε : ℝ} (h : 0 < ε) :
    ∃ n ≥ N, ∀ l ≥ N, s.energy l < s.energy n + ε := by
  let A := s.energy '' Ici N
  have ex : A.Nonempty := ⟨_,N,mem_Ici.mpr le_rfl,rfl⟩
  have b : BddAbove A := ⟨1,by rintro _ ⟨k,_,rfl⟩; exact bound k⟩
  obtain ⟨_,⟨k,hk,rfl⟩,z⟩ := exists_lt_of_lt_csSup ex (sub_lt_self _ h)
  exact ⟨k,hk,fun i hi => (le_csSup b (show s.energy i ∈ A from ⟨i,hi,rfl⟩)).trans_lt
    (sub_lt_iff_lt_add.mp z)⟩

/-- The two coefficients are the probabilities that the two mark answers
agree. They can be estimated without disclosing the sort. -/
def again (n : ℕ) := (3 + s.energy n) / 4
def later (e : ℕ → ℕ → ℝ) (n l : ℕ) := (3 - 2*e n l + s.product n l) / 4

def retains (e : ℕ → ℕ → ℝ) :=
  ∀ ε : ℝ, 0 < ε → ∀ᶠ n in atTop, ∀ᶠ l in atTop, s.again n ≤ s.later e n l + ε

variable {e : ℕ → ℕ → ℝ}

theorem decompose (n l : ℕ) :
    8*(s.again n - s.later e n l) =
    4 * e n l + s.difference n l + s.energy n - s.energy l := by
  unfold again later product
  ring

def good (e : ℕ → ℕ → ℝ) :=
  ∀ δ : ℝ, 0 < δ → ∃ᶠ n in atTop, ∀ᶠ l in atTop, 4 * e n l + s.difference n l < δ

theorem anchor (bound : ∀ n, s.energy n ≤ 1) (h : s.retains e) : s.good e := by
  intro δ hd
  obtain ⟨N,H⟩ := eventually_atTop.1 (h (δ/16) (by positivity))
  refine frequently_atTop.2 fun M => ?_
  obtain ⟨n,k,b⟩ := s.almost_top bound (max M N) (half_pos hd)
  refine ⟨n,(le_max_left _ _).trans k,?_⟩
  filter_upwards [H n ((le_max_right _ _).trans k),eventually_ge_atTop (max M N)] with l w hl
  linarith only [w,b l hl,s.decompose (e := e) n l]

theorem close (h : s.good e) (pos : ∀ n l, 0 ≤ e n l) {δ : ℝ} (hd : 0 < δ) :
    ∃ n, ∀ᶠ l in atTop, e n l < δ ∧ s.v l < δ ∧ dist (s.u n) (s.u l)^2 < δ := by
  obtain ⟨n,k⟩ := (h _ hd).exists
  refine ⟨n,?_⟩
  filter_upwards [k] with l w
  unfold difference at w
  have a := s.pos n
  have b := s.pos l
  have c := pos n l
  have d := sq_nonneg (dist (s.u n) (s.u l))
  refine ⟨?_,?_,?_⟩ <;> linarith

theorem converge [CompleteSpace X] (h : s.good e) (pos : ∀ n l, 0 ≤ e n l) :
    s.strong := by
  constructor
  · apply cauchySeq_tendsto_of_complete
    refine Metric.cauchySeq_iff.mpr fun ε hp => ?_
    obtain ⟨n,k⟩ := s.close h pos (show 0 < (ε/2)^2 by positivity)
    obtain ⟨N,H⟩ := eventually_atTop.mp k
    have near (l : ℕ) (hl : N ≤ l) : dist (s.u n) (s.u l) < ε/2 :=
      (abs_lt_of_sq_lt_sq' (H l hl).2.2 (half_pos hp).le).2
    refine ⟨N,fun l hl m hm => ?_⟩
    apply lt_of_le_of_lt (dist_triangle_left _ _ (s.u n))
    linarith [near l hl,near m hm,dist_comm (s.u l) (s.u n),dist_comm (s.u m) (s.u n)]
  refine Metric.tendsto_nhds.mpr fun ε hp => ?_
  obtain ⟨n,k⟩ := s.close h pos hp
  filter_upwards [k] with l w
  rw [Real.dist_eq,sub_zero,abs_of_nonneg (s.pos l)]
  exact w.2.1

end Sample
end
end D0.Independent
