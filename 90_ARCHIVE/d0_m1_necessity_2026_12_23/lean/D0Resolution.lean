import GRFinish

/-! Exact finite access and a cofinal family of repeatable resolution tests.
The analytic estimates connecting the observable peak to the 74 Euler rows
are hypotheses of this file, proved separately in the accompanying argument. -/

namespace D0.Resolution
open D0.GRFinish D0GRExecution Filter Topology

theorem access (r : Reading) : r.possible ↔ r.bound :=
  first_reading_iff r.left r.right r.last

theorem gap (r : Reading) :
    r.possible ↔ |(r.left.card : ℝ) - (r.right.card : ℝ)| ≤ (r.last.card : ℝ) := by
  rw [access, Reading.bound, abs_le]
  constructor
  · rintro ⟨h,j⟩
    have h' : (r.left.card : ℝ) ≤ (r.right.card : ℝ) + (r.last.card : ℝ) := by exact_mod_cast h
    have j' : (r.right.card : ℝ) ≤ (r.left.card : ℝ) + (r.last.card : ℝ) := by exact_mod_cast j
    constructor <;> linarith
  · rintro ⟨h,j⟩
    constructor
    · exact_mod_cast (show (r.left.card : ℝ) ≤ (r.right.card : ℝ) + (r.last.card : ℝ) by linarith)
    · exact_mod_cast (show (r.right.card : ℝ) ≤ (r.left.card : ℝ) + (r.last.card : ℝ) by linarith)

/-- Disjoint repetitions multiply the discrepancy AND the terminal capacity. -/
theorem disjoint_repetitions (r s : Reading) (b : ℕ) (pos : 0 < b)
    (left : s.left.card = b * r.left.card)
    (right : s.right.card = b * r.right.card)
    (last : s.last.card = b * r.last.card) : s.possible ↔ r.possible := by
  rw [access, access, Reading.bound, Reading.bound, left, right, last, ← Nat.left_distrib,
    ← Nat.left_distrib, Nat.mul_le_mul_left_iff pos, Nat.mul_le_mul_left_iff pos]

noncomputable section

/-- Resolution index zero denotes the first (unit) multiplier. -/
def width (j : ℕ) : ℝ := (j : ℝ) + 1
theorem width_pos (j : ℕ) : 0 < width j := by unfold width; positivity

/-- C is the volume factor, e.g. 18. The old count difference equals
|Delta K|/16. The contact condition itself uses only finite sets. -/
def score (C : ℝ) (j : ℕ) (r : Reading) : ℝ :=
  C * |(r.left.card : ℝ) - (r.right.card : ℝ)| /
    (width j * (r.last.card : ℝ))

theorem score_iff (C : ℝ) (pos : 0 < C) (j : ℕ) (r : Reading)
    (nonempty : 0 < r.last.card) :
    r.possible ↔ width j * score C j r ≤ C := by
  have hr : (0:ℝ) < r.last.card := by exact_mod_cast nonempty
  have w := width_pos j
  rw [gap, score, ← mul_div_assoc, div_le_iff₀ (mul_pos w hr)]
  rw [← mul_assoc, mul_comm C (width j * _), mul_assoc (width j) _ C,
    mul_comm (r.last.card : ℝ) C, ← mul_assoc]
  exact (mul_le_mul_iff_right₀ (mul_pos w pos)).symm

abbrev Index (F : Family) (t : F.Tape) (k : ℕ) :=
  Fin (F.extraCopies t k + 1) × Fin 74 × Bool

def atLevel (F : Family) (t : F.Tape) (k : ℕ) : Prop :=
  ∀ c i s, (F.question t k c i s).possible

def peak (C : ℝ) (j : ℕ) (F : Family) (t : F.Tape) (k : ℕ) : ℝ :=
  Finset.univ.sup' (Finset.univ_nonempty (α := Index F t k))
    (fun i => score C j (F.question t k i.1 i.2.1 i.2.2))

theorem peak_iff (C : ℝ) (pos : 0 < C) (j : ℕ) (F : Family) (t : F.Tape) (k : ℕ)
    (nonempty : ∀ c i s, 0 < (F.question t k c i s).last.card) :
    atLevel F t k ↔ width j * peak C j F t k ≤ C := by
  rw [mul_comm, ← le_div_iff₀ (width_pos j), peak, Finset.sup'_le_iff]
  constructor
  · rintro h ⟨c,i,s⟩ _
    rw [le_div_iff₀ (width_pos j), mul_comm]
    exact (score_iff C pos j _ (nonempty c i s)).mp (h c i s)
  · intro h c i s
    specialize h (c,i,s) (Finset.mem_univ _)
    rw [le_div_iff₀ (width_pos j), mul_comm] at h
    exact (score_iff C pos j _ (nonempty c i s)).mpr h

/-- No upper bound on the permitted finite multipliers. No particular growth rate. -/
def cofinal (S : Set ℕ) := ∀ B : ℝ, ∃ j ∈ S, B < width j

theorem cofinal_all : cofinal Set.univ := by
  intro b
  obtain ⟨n,h⟩ := exists_nat_gt b
  exact ⟨n,Set.mem_univ _,by unfold width; linarith⟩

/-- d is the fixed continuum norm. rho may include the 1/h change of
connection coordinates. The measured raw maximum is never rescaled away. -/
structure Estimate (d : ℝ) (p : ℕ → ℕ → ℝ) : Prop where
  nonnegative : 0 ≤ d
  bounds : ∀ j, ∃ e r : ℕ → ℝ, Tendsto e atTop (𝓝 0) ∧
    ∀ᶠ k in atTop, d - e k ≤ p j k ∧ p j k ≤ r k * d + e k

def often (S : Set ℕ) (C : ℝ) (p : ℕ → ℕ → ℝ) :=
  ∀ j ∈ S, ∀ K : ℕ, ∃ k ≥ K, width j * p j k ≤ C

def stable (S : Set ℕ) (C : ℝ) (p : ℕ → ℕ → ℝ) :=
  ∀ j ∈ S, ∀ᶠ k in atTop, width j * p j k ≤ C

theorem stable_often {S C p} (h : stable S C p) : often S C p := by
  intro j hj K
  exact ((eventually_ge_atTop K).and (h j hj)).exists

/-- One fixed finite test defeats the whole tail. No field-dependent
choice of widths is needed in the original quantifier. -/
theorem refusal {d : ℝ} {p : ℕ → ℕ → ℝ} (e : Estimate d p)
    {C : ℝ} {j : ℕ} (large : C < width j * d) :
    ∀ᶠ k in atTop, C < width j * p j k := by
  obtain ⟨err,r,t,b⟩ := e.bounds j
  have conv : Tendsto (fun k => width j * (d - err k)) atTop (𝓝 (width j * d)) := by
    simpa using (tendsto_const_nhds (x := d) |>.sub t).const_mul (width j)
  filter_upwards [conv.eventually (lt_mem_nhds large), b] with k hk bb
  exact lt_of_lt_of_le hk (mul_le_mul_of_nonneg_left bb.1 (width_pos j).le)

theorem robust_iff {S : Set ℕ} (u : cofinal S) {C : ℝ} (pos : 0 < C)
    {d : ℝ} {p : ℕ → ℕ → ℝ} (e : Estimate d p) :
    (often S C p ↔ d = 0) ∧ (stable S C p ↔ d = 0) := by
  have sound (h : often S C p) : d = 0 := by
    by_contra hn
    have hd := lt_of_le_of_ne e.nonnegative (Ne.symm hn)
    obtain ⟨j,hj,w⟩ := u (C / d)
    obtain ⟨K,hK⟩ := eventually_atTop.1 (refusal e ((div_lt_iff₀ hd).mp w))
    obtain ⟨k,lo,ok⟩ := h j hj K
    exact (not_le.mpr (hK k lo)) ok
  have recovery (h : d = 0) : stable S C p := by
    intro j _
    obtain ⟨err,r,t,b⟩ := e.bounds j
    have conv : Tendsto (fun k => width j * err k) atTop (𝓝 0) := by
      simpa using t.const_mul (width j)
    filter_upwards [conv.eventually (gt_mem_nhds pos), b] with k hk bb
    have sh : p j k ≤ err k := by simpa [h] using bb.2
    exact le_trans (mul_le_mul_of_nonneg_left sh (width_pos j).le) (le_of_lt hk)
  exact ⟨⟨sound, fun h => stable_often (recovery h)⟩,⟨fun h => sound (stable_often h),recovery⟩⟩

/-- The exact price of bounded resolution. A nonzero residual below
every tested tolerance is compatible with all the inequalities. -/
theorem bounded_leak {S : Set ℕ} (b : ¬ cofinal S) {C : ℝ} (pos : 0 < C) :
    ∃ d : ℝ, 0 < d ∧ (∀ j ∈ S, width j * d < C) ∧
      Estimate d (fun _ _ => d) ∧ stable S C (fun _ _ => d) := by
  unfold cofinal at b
  push Not at b
  obtain ⟨B,hB⟩ := b
  let d := C / (|B|+1)
  have hd : 0 < d := div_pos pos (by positivity)
  have sep (j : ℕ) (hj : j ∈ S) : width j * d < C := by
    unfold d
    rw [← mul_div_assoc, div_lt_iff₀ (by positivity), mul_comm C]
    exact (mul_lt_mul_iff_left₀ pos).mpr
      (lt_of_le_of_lt (hB j hj) (by linarith [le_abs_self B]))
  refine ⟨d,hd,sep,⟨hd.le,fun _ => ⟨fun _ => 0,fun _ => 1,tendsto_const_nhds,?_⟩⟩,
    fun j hj => Eventually.of_forall (fun _ => (sep j hj).le)⟩
  exact Eventually.of_forall (fun _ => by simp)

theorem sharp {S : Set ℕ} {C : ℝ} (pos : 0 < C) :
    cofinal S ↔ ∀ (d : ℝ) (p : ℕ → ℕ → ℝ), Estimate d p → often S C p → d = 0 := by
  refine ⟨fun u _ _ e => (robust_iff u pos e).1.mp, ?_⟩
  intro sound
  by_contra h
  obtain ⟨d,hd,_,e,t⟩ := bounded_leak h pos
  exact hd.ne' (sound d _ e (stable_often t))

/-- A direct statement about the producer's first contacts. The only
asymptotic input is the two-sided comparison with the continuum residual. -/
theorem all_contacts {S : Set ℕ} (u : cofinal S) {C : ℝ} (pos : 0 < C)
    (F : ℕ → Family) (t : ∀ j, (F j).Tape)
    (z : ∀ j k c i s, 0 < ((F j).question (t j) k c i s).last.card)
    {d : ℝ} (e : Estimate d (fun j k => peak C j (F j) (t j) k)) :
    ((∀ j ∈ S, ∀ K : ℕ, ∃ k ≥ K, atLevel (F j) (t j) k) ↔ d = 0) ∧
    ((∀ j ∈ S, ∀ᶠ k in atTop, atLevel (F j) (t j) k) ↔ d = 0) := by
  have tr (j k : ℕ) := peak_iff C pos j (F j) (t j) k (z j k)
  simp only [tr]
  exact robust_iff u pos e
end
end D0.Resolution
