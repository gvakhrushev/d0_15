import ThreeProbes

/-!
An exact removal test on an arbitrary permitted move, even if no
stationary ensemble or bound on its fee has been supplied. The same
successor and exactly the same three replies can be kept.
-/
noncomputable section
namespace D0.Origin.MeterLaw
open D0.ScenePrice D0.Meter D0.Foundation.EndogenousActionQuantum

def rebate (q : Tape) (m : Move) := m.2 + later (post q m) 5 - later q 6

def corrected (q : Tape) (m : Move) : Move := (m.1, m.2 - rebate q m)

theorem exact_rebate (q : Tape) (m : Move) :
    rebate q m = m.2 + 31 - later q 6 := by
  rw [rebate,recursion,(prices _).2.1,show 1+5=6 by rfl]
  omega

theorem enough_one (q : Tape) : later q 1 + 31 ≤ later q 6 := by
  have a := supports_later q.balance q.zone q.depth (by decide : 0 < 1) 5 Zone.a
  change target q 1 + price Zone.a 5 ≤ target q 6 at a
  rw [← settle,← settle,(prices _).2.1] at a
  omega

theorem recoverable {q : Tape} {m : Move} (go : permitted q m) :
    let l := corrected q m
    permitted q l ∧ l.1 = m.1 ∧ l.2 + rebate q m = m.2 ∧
      l.2 + later (post q m) 5 = later q 6 ∧
      later (post q l) 5 = later (post q m) 5 ∧
      (∀ h, ask (post q l) h ↔ ask (post q m) h) := by
  have a := enough_one q
  have b := exact_rebate q m
  have c := recursion q m 5
  rw [(prices _).2.1,show 1+5=6 by rfl] at c
  let l := corrected q m
  have fee : l.2 = m.2 - rebate q m := rfl
  have same : l.1 = m.1 := rfl
  have ok : permitted q l := by
    obtain ⟨zone,old⟩ := (next_test q m).mp go
    rw [next_test,same,← settle]
    rw [← settle] at old
    exact ⟨zone,by omega⟩
  have other := recursion q l 5
  rw [(prices _).2.1,show 1+5=6 by rfl] at other
  have amount : later (post q l) 5 = later (post q m) 5 := by omega
  change permitted q l ∧ l.1 = m.1 ∧ l.2 + rebate q m = m.2 ∧
      l.2 + later (post q m) 5 = later q 6 ∧ later (post q l) 5 = later (post q m) 5 ∧ _
  refine ⟨ok,same,by omega,by omega,amount,?_⟩
  have eq : entry (post q l) = entry (post q m) := by
    have z : (post q l).zone (post q l).depth = (post q m).zone (post q m).depth := by
      simp [Tape.zone,post,same]
    simp only [entry,z,asks (post_solvent go),asks (post_solvent ok),amount]
  intro h
  exact (check (post_solvent ok) h).trans ((by rw [eq] :
    reply (entry (post q l)) h ↔ reply (entry (post q m)) h).trans
      (check (post_solvent go) h).symm)

theorem no_more {q : Tape} {m l : Move} (go : permitted q m) (alt : permitted q l)
    (yes : ∀ h, ask (post q m) h → ask (post q l) h) :
    m.2 ≤ l.2 + rebate q m := by
  have a := cap (post_solvent go) (post_solvent alt) (fun h ok =>
    (check (post_solvent alt) h).mp (yes h ((check (post_solvent go) h).mpr ok)))
  have b := recursion q l 5
  rw [show 1+5=6 by rfl] at b
  unfold rebate
  omega

theorem iff_paid {q : Tape} {m : Move} (go : permitted q m) :
    (∀ l, permitted q l → (∀ h, ask (post q m) h → ask (post q l) h) → m.2 ≤ l.2) ↔
      m.2 + later (post q m) 5 = later q 6 := by
  constructor
  · intro best
    obtain ⟨ok,_,sum,tight,_,same⟩ := recoverable go
    have free := best _ ok (fun h => (same h).mpr)
    omega
  · intro tight l ok same
    simpa only [rebate,tight,Nat.sub_self,Nat.add_zero] using no_more go ok same

#print axioms D0.Origin.MeterLaw.exact_rebate
#print axioms D0.Origin.MeterLaw.enough_one
#print axioms D0.Origin.MeterLaw.recoverable
#print axioms D0.Origin.MeterLaw.no_more
#print axioms D0.Origin.MeterLaw.iff_paid
end D0.Origin.MeterLaw
