import EarlierUse
import SignReference

/-! Each pass is a controlled permutation followed, after the actual
mark, by the adjoint of the same device. A replacement on the active
command alone changes neither payload channel in isolation. The two
passes need not use the same device. -/
namespace D0.Independent.Echo.Frame
open Finset D0GRExecution D0.GRFinish
noncomputable section

def sign (s u : Bool) : ℝ := if s && u then -1 else 1

theorem reversible (s u : Bool) : sign s u * sign s u = 1 := by
  cases s <;> cases u <;> norm_num [sign]

/-- On a fixed command the two implementations have the same
products of amplitudes, including possible correlated inputs. -/
theorem channel (s u : Bool) (a b : ℝ) :
    (sign s u * a) * (sign s u * b) = a*b := by
  rw [mul_mul_mul_comm,reversible,one_mul]

theorem turn (s u v : Bool) : sign s u*sign s v = sign s (u != v) := by
  cases s <;> cases u <;> cases v <;> norm_num [sign]

theorem two (s t u v : Bool) :
    sign s u * sign s v * (sign t v * sign t u) = sign (s != t) (u != v) := by
  rw [turn,turn,show (v != u) = (u != v) by simp [bne_comm]]
  cases s <;> cases t <;> cases u <;> cases v <;> norm_num [sign]

/-- The actual occupation, including the altered address β, is
returned before the second central command. Neither command table
is evaluated on the original address by assumption. -/
theorem paired (m enabled : Bool) (h : Bool → Bool)
    (answer issued : Bool → Bool) (ac : Bool × Bool) :
    let u := enabled && h m
    let z := pass_pair u ac
    let update := fun k : Bool → Bool => marked k (answer z.1) (issued z.1)
    let v := enabled && update h m
    let mid := pass_pair v z
    let z' := pass_pair (enabled && update h m) mid
    let h' := marked (update h) (answer z'.1) (issued z'.1)
    z' = z ∧ h' = h ∧ pass_pair (enabled && h' m) z' = ac := by
  have idem (i : Bool) (a : Bool × Bool) : pass_pair i (pass_pair i a) = a := by
    cases i <;> rfl
  dsimp only
  rw [idem,Borrowed.again,idem]
  exact ⟨rfl,rfl,rfl⟩

variable {I : Type} {q : I → Reading} (r : Run q) (d : Contact)
  (p : ∀ j, Order (q j))

theorem follows (x : r.X) (s t : Bool) :
    let u := first (r.hit x)
    let v := last (r.hit x) p
    sign s u * sign s v * (sign t v * sign t u) =
      sign (s != t) (r.flags d p x) := by
  dsimp only
  rw [two]
  have h : (first (r.hit x) != last (r.hit x) p) = r.flags d p x := by
    apply Bool.eq_iff_iff.mpr
    simp only [Run.flags,bne_iff_ne,d.compare]
  rw [h]

/-- The hidden physical state may be arbitrary, including the whole
other party.  Equal commands erase its change on every state. -/
theorem arbitrary {H : Type} (m : Memory H)
    (good : ∀ j, (p j).good) (x : r.X) (h : H) :
    m.test h (first (r.hit x)) (last (r.hit x) p) = h := by
  have eq := (controls (r.hit x) p).mpr
    (fun yes _ => good _ _ ((r.hit x).inside yes) _ _)
  rw [Memory.test,eq,m.undo]

end
end D0.Independent.Echo.Frame
