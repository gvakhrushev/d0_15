import D0.Condensed.IncrementMetricContinuation

/-!
# The exact remaining intervals in the ten measured coordinates
-/

noncomputable section

namespace D0.Condensed.IncrementMetric.Archive

open D0.Foundation Records Matrix

/-- Distance of a detector coordinate to its calibrated threshold. -/
def slack (v : Sym4Vec) (i : Fin 10) : ℝ :=
  if i = 0 then -3/4 - v i else v i

theorem slack_pos {v : Sym4Vec} (h : accept v) (i : Fin 10) : 0 < slack v i := by
  obtain ⟨h0, h1, h2, h3, h4, h5, h6, h7, h8, h9⟩ := h
  have ha : v 0 < -(3/4) := by linarith
  fin_cases i <;> norm_num [slack] <;> assumption

theorem weak_restore (v : Sym4Vec) : WeakPass (restore v) ↔ ∀ i, 0 ≤ slack v i := by
  have he : observations (restore v) = v := detector.apply_symm_apply v
  have hw : ∀ G : Mat, WeakPass G ↔
      (let y := observations G
       4 * y 0 ≤ -3 ∧ 0 ≤ y 1 ∧ 0 ≤ y 2 ∧ 0 ≤ y 3 ∧ 0 ≤ y 4 ∧ 0 ≤ y 5 ∧
         0 ≤ y 6 ∧ 0 ≤ y 7 ∧ 0 ≤ y 8 ∧ 0 ≤ y 9) := by
    intro G
    simp only [WeakPass, nine, rays, and_assoc]
    rfl
  rw [hw, he]
  constructor
  · rintro ⟨h0, h1, h2, h3, h4, h5, h6, h7, h8, h9⟩ i
    have ha : v 0 ≤ -(3/4) := by linarith
    fin_cases i <;> norm_num [slack] <;> assumption
  · intro h
    have h0 : 0 ≤ -3/4 - v 0 := h 0
    exact ⟨by linarith, h 1, h 2, h 3, h 4, h 5, h 6, h 7, h 8, h 9⟩

def word (n : ℕ) (w : BinaryStage n) : D0Continuum :=
  embed (fun i => if hi : i < n then w ⟨i, hi⟩ else true)

def remaining (R : Report) (n : ℕ) (i : Fin 10) : ℝ :=
  Finset.univ.inf' Finset.univ_nonempty
    (fun w : BinaryStage n => slack (values R n (word n w)) i)

theorem word_values (R : Report) (n : ℕ) (x : D0Continuum) :
    values R n (word n (fun j => beta x j.val)) = values R n x := by
  apply restore_injective
  rw [restore_values, restore_values]
  apply paired_agree
  intro i hi
  simp [word, hi]

theorem le_remaining (R : Report) (n : ℕ) (i : Fin 10) (r : ℝ) :
    r ≤ remaining R n i ↔ ∀ x, r ≤ slack (values R n x) i := by
  rw [remaining, Finset.le_inf'_iff]
  constructor
  · intro h x
    rw [← word_values R n x]
    exact h _ (Finset.mem_univ _)
  · exact fun h w _ => h (word n w)

theorem remaining_pos {R : Report} (h : Checks R) (n : ℕ) (i : Fin 10) :
    0 < remaining R n i :=
  (Finset.lt_inf'_iff _).mpr fun _ _ => slack_pos (h.2 _ _) _

theorem slack_both (v z : Sym4Vec) (i : Fin 10) :
    (∀ b : Bool, 0 ≤ slack (v + sign b • z) i) ↔ |z i| ≤ slack v i := by
  rw [Bool.forall_bool, abs_le]
  by_cases hi : i = 0 <;> simp [slack, hi, sign] <;> constructor <;>
    rintro ⟨h1,h2⟩ <;> constructor <;> linarith

theorem restore_step (v z : Sym4Vec) (r : ℝ) :
    restore (v + r • z) = restore v + r • restore z := by
  rw [restore, map_add, map_smul]
  ext; rfl

theorem fits_restore (R : Report) (n : ℕ) (z : Sym4Vec) :
    Fits R n (restore z) ↔ ∀ i, |z i| ≤ remaining R n i := by
  have he (x : D0Continuum) (b : Bool) :
      shown R n x + sign b • restore z = restore (values R n x + sign b • z) := by
    rw [restore_step, restore_values, shown]
  constructor
  · intro hw i
    apply (le_remaining R n i _).mpr
    intro x
    apply (slack_both _ _ _).mp
    intro b
    have hp := hw.2 x b
    rw [he, weak_restore] at hp
    exact hp i
  · intro h
    refine ⟨sym4OfVec_isSymm _, fun x b => ?_⟩
    rw [he, weak_restore]
    intro i
    exact (slack_both _ _ _).mpr ((le_remaining R n i _).mp (h i) x) b

theorem measured_box {R : Report} (h : Checks R) (n : ℕ) (x : D0Continuum) (z : Sym4Vec) :
    Possible R n x (restore z) ↔ ∀ i, |z i| ≤ remaining R n i :=
  (possible_iff h n x _).trans (fits_restore R n z)

end D0.Condensed.IncrementMetric.Archive
