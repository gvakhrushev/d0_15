import CalendarPath
import CalendarLaw

/-!
One old tape, one table, one answer. Charge at most two physical ticks
per tape tick against the two current expenditures together. Allow one
unpaired tick on the *cumulative* bill. There is no test for either
separate deadline and no order assumed between the two expenditures.
-/
noncomputable section
namespace D0.Origin.Pool
open D0.ScenePrice D0.Stationary D0.Far D0.Bias D0.Origin.Competition
open D0.Foundation.VerifiabilityNecessity D0.Foundation.EndogenousActionQuantum
open MeasureTheory Filter

variable {Ω : Type} {D E : ProspectiveDynamics} {x : Run D Ω} {y : Run E Ω}
  {p r k : ℝ} {N K w d : ℕ} {C : ℕ → Prop} {W F : ℕ → ℕ} {P : VerificationProtocol}
  {z : Zone}

def share (x : Run D Ω) (y : Run E Ω) (K : ℕ) (v : Ω) (i : ℕ) :=
  (Batch.nominal x K v i + Batch.nominal y K v i - 1)/2

theorem credit (h : Scale p r k) (hx : x.Replay) (hy : y.Replay)
    (hd : 0 < d) (fit : Calendar.fitsAt N w d) (v : Ω) {S : Ω → ℕ → ℝ}
    (line : ∀ j, Calendar.room x N w v j + Calendar.room y N w v j ≤ 2*S v j+1) (i : ℕ) :
    share x y (Calendar.width d) v i ≤
      Calendar.timed N (Calendar.width d) S v i +
        (Batch.saved (Calendar.keep N (Calendar.width d)) (i+1):ℝ) := by
  have l := Calendar.earlier h hx hd fit v i
  have r := Calendar.earlier h hy hd fit v i
  unfold share
  unfold Calendar.timed at l r ⊢
  linarith [line (Calendar.frame N (Calendar.width d) i)]

theorem lower (h : Scale p r k) (hx : x.Replay) (hy : y.Replay)
    (pos : 0 < K) (v : Ω) (i : ℕ) :
    x.priceAt v 0 (K*(i+1)) + y.priceAt v 0 (K*(i+1)) + 16/55 <
      2*share x y K v i := by
  have left := (Work.quoted_margin h hx (K*(i+1)) pos v).trans_le
    (add_le_add_left (x.covers v (K*(i+1)) K) _)
  have right := (Work.quoted_margin h hy (K*(i+1)) pos v).trans_le
    (add_le_add_left (y.covers v (K*(i+1)) K) _)
  unfold share Batch.nominal
  rw [show K*(i+2)=K*(i+1)+K by ring,x.chain,y.chain,zero_add]
  linarith [(strict_gap h Zone.a _ pos).1]

/-- The same finite stop bounds the realised sum. The posted price
is still for just one issued predicate at each packet. -/
theorem stop (h : Scale p r k) (V : VerificationContract P)
    (hx : x.Replay) (hy : y.Replay) (hd : 0 < d) (fit : Calendar.fitsAt N w d)
    {a : Stream d Ω} {t : Dictionary d d} (full : OneReader.fits_all d z d t)
    {q : Blind.Port (a.send d)} {v : Ω} {S : Ω → ℕ → ℝ}
    (valid : Calendar.clean q t S N P v)
    (line : ∀ j, Calendar.room x N w v j + Calendar.room y N w v j ≤ 2*S v j+1) :
    ∃ n > 0, x.priceAt v 0 (Calendar.width d*n) + y.priceAt v 0 (Calendar.width d*n) + 16/55 <
      2 * ∑ j ∈ Finset.range n, OneReader.posted a z d ((a.send d).turn v j) := by
  have ok (s) : Knows (t s) := fun u => ⟨_,(full s).2.1 u⟩
  obtain ⟨n,miss⟩ := Calendar.direct V ok valid (credit h hx hy hd fit v line)
  by_contra! all
  apply miss
  apply OneReader.load full
  intro i
  linarith [lower h hx hy (Calendar.width_pos hd) v i,all (i+1) (Nat.succ_pos _)]

variable [MeasurableSpace Ω] {μ : Measure Ω} {H : HistoryBook μ z} {T U : Ω → Ω}

def audit (x : Run D Ω) (y : Run E Ω) (H : HistoryBook μ z)
    (P : VerificationProtocol) (N w d : ℕ) :=
  let a := (H.frame d).send d
  ∃ t, OneReader.fits_all d z d t ∧ ∃ (q : Blind.Port a) (S : Ω → ℕ → ℝ),
    (∀ᵐ v ∂μ, Calendar.clean q t S N P v) ∧
    ∀ᵐ v ∂μ, ∀ j, Calendar.room x N w v j + Calendar.room y N w v j ≤ 2*S v j+1

def series (x : Run D Ω) (y : Run E Ω) (H : HistoryBook μ z) (P : VerificationProtocol)
    (C : ℕ → Prop) (W F : ℕ → ℕ) :=
  ∀ N, C N →
    let d := Calendar.level N (W N) F
    0 < d → audit x y H P N (W N+F d) d

theorem stops (h : Scale p r k) (V : VerificationContract P)
    (hx : x.Replay) (hy : y.Replay) (hd : 0 < d) (fit : Calendar.fitsAt N w d)
    (pass : audit x y H P N w d) :
    ∀ᵐ v ∂μ, ∃ n > 0, x.priceAt v 0 (Calendar.width d*n) +
      y.priceAt v 0 (Calendar.width d*n) + 16/55 <
      2 * ∑ j ∈ Finset.range n, OneReader.posted (H.frame d) z d
        (((H.frame d).send d).turn v j) := by
  obtain ⟨t,full,q,S,valid,line⟩ := pass
  filter_upwards [valid,line] with v good room
  exact stop h V hx hy hd fit full good room

theorem common (one : Instrument x H T) (two : Instrument y H U) : T = U := by
  simpa using (one.time 1).symm.trans (two.time 1)

theorem duplicate (live : Calendar.series x H P C W F) : series x x H P C W F := by
  intro N ok d pos
  obtain ⟨t,full,q,S,valid,line⟩ := live N ok pos
  refine ⟨t,full,q,S,valid,?_⟩
  filter_upwards [line] with v yes
  intro j
  linarith [yes j]

#print axioms D0.Origin.Pool.credit
#print axioms D0.Origin.Pool.lower
#print axioms D0.Origin.Pool.stop
#print axioms D0.Origin.Pool.stops
#print axioms D0.Origin.Pool.common
#print axioms D0.Origin.Pool.duplicate
end D0.Origin.Pool
