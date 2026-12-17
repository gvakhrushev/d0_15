import Std

/-!
One binary question on an old empty input and the marked inputs.
Masses on the same ray are read by the same effect. No branch is
discarded or renormalized. The secant bound uses a common fixed price.
-/

namespace D0OldMark

open Std Lean.Grind

variable {R : Type} [CommRing R]

/-- The three masses are empty active, marked active and archive.
The reader answers empty with probability t on their common ray. -/
def firstError (archiveEmpty : Bool) (q u t : R) : R :=
  (1 - q) * (1 - t) + u * t + (q - u) * (if archiveEmpty then 1 - t else t)

theorem split_mass (q u : R) : (1 - q) + u + (q - u) = 1 := by grind

theorem marked_archive (q u t : R) :
    firstError false q u t = (1 - q) * (1 - t) + q * t := by
  unfold firstError
  grind

theorem empty_archive (q u t : R) :
    firstError true q u t = (1 - u) * (1 - t) + u * t := by
  unfold firstError
  grind

variable [LE R] [LT R] [LawfulOrderLT R] [IsLinearOrder R] [OrderedRing R]

/-- For a surviving mass w, x is the part on which the answer is empty.
Any common lower bound eta for the two priors works. -/
theorem survivor_bound {q w x eta : R} (hx : 0 ≤ x) (hw : x ≤ w)
    (hq : eta ≤ q) (hc : eta ≤ 1 - q) :
    eta * w ≤ (1 - q) * (w - x) + q * x := by
  have h₁ := OrderedRing.mul_le_mul_of_nonneg_right hq hx
  have h₂ := OrderedRing.mul_le_mul_of_nonneg_right hc (show 0 ≤ w - x by grind)
  grind

theorem first_bound {q t eta : R} (u : R) (ht : 0 ≤ t) (ht' : t ≤ 1)
    (hq : eta ≤ q) (hc : eta ≤ 1 - q) : eta ≤ firstError false q u t := by
  have h := survivor_bound ht ht' hq hc
  rw [marked_archive]
  rwa [Semiring.mul_one] at h

theorem minimum_error [Min R] [LawfulOrderInf R] (q u : R) {t : R}
    (ht : 0 ≤ t) (ht' : t ≤ 1) :
    min q (1 - q) ≤ firstError false q u t :=
  first_bound u ht ht' min_le_left min_le_right

theorem archive_forced {archiveEmpty : Bool} {q u t eta e : R}
    (ht : 0 ≤ t) (ht' : t ≤ 1) (hq : eta ≤ q) (hc : eta ≤ 1 - q)
    (he : firstError archiveEmpty q u t ≤ e) (hsmall : e < eta) :
    archiveEmpty = true := by
  cases archiveEmpty with
  | false =>
    have := first_bound u ht ht' hq hc
    grind
  | true => rfl

/-- At zero error the entire marked active mass on this ray vanishes. -/
theorem exact_reading {archiveEmpty : Bool} {q u t : R}
    (hq : 0 < q) (hq' : q < 1) (hu : 0 ≤ u) (hu' : u ≤ q)
    (ht : 0 ≤ t) (ht' : t ≤ 1) (he : firstError archiveEmpty q u t ≤ 0) :
    archiveEmpty = true ∧ u = 0 ∧ t = 1 := by
  have hlabel : archiveEmpty = true := by
    by_cases h : q ≤ 1 - q
    · exact archive_forced ht ht' (by grind) h he hq
    · exact archive_forced ht ht' (eta := 1 - q) (by grind) (by grind) he (by grind)
  rw [hlabel, empty_archive] at he
  have hpos : 0 < 1 - u := by grind
  have ht1 : t = 1 := by
    by_cases h : t = 1
    · exact h
    · have := OrderedRing.mul_pos hpos (show 0 < 1 - t by grind)
      have := OrderedRing.mul_nonneg hu ht
      grind
  rw [ht1, AddCommGroup.sub_self, Semiring.mul_zero, Semiring.mul_one] at he
  exact ⟨hlabel, by grind, ht1⟩

theorem zero_survivor {q w x : R} (hq : 0 < q) (hq' : q < 1)
    (hx : 0 ≤ x) (hw : x ≤ w) (he : (1 - q) * (w - x) + q * x ≤ 0) :
    w = 0 := by
  have h₁ := OrderedRing.mul_nonneg (show 0 ≤ 1 - q by grind) (show 0 ≤ w - x by grind)
  have h₂ := OrderedRing.mul_nonneg (show 0 ≤ q by grind) hx
  have hx0 : x = 0 := by
    by_cases h : x = 0
    · exact h
    · have := OrderedRing.mul_pos hq (show 0 < x by grind)
      grind
  by_cases h : w = 0
  · exact h
  · have := OrderedRing.mul_pos (show 0 < 1 - q by grind) (show 0 < w - x by grind)
    grind

/-- The next step closes the question provided unresolved questions
must retain a positive live mass and both answers are still charged. -/
theorem deadline {q w x : R} {pending : Prop} (hq : 0 < q) (hq' : q < 1)
    (hx : 0 ≤ x) (hw : x ≤ w) (he : (1 - q) * (w - x) + q * x ≤ 0)
    (retained : pending → 0 < w) : ¬ pending := by
  intro h
  have := retained h
  have := zero_survivor hq hq' hx hw he
  grind

/-- Price and model secants with the same additive K on both ends.
The budget is stated without dividing by the positive step. -/
theorem secant {Pplus Pminus Mplus Mminus K bp bm step price model budget : R}
    (hp : -bp ≤ Pplus - (Mplus + K) ∧ Pplus - (Mplus + K) ≤ bp)
    (hm : -bm ≤ Pminus - (Mminus + K) ∧ Pminus - (Mminus + K) ≤ bm)
    (hpsec : 2 * step * price = Pplus - Pminus)
    (hmsec : 2 * step * model = Mplus - Mminus)
    (hs : 0 < step) (hb : bp + bm ≤ 2 * step * budget) :
    -budget ≤ price - model ∧ price - model ≤ budget := by
  have hpos : 0 < 2 * step := by grind
  constructor
  · by_cases h : -budget ≤ price - model
    · exact h
    · have := OrderedRing.mul_lt_mul_of_pos_left (show price - model < -budget by grind) hpos
      grind
  · by_cases h : price - model ≤ budget
    · exact h
    · have := OrderedRing.mul_lt_mul_of_pos_left (show budget < price - model by grind) hpos
      grind

end D0OldMark
