import OneScore

/-! One Bernoulli trial from two independent preparations. One pair
of golden letters per preparation chooses between reference and actual
record. AA and BB never score. No conditioning on accepted draws. -/
namespace D0.Independent.Echo.Born
open D0.Foundation.VerifiabilityNecessity Finset
noncomputable section

structure Port (X : Type) where
  P : VerificationProtocol
  M : VerificationContract P
  word : X → P.State
  one : Function.Injective word
  line : P.Line
  catalog : P.Catalogue

def binary : Port Bool :=
  ⟨canonicalProtocol,canonicalProtocol_verifiable,id,Function.injective_id,false,PUnit.unit⟩

def chance (x : ℝ) (v : Bool) := if v then x else 1-x

theorem inject : Function.Injective chance := by
  intro a b h
  simpa [chance] using congrFun h true

namespace Port
variable {X : Type} [Fintype X] (r : Port X) (p q : X → ℝ)

def same := meet r.P r.word r.line r.catalog p q
def defect := distance r.P r.word r.line r.catalog p q

def win := (1-r.same p p) + r.same p q + r.same q p + (1-r.same q q)

theorem symmetry : r.same p q = r.same q p := by
  simp only [same,diagonal r.P r.M r.word r.one]
  exact sum_congr rfl fun _ _ => mul_comm _ _

theorem value : r.win p q = 2 - r.defect p q := by
  rw [win,r.symmetry q p]
  unfold defect same distance
  ring

theorem nonneg : 0 ≤ r.defect p q := by
  rw [defect,square _ r.M _ r.one]
  exact sum_nonneg fun _ _ => sq_nonneg _

theorem zero : r.defect p q = 0 ↔ p=q := by
  rw [← same_law r.P r.M r.word r.one r.line r.catalog]
  exact ⟨fun h => h.le, fun h => le_antisymm h (r.nonneg p q)⟩

end Port

inductive Method (d : Bill) where
  | one (raw : ∀ x, d.f x^2 ≤ 1)
  | two (port : Port (Option d.X))

variable (d : Bill) (u : Port (Option d.X)) (r y : ℝ)
def lateAnswer := (d.a*d.clock + d.b*y)/(d.a*d.clock + d.b*d.Z)

def paired := (d.a*d.b)^2 *
   (d.a * u.win d.birth d.stop +
    d.b * binary.win (chance (d.a+d.b*r)) (chance (lateAnswer d y)))

theorem paired_iff : 2*(d.a*d.b)^2 ≤ paired d u r y ↔
    d.birth = d.stop ∧ d.a+d.b*r = lateAnswer d y := by
  rw [paired, mul_comm 2, mul_le_mul_iff_right₀ (sq_pos_of_pos (mul_pos d.left d.right)),
    Port.value,Port.value,← Port.zero u,← show chance (d.a+d.b*r) = chance (lateAnswer d y) ↔
      d.a+d.b*r = lateAnswer d y from inject.eq_iff,← Port.zero binary]
  generalize ha : u.defect d.birth d.stop = a
  generalize hb : binary.defect (chance (d.a+d.b*r)) (chance (lateAnswer d y)) = b
  have na := (u.nonneg _ _).trans_eq ha
  have nb := (binary.nonneg _ _).trans_eq hb
  have plus := d.full
  constructor
  · intro h
    have z : d.a*a + d.b*b ≤ 0 := by linarith only [plus,h]
    have x : d.a*a ≤ 0 := (le_add_of_nonneg_right (mul_nonneg d.right.le nb)).trans z
    have w : d.b*b ≤ 0 := (le_add_of_nonneg_left (mul_nonneg d.left.le na)).trans z
    exact ⟨le_antisymm (nonpos_of_mul_nonpos_right x d.left) na,
      le_antisymm (nonpos_of_mul_nonpos_right w d.right) nb⟩
  rintro ⟨rfl,rfl⟩
  linarith only [plus]

theorem at_stop (h : d.birth = d.stop) : d.Z = 1 ∧ ∀ x, d.f x^2 = 1 := by
  have e : d.a = d.early := congrFun h none
  have hz := d.positive
  have a := d.left
  have b := d.right
  rw [Bill.early, eq_div_iff (by positivity)] at e
  have one := mul_left_cancel₀ a.ne' (e.trans (mul_one d.a).symm)
  have z : d.Z=1 := mul_left_cancel₀ b.ne' (show d.b*d.Z = d.b*1 by
    linarith only [one,d.full])
  refine ⟨z,fun x => ?_⟩
  have eq := congrFun h (some x)
  simp only [Bill.birth,Bill.stop,z,mul_one,d.full,div_one] at eq
  apply mul_left_cancel₀ (mul_pos b (d.support x)).ne'
  exact eq.symm.trans (mul_one _).symm

end
end D0.Independent.Echo.Born
