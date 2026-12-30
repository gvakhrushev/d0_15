import Meter

/-!
One prefix policy from any live history. It reads the next vertex but
does not use it to price the move. Its budget attains all horizons at once.
-/
noncomputable section
namespace D0.Meter
open D0.ScenePrice
open D0.Foundation.EndogenousActionQuantum

def target (q : Tape) := required q.balance q.zone q.depth
def solventAt (q : Tape) := Solvent q.balance q.zone q.depth
def request (v : ℕ → Vertex) (n : ℕ) : Prop :=
  ∀ i < n, (v i).1 ≠ (v (i+1)).1

variable (q : Tape) (v : ℕ → Vertex)

theorem rises (i : ℕ) : target q i ≤ target q (i+1) := by
  obtain ⟨t,ht,e⟩ := witness q.balance q.zone q.depth i
  unfold target
  rw [e]
  have mono := price_mono (q.zone t) (show q.depth-t+i ≤ q.depth-t+(i+1) by omega)
  exact (Nat.add_le_add_left mono _).trans
    (from_cut q.balance q.zone q.depth ht (i+1))

def offer (i : ℕ) : Move := (v (i+1), target q (i+1) - target q i)
def plan : ℕ → List Move
  | 0 => []
  | i+1 => plan i ++ [offer q v i]

structure Track (i : ℕ) (r : Tape) : Prop where
  count : r.depth = q.depth + i
  kept : ∀ t ≤ q.depth, r.balance t = q.balance t ∧ r.zone t = q.zone t
  added : ∀ j ≤ i, r.balance (q.depth+j) = target q j ∧ r.point (q.depth+j) = v j

variable {q v} {i : ℕ} {r : Tape}

theorem initial_track (paid : solventAt q) (root : q.point q.depth = v 0) :
    Track q v 0 q := by
  refine ⟨rfl, fun _ _ => ⟨rfl,rfl⟩, ?_⟩
  intro j hj
  have : j = 0 := by omega
  subst j
  exact ⟨(at_cut _ _ _ paid).symm, root⟩

theorem Track.finish_bill (h : Track q v i r) : r.now = target q i := by
  rw [Tape.now,h.count]
  exact (h.added i le_rfl).1

theorem Track.after (h : Track q v i r) :
    r.now + (offer q v i).2 = target q (i+1) := by
  rw [h.finish_bill]
  exact Nat.add_sub_of_le (rises q i)

theorem Track.cover (h : Track q v i r) (edge : (v i).1 ≠ (v (i+1)).1) :
    permitted r (offer q v i) := by
  apply (equivalence _ _).mpr
  constructor
  · rw [Tape.zone,h.count,(h.added i le_rfl).2]
    exact edge
  · intro t ht
    rw [h.after,h.count]
    by_cases early : t ≤ q.depth
    · rw [(h.kept t early).1, (h.kept t early).2,
        show q.depth+i+1-t = q.depth-t+(i+1) by omega]
      exact from_cut _ _ _ early _
    · have depth := h.count
      let j := t-q.depth
      have hj : 0 < j := Nat.sub_pos_of_lt (by omega)
      have cut : q.depth+j = t := Nat.add_sub_of_le (by omega)
      have hpaid := (h.added j (by omega)).1
      rw [cut] at hpaid
      rw [hpaid,show q.depth+i+1-t = i+1-j by omega]
      have bound := supports_later q.balance q.zone q.depth hj (i+1-j) (r.zone t)
      rw [Nat.add_sub_of_le (show j ≤ i+1 by omega)] at bound
      exact bound

theorem Track.keep (h : Track q v i r) :
    Track q v (i+1) (post r (offer q v i)) := by
  have depth := h.count
  refine ⟨by simp [post,depth,Nat.add_assoc],?_,?_⟩
  · intro t ht
    have k : t ≤ r.depth := by omega
    simpa only [post,Tape.zone,if_pos k] using (h.kept t ht)
  · intro j hj
    by_cases old : j ≤ i
    · have k : q.depth+j ≤ r.depth := by omega
      simpa only [post,if_pos k] using h.added j old
    · have eq : j = i+1 := by omega
      have k : ¬ q.depth+j ≤ r.depth := by omega
      simp only [post,if_neg k]
      rw [eq]
      exact ⟨h.after,rfl⟩

theorem live (paid : solventAt q) (root : q.point q.depth = v 0)
    (path : request v i) : device.executable q (plan q v i) ∧
      Track q v i (finish q (plan q v i)) := by
  induction i with
  | zero => exact ⟨trivial, initial_track paid root⟩
  | succ i ih =>
    obtain ⟨go,same⟩ := ih (fun t ht => path t (by omega))
    have ok := same.cover (path i (by omega))
    rw [plan]
    have ext := device.executable_append q (plan q v i) [offer q v i]
    refine ⟨ext.mpr ⟨go,ok,trivial⟩,?_⟩
    have now : finish q (plan q v i ++ [offer q v i]) =
        post (finish q (plan q v i)) (offer q v i) :=
      device.run_append q (plan q v i) [offer q v i]
    rw [now]
    exact same.keep

theorem attained (paid : solventAt q) (root : q.point q.depth = v 0)
    (path : request v i) :
    device.totalPrice q (plan q v i) = (bill q.balance q.zone q.depth i : ℝ) := by
  have cum := (live paid root path).2.finish_bill
  have e : (finish q (plan q v i)).now = q.now + bill q.balance q.zone q.depth i :=
    cum.trans (account q.balance q.zone q.depth i).symm
  have e' : ((finish q (plan q v i)).now : ℝ) = (q.now : ℝ) + bill q.balance q.zone q.depth i := by
    exact_mod_cast e
  rw [ledger] at e'
  exact add_left_cancel e'

/-- The input specifies an arbitrary lawful request. The competing
orders may be unrelated, longer and paid on a different clock. -/
def original (paid : solventAt q) (root : q.point q.depth = v 0)
    (path : request v i) : ProspectiveExecution device where
  initial := q
  goal := fun r : Tape => q.depth+i ≤ r.depth
  chosen := plan q v i
  chosen_executable := (live paid root path).1
  chosen_goal := le_of_eq (live paid root path).2.count.symm
  optimal := by
    intro other executable ends
    exact (attained paid root path).le.trans (lower (l := other) paid executable ends)

/-- Starting the same plan with no unpaid reset gives a tariff which
uses only the first vertex and the tick index. -/
theorem cost_fresh (root : q.point q.depth = v 0)
    (path : request v i)
    (fresh : q.depth = 0) (zero : q.now = 0) :
    device.totalPrice q (plan q v i) = (price (v 0).1 i : ℝ) := by
  have paid : solventAt q := by
    intro t ht
    have : t = q.depth := by omega
    simp [this]
  have h : q.zone 0 = (v 0).1 := by
    rw [← root, Tape.zone, fresh]
  rw [attained paid root path, bill, required, fresh]
  rw [Tape.now, fresh] at zero
  simp [h,zero]

#print axioms rises
#print axioms live
#print axioms attained
#print axioms original
#print axioms cost_fresh

end D0.Meter
