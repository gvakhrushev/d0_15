import D0Resolution

/-!
The content of the old question is fixed physically at the second switch.
A finite program is chosen without the last submission. Selection order
may affect the program written and cannot affect the acceptance bit.
-/
namespace D0.Physical
open D0.GRFinish D0GRExecution D0.Resolution

abbrev Plan (r : Reading) :=
  Equiv.Perm (Fin r.size) × Equiv.Perm (Fin r.size) ×
    (Fin r.size → Equiv.Perm Bool)

def safe (r : Reading) (p : Plan r) : Prop :=
  ∀ i ∉ r.last, ∀ m : Bool,
    returnsLetter m (delivered (r.left.image p.1) i (p.2.2 i m)) ∧
    returnsLetter m (delivered (r.right.image p.2.1) i (p.2.2 i m))

instance decSafe (r : Reading) (p : Plan r) : Decidable (safe r p) := by
  unfold safe returnsLetter
  infer_instance

def select (r : Reading) (l : List (Plan r)) : Option (Plan r) :=
  l.find? (fun p => decide (safe r p))

theorem selected (r : Reading) (l : List (Plan r)) :
    (select r l).isSome = true ↔ ∃ p ∈ l, safe r p := by
  simp [select]

theorem executable (r : Reading) (l : List (Plan r)) (cover : ∀ p, p ∈ l) :
    (select r l).isSome = true ↔ r.possible := by
  rw [selected,Reading.possible,early_iff_old]
  constructor
  · rintro ⟨⟨p,q,w⟩,_,ok⟩
    exact ⟨p,q,w,ok⟩
  · rintro ⟨p,q,w,ok⟩
    exact ⟨(p,q,w),cover _,ok⟩

theorem schedule_invariant (r : Reading) (l m : List (Plan r))
    (h : ∀ p, p ∈ l) (g : ∀ p, p ∈ m) :
    (select r l).isSome = (select r m).isSome := by
  exact Bool.eq_iff_iff.mpr ((executable r l h).trans (executable r m g).symm)

/-- All permutations of the actual occupied places, including the last ones.
Any complete finite enumeration suffices, irrespective of the choice of order.
This is a feasibility proof, with no contention between distinct requests. -/
structure Library where
  choices : (r : Reading) → List (Plan r)
  complete : ∀ r p, p ∈ choices r

noncomputable def allPlans : Library where
  choices r := (Finset.univ : Finset (Plan r)).toList
  complete r p := by simp

def runs (a : Library) (r : Reading) :=
  (select r (a.choices r)).isSome = true

/-- This execution semantics defines issuance only on the prepared tapes.
All other Family data, including questions and the full price, are untouched.
The comparison program is indexed by the signed address before submission. -/
def served (F : Family) (a : Library) : Family :=
  { F with issued := fun t => F.tests t (runs a) }

theorem admission (F : Family) (a : Library) : (served F a).Admission := by
  constructor
  · intro t h n c i s
    exact (executable _ _ (a.complete _)).mp (h n c i s)
  · intro t _ h n c i s
    exact (executable _ _ (a.complete _)).mpr (h n c i s)

theorem unchanged (F : Family) (a b : Library) :
    (served F a).issued = (served F b).issued := by
  have eq : runs a = runs b := by
    funext r
    exact congrArg (· = true) (schedule_invariant r _ _ (a.complete _) (b.complete _))
  change (fun t => F.tests t (runs a)) = (fun t => F.tests t (runs b))
  rw [eq]

/-- A sufficient physical implementation has a usable schedule whenever
the unrestricted finite search finds one. It need not realize all permutations. -/
theorem menu_exact (r : Reading) (l : List (Plan r)) :
    ((select r l).isSome = true ↔ r.possible) ↔
    ((∃ p, safe r p) → ∃ p ∈ l, safe r p) := by
  rw [selected,Reading.possible,early_iff_old]
  have eq : oldComparison r.left r.right r.last ↔ ∃ p, safe r p := by
    constructor
    · rintro ⟨p,q,w,h⟩
      exact ⟨(p,q,w),h⟩
    · rintro ⟨⟨p,q,w⟩,h⟩
      exact ⟨p,q,w,h⟩
  rw [eq]
  exact ⟨fun h => h.mpr,fun h => ⟨fun ⟨p,_,j⟩ => ⟨p,j⟩,h⟩⟩

end D0.Physical
