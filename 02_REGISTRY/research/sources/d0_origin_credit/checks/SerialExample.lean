import SerialTail

/-!
Run the actual one-bill paths through both readers, charging one period
of maintenance, one header and every single handling step. The same
examples work even if all known reader pairs must be checked.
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

variable {B c : ℕ} (plan : Pulse.Plan B Ω)

theorem surcharge (period : 6*N ≤ B*(1+w)) (cost : c ≤ 6) (v : Ω) (j : ℕ) :
    ((c*Pulse.hits plan v (N*j):ℕ):ℝ) ≤ 6+(1+(w:ℝ))*j := by
  have more : 6*(N:ℝ) ≤ B*(1+(w:ℝ)) := by exact_mod_cast period
  have hi := Debit.sum plan (N:=N) (w:=((w:ℝ)-1)/2) (by linarith) (le_refl 3) v j
  have le : ((c*Pulse.hits plan v (N*j):ℕ):ℝ) ≤ ((6*Pulse.hits plan v (N*j):ℕ):ℝ) := by
    exact_mod_cast Nat.mul_le_mul_right _ cost
  push_cast at hi le ⊢
  linarith

theorem cap (h : Scale p r k) (charge : ∀ v j,
    ((c*Pulse.hits plan v (N*j):ℕ):ℝ) ≤ 6+(1+(w:ℝ))*j) (v : Ω) (j : ℕ) :
    free (SingleBill.run plan h c) N w v j / 2 ≤
      k*N*(j+1:ℕ)+(k*N+4+(w:ℝ))+((j+1:ℕ):ℝ)/2 := by
  have pos := D0.Bias.strict h
  have base := Nat.floor_le (show 0 ≤ plan.phase v + 2*k*((N*(j+2):ℕ):ℝ) by
    have := plan.nonneg v; positivity)
  have extra := charge v (j+2)
  rw [free,SingleBill.spent,Pulse.total,Nat.cast_add]
  push_cast at base extra ⊢
  linarith [plan.small v,Nat.cast_nonneg (α:=ℝ) (D0.Shared.joint .a N),Nat.cast_nonneg (α:=ℝ) w]

theorem physical (h : Scale p r k) (hd : 0 < d) (fit : Calendar.fitsAt N w d)
    (charge : ∀ v j, ((c*Pulse.hits plan v (N*j):ℕ):ℝ) ≤ 6+(1+(w:ℝ))*j)
    (v : Ω) (i : ℕ) :
    available work (SingleBill.run plan h c) N w d v i / 2 ≤
      k*(d*steps d:ℕ)*(i+1:ℕ) + ((k*N+4+(w:ℝ)+k*N)+(i+1:ℕ)) := by
  let K := Calendar.width d
  let j := Calendar.frame N K i+1
  have start := Calendar.width_pos hd
  have enough := (Calendar.afford fit hd).1
  have tail : (N:ℝ)*j ≤ K*(i+1:ℕ)+(N:ℝ) := by exact_mod_cast (Calendar.dates i start enough).2.1
  have time := mul_le_mul_of_nonneg_left tail (D0.Bias.strict h).le
  have tags : (Batch.saved (Calendar.keep N K) (i+1):ℝ)+2*(j:ℝ) = 2*(i+1:ℕ) := by
    exact_mod_cast Calendar.signs start enough i
  have cost := cap plan h charge v (Calendar.frame N K i)
  have zero := Nat.cast_nonneg (α:=ℝ) j
  unfold available
  change _ ≤ k*K*(i+1:ℕ) + _
  unfold j at *
  linarith [Nat.cast_nonneg (α:=ℝ) (work.total N d v (i+1))]

variable [MeasurableSpace Ω] {μ : Measure Ω} [IsProbabilityMeasure μ]
  {H : HistoryBook μ z} {T : Ω → Ω}

theorem all_readers (h : Scale p r k) (V : VerificationContract P) (thin : Supports H r)
    (hd : 0 < d) (fit : Calendar.fitsAt N w d)
    (charge : ∀ v j, ((c*Pulse.hits plan v (N*j):ℕ):ℝ) ≤ 6+(1+(w:ℝ))*j)
    (left : ∀ s, Knows (t s)) (right : ∀ s, Knows (u s)) :
    let a := (H.frame d).send d
    let x := SingleBill.run plan h c
    ∀ᵐ v ∂μ, clean work (meter work a x N w t u) x N w t u P v := by
  have pos : 0 < N := lt_of_lt_of_le (Calendar.width_pos hd) (Calendar.afford fit hd).1
  exact (rare h (route (H.frame d) d) (thin d d hd hd) left right
    (physical (work:=work) plan h hd fit charge)).mono fun _ => sufficient V pos

theorem passes (h : Scale p r k) (V : VerificationContract P) (thin : Supports H r)
    (hd : 0 < d) (fit : Calendar.fitsAt N w d)
    (charge : ∀ v j, ((c*Pulse.hits plan v (N*j):ℕ):ℝ) ≤ 6+(1+(w:ℝ))*j) :
    audit work (SingleBill.run plan h c) H P N w d := by
  obtain ⟨t,full⟩ := OneReader.table h hd hd z
  have ok (s) : Knows (t s) := fun b => ⟨_,(full s).2.1 b⟩
  exact ⟨t,t,full,full,_,all_readers plan h V thin hd fit charge ok ok⟩

theorem normal (h : Scale p r k) (V : VerificationContract P) (thin : Supports H r) :
    series work (SingleBill.run plan h 0) H P C W F := by
  intro n _ _ pos
  apply passes plan h V thin pos (Calendar.chosen _ _ _ pos)
  intro v j
  rw [zero_mul,Nat.cast_zero]
  positivity

theorem slow (h : Scale p r k) (V : VerificationContract P) (thin : Supports H r)
    (period : ∀ n, 2 ≤ n → C n → 6*n ≤ B*(1+W n)) (cost : c ≤ 6) :
    series work (SingleBill.run plan h c) H P C W F := by
  intro n ok _ pos
  have fit := Calendar.chosen n (W n) F pos
  apply passes plan h V thin pos fit
  apply surcharge plan _ cost
  exact (period n (Calendar.afford fit pos).2.2 ok).trans (Nat.mul_le_mul_left _ (by omega))

#print axioms D0.Origin.Serial.surcharge
#print axioms D0.Origin.Serial.cap
#print axioms D0.Origin.Serial.physical
#print axioms D0.Origin.Serial.all_readers
#print axioms D0.Origin.Serial.passes
#print axioms D0.Origin.Serial.normal
#print axioms D0.Origin.Serial.slow
end D0.Origin.Serial
