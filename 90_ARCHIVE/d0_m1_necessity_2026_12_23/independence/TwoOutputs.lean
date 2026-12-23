import ControlQuestion

/-! The two outcomes are returned by a single calibrated instrument.
All signed names are tested on their individual preparations. This
module proves the bound on every isometry with these output rows,
including arbitrary hidden output coordinates. -/
namespace D0.Independent.Echo
open Finset Joint D0.GRFinish
noncomputable section

variable {X : Type} [Fintype X]

def basis (u v : ℝ) (w : X → ℝ) : Option X → ℝ
  | none => u
  | some x => v * w x

def markedWord (d : X → Bool) : Option X → Bool
  | none => false
  | some x => d x

structure Instrument (d : X → Bool) where
  Y : Type
  [ny : NormedAddCommGroup Y]
  [iy : InnerProductSpace ℝ Y]
  amp : Bool → Bool → Option X → Y
  fixed : ∀ i b z, markedWord d z ≠ i → amp i b z = 0
  full : ∀ f : Option X → ℝ,
    (∑ i : Bool, ∑ b : Bool, ‖coherent f (amp i b)‖^2) = ∑ z, f z ^ 2

attribute [instance] Instrument.ny Instrument.iy

namespace Instrument
variable {d : X → Bool} (q : Instrument d) (s : Gate) (w : X → ℝ)

def mass (d : X → Bool) (w : X → ℝ) := ∑ x, if d x then w x^2 else 0

def errors := ∑ i : Bool,
  (‖coherent (basis s.a s.b w) (q.amp i true)‖^2 +
    ‖coherent (basis (-s.b) s.a w) (q.amp i false)‖^2)

theorem vanishes (b : Bool) : q.amp true b none = 0 :=
  q.fixed _ _ _ (by simp [markedWord])

def flag : RecordTest X :=
  ⟨q.Y,fun i x => q.amp true i (some x)⟩

theorem reduce (u v : ℝ) (b : Bool) :
    coherent (basis u v w) (q.amp true b) = v • coherent w (q.flag.branch b) := by
  simp only [coherent,Fintype.sum_option,basis,q.vanishes,smul_zero,zero_add,
    mul_smul,Finset.smul_sum]
  rfl

theorem paid : q.flag.miss s w ≤ q.errors s w := by
  have h := single_le_sum (s := (univ : Finset Bool))
    (f := fun i => ‖coherent (basis s.a s.b w) (q.amp i true)‖^2 +
      ‖coherent (basis (-s.b) s.a w) (q.amp i false)‖^2)
    (fun _ _ => add_nonneg (sq_nonneg _) (sq_nonneg _)) (mem_univ true)
  dsimp only at h
  rw [q.reduce,q.reduce] at h
  have fact (t : ℝ) (v : q.flag.E) : ‖t • v‖^2 = t^2 * ‖v‖^2 := by
    rw [norm_smul,mul_pow,Real.norm_eq_abs,sq_abs]
  refine le_trans (le_of_eq ?_) h
  unfold RecordTest.miss
  rw [add_comm]
  exact congrArg₂ (· + ·) (fact _ _).symm (fact _ _).symm

theorem occupied : ‖coherent w (q.flag.branch false)‖^2 +
    ‖coherent w (q.flag.branch true)‖^2 = mass d w := by
  let w' (x : X) := if d x then w x else 0
  have yes (b : Bool) : coherent (basis 0 1 w') (q.amp true b) =
      coherent w (q.flag.branch b) := by
    rw [q.reduce,one_smul]
    refine sum_congr rfl fun x _ => ?_
    unfold w'
    split
    · rfl
    · rename_i k
      have eq := q.fixed true b (some x) k
      change (0:ℝ) • q.amp true b (some x) = w x • q.amp true b (some x)
      rw [eq,smul_zero,smul_zero]
  have no (b : Bool) : coherent (basis 0 1 w') (q.amp false b) = 0 := by
    rw [coherent,Fintype.sum_option]
    simp only [basis,zero_smul,zero_add,one_mul]
    refine sum_eq_zero fun x _ => ?_
    unfold w'
    split
    · rename_i k
      rw [q.fixed _ _ _ (by simp [markedWord,k]),smul_zero]
    · exact zero_smul _ _
  have h := q.full (basis 0 1 w')
  simp only [Fintype.sum_bool,yes,no,norm_zero,Fintype.sum_option,basis,one_mul,
    zero_pow (by decide : 2 ≠ 0),add_zero,zero_add] at h
  rw [add_comm]
  simpa [w',mass,ite_pow] using h

theorem decisive : s.b^2 * mass d w ≤ q.errors s w := by
  rw [← q.occupied w]
  exact (q.flag.bound s w).trans (q.paid s w)

theorem forces (live : ∀ x, w x ≠ 0) (ok : q.errors s w ≤ 0) :
    ∀ x, d x ≠ true := by
  have h : mass d w ≤ 0 := le_of_mul_le_mul_left
    (by rw [mul_zero]; exact (q.decisive s w).trans ok) (sq_pos_of_pos s.pos)
  intro x eq
  have b := single_le_sum (s := univ) (f := fun j => if d j then w j^2 else 0)
    (fun _ _ => by dsimp only; split <;> positivity) (mem_univ x)
  dsimp only at b
  rw [if_pos eq] at b
  exact (sq_pos_of_ne_zero (live x)).not_ge (b.trans h)

end Instrument

namespace Use
variable (F : Family) (d : Contact) (s : Gate) (u : Application F)

def repeated (t : F.Tape) :=
  ∀ n, ∃ p, ∃ q : Instrument ((u t n).toRun.flags d p), q.errors s (u t n).w ≤ 0

theorem from_record (limits : F.Limits) (work : F.Work)
    (take : ∀ t, F.issued t → repeated F d s u t)
    (issue : ∀ t, F.liftCandidate t → (∀ n, (u t n).can d s) → F.issued t) :
    F.Conclusion := by
  refine compare F d s u limits work ?_ issue
  intro t real n
  obtain ⟨p,q,ok⟩ := take t real n
  refine ⟨p,?_⟩
  rw [excluded _ _ _ (u t n).live]
  exact q.forces s _ (u t n).live ok

variable {H : Type} [Fintype H] [DecidableEq H]

theorem from_memory (m : Memory H) (h : H) (seen : m.sees h)
    (r : ∀ t, History (Execution.ask F t))
    (limits : F.Limits) (work : F.Work)
    (take : ∀ t, F.issued t → ∃ p, (r t).repeats p m h s)
    (issue : ∀ t, F.liftCandidate t → (∃ p, (r t).repeats p m h s) → F.issued t) :
    F.Conclusion := by
  have eq (t) : (∃ p, (r t).repeats p m h s) ↔ F.tests t Reading.possible := by
    rw [(r t).iff_tables m h s seen]
    simp only [Family.tests,Execution.ask,Execution.Idx,Prod.forall]
  exact F.sameFamily limits
    ⟨fun t ht => (eq t).mp (take t ht),fun t lift ok => issue t lift ((eq t).mpr ok)⟩ work

end Use
end
end D0.Independent.Echo
