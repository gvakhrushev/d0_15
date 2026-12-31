import BlindTape

/-!
Converse on exactly the same dictionary and deadlines. Keep the least
cost of the answers actually delivered, and whether it has ever missed
a deadline. No knowledge of the source, unused suffix or future outputs
enters this monitor. Actual processing costs remain part of net slots.
-/
noncomputable section
namespace D0.Origin.Blind
open D0.JointTest D0.ScenePrice D0.Bias D0.Foundation.VerifiabilityNecessity
open MeasureTheory Filter
open scoped Classical

variable {A : Type} {Ω R : Type} {d L : ℕ} {t : Ticket A} {g : A → Prop}

def amount (t : Ticket A) (g : A → Prop) :=
  if h : ∃ m, D0.OneReader.Fits g t m then Nat.find h + 2 else 0

theorem paid {w v : List Bool} (yes : tagged t w = some (g,v)) :
    amount t g + v.length ≤ w.length := by
  obtain ⟨u,_,eq,code⟩ := extract yes
  have cost : amount t g ≤ u.length := by
    specialize code []
    rw [List.append_nil] at code
    match u with
    | [] => cases code
    | false::_ => cases code
    | [true] => cases code
    | true::true::_ => cases code
    | true::false::q =>
      have fits := parsed (t:=t) (w:=q) (g:=g) code
      unfold amount
      split
      · rename_i yes
        exact Nat.add_le_add_right (Nat.find_min' yes fits) 2
      · exact Nat.zero_le _
  rw [eq,List.length_append]
  omega

theorem actual (ok : Knows t) (e : A) : amount t (fun q => e=q) = least t ok e := by
  unfold amount least
  rw [dif_pos (ok e)]

variable (a : Shipping d L Ω) (tables : Dictionary d L) (slots : Ω → ℕ → ℝ)

def monitor : Port a where
  State := ℕ × Prop
  init := fun _ => (0,True)
  step := fun y i q g =>
    let n := q.1 + amount (tables (a.loc (a.turn y i))) g
    (n,q.2 ∧ (n:ℝ) ≤ slots y i)
  check := fun _ q => if q.2 then none else some false

theorem valid (y : Ω) (w : List Bool) (n : ℕ) {s : ℕ × Prop} {v : List Bool}
    (run : (monitor a tables slots).run tables slots y w n = some (s,v)) :
    s.1 + v.length ≤ w.length ∧ s.2 := by
  induction n generalizing s v with
  | zero =>
    rw [Port.run] at run
    obtain ⟨rfl,rfl⟩ := Prod.mk.inj (Option.some.inj run)
    exact ⟨by simp [monitor],trivial⟩
  | succ n ih =>
    rw [Port.run] at run
    cases prev : (monitor a tables slots).run tables slots y w n with
    | none => simp [prev] at run
    | some pair =>
      obtain ⟨q,u⟩ := pair
      have earlier := ih prev
      cases read : tagged (tables (a.loc (a.turn y n))) u with
      | none => simp [prev,read] at run
      | some pair =>
        obtain ⟨f,tail⟩ := pair
        simp only [prev,Option.bind_eq_bind,Option.bind_some,read] at run
        split at run
        · rename_i ontime
          obtain ⟨rfl,rfl⟩ := Prod.mk.inj (Option.some.inj run)
          have size := paid read
          have total : q.1 + amount (tables (a.loc (a.turn y n))) f + tail.length ≤ w.length :=
            by omega
          exact ⟨total,earlier.2,(Nat.cast_le.mpr (Nat.le_sub_of_add_le total)).trans ontime⟩
        · contradiction

theorem original (known : ∀ z, Knows (tables z)) (y : Ω) (n : ℕ) :
    let q := (monitor a tables slots).direct y n
    q.1 = ∑ i ∈ Finset.range n, a.fees tables known y i ∧
    (q.2 ↔ ∀ j < n, ((∑ i ∈ Finset.range (j+1), a.fees tables known y i:ℕ):ℝ) ≤ slots y j) := by
  induction n with
  | zero => simp [monitor,Port.direct]
  | succ n ih =>
    dsimp only at ih ⊢
    rw [Port.direct]
    dsimp only [monitor]
    rw [actual (known _)]
    simp only [monitor] at ih
    rw [ih.1,ih.2,Finset.sum_range_succ]
    constructor
    · rfl
    · rw [Nat.forall_lt_succ_right]
      simp only [Finset.sum_range_succ,Shipping.fees]

theorem stopped (known : ∀ z, Knows (tables z)) (y : Ω) (n : ℕ)
    (no : ¬ a.Replay tables y n (slots y)) :
    (monitor a tables slots).check n ((monitor a tables slots).direct y (n+1)) = some false := by
  have miss : ¬ ((monitor a tables slots).direct y (n+1)).2 := by
    intro good
    have enough := (original a tables slots known y (n+1)).2.mp good
    apply no
    apply (a.ledger tables known slots y n).mpr
    intro p mem
    obtain ⟨i,hi,rfl⟩ := List.mem_map.mp mem
    exact enough i (List.mem_range.mp hi)
  exact if_neg miss

variable [MeasurableSpace Ω] [MeasurableSpace R] {P : VerificationProtocol}
  {μ : Measure Ω} (ν : Measure R) (draw : R → List Bool)

theorem monitor_ok (V : VerificationContract P) (known : ∀ z, Knows (tables z))
    (finish : ∀ᵐ y ∂μ, ∃ n, ¬ a.Replay tables y n (slots y)) :
    (monitor a tables slots).sound tables slots μ ν draw P := by
  obtain ⟨l,r,diff⟩ := V.state_nontrivial.exists_pair_ne
  refine ⟨l,r,diff,?_,?_⟩
  · filter_upwards [finish] with y done
    obtain ⟨n,no⟩ := done
    exact ⟨n,fun line cat => by rw [V.correct,decide_eq_false (by simp)]; exact stopped _ _ _ known y n no⟩
  · refine ae_of_all _ fun z n s v b run check => ?_
    have good := (valid a tables slots _ _ _ run).2
    have none : (monitor a tables slots).check n s = Option.none := if_pos good
    rw [none] at check
    contradiction

theorem iff_trial [IsProbabilityMeasure ν] (V : VerificationContract P) (ready : samples a tables μ ν draw)
    (known : ∀ z, Knows (tables z)) :
    (∃ q : Port a, q.sound tables slots μ ν draw P) ↔
      ∃ probe : Shipping.Trial P μ a tables, probe.slots = slots := by
  constructor
  · rintro ⟨q,ok⟩
    exact recover V ready ok known
  · rintro ⟨probe,rfl⟩
    exact ⟨_,monitor_ok _ _ _ ν draw V known (a.conflict V probe)⟩

#print axioms D0.Origin.Blind.paid
#print axioms D0.Origin.Blind.actual
#print axioms D0.Origin.Blind.valid
#print axioms D0.Origin.Blind.original
#print axioms D0.Origin.Blind.stopped
#print axioms D0.Origin.Blind.monitor_ok
#print axioms D0.Origin.Blind.iff_trial
end D0.Origin.Blind
