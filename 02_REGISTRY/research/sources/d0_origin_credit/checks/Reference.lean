import AddressCredit
import D0.Foundation.VerifiabilityNecessity

/-!
Origin is an operational question. Separate access to the old input,
access to the late reference, and the cost of the *existing* ticket.
-/
noncomputable section
namespace D0.Origin
open D0.ScenePrice D0.Far D0.Bias D0.JointTest
open D0.Foundation.VerifiabilityNecessity
open scoped Classical

/-- A trace can have many physical realizations. A completed decision
is possible exactly when the demanded answers are constant on overlaps.
No implicit requirement to report a source identifier. -/
theorem decides_iff {X E Y : Type} (can : X → E → Prop) (ask : X → Y → Prop) :
    (∃ f : E → Y → Prop, ∀ x e, can x e → ∀ y, f e y ↔ ask x y) ↔
    ∀ x x' e, can x e → can x' e → ∀ y, ask x y ↔ ask x' y := by
  constructor
  · rintro ⟨f,ok⟩ x x' e h h' y
    exact (ok x e h y).symm.trans (ok x' e h' y)
  · intro same
    refine ⟨fun e y => ∃ x, can x e ∧ ask x y,fun x e h y => ?_⟩
    exact ⟨fun ⟨z,k,b⟩ => (same z x e k h y).mp b,fun b => ⟨x,h,b⟩⟩

/-- One safe next choice per realized record. This is strictly weaker
than checking every independently supplied second occurrence. -/
theorem can_continue {X E Y : Type} [Nonempty Y]
    (can : X → E → Prop) (fresh : X → Y → Prop) :
    (∃ next : E → Y, ∀ x e, can x e → fresh x (next e)) ↔
    ∀ e, (∃ x, can x e) → ∃ y, ∀ x, can x e → fresh x y := by
  constructor
  · rintro ⟨next,h⟩ e _
    exact ⟨next e,fun x => h x e⟩
  · intro good
    have total (e) : ∃ y, ∀ x, can x e → fresh x y := by
      by_cases live : ∃ x, can x e
      · exact good e live
      obtain ⟨y⟩ := ‹Nonempty Y›
      exact ⟨y,fun x h => (live ⟨x,h⟩).elim⟩
    choose f ok using total
    exact ⟨f,fun x e => ok e x⟩

/-- If a late auditor may test whether *the same line* was used twice,
the line memory is forced, without postulating joint injectivity.
Different line labels do not by themselves establish causal independence. -/
theorem line_memory {P : VerificationProtocol} (V : VerificationContract P)
    {E : Type} (mem : P.Line → E)
    (test : (P.Catalogue → P.State → P.State → Bool) → E → P.Line → Prop)
    (checked : ∀ l q, test (verificationLineOutcome P l) (mem l) q ↔ l ≠ q) :
    Function.Injective mem := by
  apply provenance_memory_injective_of_joint_injective V
  intro l q eq
  have a := congrArg Prod.fst eq
  have b := congrArg Prod.snd eq
  change verificationLineOutcome P l = verificationLineOutcome P q at a
  change mem l = mem q at b
  by_contra diff
  have yes := (checked l q).mpr diff
  rw [a,b] at yes
  exact (checked q q).mp yes rfl

/-- Reference-side collision test at the same old preparation. A change
of the semantic reference is not a catalogue change. -/
def Isolated {Q R : Type} (b : Q → R) (w : Q) := ∀ q, b q = b w → q = w

theorem two_lines {P : VerificationProtocol} (V : VerificationContract P)
    (l l' : P.Line) (c c' : P.Catalogue) (w : P.State) {R : Type} (b : P.State → R) :
    (∀ q, b q = b w →
      P.compare l c (P.record w) (P.record w) =
      P.compare l' c' (P.record w) (P.record q)) ↔ Isolated b w := by
  constructor
  · intro agree q same
    have e := agree q same
    by_contra diff
    rw [V.correct,V.correct,decide_eq_false (by simp),decide_eq_true (Ne.symm diff)] at e
    exact Bool.false_ne_true e
  · intro iso q same
    rw [iso q same]
    exact verification_lines_agree V l l' c c' w w

section Tickets
variable {A U Q R B : Type}

/-- Change only the interpretation of terminal predicates. -/
def transform (g : (A → Prop) → B → Prop) : Ticket A → Ticket B
  | .stop f => .stop (g f)
  | .fork l r => .fork (transform g l) (transform g r)

theorem work (g : (A → Prop) → B → Prop) (t : Ticket A) :
    (transform g t).work = t.work := by
  induction t <;> simp_all [transform,Ticket.work]

theorem available (g : (A → Prop) → B → Prop) (t : Ticket A) {f : A → Prop}
    (hf : f ∈ t.outputs) : g f ∈ (transform g t).outputs := by
  induction t with
  | stop x => simp [transform,Ticket.outputs,(show f = x by simpa [Ticket.outputs] using hf)]
  | fork l r a b =>
    rw [Ticket.outputs,List.mem_append] at hf
    rw [transform,Ticket.outputs,List.mem_append]
    exact hf.imp a b

/-- Same slots, same work, real equality against *all* late references.
The right-hand comparison sees b q and no other information about q. -/
def Using (name : A → Q) (b : Q → R) (U : Type) (w : ℕ) :=
  ∃ T : U → Ticket R, (∀ j, (T j).work ≤ w) ∧
    ∀ a : A, ∃ j, ∃ f ∈ (T j).outputs, ∀ q, f (b q) ↔ name a = q

theorem reference_iff {name : A → Q} (inj : Function.Injective name)
    (b : Q → R) (U : Type) (w : ℕ) :
    Using name b U w ↔ (∀ a, Isolated b (name a)) ∧ Addressable A U w := by
  constructor
  · rintro ⟨T,cap,all⟩
    constructor
    · intro a q same
      obtain ⟨j,f,_,ok⟩ := all a
      exact ((ok q).mp (by rw [same]; exact (ok _).mpr rfl)).symm
    · let g := fun (f : R → Prop) a => f (b (name a))
      refine ⟨fun j => transform g (T j),fun j => by rw [work]; exact cap j,?_⟩
      intro a
      obtain ⟨j,f,hf,ok⟩ := all a
      refine ⟨j,g f,available g _ hf,fun z => ?_⟩
      exact (ok (name z)).trans inj.eq_iff
  · rintro ⟨iso,T,cap,all⟩
    let g := fun (f : A → Prop) r => ∃ z, f z ∧ b (name z) = r
    refine ⟨fun j => transform g (T j),fun j => by rw [work]; exact cap j,?_⟩
    intro a
    obtain ⟨j,f,hf,ok⟩ := all a
    refine ⟨j,g f,available g _ hf,fun q => ?_⟩
    constructor
    · rintro ⟨z,h,e⟩
      rw [← (ok z).mp h] at e
      exact (iso a q e.symm).symm
    · rintro rfl
      exact ⟨a,(ok a).mpr rfl,rfl⟩

end Tickets
end D0.Origin

#print axioms D0.Origin.decides_iff
#print axioms D0.Origin.can_continue
#print axioms D0.Origin.line_memory
#print axioms D0.Origin.two_lines
#print axioms D0.Origin.work
#print axioms D0.Origin.available
#print axioms D0.Origin.reference_iff
