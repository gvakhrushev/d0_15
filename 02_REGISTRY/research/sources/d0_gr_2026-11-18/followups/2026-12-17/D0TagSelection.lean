import Mathlib.Analysis.SpecialFunctions.Log.Basic
import Mathlib.Data.Matrix.Basic
import Mathlib.Data.Real.Basic
import Mathlib.Data.Real.Sqrt
import Mathlib.LinearAlgebra.Matrix.SchurComplement
import Mathlib.LinearAlgebra.Matrix.Trace
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Ring

/-!
Finite real selection.  X is the hidden part of the current cut, R is
the pulled-back next cut and S its live part.  The probe columns are the
marked inputs after removing the live components.  The assumptions that
identify these objects with a physical programme are external.
-/

open Matrix
namespace D0TagSelection

variable {n k : Type*} [Fintype n]

def Projection (X : Matrix n n ℝ) : Prop := Xᵀ = X ∧ X * X = X

/-- There is no nonzero orthogonal projection onto directions missed
by the reached records, the following live cut and all marked inputs. -/
def Covers (G S : Matrix n n ℝ) (Z : Matrix n k ℝ) : Prop :=
  ∀ Y : Matrix n n ℝ, Projection Y → G * Y = 0 → S * Y = 0 →
    Y * Z = 0 → Y = 0

/-- The defect test makes the unobserved exit itself a projection. -/
theorem exit_projection (X R : Matrix n n ℝ)
    (hx : Projection X) (hr : Projection R) (hc : X * R = R * X) :
    Projection (X - R * X) := by
  constructor
  · rw [transpose_sub, transpose_mul, hx.1, hr.1, hc]
  · have cut : X * (R * X) = R * X := by
      rw [← Matrix.mul_assoc, hc, Matrix.mul_assoc, hx.2]
    have stop : R * (X - R * X) = 0 := by
      rw [Matrix.mul_sub, ← Matrix.mul_assoc, hr.2, sub_self]
    rw [Matrix.sub_mul, Matrix.mul_assoc, Matrix.mul_sub X, hx.2, cut, stop, sub_zero]

/-- Exact local criterion, uniform over all next cuts containing S. -/
theorem cover_iff (G S : Matrix n n ℝ) (Z : Matrix n k ℝ) (hs : Projection S) :
    Covers G S Z ↔
    ∀ X R : Matrix n n ℝ, Projection X → Projection R → S * R = S →
      G * X = 0 → X * Z = 0 → X * R = R * X → X - R * X = 0 := by
  constructor
  · intro cover X R hx hr sr gx xz commute
    apply cover _ (exit_projection X R hx hr commute)
    · rw [Matrix.mul_sub, ← commute, ← Matrix.mul_assoc, gx, zero_mul, sub_zero]
    · rw [Matrix.mul_sub, ← Matrix.mul_assoc, sr, sub_self]
    · rw [Matrix.sub_mul, Matrix.mul_assoc, xz, Matrix.mul_zero, sub_zero]
  · intro uniform Y hy gy sy yz
    have ys : Y * S = 0 := by
      have z := congrArg Matrix.transpose sy
      rwa [transpose_mul, hy.1, hs.1, transpose_zero] at z
    have z := uniform Y S hy hs hs.2 gy yz (ys.trans sy.symm)
    rwa [sy, sub_zero] at z

/-- The entire matrix of the exit, including mixed entries, is unchanged. -/
theorem full_exit (E X R : Matrix n n ℝ) (hx : Projection X) (hr : Projection R)
    (h : X - R * X = 0) :
    (E + X) * ((E + X) - R * (E + X)) = E * (E - R * E) := by
  have rx : R * X = X := (sub_eq_zero.mp h).symm
  have xr : X * R = X := by
    have eq := congrArg Matrix.transpose rx
    rwa [transpose_mul, hx.1, hr.1] at eq
  rw [Matrix.mul_add, rx, add_sub_add_right_eq_sub, Matrix.add_mul,
      Matrix.mul_sub X, ← Matrix.mul_assoc, xr, sub_self, add_zero]

theorem gram_zero [Fintype k] (B : Matrix n k ℝ) : trace (B * Bᵀ) = 0 ↔ B = 0 := by
  constructor
  · intro eq
    simp only [Matrix.trace, diag_apply, Matrix.mul_apply, transpose_apply, ← sq] at eq
    have h := (Finset.sum_eq_zero_iff_of_nonneg
      (fun i _ => Finset.sum_nonneg (fun j _ => sq_nonneg (B i j)))).mp eq
    ext i j
    exact sq_eq_zero_iff.mp ((Finset.sum_eq_zero_iff_of_nonneg
      (fun k _ => sq_nonneg (B i k))).mp (h i (Finset.mem_univ i)) j (Finset.mem_univ j))
  · rintro rfl
    simp

theorem commutation (X R : Matrix n n ℝ) (hx : Projection X) (hr : Projection R)
    (eps : trace ((X - X*R*X) - (X - X*R*X)*(X - X*R*X)) = 0) :
    X * R = R * X := by
  let A := X*R*X
  have ax : A * X = A := by unfold A; rw [Matrix.mul_assoc, hx.2]
  have xa : X * A = A := by unfold A; rw [← Matrix.mul_assoc, ← Matrix.mul_assoc, hx.2]
  have sym : Aᵀ = A := by
    unfold A
    rw [transpose_mul, transpose_mul, hx.1, hr.1, ← Matrix.mul_assoc]
  have sq : (X - A) * (X - A) = X - A - (A - A * A) := by
    rw [Matrix.sub_mul, Matrix.mul_sub, Matrix.mul_sub, hx.2, xa, ax]
  have rr : X * R * (R * X) = A := by
    rw [← Matrix.mul_assoc, Matrix.mul_assoc X R R, hr.2]
  have ra : (X * R) * A = A * A := by
    calc
      _ = (X * R) * (X * A) := by rw [xa]
      _ = A * A := by rw [← Matrix.mul_assoc]
  have ar : A * (R * X) = A * A := by
    calc
      _ = (A * X) * (R * X) := by rw [ax]
      _ = A * A := by rw [Matrix.mul_assoc A, ← Matrix.mul_assoc X R X]
  have nz : (R * X - A)ᵀ = 0 := by
    apply (gram_zero _).mp
    rw [transpose_transpose, transpose_sub, transpose_mul, hx.1, hr.1, sym,
        Matrix.sub_mul, Matrix.mul_sub, Matrix.mul_sub, rr, ra, ar, sub_self, sub_zero]
    change trace ((X - A) - (X - A) * (X - A)) = 0 at eps
    rwa [sq, sub_sub_cancel] at eps
  have left := nz
  rw [transpose_sub, transpose_mul, hx.1, hr.1, sym, sub_eq_zero] at left
  have right := congrArg Matrix.transpose nz
  rw [transpose_transpose, transpose_zero, sub_eq_zero] at right
  exact left.trans right.symm

/-- The operational implication, with precisely the coverage assumption.
The columns of Z can include the square roots of the probe weights. -/
theorem measured_selection [Fintype k] (G S E X R : Matrix n n ℝ)
    (Z : Matrix n k ℝ) (c : ℝ) (pos : 0 < c) (cover : Covers G S Z)
    (hs : Projection S) (hx : Projection X) (hr : Projection R)
    (sr : S * R = S) (gx : G * X = 0)
    (eps : trace ((X - X*R*X) - (X - X*R*X)*(X - X*R*X)) = 0)
    (marks : c * trace ((X * Z) * (X * Z)ᵀ) = 0) :
    (E + X) * ((E + X) - R * (E + X)) = E * (E - R * E) := by
  have xz := (gram_zero _).mp ((mul_eq_zero.mp marks).resolve_left pos.ne')
  apply full_exit E X R hx hr
  exact (cover_iff G S Z hs).mp cover X R hx hr sr gx xz
    (commutation X R hx hr eps)

/-- One unconditioned archive count decides equality of the complete exit
map. L is the actual next rejection after the paid step. The lemma can
be applied to the direct sum of all stages, even across the seam. -/
theorem archive_iff (L E X : Matrix n n ℝ) (orth : E * Xᵀ = 0) :
    trace ((L * (E + X))ᵀ * (L * (E + X))) = trace ((L * E)ᵀ * (L * E)) ↔
      L * (E + X) = L * E := by
  have cross : (L * E) * (L * X)ᵀ = 0 := by
    rw [transpose_mul, ← Matrix.mul_assoc, Matrix.mul_assoc L E,
      orth, mul_zero, zero_mul]
  have other : (L * X) * (L * E)ᵀ = 0 := by
    have z := congrArg Matrix.transpose cross
    rwa [transpose_mul, transpose_transpose, transpose_zero] at z
  rw [trace_mul_comm, trace_mul_comm (L*E)ᵀ, Matrix.mul_add, transpose_add,
      Matrix.add_mul, Matrix.mul_add, Matrix.mul_add, cross, other,
      add_zero, zero_add, trace_add, add_eq_left, gram_zero, add_eq_left]

/-- The trace check implies equality of the actual effects, before
any scalar feedback or choice of fugacity. -/
theorem archive_effect (L E X : Matrix n n ℝ) (orth : E * Xᵀ = 0)
    (count : trace ((L * (E + X))ᵀ * (L * (E + X))) = trace ((L * E)ᵀ * (L * E))) :
    (L * (E + X))ᵀ * (L * (E + X)) = (L * E)ᵀ * (L * E) := by
  rw [(archive_iff L E X orth).mp count]

/-- A single reserve axis.  The raw phase G Z G* sends the live input
to (a²-b²) x + 2ab y.  Response is the squared norm of P y. -/
theorem golden_mass (a b response : ℝ) :
    2*a^2*b^2*((2*a*b)^2*response) = 8*(a^2*b^2)^2*response := by
  ring

theorem golden_iff (a b response : ℝ) (ha : a ≠ 0) (hb : b ≠ 0) :
    2*a^2*b^2*((2*a*b)^2*response) = 0 ↔ response = 0 := by
  rw [golden_mass]
  simp [ha, hb]

/-- Apply to every positive eigenvalue of the hidden contraction and sum.
The factors on the right are the two tests, with their actual weights. -/
theorem coverage_bound (c s probe gap : ℝ) (hc : 0 ≤ c) (hc' : c ≤ 1)
    (hs : s ≤ 1 - c) (hp : 0 ≤ probe) (hgap : gap ≤ s + probe) :
    gap * c ≤ c * (1-c) + probe := by
  calc
    gap * c ≤ (s + probe) * c := mul_le_mul_of_nonneg_right hgap hc
    _ ≤ c * (1-c) + probe := by
      nlinarith [mul_le_mul_of_nonneg_left hs hc,
        mul_le_mul_of_nonneg_left hc' hp]

/-- A rational separator for the two possible diagonal scalings. -/
noncomputable def weight (x : ℝ) : ℝ := (x - 1) / (x + 1)

theorem separator (x y u : ℝ) (hx : 0 < x) (hy : 0 < y) :
    ((x*y*u)^2 - u^2) * (weight x + weight y) =
    (2*(x*y+1) / ((x+1)*(y+1))) * (x*y*u-u)^2 := by
  unfold weight
  field_simp
  ring

theorem weighted_sum (U : Matrix n n ℝ) (w : n → ℝ)
    (row : ∀ i, ∑ j, (U i j)^2 = 1) (col : ∀ j, ∑ i, (U i j)^2 = 1) :
    ∑ i, ∑ j, (U i j)^2 * (w i + w j) = (∑ i, w i) + ∑ j, w j := by
  simp_rw [mul_add, Finset.sum_add_distrib]
  congr 1
  · simp_rw [← Finset.sum_mul, row, one_mul]
  · rw [Finset.sum_comm]
    simp_rw [← Finset.sum_mul, col, one_mul]

/-- Two normalized matrices V and U are related by the same positive
factor on each occurrence of an address.  This only compares scalings
of one and the same raw matrix. -/
theorem unique_step (U V : Matrix n n ℝ) (r : n → ℝ)
    (pos : ∀ i, 0 < r i) (rel : ∀ i j, V i j = r i * r j * U i j)
    (ur : ∀ i, ∑ j, (U i j)^2 = 1) (uc : ∀ j, ∑ i, (U i j)^2 = 1)
    (vr : ∀ i, ∑ j, (V i j)^2 = 1) (vc : ∀ j, ∑ i, (V i j)^2 = 1) :
    V = U := by
  let w := fun i => weight (r i)
  let f := fun i j => ((V i j)^2 - (U i j)^2) * (w i + w j)
  have balance : ∑ i, ∑ j, f i j = 0 := by
    simp only [f, sub_mul, Finset.sum_sub_distrib]
    rw [weighted_sum V w vr vc, weighted_sum U w ur uc, sub_self]
  have coeff (i j : n) : 0 < 2*(r i*r j+1) / ((r i+1)*(r j+1)) := by
    have := pos i
    have := pos j
    positivity
  have ident (i j : n) : f i j =
      (2*(r i*r j+1) / ((r i+1)*(r j+1))) * (V i j-U i j)^2 := by
    unfold f w
    rw [rel, separator _ _ _ (pos i) (pos j)]
  have nonneg (i j : n) : 0 ≤ f i j := by
    rw [ident]
    exact mul_nonneg (coeff i j).le (sq_nonneg _)
  have rows := (Finset.sum_eq_zero_iff_of_nonneg
      (fun i _ => Finset.sum_nonneg (fun j _ => nonneg i j))).mp balance
  ext i j
  have zero := (Finset.sum_eq_zero_iff_of_nonneg
      (fun k _ => nonneg i k)).mp (rows i (Finset.mem_univ i)) j (Finset.mem_univ j)
  rw [ident] at zero
  exact sub_eq_zero.mp (sq_eq_zero_iff.mp ((mul_eq_zero.mp zero).resolve_left
    (coeff i j).ne'))

/-- Both factors are inverse square roots of the positive degree matrices.
No hypothesis on the support graph or uniqueness of the degrees. -/
theorem normalization (A U V : Matrix n n ℝ) (a b : n → ℝ)
    (ha : ∀ i, 0 < a i) (hb : ∀ i, 0 < b i)
    (hu : ∀ i j, U i j = a i * A i j * a j)
    (hv : ∀ i j, V i j = b i * A i j * b j)
    (ur : ∀ i, ∑ j, (U i j)^2 = 1) (uc : ∀ j, ∑ i, (U i j)^2 = 1)
    (vr : ∀ i, ∑ j, (V i j)^2 = 1) (vc : ∀ j, ∑ i, (V i j)^2 = 1) :
    V = U := by
  apply unique_step U V (fun i => b i / a i)
    (fun i => div_pos (hb i) (ha i)) _ ur uc vr vc
  intro i j
  rw [hu, hv]
  have hi := (ha i).ne'
  have hj := (ha j).ne'
  field_simp

/-- A jump of the integer part is impossible on a small secant.
No identification of hidden spaces or path between the endpoints. -/
theorem constant_count (m n : ℕ) (price regular quantum : ℝ)
    (pos : 0 < quantum)
    (split : price = regular + quantum * ((m : ℝ) - (n : ℝ)))
    (small : |price| + |regular| < quantum) :
    m = n ∧ price = regular := by
  have eq : m = n := by
    by_contra h
    rcases lt_or_gt_of_ne h with h | h
    · have cmp : (m : ℝ) + 1 ≤ (n : ℝ) := by
        exact_mod_cast (show m + 1 ≤ n from h)
      linarith [mul_le_mul_of_nonneg_left cmp pos.le, neg_le_abs price,
        le_abs_self regular]
    · have cmp : (n : ℝ) + 1 ≤ (m : ℝ) := by
        exact_mod_cast (show n + 1 ≤ m from h)
      linarith [mul_le_mul_of_nonneg_left cmp pos.le, le_abs_self price,
        neg_le_abs regular]
  exact ⟨eq, by simpa [eq] using split⟩

section Returns

variable [Fintype k]

theorem fourth_moment (B Y : Matrix n k ℝ) :
    trace ((Yᵀ * B)ᵀ * (Yᵀ * B)) = trace ((Y * Yᵀ) * (B * Bᵀ)) := by
  rw [transpose_mul, transpose_transpose, Matrix.mul_assoc,
    trace_mul_comm, ← Matrix.mul_assoc Y, Matrix.mul_assoc]

theorem trace_squares (S E : Matrix k k ℝ) :
    trace ((S - E) * (S + E)) = trace (S * S) - trace (E * E) := by
  rw [Matrix.sub_mul, Matrix.mul_add, Matrix.mul_add, trace_sub, trace_add,
    trace_add, trace_mul_comm E S]
  ring

/-- An absolute fourth moment and a first return. No scalarity
of the first return effect is imposed on the old input. -/
theorem return_defect (B Y : Matrix n k ℝ) (S R : Matrix k k ℝ)
    (same : trace (S * S) = trace (R * R)) :
    2 * (trace (S * S) - trace ((Yᵀ * B)ᵀ * (Yᵀ * B))) =
    trace ((S - Bᵀ * B) * (S + Bᵀ * B)) +
    trace ((R - Yᵀ * Y) * (R + Yᵀ * Y)) +
    trace ((B * Bᵀ - Y * Yᵀ) * (B * Bᵀ - Y * Yᵀ)) := by
  have bb := fourth_moment B B
  have yy := fourth_moment Y Y
  rw [transpose_mul, transpose_transpose] at bb yy
  rw [trace_squares, trace_squares, bb, yy, fourth_moment, Matrix.sub_mul,
    Matrix.mul_sub, Matrix.mul_sub, trace_sub, trace_sub, trace_sub,
    trace_mul_comm (B*Bᵀ) (Y*Yᵀ), same]
  ring

end Returns

section Price

variable [DecidableEq n]

theorem unit_factor (y : Matrix n Unit ℝ) (hy : yᵀ * y = 1) (z : ℝ) :
    det (1 - z • (y * yᵀ)) = 1 - z := by
  rw [← Matrix.smul_mul, det_one_sub_mul_comm, Matrix.mul_smul, hy, det_unique]
  simp

theorem det_exit (A X : Matrix n n ℝ) (ax : A * X = 0) (z : ℝ) :
    det (1 - z • (A + X)) = det (1 - z • A) * det (1 - z • X) := by
  rw [← Matrix.det_mul, Matrix.sub_mul, Matrix.one_mul, Matrix.mul_sub,
    Matrix.mul_one, Matrix.smul_mul, Matrix.mul_smul, ax, smul_zero, smul_zero,
    sub_zero, smul_add, sub_add_eq_sub_sub, sub_right_comm]

/-- A missed, normalized column gives a new projector with the same
marked data and vanishing defect. Its full log price increases strictly. -/
theorem missed_axis (E G S : Matrix n n ℝ) (Z : Matrix n k ℝ)
    (he : Projection E) (hs : Projection S)
    (y : Matrix n Unit ℝ) (hy : yᵀ * y = 1)
    (gy : G * y = 0) (ey : E * y = 0) (sy : S * y = 0) (yz : yᵀ * Z = 0)
    (z H : ℝ) (hz : 0 < z) (hz' : z < 1)
    (ok : 0 < det (1 - z • (E * (E - S * E)))) :
    let X := y * yᵀ
    let C := X - X * S * X
    let F := (E + X) * ((E + X) - S * (E + X))
    let A := E * (E - S * E)
    Projection X ∧ Projection (E + X) ∧ G * X = 0 ∧ X * Z = 0 ∧ trace (C - C * C) = 0 ∧
    H - Real.log (det (1 - z • F)) =
      H - Real.log (det (1 - z • A)) - Real.log (1 - z) ∧
    H - Real.log (det (1 - z • A)) < H - Real.log (det (1 - z • F)) := by
  intro X C F A
  have hx : Projection X := by
    constructor
    · unfold X
      rw [transpose_mul, transpose_transpose]
    · unfold X
      rw [Matrix.mul_assoc, ← Matrix.mul_assoc yᵀ, hy, Matrix.one_mul]
  have sx : S * X = 0 := by unfold X; rw [← Matrix.mul_assoc, sy, Matrix.zero_mul]
  have ex : E * X = 0 := by unfold X; rw [← Matrix.mul_assoc, ey, Matrix.zero_mul]
  have xs : X * S = 0 := by
    have q := congrArg Matrix.transpose sx
    rwa [transpose_mul, hx.1, hs.1, transpose_zero] at q
  have xe : X * E = 0 := by
    have q := congrArg Matrix.transpose ex
    rwa [transpose_mul, hx.1, he.1, transpose_zero] at q
  have split : F = A + X := by
    unfold F A
    rw [Matrix.mul_add, sx, add_zero, add_sub_right_comm, Matrix.add_mul,
      Matrix.mul_add, ex, add_zero, Matrix.mul_add X, Matrix.mul_sub X,
      ← Matrix.mul_assoc X, xs, zero_mul, xe, sub_zero, zero_add, hx.2]
  have ax : A * X = 0 := by
    unfold A
    rw [Matrix.mul_assoc, Matrix.sub_mul, Matrix.mul_assoc S, ex, mul_zero,
      sub_zero, mul_zero]
  have hp : Projection (E + X) := by
    constructor
    · rw [transpose_add, he.1, hx.1]
    · rw [Matrix.add_mul, Matrix.mul_add, Matrix.mul_add, he.2, ex, xe,
        hx.2, add_zero, zero_add]
  refine ⟨hx, hp, ?_, ?_, ?_, ?_⟩
  · unfold X
    rw [← Matrix.mul_assoc, gy, Matrix.zero_mul]
  · unfold X
    rw [Matrix.mul_assoc, yz, Matrix.mul_zero]
  · unfold C
    rw [xs, zero_mul, sub_zero, hx.2, sub_self, trace_zero]
  · have nz : 0 < 1 - z := sub_pos.mpr hz'
    have neg := Real.log_neg nz (sub_lt_self 1 hz)
    rw [split, det_exit _ _ ax, unit_factor y hy, Real.log_mul ok.ne' nz.ne']
    exact ⟨by ring, by linarith⟩

def NoMiss (G S : Matrix n n ℝ) (Z : Matrix n k ℝ) : Prop :=
  ∀ y : Matrix n Unit ℝ, G * y = 0 → S * y = 0 → yᵀ * Z = 0 → y = 0

omit [DecidableEq n] in
theorem complete_cover (G S : Matrix n n ℝ) (Z : Matrix n k ℝ)
    (h : NoMiss G S Z) : Covers G S Z := by
  intro Y hy gy sy yz
  ext i j
  let y : Matrix n Unit ℝ := fun l _ => Y l j
  have gy' : G * y = 0 := by
    ext l u
    exact congrArg (fun V : Matrix n n ℝ => V l j) gy
  have sy' : S * y = 0 := by
    ext l u
    exact congrArg (fun V : Matrix n n ℝ => V l j) sy
  have yz' : yᵀ * Z = 0 := by
    have ty : Yᵀ * Z = 0 := by rw [hy.1, yz]
    ext u l
    exact congrArg (fun V : Matrix n k ℝ => V j l) ty
  exact congrArg (fun V : Matrix n Unit ℝ => V i ()) (h y gy' sy' yz')

omit [DecidableEq n] in
theorem normalize_column (y : Matrix n Unit ℝ) (ne : y ≠ 0) :
    ∃ t : ℝ, (t • y)ᵀ * (t • y) = 1 := by
  let s : ℝ := ∑ i, (y i ())^2
  have pos : 0 < s := by
    obtain ⟨i, hi⟩ : ∃ i, y i () ≠ 0 := by
      by_contra! h
      apply ne
      ext j u
      cases u
      exact h j
    exact Finset.sum_pos' (fun i _ => sq_nonneg (y i ()))
      ⟨i, Finset.mem_univ i, sq_pos_of_ne_zero hi⟩
  have length : yᵀ * y = s • (1 : Matrix Unit Unit ℝ) := by
    ext i j
    cases i
    cases j
    simp [s, Matrix.mul_apply, sq]
  refine ⟨(Real.sqrt s)⁻¹, ?_⟩
  rw [transpose_smul, Matrix.smul_mul, Matrix.mul_smul, length,
    ← mul_smul, ← mul_smul, ← sq, inv_pow, Real.sq_sqrt pos.le, inv_mul_cancel₀ pos.ne',
    one_smul]

/-- For fixed heat and calibrated live effect, the two tests select the
absolute log price uniformly iff the advertised family misses no axis. -/
theorem price_iff [Fintype k] (E G S : Matrix n n ℝ) (Z : Matrix n k ℝ)
    (he : Projection E) (hs : Projection S) (eg : E * G = E)
    (z H c : ℝ) (hz : 0 < z) (hz' : z < 1) (pos : 0 < c)
    (ok : 0 < det (1 - z • (E * (E - S * E)))) :
    NoMiss G S Z ↔
    ∀ X R : Matrix n n ℝ, Projection X → Projection (E + X) → Projection R →
      S * R = S → G * X = 0 → E * (E - R * E) = E * (E - S * E) →
      trace ((X - X*R*X) - (X - X*R*X)*(X - X*R*X)) = 0 →
      c * trace ((X * Z) * (X * Z)ᵀ) = 0 →
      H - Real.log (det (1 - z • ((E + X) * ((E + X) - R * (E + X))))) =
      H - Real.log (det (1 - z • (E * (E - S * E)))) := by
  constructor
  · intro h X R hx _ hr sr gx live eps marks
    rw [measured_selection G S E X R Z c pos (complete_cover G S Z h)
        hs hx hr sr gx eps marks, live]
  · intro select y gy sy yz
    by_contra ne
    obtain ⟨t, ht⟩ := normalize_column y ne
    have g : G * (t • y) = 0 := by rw [Matrix.mul_smul, gy, smul_zero]
    have e : E * (t • y) = 0 := by rw [← eg, Matrix.mul_assoc, g, Matrix.mul_zero]
    have s : S * (t • y) = 0 := by rw [Matrix.mul_smul, sy, smul_zero]
    have w : (t • y)ᵀ * Z = 0 := by
      rw [transpose_smul, Matrix.smul_mul, yz, smul_zero]
    obtain ⟨hx, hp, gx, xz, eps, _, lt⟩ :=
      missed_axis E G S Z he hs _ ht g e s w z H hz hz' ok
    have eq := select _ S hx hp hs hs.2 gx rfl eps (by rw [xz, Matrix.zero_mul,
      trace_zero, mul_zero])
    exact lt.ne eq.symm

end Price

end D0TagSelection
