import Unseen

/-! Transport by the measured rows, with no restriction on how
the entire receiver is programmed at the next transmission. -/
namespace D0.Independent
open D0.GRFinish
open scoped Classical BigOperators
noncomputable section

namespace Cut
open Sweep
variable {J : Type} [Fintype J] {y : J → ℝ} {z : Volume J y}
  (e : Layout z) (p : z.Plan) (S : Type) [Fintype S]

/-- An arbitrary finite register S of additional letters. -/
def shift (r : e.Draw) : Tail (S ⊕ Fin e.L)
  | .inl _ => 0
  | .inr u => if e.slot u (r u) ∈ z.blind p then 1 else 0

omit [Fintype S] in
theorem none (r : e.Draw) : shift e p S r = 0 ↔ e.free p r := by
  constructor
  · intro h u k
    have q := congr_fun h (Sum.inr u)
    simp [shift,k] at q
  intro h
  funext i
  cases i with
  | inl _ => rfl
  | inr u => simp [shift,h u]

def box {I R : Type} [Fintype I] [Fintype R] [Nonempty R] (d : R → Tail I) : Device where
  X := Tail I
  Y := R × Tail I
  channel := ranked d

def reserved : Device :=
  letI := e.takes
  box (shift e p S)

theorem between :
    e.available p ≤ (reserved e p S).keep ∧
      (reserved e p S).keep ≤ 1-(1-e.available p)/2 := by
  letI := e.takes
  letI : DecidableEq (S ⊕ Fin e.L) := fun _ _ => Classical.propDecidable _
  letI : Nonempty (S ⊕ Fin e.L) := ⟨.inr (Classical.choice e.settings)⟩
  have c : (𝔼 r, if shift e p S r = 0 then (1:ℝ) else 0) = e.available p := by
    simp only [none]
    exact e.proportion p
  have v := lower (shift e p S)
  have w := higher (shift e p S)
  rw [c] at v w
  change e.available p ≤ 1-loss (ranked (shift e p S)) ∧
    1-loss (ranked (shift e p S)) ≤ _
  constructor <;> linarith only [v,w]

end Cut

namespace Cut
variable {J : ℕ → Type} [∀ n, Fintype (J n)] {y : ∀ n, J n → ℝ}
  {z : ∀ n, Volume (J n) (y n)} (e : ∀ n, Layout (z n))

/-- The overlap floor is required only for the forward implication.
One pair with small enough overlap is needed for the converse. -/
structure Tests (e : ∀ n, Layout (z n)) where
  device : ∀ n, (z n).Plan → Device
  common : ∀ n p x y, (1-(e n).available p)/4 ≤ overlap (device n p).channel x y
  separate : ∀ n p, ∃ x y, overlap (device n p).channel x y ≤ 1-(e n).available p

def concrete (S : ℕ → Type) [∀ n, Fintype (S n)] : Tests e where
  device n p := reserved (e n) p (S n)
  common n p x y := by
    apply le_trans _ (least _ _ _)
    have t := (between (e n) p (S n)).2
    unfold Device.keep at t
    linarith only [t,((e n).limits p).2.1]
  separate n p := by
    obtain ⟨x,y,w⟩ := best (reserved (e n) p (S n)).channel
    have t := (between (e n) p (S n)).1
    unfold Device.keep at t
    exact ⟨x,y,w.trans_le (by linarith only [t])⟩

namespace Tests
variable {e} (a : Tests e) (m : Meter)

def menu : Sweep.Menu e where
  keep n p := (a.device n p).keep
  lower n p := by
    obtain ⟨x,y,w⟩ := a.separate n p
    exact le_sub_comm.mpr ((least _ x y).trans w)
  upper n p := by
    obtain ⟨x,y,w⟩ := best (a.device n p).channel
    exact sub_le_sub_left ((a.common _ _ x y).trans_eq w) _

def answers :=
  ∃ p : ∀ n, (z n).Plan, retained (fun n => a.device n (p n)) m

theorem identify : a.answers m ↔ a.menu.positive m := by
  refine exists_congr fun p => ?_
  exact (criterion _ _).trans (Sweep.reliability _ (fun i => (a.device i (p i)).bound.1)).symm

theorem exact (u : m.scale) :
    a.answers m ↔ Summable (fun n => (z n).load) ∧ m.finite :=
  (a.identify m).trans (a.menu.exact _ u)

end Tests
end Cut

namespace Registers
variable {F : Family} {d : Ledger F} (r : Registers d)
  (e : ∀ t n, Layout (r.a t n)) {X : Type} [NormedAddCommGroup X] [CompleteSpace X]
  (s : F.Tape → Sample X) (m : F.Tape → Meter) (u : ∀ t, Mesh (s t) (m t))
  (a : ∀ t, Cut.Tests (e t))

def received (t : F.Tape) := (a t).answers (m t).mixed ∧ Summable (u t).gap

theorem cut_finish
    (law : analytic (F := F) s)
    (lift : ∀ x, F.solves x → ∃ t, F.liftCandidate t ∧ F.tends t x ∧
      (m t).scale ∧ (m t).finite ∧ Summable (fun n => (r.a t n).load) ∧ Summable (u t).gap)
    (need : ∀ t, F.issued t → r.received e s m u a t)
    (allow : ∀ t, F.liftCandidate t → r.received e s m u a t → F.issued t)
    (curved : ∃ x, F.curved x ∧ F.solves x)
    (wrong : ∃ t x, F.tends t x ∧ ¬ F.solves x ∧ (s t).strong) :
    F.Conclusion := by
  refine r.early_finish e s m u (fun t => (a t).menu) law lift ?_ ?_ curved wrong
  · intro t h
    have k := need t h
    exact ⟨((a t).identify _).mp k.1,k.2⟩
  intro t h k
  exact allow t h ⟨((a t).identify _).mpr k.1,k.2⟩

end Registers
end
end D0.Independent
