import PublicOrigin

/-! One joint experiment with a sound, possibly inconclusive witness
of unequal commands on a signed history. Neither a hidden memory nor
an added physical interaction is part of the abstract obstruction. -/
namespace D0.Independent.Echo
open Finset Joint D0.Foundation.VerifiabilityNecessity D0GRExecution
noncomputable section

/-- Two distinct control states are tested on an occupied AB target.
No simultaneous physical accessibility follows from the abstract
D0 verification contract. -/
structure Contact where
  P : VerificationProtocol
  M : VerificationContract P
  send : Bool → P.State
  action : P.State → Bool × Bool
  observed : ∀ i, action (send i) = pass_pair i (false,true)
  l : P.Line
  c : P.Catalogue

namespace Contact
variable (d : Contact)

theorem distinct : Function.Injective d.send := by
  intro a b eq
  have e := congrArg d.action eq
  rw [d.observed,d.observed] at e
  cases a <;> cases b <;> simp_all [pass_pair]

def check (x y : Bool) :=
  d.P.compare d.l d.c (d.P.record (d.send x)) (d.P.record (d.send y))

theorem compare (x y : Bool) : d.check x y = true ↔ x ≠ y := by
  rw [check,d.M.correct,decide_eq_true_eq]
  exact not_congr d.distinct.eq_iff

end Contact

/-- Two components of one joint readout confirm the history and
answer zero or one about the preparation. All other outcomes can be
forgotten. A false positive at e would change the test. -/
structure RecordTest (X : Type) where
  E : Type
  [normed : NormedAddCommGroup E]
  [inner : InnerProductSpace ℝ E]
  branch : Bool → X → E

attribute [instance] RecordTest.normed RecordTest.inner

namespace RecordTest
variable {X : Type} [Fintype X] (t : RecordTest X) (s : Gate) (w : X → ℝ)

def click (x : X) := ‖t.branch false x‖^2 + ‖t.branch true x‖^2

def miss :=
  s.a^2 * ‖coherent w (t.branch false)‖^2 +
  s.b^2 * ‖coherent w (t.branch true)‖^2

theorem bound : s.b^2 * (‖coherent w (t.branch false)‖^2 +
    ‖coherent w (t.branch true)‖^2) ≤ t.miss s w := by
  rw [miss,mul_add]
  exact add_le_add_left (mul_le_mul_of_nonneg_right s.ordered (sq_nonneg _)) _

theorem absent (sure : t.miss s w ≤ 0) (i : Bool) :
    coherent w (t.branch i) = 0 := by
  have e := t.bound s w
  have z := le_of_mul_le_mul_left
    ((e.trans sure).trans_eq (mul_zero (s.b^2)).symm) (sq_pos_of_pos s.pos)
  cases i
  · exact norm_eq_zero.mp (sq_eq_zero_iff.mp (by
      linarith only [z,sq_nonneg ‖coherent w (t.branch false)‖,
        sq_nonneg ‖coherent w (t.branch true)‖]))
  · exact norm_eq_zero.mp (sq_eq_zero_iff.mp (by
      linarith only [z,sq_nonneg ‖coherent w (t.branch false)‖,
        sq_nonneg ‖coherent w (t.branch true)‖]))

def names (x : X) := ∀ i y, y ≠ x → t.branch i y = 0

theorem point {x : X} (signed : t.names x) (i : Bool) :
    coherent w (t.branch i) = w x • t.branch i x := by
  unfold coherent
  exact sum_eq_single_of_mem x (mem_univ _) fun y _ ne => by rw [signed _ y ne,smul_zero]

theorem detection {x : X} (signed : t.names x) :
    s.b^2 * w x ^ 2 * t.click x ≤ t.miss s w := by
  have e := t.bound s w
  simp only [t.point w signed,norm_smul,mul_pow,Real.norm_eq_abs,sq_abs] at e
  exact le_trans (by rw [click]; exact le_of_eq (by ring)) e

theorem no_click {x : X} (signed : t.names x) (sure : t.miss s w ≤ 0)
    (live : w x ≠ 0) : ¬ 0 < t.click x := by
  intro yes
  exact not_lt_of_ge ((t.detection s w signed).trans sure)
    (mul_pos (mul_pos (sq_pos_of_pos s.pos) (sq_pos_of_ne_zero live)) yes)

end RecordTest

variable {X : Type} [Fintype X] (w : X → ℝ) (s : Gate)

/-- The physical assumption is coverage by a compatible signed
challenge. Different histories may be checked on different repetitions.
The charged histories, preparation and old question are common. -/
def covered (flag : X → Bool) :=
  ∀ x, flag x = true → ∃ t : RecordTest X,
    t.names x ∧ t.miss s w ≤ 0 ∧ 0 < t.click x

theorem excluded (flag : X → Bool) (live : ∀ x, w x ≠ 0) :
    covered w s flag ↔ ∀ x, flag x ≠ true := by
  constructor
  · intro h x e
    obtain ⟨t,signed,sure,yes⟩ := h x e
    exact t.no_click s w signed sure (live x) yes
  · intro h x e
    exact (h x e).elim

end
end D0.Independent.Echo
