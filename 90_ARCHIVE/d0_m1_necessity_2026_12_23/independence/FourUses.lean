import SingleCall
import RowLoss

/-! Four forward uses on a common memory. Each middle pair is tested
on its actual input. The old receiver is calibrated only at the end. -/
namespace D0.Independent.Echo.Single
open D0.GRFinish D0GRExecution Finset
noncomputable section

structure Trial {I : Type} (q : I → Reading) extends Issue q where
  H : Type
  [hn : NormedAddCommGroup H]
  [hi : InnerProductSpace ℂ H]
  E : Type
  [en : NormedAddCommGroup E]
  [ei : InnerProductSpace ℂ E]
  seed : X → H
  unitSeed : ∀ x, ‖seed x‖ = 1
  step : X → Bool → H →ₗᵢ[ℂ] H
  read : X → H →ₗᵢ[ℂ] E
  receipt : E
  given : ‖receipt‖ = 1

attribute [instance] Trial.hn Trial.hi Trial.en Trial.ei

namespace Trial
local instance forget (E : Type) [NormedAddCommGroup E] [InnerProductSpace ℂ E] :
    InnerProductSpace ℝ E := InnerProductSpace.rclikeToReal ℂ E
variable {I : Type} {q : I → Reading} (b : Trial q) (g : Gate)

def flank (x : b.X) := b.step x (first (b.hit x))
def start (x : b.X) := b.flank x (b.seed x)

def out (x : b.X) (t : Bool) :=
  b.read x (b.flank x (b.step x t (b.step x t (b.start x))))

def base (x : b.X) := b.out x (first (b.hit x))
def blank := ∀ x, b.base x = b.receipt

theorem clean (x : b.X) (t : Bool) : ‖b.out x t‖ = 1 := by simp [out,start,b.unitSeed]

def distinct (x : b.X) :=
  ∃ y, ‖y‖ = 1 ∧ reverse (b.step x true) (b.step x false) (g.b^2) (b.start x) y ≠ 0

theorem contrast (x : b.X) : b.distinct g x ↔ b.out x true ≠ b.out x false := by
  have small := sq_pos_of_pos g.pos
  have hole : g.b^2 < 1 := by linarith only [g.one,g.ordered,small]
  rw [distinct,single _ _ _ _ small hole (by simp [start,b.unitSeed])]
  simp only [out,ne_eq,(b.read x).injective.eq_iff,(b.flank x).injective.eq_iff]

/-- An actual disabled sibling can fix the same reference without
assuming it in advance on the possibly erroneous branch. -/
def linked (x : b.X) :=
  b.base x = b.receipt ∨ ∃ y, (b.hit y).enabled = false ∧ b.base x = b.base y

def covers :=
  ∀ j i, ∀ hi : i ∉ (q j).last, ∀ t m, ∃ x h,
    b.hit x = ⟨j,i,t,m,h,true,true,fun _ => hi⟩ ∧ b.distinct g x ∧ b.linked x

variable (p : ∀ j, Order (q j))

def vector (x : b.X) := b.out x (last (b.hit x) p)
def error := lost g b.w b.receipt (b.vector p)
def can := ∃ p, b.error g p = 0

theorem exact_row :
    b.error g p = 0 ↔ ∀ x, b.vector p x = b.receipt :=
  all _ _ _ _ b.unit b.given (fun x => b.clean x _) b.live

theorem neutral (ok : b.error g p = 0) {x : b.X} (matchRef : b.linked x) :
    b.base x = b.receipt := by
  rcases matchRef with e|⟨y,off,k⟩
  · exact e
  have same := (controls (b.hit y) p).mpr (by simp [off])
  rw [k,base,same]
  exact (b.exact_row g p).mp ok y

theorem coincide (ok : b.error g p = 0) {x : b.X} (see : b.distinct g x)
    (same : b.linked x) : first (b.hit x) = last (b.hit x) p := by
  have a : b.out x (first (b.hit x)) = b.out x (last (b.hit x) p) :=
    (b.neutral g p ok same).trans ((b.exact_row g p).mp ok x).symm
  have ne := (b.contrast g x).mp see
  cases h : first (b.hit x) <;> cases k : last (b.hit x) p <;>
    simp [h,k,ne,Ne.symm ne] at a ⊢

theorem requires_good (enough : b.covers g) (ok : b.error g p = 0) :
    ∀ j, (p j).good := by
  intro j i hi t m
  obtain ⟨x,_,hit,yes,same⟩ := enough j i hi t m
  have k := b.coincide g p ok yes same
  rw [controls,hit] at k
  exact k rfl rfl

theorem iff_good (good : ∀ j, (p j).good) : b.error g p = 0 ↔ b.blank := by
  rw [exact_row]
  have k (x : b.X) : b.vector p x = b.base x := by
    have same := (controls (b.hit x) p).mpr
      (fun a _ => good _ _ ((b.hit x).inside a) _ _)
    rw [vector,base,same]
  simp only [k,blank]

theorem available (enough : b.covers g) : b.can g ↔ b.blank ∧ ∀ j, (q j).possible := by
  simp only [can,← order_iff,Classical.skolem]
  constructor
  · rintro ⟨p,ok⟩
    have good := b.requires_good g p enough ok
    exact ⟨(b.iff_good g p good).mp ok,p,good⟩
  rintro ⟨ok,p,good⟩
  exact ⟨p,(b.iff_good g p good).mpr ok⟩

end Trial
end
end D0.Independent.Echo.Single
