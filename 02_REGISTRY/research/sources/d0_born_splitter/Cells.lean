import Precision

/-! The open cell determines all intensity values which can be approached
by finite words with the same record. Endpoints need not be attainable. -/
set_option autoImplicit false
noncomputable section
open Filter Topology Finset
namespace D0Audit.Splitter
variable {I : Type} {n : ℕ}

def outer (k : ℤ) := 2*k.natAbs + 1
def cap (I : Type) : Tickets I := fun _ d i => outer (d i).1 ^ 2 + outer (d i).2 ^ 2

/-- Signed endpoints in units of 1/(2·3ⁿ). The inner endpoint at zero
is zero. The outer endpoint there can be taken on either side. -/
def edge (high : Bool) (k : ℤ) : ℤ :=
  if high then (if k < 0 then 2*k-1 else 2*k+1)
  else if k < 0 then 2*k+1 else if k = 0 then 0 else 2*k-1

theorem edge_bounds (high : Bool) (k : ℤ) :
    |edge high k - 2*k| ≤ 1 ∧
      (edge high k).natAbs = (if high then outer k else inner k) := by
  unfold edge outer inner
  cases high <;> simp only [Bool.false_eq_true, if_false, if_true] <;>
    simp only [abs_eq_max_neg] <;> split_ifs <;> omega

def point (n : ℕ) (high : Bool) (k : ℤ) : ℝ := (edge high k : ℝ) / (2*3^n)

def face (n : ℕ) (high : Bool) (z : I → ℂ) (i : I) : ℂ :=
  ⟨point n high (digit n (z i).re), point n high (digit n (z i).im)⟩

theorem point_distance (high : Bool) (k : ℤ) (n : ℕ) :
    |(3:ℝ)^n * point n high k - k| ≤ 1/2 := by
  have h : |(edge high k : ℝ) - 2*k| ≤ 1 := by exact_mod_cast (edge_bounds high k).1
  rw [point, show (3:ℝ)^n * (edge high k / (2*3^n)) = edge high k / 2 by field_simp]
  rw [abs_le] at h ⊢
  constructor <;> linarith

theorem point_square (high : Bool) (k : ℤ) (n : ℕ) :
    point n high k ^ 2 =
      ((if high then outer k else inner k : ℕ) : ℝ)^2 / (budget n : ℝ) := by
  rw [← (edge_bounds high k).2]
  have val : ((edge high k).natAbs : ℝ) = |(edge high k : ℝ)| := by
    rw [← Int.cast_natCast, Int.natCast_natAbs, Int.cast_abs]
  rw [val,sq_abs,point,div_pow,budget]
  push_cast
  rfl

theorem face_power (n : ℕ) (high : Bool) (z : I → ℂ) (i : I) :
    sq (face n high z i) = paid (if high then cap I else allot I) n z i := by
  rw [sq,Complex.sq_norm,Complex.normSq_apply,← pow_two,← pow_two]
  simp only [face,point_square]
  cases high <;> simp [paid,cap,allot,record,add_div]

theorem cap_ge (n : ℕ) (z : I → ℂ) (i : I) :
    sq (z i) ≤ paid (cap I) n z i := by
  have bound (x : ℝ) : x^2 ≤ point n true (digit n x) ^ 2 := by
    apply sq_le_sq.mpr
    have h := digit_range n x
    have edge_eq : |(edge true (digit n x) : ℝ)| = 2 * |(digit n x : ℝ)| + 1 := by
      rw [← Int.cast_abs, ← Int.natCast_natAbs, (edge_bounds true _).2]
      simp only [if_true,outer]
      rw [Int.natCast_add, Int.natCast_mul, Int.natCast_natAbs]
      push_cast
      rfl
    rw [point,abs_div,edge_eq,abs_of_pos (by positivity : (0:ℝ) < 2*3^n),
      le_div_iff₀ (by positivity)]
    obtain ⟨l,u⟩ := h
    have d := le_abs_self (digit n x : ℝ)
    have e := neg_le_abs (digit n x : ℝ)
    rcases le_total 0 x with hx|hx
    · rw [abs_of_nonneg hx]
      linarith
    rw [abs_of_nonpos hx]
    linarith
  rw [← show sq (face n true z i) = paid (cap I) n z i from face_power n true z i]
  simp only [sq,Complex.sq_norm,Complex.normSq_apply,← pow_two,face]
  exact add_le_add (bound _) (bound _)

def InDigit (n : ℕ) (k : ℤ) (x : ℝ) : Prop := |(3:ℝ)^n*x - k| < 1/2

def InCell (n : ℕ) (z w : I → ℂ) : Prop :=
  ∀ i, InDigit n (digit n (z i).re) (w i).re ∧ InDigit n (digit n (z i).im) (w i).im

theorem integral_cell {z : I → ℂ} (inside : ∀ j, IntegralPair (z j)) (n : ℕ) :
    InCell n z z := by
  have h (x : ℝ) (ix : IsIntegral ℤ x) : InDigit n (digit n x) x := by
    rw [InDigit, abs_lt]
    constructor <;> linarith [strict_digit ix n,(digit_range n x).2]
  exact fun j => ⟨h _ (inside j).1,h _ (inside j).2⟩

theorem InDigit.eventually {k : ℤ} {x : ℝ} (h : InDigit n k x) :
    ∀ᶠ y in 𝓝 x, digit n y = k := by
  have cont : Continuous (fun y : ℝ => |(3:ℝ)^n*y-k|) := by fun_prop
  filter_upwards [(cont.tendsto x).eventually (gt_mem_nhds h)] with y hy
  apply Int.floor_eq_iff.mpr
  change |(3:ℝ)^n*y-k| < 1/2 at hy
  rw [abs_lt] at hy
  constructor <;> linarith

theorem InCell.eventually [Fintype I] {z w : I → ℂ} (h : InCell n z w)
    {f : ℕ → I → ℂ} (lim : ∀ j, Tendsto (fun k => f k j) atTop (𝓝 (w j))) :
    ∀ᶠ k in atTop, record n (f k) = record n z := by
  refine ((eventually_all (p := fun j k => record n (f k) j = record n z j)).mpr ?_).mono
    (fun _ eq => funext eq)
  intro j
  filter_upwards [((Complex.continuous_re.tendsto _).comp (lim j)).eventually (h j).1.eventually,
    ((Complex.continuous_im.tendsto _).comp (lim j)).eventually (h j).2.eventually] with k re im
  exact Prod.ext re im

end D0Audit.Splitter
