import Application

/- A criterion for the only unresolved comparison, for mask-dependent
   nonnegative prices. The anchors need equality only on the two exhibited
   words. All other small steps need just a lower bound. -/
namespace D0Audit.JointPrice
open D0Audit.Calibration

variable {k : ℕ}

def paid (p : Mask k → ℝ) (w : List (Mask k)) : ℝ := (w.map p).sum

/-- The restricted observation of a price schedule on the original steps.
    The additional full-mask price may be any nonnegative real. -/
structure CalibrationData (p : Mask k → ℝ) : Prop where
  floor : ∀ s, 1 ≤ s.card → s.card ≤ k → (4:ℝ) * s.card ≤ p s
  nonneg : 0 ≤ p Finset.univ
  direct : paid p (A k) = 8 * k
  restore : p {none} = 4

private theorem full_eq (s : Mask k) (h : s.card = 2*k+1) : s = Finset.univ :=
  Finset.eq_univ_of_card s (by simpa [Index] using h)

private theorem uniform (w : List (Mask k)) (h : ∀ s ∈ w, s.card = 2*k+1)
    (x : State k) (i : Index k) (hx : x i = x none) :
    run x w i = run x w none := by
  induction w generalizing x with
  | nil => exact hx
  | cons s w ih =>
    have hs := full_eq s (h s (by simp))
    subst s
    exact ih (fun t ht => h t (List.mem_cons_of_mem _ ht)) _
      (by simp [Calibration.flip, hx])

/-- A word made solely of full flips keeps every pair equal. Even a free
    full flip cannot remove the need for one genuine small operation. -/
theorem small_needed (hk : 1 ≤ k) {w : List (Mask k)}
    (hg : run (start k) w = goal k) :
    ∃ s ∈ w, s.card ≠ 2*k+1 := by
  by_contra! h
  have eq := uniform w h (start k) (some (true, ⟨0, hk⟩)) rfl
  rw [hg] at eq
  exact Bool.false_ne_true eq.symm

variable {p : Mask k → ℝ}

private theorem paid_nonneg (c : CalibrationData p) {w : List (Mask k)} (hw : ok w) :
    0 ≤ paid p w := by
  apply List.sum_nonneg
  intro z hz
  obtain ⟨s, hs, rfl⟩ := List.mem_map.mp hz
  obtain ⟨h1, h2 | h2⟩ := hw s hs
  · exact le_trans (by positivity) (c.floor s h1 h2)
  · rw [full_eq s h2]
    exact c.nonneg

private theorem paid_one (c : CalibrationData p) {w : List (Mask k)} (hw : ok w)
    {s} (hs : s ∈ w) : p s ≤ paid p w := by
  obtain ⟨u, v, rfl⟩ := List.mem_iff_append.mp hs
  have a := paid_nonneg c (w := u) (fun t ht => hw t (by simp [ht]))
  have b := paid_nonneg c (w := v) (fun t ht => hw t (by simp [ht]))
  rw [show paid p (u ++ s :: v) = paid p u + (p s + paid p v) by simp [paid]]
  linarith

theorem with_full (hk : 1 ≤ k) (c : CalibrationData p)
    {w : List (Mask k)} (hw : ok w) (hg : run (start k) w = goal k) (hl : Full w) :
    p Finset.univ + 4 ≤ paid p w := by
  obtain ⟨s, hs, hsmall⟩ := small_needed hk hg
  obtain ⟨h1, hor⟩ := hw s hs
  have hp := c.floor s h1 (hor.resolve_right hsmall)
  have h4 : (4:ℝ) ≤ p s := by
    have hx : (1:ℝ) ≤ s.card := by exact_mod_cast h1
    linarith
  obtain ⟨t, ht, hlarge⟩ := hl
  have ne : s ≠ t := fun eq => hsmall (eq.symm ▸ hlarge)
  obtain ⟨u, v, rfl⟩ := List.mem_iff_append.mp ht
  have hdel : ok (u ++ v) := by
    intro r hr
    apply hw
    simp at hr ⊢
    tauto
  have hmem : s ∈ u ++ v := by simpa [ne] using hs
  have hrem := paid_one c hdel hmem
  rw [show paid p (u ++ t :: v) = p t + paid p (u ++ v) by simp [paid]; ring,
      full_eq t hlarge]
  exact add_le_add le_rfl (h4.trans hrem)

private theorem linear_bound (c : CalibrationData p)
    {w : List (Mask k)} (hw : ok w) (hn : ¬ Full w) :
    (4:ℝ) * Calibration.dist w ≤ paid p w := by
  induction w with
  | nil => simp [paid, Calibration.dist]
  | cons s w ih =>
    obtain ⟨h1, hor⟩ := hw s (by simp)
    have hs := c.floor s h1 (hor.resolve_right (fun e => hn ⟨s, by simp, e⟩))
    have ht := ih (fun t h => hw t (List.mem_cons_of_mem _ h)) (by
      rintro ⟨t, h, e⟩
      exact hn ⟨t, List.mem_cons_of_mem _ h, e⟩)
    rw [show Calibration.dist (s::w) = s.card + Calibration.dist w by simp [Calibration.dist],
        Nat.cast_add, mul_add, show paid p (s::w) = p s + paid p w by simp [paid]]
    exact add_le_add hs ht

theorem without_full (hk : 2 ≤ k) (c : CalibrationData p)
    {w : List (Mask k)} (hw : ok w) (hg : run (start k) w = goal k) (hn : ¬ Full w) :
    (8:ℝ) * k ≤ paid p w := by
  apply le_trans _ (linear_bound c hw hn)
  exact_mod_cast (separation hk w hw hg).2.1

theorem joint_bill (c : CalibrationData p) : paid p (B k) = p Finset.univ + 4 := by
  simp [paid, B, c.restore]

theorem side (hk : 2 ≤ k) (b : Bool) :
    Full (choice k b) ↔ b = true :=
  (identifies hk (attained hk b (cut := fun _ => True) trivial) trivial).1


def Minimizes (p : Mask k → ℝ) (cut : List (Mask k) → Prop) (w : List (Mask k)) : Prop :=
  Feasible cut w ∧ ∀ v, Feasible cut v → paid p w ≤ paid p v

/-- A comparison of TWO bills suffices for the entire class of executable
    words, even with additional constraints retaining both reference words.
    Equality exhibits optimal words with both values of Full. -/
theorem threshold (hk : 2 ≤ k) (c : CalibrationData p)
    {cut : List (Mask k) → Prop} (ha : cut (A k)) (hb : cut (B k)) :
    (Minimizes p cut (A k) ↔ 8 * (k : ℝ) ≤ p Finset.univ + 4) ∧
    (Minimizes p cut (B k) ↔ p Finset.univ + 4 ≤ 8 * (k : ℝ)) ∧
    ((∀ w, Minimizes p cut w → Full w) ↔ p Finset.univ + 4 < 8 * (k : ℝ)) ∧
    ((∀ w, Minimizes p cut w → ¬ Full w) ↔ 8 * (k : ℝ) < p Finset.univ + 4) := by
  have fa : Feasible cut (A k) := (attained hk false (cut := cut) ha).1
  have fb : Feasible cut (B k) := (attained hk true (cut := cut) hb).1
  have big {w : List (Mask k)} := with_full (w := w) (by omega : 1 ≤ k) c
  have small {w : List (Mask k)} := without_full (w := w) hk c
  have a : Minimizes p cut (A k) ↔ 8 * (k : ℝ) ≤ p Finset.univ + 4 := by
    constructor
    · intro h
      rw [← c.direct, ← joint_bill c]
      exact h.2 _ fb
    · intro le
      refine ⟨fa, fun w h => ?_⟩
      rw [c.direct]
      by_cases hs : Full w
      · exact le.trans (big h.1 h.2.1 hs)
      · exact small h.1 h.2.1 hs
  have b : Minimizes p cut (B k) ↔ p Finset.univ + 4 ≤ 8 * (k : ℝ) := by
    constructor
    · intro h
      rw [← c.direct, ← joint_bill c]
      exact h.2 _ fa
    · intro le
      refine ⟨fb, fun w h => ?_⟩
      rw [joint_bill c]
      by_cases hs : Full w
      · exact big h.1 h.2.1 hs
      · exact le.trans (small h.1 h.2.1 hs)
  refine ⟨a, b, ⟨?_, ?_⟩, ⟨?_, ?_⟩⟩
  · intro h
    exact lt_of_not_ge fun le => Bool.false_ne_true ((side hk false).mp (h _ (a.mpr le)))
  · intro lt w h
    by_contra hn
    have le := (small h.1.1 h.1.2.1 hn).trans (h.2 _ fb)
    rw [joint_bill c] at le
    exact lt.not_ge le
  · intro h
    exact lt_of_not_ge fun le => h _ (b.mpr le) ((side hk true).mpr rfl)
  · intro lt w h hl
    have le := (big h.1.1 h.1.2.1 hl).trans (h.2 _ fa)
    rw [c.direct] at le
    exact lt.not_ge le

/-- The tariff is evaluated on the changed set recovered from the two states. -/
def schedule (k : ℕ) (b : Bool) (s : Mask k) : ℝ := charge k b s.card

theorem paid_eq (b : Bool) (w : List (Mask k)) :
    paid (schedule k b) w = (bill b w : ℝ) := by
  induction w with
  | nil => simp [paid, bill, cheap, Calibration.dist]
  | cons s w ih =>
    rw [show paid (schedule k b) (s :: w) = schedule k b s + paid (schedule k b) w by
          simp [paid], ih, bill_cons, Nat.cast_add]
    rfl

theorem applies (b : Bool) (cut : List (Mask k) → Prop) (w : List (Mask k)) :
    Minimizes (schedule k b) cut w ↔ Best b cut w := by
  simp only [Minimizes, Best, paid_eq, same_bill]

theorem schedules_calibrated (hk : 2 ≤ k) (b : Bool) :
    CalibrationData (schedule k b) where
  floor := by
    intro s _ hs
    have h : charge k b s.card = 4 * s.card := by
      cases b
      · rfl
      · exact (metricLaws k _ 0 0).2.2.2 hs
    simp [schedule, h]
  nonneg := by unfold schedule; positivity
  direct := by
    obtain ⟨_, _, _, _, f, g, _, _⟩ := paths hk
    rw [paid_eq]
    have eq : bill b (A k) = 8*k := by cases b; exact f; exact g
    rw [eq]
    norm_cast
  restore := by
    have h : charge k b 1 = 4 := by unfold charge low; split <;> omega
    simp [schedule, h]

private theorem commute (x : State k) (s t : Mask k) :
    Calibration.flip (Calibration.flip x s) t = Calibration.flip (Calibration.flip x t) s := by
  funext i
  by_cases hs : i ∈ s <;> by_cases ht : i ∈ t <;> simp [Calibration.flip, hs, ht]

private theorem swap_pair (hk : 2 ≤ k) {cut : List (Mask k) → Prop}
    (keep : ∀ w, w.length = 2 → cut w) {s t : Mask k} (h : Minimizes p cut [s, t]) :
    [s, t] ≠ [t, s] ∧ Minimizes p cut [t, s] := by
  obtain ⟨⟨hw, hg, _⟩, opt⟩ := h
  change Calibration.flip (Calibration.flip (start k) s) t = goal k at hg
  constructor
  · intro eq
    have e : s = t := (List.cons.inj eq).1
    subst t
    rw [inverse] at hg
    have contra := congrFun hg (some (false, ⟨0, by omega⟩))
    exact Bool.false_ne_true contra
  · refine ⟨⟨?_, (commute _ t s).trans hg, keep _ rfl⟩, fun v hv => ?_⟩
    · simp [ok] at hw ⊢
      exact hw.symm
    · rw [show paid p [t, s] = paid p [s, t] by simp [paid, add_comm]]
      exact opt v hv

/-- Even the entire mask price table does not choose a unique word here.
    Both orders have the same sum but distinct first operations. -/
theorem two_optima (hk : 2 ≤ k) (c : CalibrationData p)
    {cut : List (Mask k) → Prop} (keep : ∀ w, w.length = 2 → cut w) :
    ∃ s t : Mask k, [s, t] ≠ [t, s] ∧
      Minimizes p cut [s, t] ∧ Minimizes p cut [t, s] := by
  obtain ⟨a, b, _⟩ := threshold hk c (keep (A k) rfl) (keep (B k) rfl)
  rcases le_total (8 * (k : ℝ)) (p Finset.univ + 4) with h | h
  · have first := a.mpr h
    obtain ⟨ne, other⟩ := swap_pair hk keep first
    exact ⟨_, _, ne, first, other⟩
  · have first := b.mpr h
    obtain ⟨ne, other⟩ := swap_pair hk keep first
    exact ⟨_, _, ne, first, other⟩

#print axioms two_optima
#print axioms small_needed
#print axioms threshold
#print axioms applies
#print axioms schedules_calibrated

end D0Audit.JointPrice
