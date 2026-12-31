import SerialMeter

/-!
Transfer to the one-bill conclusion. No choice of equal dictionaries,
per-side clock, speed or reserved share is an assumption in this test.
-/
noncomputable section
namespace D0.Origin.Serial
open D0.ScenePrice D0.Bias D0.Stationary D0.Far D0.JointTest D0.Origin.Competition
open D0.Foundation.VerifiabilityNecessity D0.Foundation.EndogenousActionQuantum
open MeasureTheory Filter
open scoped Classical

variable {Ω : Type} {D : ProspectiveDynamics} {x : Run D Ω}
  {p r k : ℝ} {N w d j : ℕ} {C : ℕ → Prop} {W F : ℕ → ℕ} {P : VerificationProtocol}
  {z : Zone} {a : Shipping d d Ω} {t u : Dictionary d d}
variable {work : Expenses Ω}


theorem fee (full : OneReader.fits_all d z d t) (A : Stream d Ω) (v : Ω) (i : ℕ) :
    (notice (A.send d) t v i:ℝ) ≤ OneReader.posted A z d ((A.send d).turn v i) := by
  let a := A.send d
  obtain ⟨bits,hi,read⟩ := OneReader.tag full (a.issue (a.turn v i))
  have knows (s) : Knows (t s) := fun b => ⟨_,(full s).2.1 b⟩
  unfold notice
  rw [Blind.actual (knows _)]
  exact Nat.cast_le.mpr ((least_paid (knows _) read).trans hi)

theorem transfer (h : Scale p r k) (old : SingleBill.retest x)
    (hd : 0 < d) (fit : Calendar.fitsAt N w d) (v : Ω) (i : ℕ) :
    x.priceAt v 0 (Calendar.width d*(i+1)) + 16/55 < available work x N w d v i + (work.total N d v (i+1):ℝ) := by
  let K := Calendar.width d
  let j := Calendar.frame N K i
  have before := SingleBill.transfer h old hd fit v i
  have mark : (Batch.saved (Calendar.keep N K) (i+1):ℝ) + 2*(j+1:ℕ) = 2*(i+1:ℕ) := by
    exact_mod_cast Calendar.signs (Calendar.width_pos hd) (Calendar.afford fit hd).1 i
  have cash := difference (w:=w) (N:=N) x v j
  dsimp only at before
  unfold available
  unfold j K at *
  linarith [Nat.cast_nonneg (α:=ℝ) (Calendar.frame N (Calendar.width d) i),
    mul_nonneg (Nat.cast_nonneg (α:=ℝ) w)
      (Nat.cast_nonneg (α:=ℝ) (Calendar.frame N (Calendar.width d) i+1))]

theorem stop (h : Scale p r k) (V : VerificationContract P) (old : SingleBill.retest x)
    (hd : 0 < d) (fit : Calendar.fitsAt N w d) (A : Stream d Ω)
    (left : OneReader.fits_all d z d t) (right : OneReader.fits_all d z d u)
    {q : Observer (A.send d)} {v : Ω} (yes : clean work q x N w t u P v) :
    ∃ n > 0, x.priceAt v 0 (Calendar.width d*n) + 16/55 <
      2 * ∑ j ∈ Finset.range n, OneReader.posted A z d ((A.send d).turn v j) + (work.limit:ℝ)*n := by
  have pos : 0 < N := lt_of_lt_of_le (Calendar.width_pos hd) (Calendar.afford fit hd).1
  obtain ⟨i,miss⟩ := necessary V pos (fun s b => ⟨_,(left s).2.1 b⟩)
    (fun s b => ⟨_,(right s).2.1 b⟩) yes
  have paid := transfer (work:=work) h old hd fit v i
  have hi : (work.total N d v (i+1):ℝ) ≤ (work.limit:ℝ)*(i+1:ℕ) := by
    exact_mod_cast work.bounded N d v (i+1)
  refine ⟨i+1,Nat.succ_pos _,paid.trans_le (add_le_add (miss.le.trans ?_) hi)⟩
  rw [sumAt,Nat.cast_sum,Finset.mul_sum]
  refine Finset.sum_le_sum fun j _ => ?_
  rw [Nat.cast_add]
  linarith [fee left A v j,fee right A v j]

variable [MeasurableSpace Ω] {μ : Measure Ω} {H : HistoryBook μ z} {T : Ω → Ω}

def audit (work : Expenses Ω) (x : Run D Ω) (H : HistoryBook μ z) (P : VerificationProtocol) (N w d : ℕ) :=
  ∃ t u, OneReader.fits_all d z d t ∧ OneReader.fits_all d z d u ∧
    ∃ q : Observer ((H.frame d).send d), ∀ᵐ v ∂μ, clean work q x N w t u P v

def series (work : Expenses Ω) (x : Run D Ω) (H : HistoryBook μ z) (P : VerificationProtocol)
    (C : ℕ → Prop) (W F : ℕ → ℕ) :=
  ∀ N, C N →
    let d := Calendar.level N (W N) F
    0 < d → audit work x H P N (W N+F d) d

theorem losses (h : Scale p r k) (V : VerificationContract P) (old : SingleBill.retest x)
    (small : Calendar.scales C W) (live : series work x H P C W F) :
    SingleBill.manyLosses x H work.limit := by
  intro m
  obtain ⟨N,_,ok,big⟩ := Calendar.expands small F m
  have hd := Nat.zero_lt_of_lt big
  obtain ⟨t,u,left,right,q,yes⟩ := live _ ok hd
  refine ⟨_,big,?_⟩
  exact yes.mono fun _ => stop h V old hd (Calendar.chosen _ _ _ hd) _ left right

theorem cofinal (h : Scale p r k) (V : VerificationContract P) (old : SingleBill.retest x)
    (small : Calendar.scales C W) (live : series work x H P C W F) :
    ∀ᵐ v ∂μ, ∀ M : ℕ, ∀ ε : ℝ, 0 < ε → ∃ n > M, ∀ b, makes x v 0 n b →
      x.priceAt v 0 n < b + ε*n :=
  SingleBill.cofinal_of_losses h old (losses h V old small live)

variable [IsProbabilityMeasure μ]

theorem continuation (h : Scale p r k) (V : VerificationContract P) (one : Instrument x H T)
    (old : SingleBill.retest x) (small : Calendar.scales C W) (live : series work x H P C W F)
    (active : 0 < μ.real ((H.frame 0).atZone z)) :
    Calendar.conclusion x H T (2*k) ∧
    (∀ᵐ v ∂μ, v ∈ (H.frame 0).atZone z → SingleBill.history one p r k v) ∧
    (∃ v, v ∈ (H.frame 0).atZone z ∧ SingleBill.history one p r k v) :=
  SingleBill.continuation_of_losses h one old (losses h V old small live) active

#print axioms D0.Origin.Serial.fee
#print axioms D0.Origin.Serial.transfer
#print axioms D0.Origin.Serial.stop
#print axioms D0.Origin.Serial.losses
#print axioms D0.Origin.Serial.cofinal
#print axioms D0.Origin.Serial.continuation
end D0.Origin.Serial
