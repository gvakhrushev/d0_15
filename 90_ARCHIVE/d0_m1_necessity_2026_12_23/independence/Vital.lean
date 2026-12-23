import Pivotal

/-! Two operational levels. If permanently neutralizing the old mark
destroys the question, arbitrarily late small charges follow. If no
infinite schedule can be neutralized, the whole sequence is small. -/
namespace D0.Independent.TailTransfer
open Filter Topology Cut Guess
noncomputable section
open scoped Classical

variable {S : ℕ → Type} [∀ n, Fintype (S n)]

abbrev Series (S : ℕ → Type) := ∀ k, Offer (S k) (S (k+1))

variable (a : Series S) (f : Table S) (v : ℕ → ℝ)

def neutral (mask : ℕ → Prop) : Gates S :=
  fun k => if mask k then (a k).gate false else (a k).gate true

def survives (mask : ℕ → Prop) :=
  ∃ g, Compatible (neutral a mask) g ∧ same f g

def needed :=
  Compatible (fun k => (a k).gate true) f ∧ ¬survives a f (fun _ => True)

def essential :=
  Compatible (fun k => (a k).gate true) f ∧
    ∀ mask : ℕ → Prop, (∃ᶠ k in atTop, mask k) → ¬survives a f mask

structure Budget : Prop where
  pos : ∀ k, 0 ≤ v k
  rare : ∀ r : ℝ, 0 < r → ∃ e : ℕ → ℝ, Summable e ∧ (∀ k, 0 ≤ e k) ∧
    ∀ k, r ≤ v k → ∀ x, (a k).amount x ≤ e k

theorem replace (old : Compatible (fun k => (a k).gate true) f)
    (mask : ℕ → Prop) (e : ℕ → ℝ) (s : Summable e) (pos : ∀ k, 0 ≤ e k)
    (h : ∀ k, mask k → ∀ x, (a k).amount x ≤ e k) : survives a f mask := by
  have d : changed (neutral a mask) f e := by
    intro k x
    rw [old.step k,neutral]
    split
    next b => exact ((a k).compare x (old.bounded (k+1))).trans (h k b x)
    next => rw [sub_self,abs_zero]; exact pos k
  obtain ⟨g,u,w,_⟩ := keep _ f e old.bounded d s
  exact ⟨g,u,w⟩

theorem often (b : Budget a v) (h : needed a f) : Sweep.often v := by
  intro r pos
  by_contra rare
  obtain ⟨n,c⟩ := eventually_atTop.mp (not_frequently.mp rare)
  obtain ⟨e,s,q,j⟩ := b.rare r pos
  let z (k : ℕ) := if n ≤ k then e k else 1
  have t : Summable z :=
    s.congr_atTop ((eventually_ge_atTop n).mono fun k hk => (if_pos hk).symm)
  refine h.2 (replace a f h.1 _ z t (fun k => ?_) (fun k _ x => ?_))
  · unfold z
    split
    · exact q k
    exact zero_le_one
  unfold z
  split
  next g => exact j k (le_of_not_gt (c k g)) x
  next =>
    refine le_trans ?_ ((a k).law.unit x).le
    apply Finset.sum_le_sum
    intro u _
    split
    · exact le_rfl
    exact (a k).law.pos x _

theorem all (b : Budget a v) (h : essential a f) : Tendsto v atTop (𝓝 0) := by
  apply Metric.tendsto_nhds.mpr
  intro r pos
  obtain ⟨e,s,q,j⟩ := b.rare r pos
  have t := replace a f h.1 (fun k => r ≤ v k) e s q j
  have w : ¬∃ᶠ k in atTop, r ≤ v k := fun g => h.2 _ g t
  exact (not_frequently.mp w).mono fun k hk => by
    rw [Real.dist_eq,sub_zero,abs_of_nonneg (b.pos _)]
    exact lt_of_not_ge hk

end
end D0.Independent.TailTransfer
