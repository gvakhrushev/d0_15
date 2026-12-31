import SharedSlots

/-!
A real monitor on the aggregate bill. All lengths, the opening,
the per-period debit and the per-answer debit are included.
-/
noncomputable section
namespace D0.Origin.SingleBill
open D0.ScenePrice D0.Stationary D0.Far D0.Bias D0.Origin.Competition
open D0.Foundation.VerifiabilityNecessity D0.Foundation.EndogenousActionQuantum
open MeasureTheory Filter
open scoped Topology

variable {Ω : Type} {D : ProspectiveDynamics} {x : Run D Ω}
  {p r k : ℝ} {N K w d i n : ℕ} {C : ℕ → Prop} {W F : ℕ → ℕ} {P : VerificationProtocol}
  {z : Zone}
open D0.Meter D0.JointTest
variable {B u : ℕ} (a : Pulse.Plan B Ω)

theorem cap (h : Scale p r k) (charge : ∀ v j,
    ((u*Pulse.hits a v (N*j):ℕ):ℝ) ≤ 6+(1+2*(w:ℝ))*j)
    (v : Ω) (j : ℕ) :
    room (run a h u) N w v j / 2 ≤
      k*N*(j+1:ℕ)+(k*N+5+(w:ℝ))+((j+1:ℕ):ℝ)/2 := by
  have pos := D0.Bias.strict h
  have base := Nat.floor_le (show 0 ≤ a.phase v + 2*k*((N*(j+2):ℕ):ℝ) by
    have := a.nonneg v; positivity)
  have extra := charge v (j+2)
  rw [room,spent,Pulse.total,Nat.cast_add]
  push_cast at base extra ⊢
  linarith [a.small v,Nat.cast_nonneg (α:=ℝ) (D0.Shared.joint .a N)]

theorem surcharge (period : 6*N ≤ B*(1+2*w)) (cost : u ≤ 6) (v : Ω) (j : ℕ) :
    ((u*Pulse.hits a v (N*j):ℕ):ℝ) ≤ 6+(1+2*(w:ℝ))*j := by
  have more : 6*(N:ℝ) ≤ B*(1+2*(w:ℝ)) := by exact_mod_cast period
  have hi := Debit.sum a (N:=N) (w:=(w:ℝ)-1/2) (by linarith) (le_refl 3) v j
  have le : ((u*Pulse.hits a v (N*j):ℕ):ℝ) ≤ ((6*Pulse.hits a v (N*j):ℕ):ℝ) := by
    exact_mod_cast Nat.mul_le_mul_right _ cost
  push_cast at hi le ⊢
  linarith

variable [MeasurableSpace Ω] {μ : Measure Ω} {H : HistoryBook μ z} {T U : Ω → Ω}
variable [IsProbabilityMeasure μ]

theorem passes (h : Scale p r k) (V : VerificationContract P) (thin : Supports H r)
    (hd : 0 < d) (fit : Calendar.fitsAt N w d)
    (charge : ∀ v j, ((u*Pulse.hits a v (N*j):ℕ):ℝ) ≤ 6+(1+2*(w:ℝ))*j) :
    audit (run a h u) H P N w d := by
  let q := run a h u
  let S := fun v j => (slots q N w v j:ℝ)
  let R := H.frame d
  let K := Calendar.width d
  let L := Calendar.timed N K S
  have old := checked a h u
  have money (v j) : S v j ≤ k*N*(j+1:ℕ)+(k*N+5+(w:ℝ))+((j+1:ℕ):ℝ)/2 := by
    have lo := (growing h old hd fit v j).1
    have nn : 0 ≤ room q N w v j := le_trans (by positivity) lo
    exact (Nat.floor_le (show 0 ≤ room q N w v j / 2 by positivity)).trans (cap a h charge v j)
  obtain ⟨t,full⟩ := OneReader.table h hd hd z
  have ok (s) : Knows (t s) := fun z => ⟨_,(full s).2.1 z⟩
  have miss := Blind.slack h (R.send d) (route _ d) (thin d d hd hd) t ok _
    (Calendar.adjusted_for h money (Calendar.width_pos hd) (Calendar.afford fit hd).1)
  refine ⟨t,full,Batch.count (R.send d) (Calendar.keep N K) t L,S,?_,?_⟩
  · filter_upwards [miss] with v late
    exact Calendar.sufficient V ok ((Calendar.receipt ok v).mpr late)
  · refine ae_of_all _ (fun v j => ?_)
    obtain ⟨e,le,eq⟩ := pairs h old hd fit v j
    have unit : (e:ℝ) ≤ 1 := by exact_mod_cast le
    exact eq.trans_le (add_le_add_right unit _)

theorem normal (h : Scale p r k) (V : VerificationContract P) (thin : Supports H r) :
    series (run a h 0) H P C W F := by
  intro n _ d pos
  apply passes a h V thin pos (Calendar.chosen _ _ _ pos)
  intro v j
  rw [zero_mul,Nat.cast_zero]
  positivity

theorem slow (h : Scale p r k) (V : VerificationContract P) (thin : Supports H r)
    (period : ∀ n, 2 ≤ n → C n → 6*n ≤ B*(1+2*W n)) (cost : u ≤ 6) :
    series (run a h u) H P C W F := by
  intro n ok d pos
  have fit := Calendar.chosen n (W n) F pos
  have hi := (Calendar.afford fit pos).2.2
  apply passes a h V thin pos fit
  apply surcharge a _ cost
  exact (period n hi ok).trans (Nat.mul_le_mul_left _ (by omega))

#print axioms D0.Origin.SingleBill.cap
#print axioms D0.Origin.SingleBill.surcharge
#print axioms D0.Origin.SingleBill.passes
#print axioms D0.Origin.SingleBill.normal
#print axioms D0.Origin.SingleBill.slow
end D0.Origin.SingleBill
