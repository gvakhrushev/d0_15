import D0Response

/-!
A single reading contains every initial rank of one polarity. The two permutations
are chosen before the last submission. Each x retains both possible m.
The exchanges themselves read d, not the eventual verdict or the bill.
-/
namespace D0.Response
open D0GRExecution D0.GRFinish

variable {H : Type} {q : Reading}

def Old (C : Turn H) (d : H → Bool) (b : Bool) :=
  ∀ h w, (pair C d (fun _ => b) h w).1 = w.1

theorem old_iff (C : Turn H) (d : H → Bool) (b : Bool) :
    Old C d b ↔ Preserved C d b := by
  rw [Old, pair_iff]
  exact ⟨fun h => h false,fun h _ => h⟩

/-- At a real junction with different signals at different working holders
this step is valid because every post-switch holder has its own preimage. -/
theorem old_at_holder (C : Turn H) (d : H → Bool) (out : Bool → Bool) :
    (∀ h w, (pair C d out h w).1 = w.1) ↔ ∀ β, Old C d (out β) := by
  simp only [pair_iff,old_iff]

/-- A position is insensitive exactly when *each* available command
leaves *each* exchange test unchanged. The terminal position is a special
case, with constant exchange test. -/
def Blind (C : Turn H) (d : Bool → H → Bool) :=
  ∀ m b, Preserved C (d m) b

structure Junction (q : Reading) where
  Memory : Type
  turn : Turn Memory
  useBit : Fin q.size → Bool → Memory → Bool
  location : ∀ x, x ∈ q.last ↔ Blind turn (useBit x)

/-- Physical comparison on both versions. Even an insensitive position
must be used in both permutations. -/
def Junction.returns (j : Junction q) :=
  ∃ (p r : Equiv.Perm (Fin q.size)) (write : Fin q.size → Equiv.Perm Bool),
   ∀ x m,
    Old j.turn (j.useBit x m) (delivered (q.left.image p) x (write x m)) ∧
    Old j.turn (j.useBit x m) (delivered (q.right.image r) x (write x m))

/-- No calibration, prescribed decoder or minimal size in this direction. -/
theorem Junction.bound (j : Junction q) (held : j.returns) : q.bound := by
  obtain ⟨p,r,w,ok⟩ := held
  have agree : ∀ x ∉ q.last, x ∈ q.left.image p ↔ x ∈ q.right.image r := by
    intro x hx
    by_contra diff
    apply hx
    apply (j.location x).mpr
    intro m b h
    obtain ⟨a,c⟩ := ok x m
    have swaps : delivered (q.left.image p) x (w x m) ≠
        delivered (q.right.image r) x (w x m) := by
      by_cases l : x ∈ q.left.image p <;> by_cases t : x ∈ q.right.image r <;>
        simp [delivered,l,t] at diff ⊢
    exact Classical.byContradiction fun bad =>
      two_signals j.turn _ _ _ swaps ((old_iff _ _ _).mp a) ((old_iff _ _ _).mp c)
        ⟨b,h,bad⟩
  simpa only [Reading.bound,Finset.card_image_of_injective _ p.injective,
    Finset.card_image_of_injective _ r.injective] using
    kept_count_bound (q.left.image p) (q.right.image r) q.last agree

/-- A control that can return on one common version already has all the
calibration needed. No selected labelling of the two responses. -/
def Junction.ready (j : Junction q) :=
  ∀ x, ∃ f : Equiv.Perm Bool, ∀ m, Preserved j.turn (j.useBit x m) (f m)

theorem Junction.prepared (j : Junction q) (ok : j.returns) : j.ready := by
  obtain ⟨p,_,w,shared⟩ := ok
  intro x
  let flip : Equiv.Perm Bool := ⟨Bool.not,Bool.not,by decide,by decide⟩
  by_cases here : x ∈ q.left.image p
  · refine ⟨w x,fun m => ?_⟩
    simpa only [delivered, if_pos here] using (old_iff _ _ _).mp (shared x m).1
  · refine ⟨(w x).trans flip,fun m => ?_⟩
    simpa only [delivered, if_neg here,Equiv.trans_apply,flip,Equiv.coe_fn_mk] using
      (old_iff _ _ _).mp (shared x m).1

theorem orient (f : Equiv.Perm Bool) (b : Bool) : f (!b) = !(f b) := by
  have diff : f (!b) ≠ f b := f.injective.ne (by cases b <;> decide)
  cases a : f (!b) <;> cases c : f b <;> simp_all

theorem Junction.exact (j : Junction q) : j.returns ↔ j.ready ∧ q.bound := by
  refine ⟨fun ok => ⟨j.prepared ok,j.bound ok⟩,?_⟩
  rintro ⟨ready,bound⟩
  choose f h using ready
  obtain ⟨p,r,w,ok⟩ := (old_comparison_iff _ _ _).mpr bound
  refine ⟨p,r,fun x => (w x).trans (f x),fun x m => ?_⟩
  simp only [old_iff,Equiv.trans_apply]
  by_cases late : x ∈ q.last
  · exact ⟨(j.location x).mp late m _,(j.location x).mp late m _⟩
  have commute (A : Finset (Fin q.size)) :
      delivered A x (f x (w x m)) = f x (delivered A x (w x m)) := by
    unfold delivered
    split
    · rfl
    · exact (orient _ _).symm
  obtain ⟨left,right⟩ := ok x late m
  rw [commute,commute,(returnsLetter_iff _ _).mp left,(returnsLetter_iff _ _).mp right]
  exact ⟨h x m,h x m⟩

theorem Junction.realize (j : Junction q) (cal : j.ready) (bound : q.bound) :
    j.returns := j.exact.mpr ⟨cal,bound⟩

theorem Junction.iff_possible (j : Junction q) (cal : j.ready) :
    j.returns ↔ q.possible :=
  (Iff.intro j.bound (j.realize cal)).trans (first_reading_iff _ _ _).symm

theorem independent_controls [Fintype H] (C : Turn H) (d : Bool → H → Bool)
    (ind : Function.Surjective (fun h => (d false h,d true h))) (idle : Blind C d) :
    16 ≤ Fintype.card H := by
  have fixed : ∀ b, Preserved C (fun h => (d false h,d true h)) b :=
    fun b h => Prod.ext (idle false b h) (idle true b h)
  simpa using capacity C _ ind fixed

/-- On a small active memory, any genuinely controlled contact suffices.
This gives the location field of Junction without a chosen encoding. -/
theorem small_port [Fintype H] (C : Turn H) (u : Fin q.size → Bool → H → Bool)
    (size : Fintype.card H < 8)
    (last : ∀ x ∈ q.last, ∀ m h, u x m h = false)
    (active : ∀ x ∉ q.last, ∃ m, Varies (u x m)) :
    ∀ x, x ∈ q.last ↔ Blind C (u x) := by
  intro x
  constructor
  · exact fun hx m _ h => (last x hx m _).trans (last x hx m h).symm
  · intro kept
    by_contra mid
    obtain ⟨m,v⟩ := active x mid
    exact not_le_of_gt size (eight C _ v (by
      rintro ⟨b,h,hv⟩
      exact hv (kept m b h)))

/-- Reuse the physical consumer, keeping the original family, full covectors,
every copy, both signs and the hypotheses on both limits. -/
theorem finish (F : Family) (limits : F.Limits) (work : F.Work)
    (wire : ∀ t n c i s, Junction (F.question t n c i s))
    (cal : ∀ t n c i s, (wire t n c i s).ready)
    (required : ∀ t, F.issued t → ∀ n c i s, (wire t n c i s).returns)
    (allowed : ∀ t, F.liftCandidate t →
        (∀ n c i s, (wire t n c i s).returns) → F.issued t) : F.Conclusion := by
  refine F.sameFamily limits ⟨?_,?_⟩ work
  · exact fun t ht n c i s => ((wire t n c i s).iff_possible (cal t n c i s)).mp
      (required t ht n c i s)
  · exact fun t ht ok => allowed t ht (fun n c i s =>
      ((wire t n c i s).iff_possible (cal t n c i s)).mpr (ok n c i s))

end D0.Response
