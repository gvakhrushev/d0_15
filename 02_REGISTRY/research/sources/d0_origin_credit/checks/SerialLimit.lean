import SerialLaw

/-!
A fixed capacity on the independently prepared old tape defeats the
inference even with every calendar and fully preserved opportunities.
A verifier need only wait until the finite supply of headers runs out.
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

variable {R : Type} {emit : R → List Bool} {work : Expenses Ω} {q : Observer a}

theorem header {A : Type} {l r : Ticket A} {b : Bool} {bits rest : List Bool} {f g : A → Prop}
    (ok : parsePair b l r bits = some (f,g,rest)) :
    rest.length + 2 ≤ bits.length + Batch.missing b := by
  have done := (pair_paid ok).1
  cases b
  · simpa [Batch.missing] using done
  · unfold parsePair at ok
    cases a1 : Batch.read true l bits with
    | none => simp [a1] at ok
    | some pair =>
      obtain ⟨k,mid⟩ := pair
      cases a2 : Batch.read false r mid with
      | none => simp [a1,a2] at ok
      | some both =>
        obtain ⟨j,h⟩ := both
        simp only [a1,a2,Option.bind_eq_bind,Option.bind_some,Option.some.injEq,Prod.mk.injEq] at ok
        obtain ⟨rfl,rfl,rfl⟩ := ok
        have tail := Batch.consumes a2
        change tagged l bits = some (k,mid) at a1
        match bits with
        | [] => cases a1
        | false::_ => cases a1
        | [true] => cases a1
        | true::true::_ => cases a1
        | true::false::suffix =>
          have under : Batch.read false l suffix = some (k,mid) := a1
          have short := Batch.consumes under
          simp [Batch.missing]
          omega

theorem count_headers (v : Ω) (bits : List Bool) (n : ℕ) {s : q.State} {rest : List Bool}
    (paid : run work q x N w t u v bits n = some (s,rest)) :
    rest.length + 2*n ≤ bits.length + Batch.saved (Calendar.keep N (Calendar.width d)) n := by
  induction n generalizing s rest with
  | zero =>
    rw [run] at paid
    obtain ⟨rfl,rfl⟩ := Prod.mk.inj (Option.some.inj paid)
    simp [Batch.saved]
  | succ i ih =>
    rw [run] at paid
    cases prev : run work q x N w t u v bits i with
    | none => simp [prev] at paid
    | some pair =>
      obtain ⟨b,h⟩ := pair
      have before := ih prev
      cases got : parsePair (Calendar.keep N (Calendar.width d) i)
          (t (a.loc (a.turn v i))) (u (a.loc (a.turn v i))) h with
      | none => simp [prev,got] at paid
      | some both =>
        obtain ⟨f,g,tail⟩ := both
        simp only [prev,got,Option.bind_eq_bind,Option.bind_some] at paid
        split at paid
        · obtain ⟨rfl,rfl⟩ := Prod.mk.inj (Option.some.inj paid)
          have size := header got
          unfold Batch.saved at *
          rw [Finset.sum_range_succ]
          omega
        · contradiction

def waitFor (a : Shipping d d Ω) (i : ℕ) : Observer a where
  State := Unit
  init := fun _ => ()
  step := fun _ _ _ _ _ => ()
  check := fun j _ => if j=i then some false else none

variable [MeasurableSpace Ω] {μ : Measure Ω} {H : HistoryBook μ z} {T : Ω → Ω}

theorem short_source (V : VerificationContract P) {L : ℕ}
    (limited : ∀ seed, (emit seed).length ≤ L)
    (hd : 0 < d) (fit : Calendar.width d ≤ N) :
    independent (waitFor a (N*(L+1))) work x μ emit N w t u P := by
  obtain ⟨l,r,diff⟩ := V.state_nontrivial.exists_pair_ne
  refine ⟨l,r,diff,?_,?_⟩
  · refine ae_of_all _ fun _ => ⟨N*(L+1),fun line cat => ?_⟩
    simp [waitFor,V.correct]
  intro seed
  refine ae_of_all _ fun v i s rest b sent check => ?_
  have eq : i=N*(L+1) := by
    by_contra ne
    simp [waitFor,ne] at check
  have cost := count_headers _ _ _ sent
  have signs := Calendar.signs (Calendar.width_pos hd) fit i
  have cap := limited seed
  have late : L < Calendar.frame N (Calendar.width d) i + 1 := by
    have more := (Calendar.dates i (Calendar.width_pos hd) fit).1
    have before := Nat.le_mul_of_pos_left (i+1) (Calendar.width_pos hd)
    by_contra! too
    have bound := Nat.mul_le_mul_left N too
    rw [Nat.mul_add,Nat.mul_one] at eq
    omega
  omega

theorem all_periods (h : Scale p r k) (V : VerificationContract P) {L : ℕ}
    (limited : ∀ seed, (emit seed).length ≤ L) :
    protocol emit work x H P C W F := by
  intro n ok d hd
  obtain ⟨t,yes⟩ := OneReader.table h hd hd z
  exact ⟨t,t,yes,yes,_,short_source V limited hd (Calendar.afford (Calendar.chosen n (W n) F hd) hd).1⟩

variable [IsProbabilityMeasure μ] {B : ℕ} {plan : Pulse.Plan B Ω}

theorem hidden (h : Scale p r k) (V : VerificationContract P) {L : ℕ}
    (limited : ∀ seed, (emit seed).length ≤ L) (given : SingleBill.Source plan H T k) :
    let s := SingleBill.run plan h 6
    s.goal = SingleBill.goal ∧ protocol emit work s H P C W F ∧ ¬ Scope.efficient s μ T := by
  refine ⟨rfl,all_periods h V limited,?_⟩
  exact SingleBill.wasted h given

#print axioms D0.Origin.Serial.header
#print axioms D0.Origin.Serial.count_headers
#print axioms D0.Origin.Serial.short_source
#print axioms D0.Origin.Serial.all_periods
#print axioms D0.Origin.Serial.hidden
end D0.Origin.Serial
