import SerialCost

/-!
Conversely one monitor, fixed before any preparation is drawn, works
at the first strict shortage. Its only inputs are the two answers,
the preparation, the index and the physical ledger.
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


def meter (work : Expenses Ω) (a : Shipping d d Ω) (x : Run D Ω) (N w : ℕ)
    (t u : Dictionary d d) : Observer a where
  State := ℕ × Prop
  init := fun _ => (0,True)
  step := fun v i s f g =>
    let b := s.1 + (Blind.amount (t (a.loc (a.turn v i))) f + Blind.amount (u (a.loc (a.turn v i))) g)
    (b,s.2 ∧ (b:ℝ) ≤ available work x N w d v i)
  check := fun _ s => if s.2 then none else some false

theorem pair_paid {A : Type} {l r : Ticket A} {b : Bool} {v h : List Bool} {f g : A → Prop}
    (ok : parsePair b l r v = some (f,g,h)) :
    h.length ≤ v.length ∧
      Blind.amount l f + Blind.amount r g + h.length ≤ v.length + Batch.missing b + 2 := by
  unfold parsePair at ok
  cases a1 : Batch.read b l v with
  | none => simp [a1] at ok
  | some part =>
    obtain ⟨k,mid⟩ := part
    cases a2 : Batch.read false r mid with
    | none => simp [a1,a2] at ok
    | some both =>
      obtain ⟨j,rest⟩ := both
      simp only [a1,a2,Option.bind_eq_bind,Option.bind_some,Option.some.injEq,Prod.mk.injEq] at ok
      obtain ⟨rfl,rfl,rfl⟩ := ok
      have p := Batch.pay b a1
      have q := Batch.pay false a2
      rw [show Batch.missing false = 2 by rfl] at q
      exact ⟨(Batch.consumes a2).trans (Batch.consumes a1),by omega⟩

theorem valid (pos : 0 < N) (v : Ω) (bits : List Bool) (n : ℕ)
    {s : ℕ × Prop} {rest : List Bool}
    (ok : run work (meter work a x N w t u) x N w t u v bits n = some (s,rest)) :
    s.1 + rest.length ≤ bits.length + Batch.saved (Calendar.keep N (Calendar.width d)) n + 2*n ∧
      rest.length ≤ bits.length ∧ s.2 := by
  induction n generalizing s rest with
  | zero =>
    rw [run] at ok
    obtain ⟨rfl,rfl⟩ := Prod.mk.inj (Option.some.inj ok)
    exact ⟨by simp [meter,Batch.saved],le_rfl,trivial⟩
  | succ i ih =>
    let mark := Calendar.keep N (Calendar.width d)
    rw [run] at ok
    cases prev : run work (meter work a x N w t u) x N w t u v bits i with
    | none => simp [prev] at ok
    | some pair =>
      obtain ⟨b,h⟩ := pair
      have good := ih prev
      cases got : parsePair (mark i) (t (a.loc (a.turn v i))) (u (a.loc (a.turn v i))) h with
      | none => unfold mark at got; simp [prev,got] at ok
      | some triple =>
        obtain ⟨f,g,tail⟩ := triple
        unfold mark at got
        simp only [prev,got,Option.bind_eq_bind,Option.bind_some] at ok
        split at ok
        · rename_i budget
          obtain ⟨rfl,rfl⟩ := Prod.mk.inj (Option.some.inj ok)
          have size := pair_paid got
          have shorter := size.1.trans good.2.1
          have plus : Batch.saved mark (i+1) = Batch.saved mark i + Batch.missing (mark i) :=
            Finset.sum_range_succ _ _
          let z := a.loc (a.turn v i)
          let val := b.1+(Blind.amount (t z) f + Blind.amount (u z) g)
          have total : val + tail.length ≤ bits.length + Batch.saved mark (i+1) + 2*(i+1) := by
            unfold val z
            unfold mark at plus ⊢
            omega
          refine ⟨total,shorter,good.2.2,?_⟩
          have eq : (val:ℝ) ≤ ((bits.length-tail.length+2*(i+1):ℕ):ℝ) +
              (Batch.saved mark (i+1):ℝ) := by
            exact_mod_cast (show val ≤ bits.length-tail.length+2*(i+1)+Batch.saved mark (i+1) by omega)
          have enough := (affordable pos v _ _).mp budget
          rw [Nat.cast_add] at enough
          change (val:ℝ) ≤ available work x N w d v i
          unfold available
          unfold mark at eq
          linarith
        · contradiction

theorem fresh_sum (v : Ω) (i : ℕ) :
    (fresh (meter work a x N w t u) v i).1 = sumAt a t u v i := by
  induction i with
  | zero => simp [fresh,meter,sumAt]
  | succ n ih =>
    rw [fresh]
    change (fresh (meter work a x N w t u) v n).1 + (notice a t v n + notice a u v n) = _
    rw [ih,sumAt,sumAt,Finset.sum_range_succ]

theorem genuine {v : Ω} (late : missed work a x N w t u v) :
    ∃ i, (meter work a x N w t u).check i
      (fresh (meter work a x N w t u) v (i+1)) = some false := by
  obtain ⟨i,miss⟩ := late
  have no : ¬ (fresh (meter work a x N w t u) v (i+1)).2 := by
    intro yes
    rw [← fresh_sum (work:=work) (x:=x) (N:=N) (w:=w)] at miss
    exact miss.not_ge yes.2
  exact ⟨i,if_neg no⟩

theorem silent (pos : 0 < N) {v : Ω} {bits rest : List Bool} {i : ℕ} {s : ℕ × Prop}
    (paid : run work (meter work a x N w t u) x N w t u v bits (i+1) = some (s,rest)) :
    (meter work a x N w t u).check i s = Option.none :=
  if_pos (valid pos _ _ _ paid).2.2

theorem sufficient (V : VerificationContract P) (pos : 0 < N) {v : Ω}
    (late : missed work a x N w t u v) :
    clean work (meter work a x N w t u) x N w t u P v := by
  obtain ⟨l,r,diff⟩ := V.state_nontrivial.exists_pair_ne
  obtain ⟨i,yes⟩ := genuine late
  refine ⟨l,r,diff,⟨i,fun line cat => ?_⟩,?_⟩
  · rw [V.correct,decide_eq_false (by simp)]
    exact yes
  · intro bits _ i s rest b paid seen
    rw [silent pos paid] at seen
    contradiction

theorem exact_test (V : VerificationContract P) (pos : 0 < N)
    (left : ∀ s, Knows (t s)) (right : ∀ s, Knows (u s)) (v : Ω) :
    (∃ q : Observer a, clean work q x N w t u P v) ↔ missed work a x N w t u v :=
  ⟨fun ⟨_,ok⟩ => necessary V pos left right ok,fun miss => ⟨_,sufficient V pos miss⟩⟩

#print axioms D0.Origin.Serial.pair_paid
#print axioms D0.Origin.Serial.valid
#print axioms D0.Origin.Serial.fresh_sum
#print axioms D0.Origin.Serial.genuine
#print axioms D0.Origin.Serial.silent
#print axioms D0.Origin.Serial.sufficient
#print axioms D0.Origin.Serial.exact_test
end D0.Origin.Serial
