import BornBit

/-! Exact noise threshold on one calibration input, including a
saturating pair of projections in the very same real plane. -/
namespace D0.Independent.Echo.Born
noncomputable section

structure Test where
  c : ℝ
  d : ℝ
  s : ℝ
  t : ℝ
  unit : c^2+d^2=1
  dp : 0 ≤ d
  heavy : d < c
  norm : s^2+t^2=1
  sp : 0 < s
  tp : 0 ≤ t

namespace Test
variable (g : Test)

def critical := (g.c-g.d)^2/2
def difference := 2*(g.c*g.s-g.d*g.t)^2-1
def ready := g.t^2 < g.critical

theorem threshold : 0 < g.difference ↔ g.ready := by
  let x := (g.c-g.d)*g.s
  let y := (g.c+g.d)*g.t
  have cp := g.dp.trans_lt g.heavy
  have pos : 0 < x+y :=
    add_pos_of_pos_of_nonneg (mul_pos (sub_pos.mpr g.heavy) g.sp)
      (mul_nonneg (add_nonneg cp.le g.dp) g.tp)
  have hi := add_pos_of_pos_of_nonneg (mul_pos (add_pos_of_pos_of_nonneg cp g.dp) g.sp)
      (mul_nonneg (sub_nonneg.mpr g.heavy.le) g.tp)
  have a : g.difference = (x-y)*((g.c+g.d)*g.s+(g.c-g.d)*g.t) := by
    unfold x y difference
    linear_combination (g.s^2+g.t^2)*g.unit + g.norm
  have b : 2*(g.critical-g.t^2) = (x-y)*(x+y) := by
    unfold x y critical
    linear_combination 2*g.t^2*g.unit - (g.c-g.d)^2*g.norm
  rw [a,show g.ready ↔ 0 < 2*(g.critical-g.t^2) by
    unfold ready
    constructor <;> intro h <;> linarith only [h], b]
  rw [mul_pos_iff_of_pos_right hi,mul_pos_iff_of_pos_right pos]

theorem angle (ok : g.ready) : 0 ≤ g.c*g.s-g.d*g.t := by
  have ts : g.t < g.s := by
    unfold ready critical at ok
    nlinarith only [ok,g.norm,g.unit,g.sp,g.tp,mul_nonneg g.dp (g.dp.trans_lt g.heavy).le]
  exact sub_nonneg.mpr (mul_le_mul g.heavy.le ts.le g.tp (g.dp.trans_lt g.heavy).le)

theorem separated (ok : g.ready) (A B : Effect) (right : g.s^2 ≤ A.a)
    (wrong : B.a ≤ g.t^2) :
    g.difference ≤ A.rate g.c g.d - B.rate g.c g.d := by
  have bound := A.lower g.c g.d g.s g.t g.sp g.tp g.norm g.dp (g.angle ok) right
  have other := B.other.lower g.c g.d g.s g.t g.sp g.tp g.norm g.dp (g.angle ok)
    (show g.s^2 ≤ 1-B.a by linarith only [wrong,g.norm])
  rw [B.complement g.c g.d g.unit] at other
  unfold difference
  linarith only [bound,other]

def worst : Effect where
  a := g.s^2
  b := g.t^2
  k := -g.s*g.t
  a0 := by positivity
  a1 := by nlinarith only [g.norm,sq_nonneg g.t]
  b0 := by positivity
  b1 := by nlinarith only [g.norm,sq_nonneg g.s]
  hit := le_of_eq (by ring)
  miss := by nlinarith only [g.norm]

theorem attained : g.worst.a = g.s^2 ∧ g.worst.other.a = g.t^2 ∧
    g.worst.rate g.c g.d - g.worst.other.rate g.c g.d = g.difference := by
  rw [Effect.complement _ _ _ g.unit]
  refine ⟨rfl,?_,?_⟩
  · change 1 - g.s^2 = g.t^2
    linarith only [g.norm]
  simp only [Effect.rate,worst,difference]
  ring

theorem uniform : (∀ A B : Effect, g.s^2 ≤ A.a → B.a ≤ g.t^2 →
    B.rate g.c g.d < A.rate g.c g.d) ↔ g.ready := by
  constructor
  · intro all
    rw [← threshold,← g.attained.2.2]
    exact sub_pos.mpr (all _ _ g.attained.1.ge g.attained.2.1.le)
  intro ok A B h k
  exact sub_pos.mp (((g.threshold).mpr ok).trans_le (g.separated ok A B h k))

end Test
end
end D0.Independent.Echo.Born
