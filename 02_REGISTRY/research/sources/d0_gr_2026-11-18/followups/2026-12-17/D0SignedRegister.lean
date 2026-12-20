import Mathlib.Analysis.Matrix.Order
import Mathlib.Analysis.InnerProductSpace.PiL2
import Mathlib.Tactic.Linarith

/-! A single readable record on an autonomous finite clock. For complex
data the quiet-history argument applies to the underlying real space.
The signed physical writer and inspection rights are hypotheses. -/

namespace D0SignedRegister
open Matrix Module
open scoped RealInnerProductSpace ComplexOrder

section
variable {ι : Type*} [Fintype ι] [DecidableEq ι]

theorem writer_commutes (P J : Matrix ι ι ℂ)
    (proj : P*P = P) (self : Pᴴ = P) (iso : Jᴴ*J = 1)
    (unit : (1-P+J*P)*(1-P+J*P)ᴴ = 1) :
    J*P = P*J := by
  have lp : (1-P+J*P)*P = J*P := by
    rw [Matrix.add_mul, Matrix.sub_mul, Matrix.one_mul, Matrix.mul_assoc, proj,
      sub_self, zero_add]
  have lq : (1-P+J*P)*(1-P) = 1-P := by
    rw [Matrix.mul_sub, Matrix.mul_one, lp, add_sub_cancel_right]
  have fix : J*P*Jᴴ = P := by
    rw [conjTranspose_add, conjTranspose_sub, conjTranspose_one, conjTranspose_mul,
      self, Matrix.mul_add, lq, ← Matrix.mul_assoc, lp] at unit
    exact add_left_cancel (unit.trans (sub_add_cancel (1 : Matrix ι ι ℂ) P).symm)
  calc
    _ = J*P*Jᴴ*J := by rw [Matrix.mul_assoc (J*P) Jᴴ J, iso, Matrix.mul_one]
    _ = P*J := by rw [fix]

/-- The invisible +1 eigenspace of ordinary XOR. -/
theorem unsigned (P J X : Matrix ι ι ℂ) (fixed : J*X = X) :
    1-(P+X)+J*(P+X) = 1-P+J*P := by
  rw [Matrix.mul_add, fixed]
  abel

end

section
variable {H : Type*} [NormedAddCommGroup H] [InnerProductSpace ℝ H]

def touch (J P : H →ₗ[ℝ] H) (x : H) := x - P x + J (P x)

def Compatible (J P : H →ₗ[ℝ] H) : Prop :=
  (∀ x, P (P x) = P x) ∧ (∀ x y, ⟪P x, y⟫ = ⟪x, P y⟫) ∧
  ∀ x, J (P x) = P (J x)

/-- The scalar is the squared norm of the actual accepted component,
even for an entangled input and a non-product projector. -/
theorem signed_mass (J P : H →ₗ[ℝ] H)
    (iso : ∀ x y, ⟪J x, J y⟫ = ⟪x, y⟫) (skew : ∀ x, ⟪J x, x⟫ = 0)
    (h : Compatible J P) (x : H) :
    ⟪J x, touch J P x⟫ = ⟪P x, P x⟫ := by
  obtain ⟨sq, self, comm⟩ := h
  have cross : ⟪J x, P x⟫ = 0 := by
    rw [← sq x, ← self, ← comm, skew]
  unfold touch
  rw [inner_add_right, inner_sub_right, skew, cross, iso, self, sq]
  simp

theorem unchanged (J P : H →ₗ[ℝ] H)
    (iso : ∀ x y, ⟪J x, J y⟫ = ⟪x, y⟫) (skew : ∀ x, ⟪J x, x⟫ = 0)
    (h : Compatible J P) (x : H) (read : ⟪J x, touch J P x⟫ = 0) :
    P x = 0 ∧ touch J P x = x := by
  rw [signed_mass J P iso skew h] at read
  have t : P x = 0 := inner_self_eq_zero.mp read
  exact ⟨t, by simp [touch, t]⟩

/-- Correct joint reading with the data splits the vector before a write.
Here a and b are returned to the common input line of the bit. -/
theorem correct_split (x a b : H)
    (separate : ⟪a, b⟫ = 0) (mass : ‖a‖^2 + ‖b‖^2 = ‖x‖^2)
    (sum : ⟪x, a + b⟫ = ‖x‖^2) : x = a + b := by
  have eq : ‖x-(a+b)‖^2 = 0 := by
    rw [norm_sub_sq_real, sum, norm_add_sq_real, separate]
    linarith
  exact sub_eq_zero.mp (norm_eq_zero.mp (sq_eq_zero_iff.mp eq))

theorem split_projection (J P : H →ₗ[ℝ] H) (x a b : H)
    (square : ∀ z, J (J z) = -z) (idem : ∀ z, P (P z) = P z)
    (sum : x = a+b) (out : touch J P x = a+J b) :
    P x = b ∧ P b = b ∧ P a = 0 := by
  have h : J (P x - b) = P x - b := by
    rw [map_sub]
    unfold touch at out
    rw [sum] at out ⊢
    calc
      _ = ((a+b) - P (a+b) + J (P (a+b))) - J b - (a+b) + P (a+b) := by abel
      _ = P (a+b) - b := by rw [out]; abel
  have ne : P x - b = 0 := by
    have f := square (P x - b)
    rw [h, h] at f
    have z : (2:ℝ) • (P x - b) = 0 := by
      rw [two_smul]
      exact eq_neg_iff_add_eq_zero.mp f
    exact (smul_eq_zero.mp z).resolve_left (by norm_num)
  have u := sub_eq_zero.mp ne
  have w := idem x
  rw [u] at w
  refine ⟨u, w, ?_⟩
  rw [sum, map_add, w] at u
  exact add_right_cancel (u.trans (zero_add _).symm)

def Quiet (J : H →ₗ[ℝ] H) : List (H →ₗ[ℝ] H) → H → H → Prop
  | [], x, y => y = x
  | P :: l, x, y => ⟪J x, touch J P x⟫ = 0 ∧ Quiet J l (touch J P x) y

theorem quiet_lap (J : H →ₗ[ℝ] H)
    (iso : ∀ x y, ⟪J x, J y⟫ = ⟪x, y⟫) (skew : ∀ x, ⟪J x, x⟫ = 0)
    (l : List (H →ₗ[ℝ] H)) (compat : ∀ P ∈ l, Compatible J P)
    (x y : H) (passed : Quiet J l x y) : y = x ∧ ∀ P ∈ l, P x = 0 := by
  induction l generalizing x with
  | nil => exact ⟨passed, by simp⟩
  | cons P l ih =>
    obtain ⟨test, rest⟩ := passed
    obtain ⟨kill, fix⟩ := unchanged J P iso skew (compat P (by simp)) x test
    rw [fix] at rest
    obtain ⟨eq, all⟩ := ih (fun Q h => compat Q (List.mem_cons_of_mem _ h)) x rest
    refine ⟨eq, ?_⟩
    intro Q h
    rcases List.mem_cons.mp h with rfl | t
    · exact kill
    · exact all Q t

end

section
variable {H ι : Type*} [NormedAddCommGroup H] [InnerProductSpace ℝ H]

theorem parallel (M : H → H) (iso : ∀ x y, ⟪M x, M y⟫ = ⟪x, y⟫)
    (j : ℕ) (x y : H) : ⟪M^[j] x, M^[j] y⟫ = ⟪x, y⟫ := by
  induction j with
  | zero => rfl
  | succ n ih => rw [Function.iterate_succ_apply', Function.iterate_succ_apply', iso, ih]

def tower (M : H → H) (v : ι → H) (k : ℕ) (s : Fin (k+1) × ι) :=
  M^[s.1.val] (v s.2)

/-- Orthogonality is imposed only against the original records. -/
theorem tower_orthonormal (M : H → H) (iso : ∀ x y, ⟪M x, M y⟫ = ⟪x, y⟫)
    (v : ι → H) (k : ℕ) (old : Orthonormal ℝ v)
    (miss : ∀ j, 1 ≤ j → j ≤ k → ∀ a b, ⟪v a, M^[j] (v b)⟫ = 0) :
    Orthonormal ℝ (tower M v k) := by
  classical
  have level : ∀ i j : Fin (k+1), i.val < j.val → ∀ a b,
      ⟪M^[i.val] (v a), M^[j.val] (v b)⟫ = 0 := by
    intro i j lt a b
    have h : j.val = i.val + (j.val - i.val) := by omega
    rw [h, Function.iterate_add_apply, parallel M iso, miss _ (by omega) (by omega)]
  rw [orthonormal_iff_ite]
  rintro ⟨i, a⟩ ⟨j, b⟩
  change ⟪M^[i.val] (v a), M^[j.val] (v b)⟫ = _
  rcases lt_trichotomy i j with lt | rfl | gt
  · simp [level i j lt a b, lt.ne]
  · rw [parallel M iso, orthonormal_iff_ite.mp old a b]
    simp
  · rw [real_inner_comm, level j i gt b a]
    simp [gt.ne']

theorem actual_orbit (J : H →ₗ[ℝ] H)
    (unit : ∀ x y, ⟪J x, J y⟫ = ⟪x, y⟫) (skew : ∀ x, ⟪J x, x⟫ = 0)
    (l : List (H →ₗ[ℝ] H)) (compat : ∀ P ∈ l, Compatible J P)
    (M : H → H) (x : H) (k : ℕ) (z y : ℕ → H)
    (start : z 1 = M x)
    (history : ∀ j, 1 ≤ j → j ≤ k → Quiet J l (z j) (y j) ∧ z (j+1) = M (y j)) :
    ∀ j, 1 ≤ j → j ≤ k → ∀ P ∈ l, P (M^[j] x) = 0 := by
  have follow : ∀ j, 1 ≤ j → j ≤ k+1 → z j = M^[j] x := by
    intro j hj
    induction j, hj using Nat.le_induction with
    | base => exact fun _ => start
    | succ n hn ih =>
      intro le
      obtain ⟨silent, step⟩ := history n hn (by omega)
      have ret := (quiet_lap J unit skew l compat _ _ silent).1
      rw [step, ret, ih (by omega), Function.iterate_succ_apply']
  intro j a b P h
  rw [← follow j a (by omega)]
  exact (quiet_lap J unit skew l compat _ _ (history j a b).1).2 P h

/-- At capacity this compares the paid operator on the entire space.
The input is the actual succession of writes. No tensor condition is
assumed for a tested projector and no powers of M are prepared by hand. -/
theorem retention_selects [Fintype ι] [Nonempty ι] [FiniteDimensional ℝ H]
    (J : H →ₗ[ℝ] H) (unit : ∀ x y, ⟪J x, J y⟫ = ⟪x, y⟫) (skew : ∀ x, ⟪J x, x⟫ = 0)
    (l : List (H →ₗ[ℝ] H)) (compat : ∀ P ∈ l, Compatible J P)
    (M : H → H) (iso : ∀ x y, ⟪M x, M y⟫ = ⟪x, y⟫)
    (v : ι → H) (k : ℕ) (old : Orthonormal ℝ v)
    (width : (k+1)*Fintype.card ι = finrank ℝ H)
    (work : ∀ x, (∀ P ∈ l, P x = 0) → ∀ i, ⟪v i, x⟫ = 0)
    (z y : ι → ℕ → H) (start : ∀ i, z i 1 = M (v i))
    (history : ∀ i j, 1 ≤ j → j ≤ k →
        Quiet J l (z i j) (y i j) ∧ z i (j+1) = M (y i j))
    (P E : H →ₗ[ℝ] H) (seen : P ∈ l)
    (agree : ∀ i, P (v i) = E (v i))
    (live : ∀ x, (∀ i, ⟪v i, x⟫ = 0) → E x = 0) :
    P = E := by
  have kill := fun i => actual_orbit J unit skew l compat M (v i) k
      (z i) (y i) (start i) (history i)
  have miss := fun j a b i t => work _ (kill t j a b) i
  have onr := tower_orthonormal M iso v k old miss
  have span := onr.linearIndependent.span_eq_top_of_card_eq_finrank
    (by simpa only [Fintype.card_prod, Fintype.card_fin] using width)
  apply LinearMap.ext_on_range span
  rintro ⟨j, i⟩
  change P (M^[j.val] (v i)) = E (M^[j.val] (v i))
  by_cases h : j.val = 0
  · rw [h]
    exact agree i
  have kill' := kill i j.val (by omega) (by omega)
  rw [kill' P seen, live _ (work _ kill')]

end

section
variable {ι : Type*} [Fintype ι]

/-- Trace of the label-changing off-diagonal block of the physical writer. -/
theorem change_trace (A B : Matrix ι ι ℂ)
    (self : Aᴴ = A) (skew : Bᴴ = -B) (eq : A*A-B*B = A) :
    trace ((A-B)ᴴ*(A-B)) = trace A := by
  rw [conjTranspose_sub, self, skew, sub_neg_eq_add, Matrix.add_mul, Matrix.mul_sub,
    Matrix.mul_sub, trace_add, trace_sub, trace_sub, trace_mul_comm B A]
  have h := congrArg Matrix.trace eq
  rw [trace_sub] at h
  rw [← h]
  abel

/-- Lower estimate from a square table of actual, possibly disturbed
visits. No assumption about the angle of the hidden summand. -/
theorem coverage [DecidableEq ι] (C V : Matrix ι ι ℂ) (a : ℝ)
    (gram : (V*Vᴴ - a • (1 : Matrix ι ι ℂ)).PosSemidef) :
    a * (trace (C*Cᴴ)).re ≤ (trace ((C*V)*(C*V)ᴴ)).re := by
  have h := (gram.mul_mul_conjTranspose_same C).trace_nonneg
  rw [Matrix.mul_sub, Matrix.mul_smul, Matrix.mul_one, Matrix.sub_mul, Matrix.smul_mul,
    ← Matrix.mul_assoc C V, Matrix.mul_assoc (C*V), trace_sub, trace_smul] at h
  rw [conjTranspose_mul]
  have b := (Complex.nonneg_iff.mp h).1
  rw [Complex.sub_re, Complex.real_smul, Complex.mul_re, Complex.ofReal_re,
    Complex.ofReal_im, zero_mul, sub_zero] at b
  exact sub_nonneg.mp b

end

theorem strict_rank (err nu r score : ℝ) (nonneg : 0 ≤ err)
    (strict : 4*err+nu < 1) (integer : r = 0 ∨ 1 ≤ r)
    (lower : (1-nu)*r ≤ score) (upper : score ≤ 4*err) : r = 0 := by
  rcases integer with z | one
  · exact z
  · have h := mul_le_mul_of_nonneg_left one (show 0 ≤ 1-nu by linarith)
    linarith

theorem seven (err nu : ℝ) (e : err ≤ 7/2000)
    (v : (21/100)*nu^2 ≤ 56*err) : 4*err+nu < 1 := by
  nlinarith [sq_nonneg (nu - 97/100)]

end D0SignedRegister
