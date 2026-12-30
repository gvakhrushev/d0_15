import D0.Condensed.IncrementMetricForecast

/-!
# Every compatible limit is realized, even at a strict detector boundary

Keep the entire early tables, including their unobserved even parts.
Append a signed geometric series, matched to the requested actual archive
thread. Each finite level stays strictly inside all comparisons.
-/

noncomputable section

namespace D0.Condensed.IncrementMetric.Archive

open D0.Foundation Records Matrix Filter Topology

def extend (A : ℕ → Mat) (n : ℕ) (x : D0Continuum) (W : Mat) (i : ℕ) : Mat :=
  if i < n then A i else sign (beta x i) • weight (i-n) • W

def matchesAt (n : ℕ) (x y : D0Continuum) : D0Continuum :=
  embed fun i => beta y (n+i) == beta x (n+i)

theorem matches_self (n : ℕ) (x : D0Continuum) : matchesAt n x x = allA := by
  simp [matchesAt, allA]

theorem matches_sign (n : ℕ) (x y : D0Continuum) (i : ℕ) :
    sign (beta (matchesAt n x y) i) = sign (beta y (n+i)) * sign (beta x (n+i)) := by
  simp only [matchesAt, beta_embed]
  cases beta y (n+i) <;> cases beta x (n+i) <;> norm_num [sign]

variable {A : ℕ → Mat} {n : ℕ} {x : D0Continuum} {W : Mat} {R : Report}

theorem extend_early (A : ℕ → Mat) (x : D0Continuum) (W : Mat) {m : ℕ} (h : m ≤ n) :
    observed (extend A n x W) m = observed A m := by
  funext y
  unfold observed deviation
  refine congrArg (minkowski4 + ·) (Finset.sum_congr rfl ?_)
  intro i hi
  rw [changeAt, changeAt, extend, if_pos ((Finset.mem_range.mp hi).trans_le h)]

theorem extend_late (A : ℕ → Mat) (n : ℕ) (x : D0Continuum) (W : Mat)
    (k : ℕ) (y : D0Continuum) :
    observed (extend A n x W) (n+k) y =
      observed A n y + amount k (matchesAt n x y) • W := by
  induction k with
  | zero => simp [extend_early A x W (le_refl n), amount]
  | succ k ih =>
    unfold amount at *
    rw [← Nat.add_assoc, observed_succ, ih, extend, if_neg (by omega),
      Nat.add_sub_cancel_left, Finset.sum_range_succ, matches_sign, add_smul,
      mul_smul, mul_smul, add_assoc]

theorem extend_limit (A : ℕ → Mat) (n : ℕ) (x : D0Continuum) (W : Mat) :
    Tendsto (fun m => observed (extend A n x W) m x) atTop (𝓝 (observed A n x + W)) := by
  apply (tendsto_add_atTop_iff_nat n).mp
  have h := ((dyadic_zero.const_sub 1).smul (tendsto_const_nhds (x := W))).const_add
    (observed A n x)
  rw [sub_zero, one_smul] at h
  apply h.congr'
  exact Eventually.of_forall fun k => by
    simp only [Nat.add_comm k n, extend_late, matches_self, amount_allA]

/-- Splice raw tables, not just their paired values. -/
def continueTable (R : Report) (n : ℕ) (B : ℕ → Mat) : Report :=
  fun k => if k ≤ n then R k else record (encode (deviation B)) k

theorem Fits.possible (h : Checks R) (hw : Fits R n W) (x : D0Continuum) :
    Possible R n x W := by
  obtain ⟨hp, ht⟩ := (checks_iff R).mp h
  obtain ⟨A, ⟨ha, he⟩, _⟩ := (representation_iff _).mp hp
  change shown R = observed A at he
  let B := extend A n x W
  let Q := continueTable R n B
  have hearly (k : ℕ) (hk : k ≤ n) : Q k = R k := if_pos hk
  have hb (i : ℕ) : (B i).IsSymm := by
    unfold B extend
    split
    · exact ha i
    · exact (hw.1.smul _).smul _
  have hq : shown Q = observed B := by
    funext k
    by_cases e : k ≤ n
    · rw [shown_congr (hearly k e), he]
      exact (extend_early A x W e).symm
    · have hl : Q k = record (encode (deviation B)) k := if_neg e
      rw [shown_congr hl, shown, decode_record, encode_observed hb]
  refine ⟨Q, hearly, (checks_iff Q).mpr ?_, ?_⟩
  · change Preserves (shown Q) ∧ ∀ m y, Pass (shown Q m y)
    rw [hq]
    refine ⟨observed_preserves B, ?_⟩
    intro m y
    rcases le_total m n with hmn | hnm
    · rw [← hq, shown_congr (hearly m hmn)]
      exact ht m y
    · obtain ⟨k, rfl⟩ := Nat.exists_eq_add_of_le hnm
      rw [show B = extend A n x W from rfl, extend_late, ← he]
      exact hw.strict h y (amount_small _ _)
  · rw [hq, he]
    exact extend_limit A n x W

/-- This is an exact region in the space of matrices. The criterion uses
the measured old words only and is independent of the chosen thread. -/
theorem possible_iff (h : Checks R) (n : ℕ) (x : D0Continuum) (W : Mat) :
    Possible R n x W ↔ Fits R n W := ⟨Possible.fits, fun hw => hw.possible h x⟩

theorem Fits.neg (h : Fits R n W) : Fits R n (-W) := by
  refine ⟨h.1.neg, fun y b => ?_⟩
  have he : sign (!b) = -sign b := by cases b <;> simp [sign]
  simpa only [he, neg_smul, smul_neg] using h.2 y (!b)

/-- A finite-dimensional robust prediction test. It applies to any proposed
number, even one using the full history and all the old tables. -/
theorem prediction_iff (h : Checks R) (n : ℕ) (x : D0Continuum) (a b : Fin 4) (y ε : ℝ) :
    (∀ W, Possible R n x W → |y - (shown R n x + W) a b| ≤ ε) ↔
    ∀ W, Fits R n W → |y - shown R n x a b| + |W a b| ≤ ε := by
  constructor
  · intro hp W hw
    have h1 := abs_le.mp (hp W (hw.possible h x))
    have h2 := abs_le.mp (hp (-W) (hw.neg.possible h x))
    rw [add_apply] at h1
    rw [add_apply, neg_apply] at h2
    rw [← le_sub_iff_add_le, abs_le]
    rcases le_total 0 (W a b) with he | he
    · rw [abs_of_nonneg he]
      constructor <;> linarith
    · rw [abs_of_nonpos he]
      constructor <;> linarith
  · intro ht W hw
    rw [add_apply, ← sub_sub]
    exact (abs_sub _ _).trans (ht W hw.fits)

end D0.Condensed.IncrementMetric.Archive
