import Trials

/-!
Test an offered number of ticks by the answers for every old deadline.
The maximal guaranteed amount and the unique shift preserving both
answers coincide. No supplied prices or optimal actual run are required.
-/
noncomputable section
namespace D0.Origin.SameRun
open D0.ScenePrice D0.Far D0.Bias D0.Stationary D0.Bias.EdgeBill
open D0.Foundation.EndogenousActionQuantum D0.Foundation.VerifiabilityNecessity
open MeasureTheory Filter
open scoped Topology Classical

/-- A reader may first reserve i ordinary ticks from any feasible budget. -/
def Safe (old new : ℕ → Prop) (i : ℕ) :=
  ∀ w, old w → i ≤ w ∧ new (w-i)

/-- An exact amount reproduces the old success *and refusal* table. -/
def Exact (old new : ℕ → Prop) (i : ℕ) :=
  ∀ w, old w ↔ i ≤ w ∧ new (w-i)

theorem release {B A : ℕ → Prop} {b a : ℕ} (lo : ∀ w, B w ↔ b ≤ w)
    (hi : ∀ w, A w ↔ a ≤ w) (i : ℕ) : Safe B A i ↔ i+a ≤ b := by
  constructor
  · intro good
    obtain ⟨noLoan,covered⟩ := good b ((lo b).mpr le_rfl)
    have enough := (hi _).mp covered
    omega
  · intro yes w old
    have enough := (lo _).mp old
    exact ⟨by omega, (hi _).mpr (by omega)⟩

/-- An excess is exposed at b, a shortfall at i+a. This also treats
a fully prepaid service, where subtraction without a check would fail. -/
theorem both {B A : ℕ → Prop} {b a : ℕ} (lo : ∀ w, B w ↔ b ≤ w)
    (hi : ∀ w, A w ↔ a ≤ w) (i : ℕ) : Exact B A i ↔ i+a = b := by
  constructor
  · intro eq
    have l := (release lo hi i).mp (fun w => (eq w).mp)
    have r := (lo (i+a)).mp ((eq _).mpr ⟨by omega,(hi _).mpr (by omega)⟩)
    exact le_antisymm l r
  · intro price w
    rw [lo,hi]
    omega

variable {d K n : ℕ} {s : Zone} {p r k : ℝ}
  {Ω : Type} [MeasurableSpace Ω] {μ : Measure Ω} [IsProbabilityMeasure μ]
  {H : HistoryBook μ s} {D E : ProspectiveDynamics} {x : Run D Ω} {y : Run E Ω}
  {Y Z : Ω → Ω} {P : VerificationProtocol}

/-- The only difference is whether the already issued prefix is available. -/
def full (I : Instrument x H Y) (u : Orders d s) (K n : ℕ) :=
  let t := arriving d s u
  Serves μ (prior I : Whole d s K n → Set Ω) (Orders n t × Orders n t)

def cut (I : Instrument x H Y) (B : Instrument y H Z) (u : Orders d s) (K n : ℕ) :=
  let t := arriving d s u
  Serves μ (together I B u : Whole d s K n → Set Ω) (Orders n t × Orders n t)

omit [IsProbabilityMeasure μ] in
theorem restrict (I : Instrument x H Y) (B : Instrument y H Z)
    (u : Orders d s) (K n w : ℕ) :
    full I u K n w → cut I B u K n w := by
  rintro ⟨T,cap,ok⟩
  refine ⟨T,cap,?_⟩
  filter_upwards [ok] with a good
  exact fun q occurs => good q occurs.1

variable (h : Scale p r k) (V : VerificationContract P)
    (first : Instrument x H Y) (tests : Trials x H P)
    (active : 0 < μ.real ((H.frame d).atZone s)) (second : Instrument y H Z)

include h V first tests active second

omit V tests in
/-- The unique shift is the largest amount the old task can guarantee.
The ordinary comparator and the same two slots suffice for both tests. -/
theorem refund_of_fair (sym : H.Fair) (u : Orders d s) (K n : ℕ) :
    ∃ i, Exact (full first u K n) (cut first second u K n) i ∧
      (∀ j, Safe (full first u K n) (cut first second u K n) j ↔ j ≤ i) ∧
      (∀ j, Exact (full first u K n) (cut first second u K n) j ↔ j = i) ∧
      (i : ℝ) = saved s (arriving d s u) (d+K) d n := by
  let t := arriving d s u
  let b := old s t (d+K) n
  let a := old t t K n
  have lo : ∀ w, full first u K n w ↔ b ≤ w := before h first sym active K n t
  have hi : ∀ w, cut first second u K n w ↔ a ≤ w :=
    after h first sym active second K n u t
  have less : a ≤ b := (hi b).mp (restrict first second u K n b ((lo b).mpr le_rfl))
  refine ⟨b-a,(both lo hi _).mpr (by omega),?_,?_,?_⟩
  · intro j
    rw [release lo hi]
    omega
  · intro j
    rw [both lo hi]
    omega
  · rw [Nat.cast_sub less,saved,diff,Nat.add_sub_cancel_left]

theorem refund (u : Orders d s) (K n : ℕ) :
    ∃ i, Exact (full first u K n) (cut first second u K n) i ∧
      (∀ j, Safe (full first u K n) (cut first second u K n) j ↔ j ≤ i) ∧
      (∀ j, Exact (full first u K n) (cut first second u K n) j ↔ j = i) ∧
      (i : ℝ) = saved s (arriving d s u) (d+K) d n :=
  refund_of_fair h first active second (Trials.fair h V first tests) u K n


def Quoted (I : Instrument x H Y) (B : Instrument y H Z)
    (u : Orders d s) (T : ℕ) (i : ℕ → ℕ) :=
  d ≤ T ∧ ∀ n, Exact (full I u (T-d) n) (cut I B u (T-d) n) (i n)

omit V tests in
/-- One complete integer table. No shift in the log score is fitted. -/
theorem unique_of_fair (sym : H.Fair) (u : Orders d s) (T : ℕ) (time : d ≤ T) :
    ∃! i, Quoted first second u T i := by
  choose i good using refund_of_fair h first active second sym u (T-d)
  refine ⟨i,⟨time,fun n => (good n).1⟩,?_⟩
  intro j ok
  funext n
  exact ((good n).2.2.1 _).mp (ok.2 n)

theorem unique (u : Orders d s) (T : ℕ) (time : d ≤ T) :
    ∃! i, Quoted first second u T i :=
  unique_of_fair h first active second (Trials.fair h V first tests) u T time

omit V tests in
theorem amount_of_fair (sym : H.Fair) (u : Orders d s) {T : ℕ} (time : d ≤ T)
    {i : ℕ → ℕ} (ok : Quoted first second u T i) :
    (fun n => (i n : ℝ)) = saved s (arriving d s u) T d := by
  funext n
  obtain ⟨j,_,_,all,eq⟩ := refund_of_fair h first active second sym u (T-d) n
  rw [Nat.add_sub_of_le time] at eq
  rw [(all (i n)).mp (ok.2 n),eq]

theorem amount (u : Orders d s) {T : ℕ} (time : d ≤ T)
    {i : ℕ → ℕ} (ok : Quoted first second u T i) :
    (fun n => (i n : ℝ)) = saved s (arriving d s u) T d :=
  amount_of_fair h first active second (Trials.fair h V first tests) u time ok

omit V tests in
/-- The absolute amount for the issued order, in ordinary clock units. -/
theorem identified_of_fair (sym : H.Fair) (u : Orders d s) {T : ℕ} (time : d ≤ T)
    {i : ℕ → ℕ} (ok : Quoted first second u T i) :
    Tendsto (mean (fun n => (i n : ℝ))) atTop
      (𝓝 (-Real.logb p (observed (H.frame d) μ s u))) := by
  rw [amount_of_fair h first active second sym u time ok,
    (measured h active (H.from_swaps h sym d u)).2]
  exact one_answer h s _ time

theorem identified (u : Orders d s) {T : ℕ} (time : d ≤ T)
    {i : ℕ → ℕ} (ok : Quoted first second u T i) :
    Tendsto (mean (fun n => (i n : ℝ))) atTop
      (𝓝 (-Real.logb p (observed (H.frame d) μ s u))) :=
  identified_of_fair h first active second (Trials.fair h V first tests) u time ok

def increment (i j : ℕ → ℕ) (N : ℕ) :=
  mean (fun n => (j n : ℝ)) N - mean (fun n => (i n : ℝ)) N

omit V tests in
theorem marginal_of_fair (sym : H.Fair) (u : Orders d s) (e : Orders 1 (arriving d s u)) {T : ℕ}
    (time : d+1 ≤ T) {i j : ℕ → ℕ} (one : Quoted first second u T i)
    (two : Quoted first second (D0.Bias.attach d s u e) T j) :
    Tendsto (increment i j) atTop (𝓝 (-Real.logb p (nextMass H u e))) := by
  have act : 0 < μ.real ((H.frame (d+1)).atZone s) := by rw [H.same]; exact active
  have y1 := identified_of_fair h first active second sym u (by omega : d ≤ T) one
  have y2 := identified_of_fair h first act second sym _ time two
  rw [(measured h active (H.from_swaps h sym _ u)).2] at y1
  rw [(measured h act (H.from_swaps h sym _ _)).2,D0.Bias.complete] at y2
  rw [(Trials.by_fair h u e active sym).2,points h,Nat.cast_one,mul_one]
  have lim := y2.sub y1
  rw [show k*↑(d+1:ℕ) + potential p r s (arriving 1 (arriving d s u) e) -
       (k*d + potential p r s (arriving d s u)) =
       k + potential p r (arriving d s u) (arriving 1 (arriving d s u) e) by
         unfold potential
         push_cast
         ring] at lim
  exact lim

theorem marginal (u : Orders d s) (e : Orders 1 (arriving d s u)) {T : ℕ}
    (time : d+1 ≤ T) {i j : ℕ → ℕ} (one : Quoted first second u T i)
    (two : Quoted first second (D0.Bias.attach d s u e) T j) :
    Tendsto (increment i j) atTop (𝓝 (-Real.logb p (nextMass H u e))) :=
  marginal_of_fair h first active second (Trials.fair h V first tests) u e time one two

variable (other : Probes y μ P r k Z)
include other

/-- Same fixed old deadline, two real consecutive action lists.
Both integer credit tables are produced here. The price of a raw action,
the probes, the charged alphabet and the clocks are the original ones. -/
theorem book03 (u : Orders d s) (T : ℕ) (time : d+1 ≤ T) :
    ∃ (i : ℕ → ℕ) (j : Orders 1 (arriving d s u) → ℕ → ℕ),
      Quoted first second u T i ∧
      (∀ e, Quoted first second (D0.Bias.attach d s u e) T (j e)) ∧
      Tendsto (fun N => ∑ e, nextMass H u e * increment i (j e) N) atTop
        (𝓝 (-(∑ e, nextMass H u e * Real.logb p (nextMass H u e)))) ∧
      ∀ e, 0 < μ.real ((H.frame (d+1)).named s (D0.Bias.attach d s u e)) ∧
        ∀ᵐ a ∂μ, a ∈ (H.frame (d+1)).named s (D0.Bias.attach d s u e) →
          let z := arriving d s u
          let t := arriving 1 z e
          let gross := fun N => cost (raw x a 0) (raw y a 0) s t T (d+1) N -
            cost (raw x a 0) (raw y a 0) s z T d N
          let price := -Real.logb p (nextMass H u e)
          Tendsto gross atTop (𝓝 (2*price)) ∧
          Tendsto (increment i (j e)) atTop (𝓝 price) ∧
          Tendsto (fun N => gross N - increment i (j e) N) atTop (𝓝 price) := by
  have act : 0 < μ.real ((H.frame (d+1)).atZone s) := by rw [H.same]; exact active
  obtain ⟨i,one⟩ := (unique h V first tests active second u T (by omega)).exists
  choose j two using fun e => (unique h V first tests act second
    (D0.Bias.attach d s u e) T time).exists
  have info := fun e => marginal h V first tests active second u e time one (two e)
  refine ⟨i,j,one,two,?_,?_⟩
  · simp_rw [← Finset.sum_neg_distrib,← mul_neg]
    exact tendsto_finsetSum _ fun e _ => (info e).const_mul _
  intro e
  refine ⟨(measured h act (Trials.law h V first tests _ _)).1,?_⟩
  filter_upwards [Trials.gross h V first tests u e second other] with a work
  intro _
  have gross := work T
  have credit := info e
  dsimp only
  rw [(Trials.conditional h V first tests u e active).2,points h,Nat.cast_one,mul_one]
    at credit ⊢
  have net := gross.sub credit
  unfold stepPrice at gross net
  rw [show ∀ j : ℝ, 2*j-j=j from fun j => by ring] at net
  exact ⟨gross,credit,net⟩

#print axioms D0.Origin.SameRun.release
#print axioms D0.Origin.SameRun.both
#print axioms D0.Origin.SameRun.restrict
#print axioms D0.Origin.SameRun.refund_of_fair
#print axioms D0.Origin.SameRun.refund
#print axioms D0.Origin.SameRun.unique_of_fair
#print axioms D0.Origin.SameRun.unique
#print axioms D0.Origin.SameRun.amount_of_fair
#print axioms D0.Origin.SameRun.amount
#print axioms D0.Origin.SameRun.identified_of_fair
#print axioms D0.Origin.SameRun.identified
#print axioms D0.Origin.SameRun.marginal_of_fair
#print axioms D0.Origin.SameRun.marginal
#print axioms D0.Origin.SameRun.book03
end D0.Origin.SameRun
