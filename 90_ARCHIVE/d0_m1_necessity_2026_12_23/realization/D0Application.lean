import D0Paired

/-!
A change of connection, outside the one accepted application.
The family parameter represents the common preparations and all other
constraints (including the initial issue without a previous letter).
Only the two-exchange test on later issues is to be decided here.
Price equality in the model must be justified by the actual two-pass tally.
-/
namespace D0.Response
open D0GRExecution D0.GRFinish

variable (q : Reading)
abbrev Mask := (n : ℕ) → Finset (Fin n)

def masked (s : Mask) : Reading := { q with last := q.last ∪ s q.size }

def port (s : Mask) (x : Fin q.size) : Bool → Names → Bool :=
  if x ∈ q.last then (fun _ _ => false) else
    if x ∈ s q.size then comparison else direct

def wired (s : Mask) : Junction (masked q s) where
  Memory := Names
  turn := both
  useBit := port q s
  location x := by
    change Fin q.size at x
    change x ∈ q.last ∪ s q.size ↔ Blind both (port q s x)
    unfold port
    by_cases late : x ∈ q.last
    · simp [late,Blind,Preserved]
    by_cases extra : x ∈ s q.size
    · simp [late,extra,common]
    · simp only [Finset.mem_union,late,extra,or_self,if_false,false_iff]
      exact fun keep => Bool.noConfusion ((direct_law false true).mp (keep false true))

theorem wire_ok (s : Mask) : (wired q s).ready := by
  intro x
  refine ⟨Equiv.refl Bool,fun m => ?_⟩
  change Fin q.size at x
  change Preserved both (port q s x m) m
  by_cases late : x ∈ q.last
  · simp [port,late,Preserved]
  by_cases extra : x ∈ s q.size
  · simpa only [port,late,extra,if_false,if_true] using common m m
  · simpa only [port,late,extra,if_false] using (direct_law m m).mpr rfl

/-- Capacity is decided by the number of sites where the actual
exchange can absorb both updates. No bound on the size of the work
is used to choose which sites are connected. -/
theorem wired_iff (s : Mask) :
    (wired q s).returns ↔
      q.left.card ≤ q.right.card + (q.last ∪ s q.size).card ∧
      q.right.card ≤ q.left.card + (q.last ∪ s q.size).card :=
  ⟨(wired q s).bound,(wired q s).realize (wire_ok q s)⟩

def none : Mask := fun _ => ∅

theorem original_test : (wired q none).returns ↔ q.bound := by
  simp only [wired_iff,none,Finset.union_empty,Reading.bound]

/-- In any two assignments of such a failed table there is an interior
site giving two different, physically distinguishable commands. -/
theorem recorded (fail : ¬ q.bound)
    (p r : Equiv.Perm (Fin q.size)) (write : Fin q.size → Equiv.Perm Bool) :
    ∃ x ∉ q.last, ∀ m h,
      let l := both.act (delivered (q.left.image p) x (write x m)) h
      let v := both.act (delivered (q.right.image r) x (write x m)) h
      l.1 ≠ v.1 ∧ l.2 ≠ v.2 ∧ comparison m l = comparison m v := by
  have diff : ∃ x ∉ q.last, ¬ (x ∈ q.left.image p ↔ x ∈ q.right.image r) := by
    by_contra! same
    exact fail (by
      simpa only [Reading.bound,Finset.card_image_of_injective _ p.injective,
        Finset.card_image_of_injective _ r.injective] using
        kept_count_bound _ _ _ same)
  obtain ⟨x,hx,bad⟩ := diff
  refine ⟨x,hx,fun m h => ?_⟩
  dsimp only
  refine ⟨?_,?_,(common m _ h).trans (common m _ h).symm⟩
  all_goals
    have ne := detected h
    by_cases hl : x ∈ q.left.image p <;> by_cases hr : x ∈ q.right.image r <;>
      cases hw : write x m <;> simp [delivered,hl,hr] at bad ⊢ <;> grind

variable (F : Family)
def route (s : Mask) : Family :=
  { F with
    question := fun t n c i sign => masked (F.question t n c i sign) s
    issued := fun t => ∀ n c i sign, (wired (F.question t n c i sign) s).returns }

theorem admission (s : Mask) : (route F s).Admission where
  required _ held n c i sign :=
    ((wired _ s).iff_possible (wire_ok _ s)).mp (held n c i sign)
  allowed _ _ ok n c i sign :=
    ((wired _ s).iff_possible (wire_ok _ s)).mpr (ok n c i sign)

theorem same_work (s : Mask) (w : F.Work) : (route F s).Work :=
  ⟨w.positive,w.right,w.residual⟩

theorem direct_limits (l : F.Limits) : (route F none).Limits where
  inhabited := l.inhabited
  offShell := l.offShell
  count t ok := l.count t fun n c i sign =>
    (original_test _).mp ((wired _ none).realize (wire_ok _ none) (ok n c i sign))
  forward := l.forward
  backward x good := by
    obtain ⟨t,ht,tx,ok⟩ := l.backward x good
    exact ⟨t,ht,tx,fun n c i sign =>
      (wired _ none).bound ((original_test _).mpr (ok n c i sign))⟩

theorem direct_finish (l : F.Limits) (w : F.Work) : (route F none).Conclusion :=
  (route F none).sameFamily (direct_limits F l) (admission F none) (same_work F none w)

end D0.Response
