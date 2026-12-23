import CheckFlow
import OneReturn

/-! The retained A row of a fresh birth for a general environment.
The output may contain arbitrary records, phases and refusal flags.
No detector calibration or probabilities of individual outcomes enter
the zero test. -/
namespace D0.Independent.Paths.Tree
open Finset
noncomputable section

variable {X E : Type} [NormedAddCommGroup E] [NormedSpace ℝ E]
  (f : X → E)

def top : Tree X → E
  | leaf x => f x
  | node c l r => c.a • top l + c.b • top r

def light : Tree X → ℝ
  | leaf _ => 0
  | node c l r => light l + light r + c.b^2 * ‖c.a • top f r - c.b • top f l‖^2

variable (t : Tree X)

theorem positive_light : 0 ≤ t.light f := by
  induction t with
  | leaf => exact le_rfl
  | node _ _ _ l r => rw [light]; positivity

theorem zero_light {w : X → ℝ} {z : ℝ} (start : t.fromRoot w z)
    (off : t.light f = 0) {u : E} (eq : t.top f = z • u) :
    t.all (fun x => f x = w x • u) := by
  induction t generalizing z with
  | leaf x =>
    change w x = z at start
    change f x = w x • u
    rwa [start]
  | node c l r lo hi =>
    have sep := c.right
    rw [light,add_eq_zero_iff_of_nonneg
      (add_nonneg (l.positive_light _) (r.positive_light _)) (by positivity),
      add_eq_zero_iff_of_nonneg (l.positive_light _) (r.positive_light _),
      mul_eq_zero] at off
    have rel : c.a • r.top f = c.b • l.top f :=
      sub_eq_zero.mp (norm_eq_zero.mp (sq_eq_zero_iff.mp (off.2.resolve_left
        (pow_ne_zero _ sep.ne'))))
    rw [top] at eq
    constructor
    · apply lo start.1 off.1.1
      rw [mul_smul,← eq,smul_add,smul_comm c.a c.b,rel,smul_smul,smul_smul,
        ← add_smul,← sq,← sq,c.one,one_smul]
    apply hi start.2 off.1.2
    rw [mul_smul,← eq,smul_add,smul_comm c.b c.a,← rel,smul_smul,smul_smul,
      ← add_smul,← sq,← sq,c.one,one_smul]

theorem unlit {w : X → ℝ} (u : E) {z : ℝ} (start : t.fromRoot w z)
    (ready : t.all (fun x => f x = w x • u)) :
    t.light f = 0 ∧ t.top f = z • u := by
  induction t generalizing z with
  | leaf x => exact ⟨rfl,(show f x = w x • u from ready).trans
      (congrArg (fun r : ℝ => r • u) start)⟩
  | node c l r lo hi =>
    obtain ⟨e,j⟩ := lo start.1 ready.1
    obtain ⟨g,k⟩ := hi start.2 ready.2
    rw [light,e,g,j,k,top,j,k]
    constructor
    · simp [mul_smul,smul_comm c.a c.b]
    simp only [mul_smul]
    rw [smul_smul,smul_smul c.b c.b,← add_smul,← sq,← sq,c.one,one_smul]

theorem every (p : X → Prop) (v : ∀ x, p x) : t.all p := by
  induction t with
  | leaf x => exact v x
  | node _ _ _ a b => exact ⟨a,b⟩

theorem energy {w v : X → ℝ} {c : ℝ} (h : ∀ x, w x = v x * c) :
    t.total w = t.total v * c^2 := by
  induction t with
  | leaf x => rw [total,total,h,mul_pow]
  | node _ _ _ a b => rw [total,total,a,b,add_mul]

theorem weight {w : X → ℝ} {z : ℝ} (b : t.fromRoot w z) : t.total w = z^2 := by
  induction t generalizing z with
  | leaf x => rw [total,show w x = z from b]
  | node c l r lo hi =>
    rw [total,lo b.1,hi b.2,mul_pow,mul_pow,← add_mul,c.one,one_mul]

end
end D0.Independent.Paths.Tree
