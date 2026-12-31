import CalendarAudit

/-!
Non-vacuity. The checking algorithm and the flat input grammar need
no new choice when N changes. For the slow pair use the same exact
real deadlines with the entire declared processing fee subtracted.
-/
noncomputable section
namespace D0.Origin.Calendar
open D0.ScenePrice D0.Stationary D0.Far D0.Bias D0.Origin.Competition
open D0.Foundation.VerifiabilityNecessity D0.Foundation.EndogenousActionQuantum
open MeasureTheory Filter

variable {Ω R : Type} {D E : ProspectiveDynamics} {x : Run D Ω} {y : Run E Ω}
  {p r k : ℝ} {N K w d : ℕ} {C : ℕ → Prop} {W F : ℕ → ℕ}

def upper (x : Run D Ω) (N w : ℕ) (k B : ℝ) :=
  ∀ y j, room x N w y j ≤ k*N*(j+1:ℕ)+B+((j+1:ℕ):ℝ)/2

theorem enough (high : ∀ y n, x.priceAt y 0 n ≤ k*n+2)
    (N w : ℕ) : upper x N w k (k*N+4) := by
  intro y j
  have base := high y (N*(j+2))
  have fee := mul_nonneg (Nat.cast_nonneg (α:=ℝ) w) (Nat.cast_nonneg (α:=ℝ) (j+1))
  unfold room
  push_cast at base fee ⊢
  linarith [Nat.cast_nonneg (α:=ℝ) j,Nat.cast_nonneg (α:=ℝ) (price Zone.a N)]

theorem adjusted_for (h : Scale p r k) {B : ℝ} {S : Ω → ℕ → ℝ}
    (ok : ∀ y j, S y j ≤ k*N*(j+1:ℕ)+B+((j+1:ℕ):ℝ)/2)
    (start : 0 < K) (fit : K ≤ N) (y : Ω) (i : ℕ) :
    Batch.added (keep N K) (timed N K S) y i ≤
      k*K*(i+1:ℕ) + ((B+k*N)+(i+1:ℕ)) := by
  let j := frame N K i+1
  have times := dates i start fit
  have a : (N:ℝ)*j ≤ K*(i+1:ℕ)+(N:ℝ) := by exact_mod_cast times.2.1
  have tags : (Batch.saved (keep N K) (i+1):ℝ)+2*(j:ℝ) = 2*(i+1:ℕ) := by
    exact_mod_cast signs start fit i
  have b := Nat.cast_nonneg (α:=ℝ) j
  have size := mul_le_mul_of_nonneg_left a (D0.Bias.strict h).le
  have base : S y (frame N K i) ≤ k*N*j+B+(j:ℝ)/2 := ok y _
  unfold Batch.added timed
  linarith

theorem adjusted (h : Scale p r k) {B : ℝ} (ok : upper x N w k B)
    (start : 0 < K) (fit : K ≤ N) (y : Ω) (i : ℕ) :
    Batch.added (keep N K) (timed N K (room x N w)) y i ≤
      k*K*(i+1:ℕ) + ((B+k*N)+(i+1:ℕ)) :=
  adjusted_for h (S:=room x N w) ok start fit y i

theorem pulse {B u : ℕ} (a : Pulse.Plan B Ω) (h : Scale p r k)
    (pos : 0 < N) (period : 3*(N:ℝ) ≤ B*(1/2+(w:ℝ))) (fee : u ≤ 3) :
    upper (Pulse.line a h u) N w k (k*N+4+(w:ℝ)) := by
  intro y j
  have need : 3*(N:ℝ) ≤ B*(1+((w:ℝ)-1/2)) := by linarith
  have hi := Debit.funded a h need fee y j
  have lo : (5:ℝ) ≤ price Zone.a N := by exact_mod_cast five Zone.a pos
  unfold Debit.net at hi
  unfold room
  linarith

variable [MeasurableSpace Ω] [MeasurableSpace R] {μ : Measure Ω} {ν : Measure R}
  {draw : R → List Bool} {P : VerificationProtocol} {Y Z : Ω → Ω}
  {z : Zone} {H : HistoryBook μ z}
variable [IsProbabilityMeasure μ]

theorem monitor (h : Scale p r k) (V : VerificationContract P)
    (thin : Supports H r) {B : ℝ} (cap : upper x N w k B)
    (hd : 0 < d) (fit : width d ≤ N) (t : Dictionary d d)
    (known : ∀ s, Knows (t s)) :
    let a := (H.frame d).send d
    let slots := timed N (width d) (room x N w)
    ∀ᵐ y ∂μ, clean (Batch.count a (keep N (width d)) t slots) t (room x N w) N P y := by
  intro a slots
  have missed := Blind.slack h a (route _ d) (thin d d hd hd) t known _
    (adjusted h cap (width_pos hd) fit)
  exact missed.mono fun y hit => sufficient V known ((receipt known y).mpr hit)

theorem admissible (h : Scale p r k) (V : VerificationContract P)
    (thin : Supports H r) {B : ℝ} (cap : upper x N w k B)
    (hd : 0 < d) (fit : width d ≤ N) :
    audit x H P N w d := by
  obtain ⟨t,full⟩ := OneReader.table h hd hd z
  have known (s) : Knows (t s) := fun v => ⟨_,(full s).2.1 v⟩
  exact ⟨t,full,_,room x N w,monitor h V thin cap hd fit t known,
    ae_of_all _ fun _ _ => le_rfl⟩

theorem example_tests (h : Scale p r k) (V : VerificationContract P) (thin : Supports H r)
    (high : ∀ y n, x.priceAt y 0 n ≤ k*n+2) : series x H P C W F := by
  intro N _ d hd
  exact admissible h V thin (enough high N _) hd (afford (chosen N (W N) F hd) hd).1

#print axioms D0.Origin.Calendar.enough
#print axioms D0.Origin.Calendar.adjusted_for
#print axioms D0.Origin.Calendar.adjusted
#print axioms D0.Origin.Calendar.pulse
#print axioms D0.Origin.Calendar.monitor
#print axioms D0.Origin.Calendar.admissible
#print axioms D0.Origin.Calendar.example_tests
end D0.Origin.Calendar
