import Fresh

/-!
One binary marginal can test a *family* of tables. The controller may route
a word to a different old address after the first W. Only the h₀=h₁=AB
witnesses have to visit each prescribed comparison with an opposite c.
-/
namespace D0.Independent
open D0GRExecution D0.GRFinish
noncomputable section

structure Order (r : Reading) where
  first : Equiv.Perm (Fin r.size)
  second : Equiv.Perm (Fin r.size)
  write : Fin r.size → Equiv.Perm Bool

def Order.send {r : Reading} (p : Order r) (i : Fin r.size) (s m : Bool) :=
  if s then delivered (r.right.image p.second) i (p.write i m)
  else delivered (r.left.image p.first) i (p.write i m)

def Order.good {r : Reading} (p : Order r) :=
  ∀ i ∉ r.last, ∀ s m, p.send i s m = m

theorem order_iff (r : Reading) : (∃ p : Order r, p.good) ↔ r.possible := by
  rw [Reading.possible, early_iff_old]
  simp only [oldComparison, returnsLetter_iff]
  constructor
  · rintro ⟨p, h⟩
    exact ⟨p.first,p.second,p.write,fun i hi m =>
      ⟨h i hi false m, h i hi true m⟩⟩
  · rintro ⟨p,q,w,h⟩
    refine ⟨⟨p,q,w⟩, fun i hi s m => ?_⟩
    cases s
    · exact (h i hi m).1
    · exact (h i hi m).2

variable {I : Type} {q : I → Reading}

/-- The index includes the actual address β after W. Incorrect submissions,
disabled controls and occupied scratch marks are legitimate trials. -/
structure Hit (q : I → Reading) where
  j : I
  rank : Fin (q j).size
  version : Bool
  m : Bool
  h : Bool → Bool
  enabled : Bool
  issued : Bool
  inside : enabled = true → rank ∉ (q j).last

def Hit.execute (w : Hit q) (p : ∀ j, Order (q j)) (a c : Bool) :=
  let b := (p w.j).send w.rank w.version w.m
  pass_pair (w.enabled && marked w.h b w.issued w.m)
    (pass_pair (w.enabled && w.h w.m) (a,c))

theorem Hit.route (w : Hit q) (p : ∀ j, Order (q j)) (a c : Bool) :
    w.execute p a c = pass_pair
      (w.enabled && w.issued && (w.m != (p w.j).send w.rank w.version w.m)) (a,c) :=
  paired_switch _ _ _ _ _ _ _

structure Panel (q : I → Reading) extends Input where
  hit : Bool → X → Hit q
  reach : ∀ j i, ∀ hi : i ∉ (q j).last, ∀ s m, ∃ a x,
    fresh a x = !a ∧ hit a x =
      ⟨j,i,s,m,fun _ => false,true,true,fun _ => hi⟩

namespace Panel
variable (d : Panel q)

def out (p : ∀ j, Order (q j)) : d.toInput.Output :=
  fun a x => (d.hit a x).execute p a (d.fresh a x)

theorem conserved (p : ∀ j, Order (q j)) : d.toInput.conserved (d.out p) := by
  intro a x
  rw [out, Hit.route]
  unfold pass_pair
  split <;> simp [add_comm]

theorem programmed (p : ∀ j, Order (q j)) :
    d.toInput.uses (d.out p) ↔ ∀ j, (p j).good := by
  rw [d.independent_iff _ (d.conserved p)]
  constructor
  · intro e j i hi s m
    obtain ⟨a,x,c,k⟩ := d.reach j i hi s m
    have eq := e a x
    rw [out, c, k, Hit.route] at eq
    by_contra ne
    cases a <;> simp [pass_pair,Ne.symm ne] at eq
  · intro good a x
    rw [out, Hit.route]
    have ok := good (d.hit a x).j
    by_cases h : (d.hit a x).enabled = true
    · rw [ok _ ((d.hit a x).inside h)]
      simp [pass_pair]
    · simp [pass_pair,h]

def available := ∃ p, d.toInput.uses (d.out p)

theorem capacity : d.available ↔ ∀ j, (q j).possible := by
  simp only [available, programmed, ← order_iff]
  exact Classical.skolem.symm

end Panel

namespace Execution
variable (F : Family)

abbrev Idx (t : F.Tape) (n : ℕ) := Fin (F.extraCopies t n + 1) × Fin 74 × Bool
def ask (t : F.Tape) (n : ℕ) (i : Idx F t n) :=
  F.question t n i.1 i.2.1 i.2.2

abbrev Trials := ∀ t n, Panel (ask F t n)

theorem one_marginal (d : Trials F) (t : F.Tape) :
    (∀ n, (d t n).available) ↔ F.tests t Reading.possible := by
  simp only [Panel.capacity, Family.tests, ask, Idx, Prod.forall]

/-- The two physical arrows refer only to the complementary letter.
No claim about other connection rights follows from this implication. -/
theorem admission (d : Trials F)
    (use : ∀ t, F.issued t → ∀ n, (d t n).available)
    (issue : ∀ t, F.liftCandidate t → (∀ n, (d t n).available) → F.issued t) :
    F.Admission :=
  ⟨fun t h => (one_marginal F d t).mp (use t h),
   fun t l h => issue t l ((one_marginal F d t).mpr h)⟩

theorem complete (d : Trials F)
    (use : ∀ t, F.issued t → ∀ n, (d t n).available)
    (issue : ∀ t, F.liftCandidate t → (∀ n, (d t n).available) → F.issued t)
    (limits : F.Limits) (work : F.Work) : F.Conclusion :=
  F.sameFamily limits (admission F d use issue) work

end Execution
end
end D0.Independent
