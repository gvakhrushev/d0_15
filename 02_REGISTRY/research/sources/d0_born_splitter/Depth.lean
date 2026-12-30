import Conjugates

/-! Depth counts actual applications of the common mixer.
All other available letters are signed permutations within an arm. -/
set_option autoImplicit false
noncomputable section
open D0.Foundation.VerifiabilityNecessity Finset
namespace D0Audit.Splitter.Board.Cost
variable {t p K : ℝ} {z : Scene} {b : Bool} {a c : Spin}

structure Good (t p K : ℝ) (b : Bool) (a : Spin) : Prop where
  r : Band t p K b a.1.re
  i : Band t p K b a.1.im
  s : Band t p K b a.2.re
  j : Band t p K b a.2.im

theorem Good.localI (h : Good t p K b a) (k : Addr) : Good t p K b (useI k a) := by
  unfold useI
  split
  · rw [spinX]
    constructor <;> simp
    · exact h.i.neg
    · exact h.r
    · exact h.j
    exact h.s.neg
  exact h

theorem Good.commonJ (h : Good t p K b a) : Good t p K b (fromBook 4 a) := by
  rw [spinY]
  constructor <;> simp
  · exact h.s.neg
  · exact h.j.neg
  · exact h.r
  exact h.i

theorem Good.turn (hp : 0 < p) (root : p+p^2=1) (sqT : t^2=p)
    (h : Good t p K b a) (k : Good t p K (!b) c) :
    Good t p (rate p*K) (!b) (t*a.1-p*c.1,t*a.2-p*c.2) ∧
    Good t p (rate p*K) b (p*a.1+t*c.1,p*a.2+t*c.2) := by
  have u := Band.mix hp root sqT h.r k.r
  have v := Band.mix hp root sqT h.i k.i
  have w := Band.mix hp root sqT h.s k.s
  have y := Band.mix hp root sqT h.j k.j
  constructor <;> constructor <;> simp <;>
    first | exact u.1 | exact u.2 | exact v.1 | exact v.2 | exact w.1 |
      exact w.2 | exact y.1 | exact y.2

def Fits (t p K : ℝ) (z : Scene) :=
  ∃ b : Bool, ∀ i : Addr, Good t p K (if high i then !b else b) (z i)

theorem Fits.start (t p : ℝ) : Fits t p 1 (slice Board.start) := by
  have e0 : Even p 1 0 := ⟨0,⟨0,0,by simp,by simp⟩,by simp⟩
  have e1 : Even p 1 1 := ⟨1,⟨1,0,by simp,by simp⟩,by simp⟩
  have o0 : Odd t p 1 0 := ⟨0,0,by simp,⟨0,0,by simp,by simp⟩,by simp⟩
  refine ⟨false,?_⟩
  intro i
  fin_cases i <;> constructor <;> simp +decide [slice,Board.start,Band,e0,e1,o0]

theorem Fits.mixed (h : Fits t p K z) (hp : 0 < p) (root : p+p^2=1) (sqT : t^2=p) :
    Fits t p (rate p*K) (tick t p .mixArms z) := by
  obtain ⟨b,h⟩ := h
  have a := Good.turn (b := b) hp root sqT (h 0) (h 2)
  have c := Good.turn (b := b) hp root sqT (h 1) (h 3)
  refine ⟨!b,?_⟩
  intro i
  fin_cases i <;> simp +decide [tick,parallel]
  · exact a.1
  · exact c.1
  · exact a.2
  exact c.2

theorem Fits.other (h : Fits t p K z) (u : Letter) (ne : u ≠ .mixArms) :
    Fits t p K (tick t p u z) := by
  obtain ⟨b,h⟩ := h
  refine ⟨b,fun i => ?_⟩
  have X := (h i).localI i
  have Y := (h i).commonJ
  cases u with
  | mixArms => exact (ne rfl).elim
  | localI => exact X
  | commonJ => exact Y
  | first => cases e : bit i <;> simp only [tick,e,Bool.false_eq_true,if_true,if_false] <;> assumption
  | second => cases e : bit i <;> simp only [tick,e,Bool.false_eq_true,if_true,if_false] <;> assumption
  | record =>
    have e : high (Equiv.swap 2 3 i) = high i := by fin_cases i <;> rfl
    have k := h (Equiv.swap 2 3 i)
    rw [e] at k
    exact k

theorem Fits.word (h : Fits t p K z) (hp : 0 < p) (root : p+p^2=1) (sqT : t^2=p)
    (w : List Letter) :
    Fits t p (rate p ^ w.count .mixArms * K) (play t p w z) := by
  induction w generalizing z K with
  | nil => simpa [play]
  | cons a w ih =>
    rw [play,List.count_cons]
    by_cases e : a = .mixArms
    · subst a
      simp only [beq_self_eq_true,if_true,pow_succ,mul_assoc]
      exact ih (h.mixed hp root sqT)
    simp [e]
    exact ih (h.other a e)

theorem rate_one (hp : 0 < p) : 1 < rate p := by
  unfold rate
  linarith [Real.sqrt_nonneg (1+p)]

def lower (p : ℝ) (m : ℕ) := 1 / ((rate p)^m)^2

theorem floor_pos (hp : 0 < p) (m : ℕ) : 0 < lower p m := by
  have hr : 0 < rate p := lt_trans zero_lt_one (rate_one hp)
  unfold lower
  positivity

theorem intensity (ht : 0 < t) (hp : 0 < p) (root : p+p^2=1) (sqT : t^2=p)
    {v : Vector} {w : List Letter} (made : play t p w (slice start) = slice v)
    {m : ℕ} (cap : w.count .mixArms ≤ m) : lower p m ≤ sq (v 0) := by
  have h := (Fits.start t p).word hp root sqT w
  rw [made,mul_one] at h
  obtain ⟨b,h⟩ := h
  have r := (h 0).r
  have i := (h 0).i
  have nz : v 0 ≠ 0 := by
    intro e
    have live := Parity.never_dark root sqT made
    rw [e,sq_zero] at live
    exact lt_irrefl _ live
  have bound : 1 ≤ ‖v 0‖ * rate p ^ w.count .mixArms := by
    have hr : 0 < rate p := lt_trans zero_lt_one (rate_one hp)
    by_cases off : (v 0).re = 0
    · have on : (v 0).im ≠ 0 := fun eq => nz (Complex.ext off eq)
      exact (i.low ht hp root sqT on).trans
        (mul_le_mul_of_nonneg_right (Complex.abs_im_le_norm _) (by positivity))
    exact (r.low ht hp root sqT off).trans
      (mul_le_mul_of_nonneg_right (Complex.abs_re_le_norm _) (by positivity))
  have hr := rate_one hp
  have base : 0 < rate p := lt_trans zero_lt_one hr
  have high := bound.trans (mul_le_mul_of_nonneg_left
    (pow_le_pow_right₀ hr.le cap) (norm_nonneg _))
  unfold lower sq
  rw [div_le_iff₀ (by positivity), ← mul_pow]
  simpa using pow_le_pow_left₀ zero_le_one high 2

variable {H Ω : Type} {D : Device Addr H} {h g s : H} {m : ℕ}

/-- Count mixers, even for words which temporarily leave the readout slice. -/
def Budget (D : Device Addr H) (t p : ℝ) (m : ℕ) (h : H) :=
  ∃ w : List Letter, w.count .mixArms ≤ m ∧ play t p w (slice start) = slice (D.amp h)

theorem floor (ht : 0 < t) (hp : 0 < p) (root : p+p^2=1) (sqT : t^2=p)
    (left : Budget D t p m h) (right : Budget D t p m g) :
    lower p m ≤ commonMass D h g := by
  obtain ⟨u,le,src⟩ := left
  obtain ⟨v,lg,dst⟩ := right
  have a := intensity ht hp root sqT src le
  have b := intensity ht hp root sqT dst lg
  exact (le_min a b).trans (single_le_sum (f := fun i => min (sq (D.amp h i)) (sq (D.amp g i)))
    (fun i _ => le_min (sq_nonnegative _) (sq_nonnegative _)) (mem_univ 0))

open MeasureTheory
variable [MeasurableSpace Ω] {μ : Measure Ω} [IsProbabilityMeasure μ]

/-- The price applies even before the gain is identified. No ordering
at the mixed preparation or certain outcome at the start is required. -/
theorem error_floor (A : Bench D t p) (R : D.Protocol μ)
    (initial : D.amp s = start) (firstRead : R.Finishes s)
    (secondRead : R.Finishes (A.mixed s)) (silent : ¬ A.Channel)
    (left : Budget D t p m h) (right : Budget D t p m g) (f : Test) (r : H) :
    lower p m ≤ error D f r h false + error D f r g true := by
  have quiet : A.Quiet := by by_contra bad; exact silent (A.channel_iff.mpr bad)
  let B : BoardControl D t p := ⟨A,quiet⟩
  have u := R.reads firstRead (B.regular initial).1
  have v := R.reads secondRead (B.regular initial).2
  exact (floor A.ht A.hp A.root A.square left right).trans
    ((B.no_better initial u v h g).trans (overlap D f r h g))

end D0Audit.Splitter.Board.Cost
