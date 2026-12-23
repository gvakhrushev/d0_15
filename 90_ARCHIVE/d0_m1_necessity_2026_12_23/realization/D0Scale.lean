import D0Measurement

/-! Normalize the *same* reading. The count scale is U/32 per polarity.
The size identity uses the fixed window N_D=(n/16)^4. No claim is made
about an arbitrary window or a freely chosen normalization. -/
namespace D0.Response
open D0.GRFinish
noncomputable section

structure Scale (q : Reading) where
  n : ℝ
  unit : ℝ
  pos : 0 < unit
  slots : (q.size : ℝ) = 18*n^12*unit

variable {q : Reading} (z : Scale q)

def Scale.response (z : Scale q) := ((q.right.card : ℝ)-q.left.card)/z.unit

def proportion (q : Reading) (s : Mask) : ℝ :=
  ((q.last ∪ s q.size).card : ℝ) / q.size

theorem price_band (s : Mask) (hq : 0 < q.size) :
    (wired q s).returns ↔ |z.response| ≤ 18*z.n^12*proportion q s := by
  have pos : 0 < (q.size : ℝ) := by exact_mod_cast hq
  have eq : 18*z.n^12*proportion q s = ((q.last ∪ s q.size).card : ℝ) / z.unit := by
    unfold proportion
    have h := z.slots
    have t := z.pos
    field_simp
    nlinarith only [congrArg (fun a : ℝ => a*((q.last ∪ s q.size).card : ℝ)) h]
  rw [wired_iff, eq, Scale.response, abs_div,abs_of_pos z.pos,div_le_div_iff_of_pos_right z.pos,
    abs_le]
  constructor
  · rintro ⟨a,b⟩
    have A : (q.left.card : ℝ) ≤ q.right.card + (q.last ∪ s q.size).card := by exact_mod_cast a
    have B : (q.right.card : ℝ) ≤ q.left.card + (q.last ∪ s q.size).card := by exact_mod_cast b
    constructor <;> linarith only [A,B]
  · rintro ⟨a,b⟩
    have A : (q.left.card : ℝ) ≤ q.right.card + (q.last ∪ s q.size).card := by linarith
    have B : (q.right.card : ℝ) ≤ q.left.card + (q.last ∪ s q.size).card := by linarith
    exact ⟨by exact_mod_cast A,by exact_mod_cast B⟩

/-- Centred trace of the two issued gradient components for the quartic
profile. The harmonic part has zero continuum trace but a nonzero finite one. -/
def gx (x y d : ℝ) := 4*y+2*d*x+4*x^3-12*x*y^2
def gy (x y : ℝ) := 4*x+4*y^3-12*y*x^2
def finiteTrace (x y d h : ℝ) :=
  (gx (x+h) y d - gx (x-h) y d + (gy x (y+h) - gy x (y-h)))/(2*h)

theorem trace_exact (x y d h : ℝ) (p : 0 < h) :
    finiteTrace x y d h = 2*d+8*h^2 := by
  unfold finiteTrace gx gy
  field_simp
  ring

/-- One plane in the unrounded coframe variation. Product of the
adjugate factors with the changed inverse column, including the denominator. -/
theorem plane (c B delta a : ℝ) (ok : 1+delta*c ≠ 0) :
    (-delta*B)*(-a) - (1+delta*c)*(-delta*B/(1+delta*c))*a =
      2*delta*B*a := by field_simp; ring

/-- The two *separate* one-sided readings have this error bound.
The bound on the integer rounding is a physical input to this lemma. -/
theorem trace_bounds (x y d h s b : ℝ) (small : h ≤ 1/4) (p : 0 < h)
    (wide : 1 ≤ s) (err : |b - finiteTrace x y d h| ≤ 18*h^4/s) :
    2*d+6*h^2 ≤ b ∧ b ≤ 2*d+10*h^2 := by
  rw [trace_exact x y d h p] at err
  have loss : 18*h^4/s ≤ 2*h^2 := by
    rw [div_le_iff₀ (by linarith only [wide] : 0 < s)]
    have : 18*h^2 ≤ 2*s := by nlinarith
    nlinarith only [mul_le_mul_of_nonneg_right this (sq_nonneg h)]
  exact ⟨by linarith [(abs_le.mp err).1],by linarith [(abs_le.mp err).2]⟩

theorem distinguish (s : Mask) (hq : 0 < q.size) (x y d h k : ℝ)
    (small : h ≤ 1/4) (p : 0 < h) (wide : 1 ≤ k)
    (err : |(|z.response|) - finiteTrace x y d h| ≤ 18*h^4/k) (pos : 0 ≤ d)
    (ok : 2*d+10*h^2 ≤ 18*z.n^12*proportion q s) :
    z.response ≠ 0 ∧ (wired q s).returns ∧
    (18*z.n^12*proportion q none ≤ 2*d → ¬ (wired q none).returns) := by
  obtain ⟨lo,hi⟩ := trace_bounds x y d h k _ small p wide err
  have strict : 2*d < |z.response| := by nlinarith
  exact ⟨abs_pos.mp (by linarith),(price_band z s hq).mpr (hi.trans ok),
    fun low held => (not_lt_of_ge (((price_band z none hq).mp held).trans low)) strict⟩

end
end D0.Response
