import Mathlib.Analysis.Matrix.Order
import Mathlib.Analysis.Matrix.PosDef
import Mathlib.LinearAlgebra.Trace
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Ring

/-! Quantitative selection on a port of full capacity.
The charges and physical conditions of the experiment, the norm
bounds for the compiler and the field limit are stated in the note. -/

namespace D0GoldenCompletion

open Matrix
open scoped ComplexOrder MatrixOrder

section
variable {v w : Type*} [Fintype v] [Fintype w]

noncomputable def tr (A : Matrix v v ℂ) : ℝ := (trace A).re
noncomputable def hs (A : Matrix v v ℂ) : ℝ := tr (Aᴴ*A)

theorem tr_add (A B : Matrix v v ℂ) : tr (A+B) = tr A + tr B := by
  rw [tr, trace_add, Complex.add_re]
  rfl

theorem tr_sub (A B : Matrix v v ℂ) : tr (A-B) = tr A - tr B := by
  rw [tr, trace_sub, Complex.sub_re]
  rfl

theorem tr_smul (a : ℝ) (A : Matrix v v ℂ) : tr (a • A) = a * tr A := by
  rw [tr, trace_smul, Complex.smul_re]
  rfl

theorem tr_swap (A : Matrix v w ℂ) (B : Matrix w v ℂ) : tr (A*B) = tr (B*A) := by
  rw [tr, trace_mul_comm]
  rfl

theorem tr_sum {ι : Type*} (s : Finset ι) (R : ι → Matrix v v ℂ) :
    tr (∑ i ∈ s, R i) = ∑ i ∈ s, tr (R i) := by
  simp only [tr, trace_sum, Complex.re_sum]

theorem difference (A B : Matrix v v ℂ) :
    hs (A-B) = hs A + hs B - 2*tr (Aᴴ*B) := by
  have eq : tr (Bᴴ*A) = tr (Aᴴ*B) := by
    unfold tr
    rw [show Bᴴ*A = (Aᴴ*B)ᴴ by rw [conjTranspose_mul, conjTranspose_conjTranspose],
        trace_conjTranspose, Complex.star_def, Complex.conj_re]
  unfold hs
  rw [conjTranspose_sub, Matrix.sub_mul, Matrix.mul_sub, Matrix.mul_sub,
    tr_sub, tr_sub, tr_sub, eq]
  ring

variable [DecidableEq v]

theorem tr_pos_mul {A B : Matrix v v ℂ} (a : 0 ≤ A) (b : 0 ≤ B) :
    0 ≤ tr (A*B) := by
  obtain ⟨C, rfl⟩ := CStarAlgebra.nonneg_iff_eq_star_mul_self.mp a
  change 0 ≤ (trace (Cᴴ * C * B)).re
  rw [Matrix.mul_assoc, trace_mul_comm]
  exact (b.posSemidef.mul_mul_conjTranspose_same C).trace_nonneg.1

theorem tr_effect {A B : Matrix v v ℂ} (a : A ≤ 1) (b : 0 ≤ B) :
    tr (A*B) ≤ tr B := by
  have t := tr_pos_mul (sub_nonneg.mpr a) b
  rwa [Matrix.sub_mul, Matrix.one_mul, tr_sub, sub_nonneg] at t

open LinearMap in
theorem tiny_idempotent (X : Matrix v v ℂ) (xx : X*X=X) (small : tr X < 1) :
    X = 0 := by
  have h : IsIdempotentElem X.toLin' := by
    change X.toLin' * X.toLin' = X.toLin'
    rw [Module.End.mul_eq_comp, ← Matrix.toLin'_mul, xx]
  have hz := h.isProj_range.trace
  rw [Matrix.trace_toLin'_eq] at hz
  have e := congrArg Complex.re hz
  rw [Complex.natCast_re] at e
  rw [tr, e] at small
  have nat : Module.finrank ℂ (LinearMap.range X.toLin') < 1 := by exact_mod_cast small
  rw [Nat.lt_one_iff.mp nat, Nat.cast_zero] at hz
  apply Matrix.toLin'.injective
  rw [map_zero]
  apply h.trace_eq_zero_iff.mp
  rwa [Matrix.trace_toLin'_eq]

/-- The lower bound on an observed Gram matrix gives the upper
bound for its inverse. The identity uses no choice of eigenbasis. -/
theorem inverse_gap (A : Matrix v v ℂ) (k : ℝ)
    (hk : 0 < k) (bound : k • (1 : Matrix v v ℂ) ≤ A) :
    A⁻¹*A = 1 ∧ A⁻¹ᴴ=A⁻¹ ∧ 0 ≤ 1-k • A⁻¹ := by
  have d := (sub_nonneg.mpr bound).posSemidef
  have f : A.PosDef := by
    have pos : (k • (1 : Matrix v v ℂ)).PosDef := PosDef.one.smul hk
    simpa only [add_comm, sub_add_cancel, add_sub_cancel] using pos.add_posSemidef d
  have e : A⁻¹*A=1 := Matrix.nonsing_inv_mul A (isUnit_iff_ne_zero.mpr f.det_pos.ne')
  have herm := f.inv.isHermitian.eq
  refine ⟨e, herm, ?_⟩
  have t := d.mul_mul_conjTranspose_same A⁻¹
  rw [Matrix.mul_sub, e, herm, Matrix.mul_smul, Matrix.mul_one] at t
  have j := (posSemidef_conjTranspose_mul_self (1-k • A⁻¹)).add (t.smul hk.le)
  rw [conjTranspose_sub, conjTranspose_one, conjTranspose_smul, star_trivial, herm,
    Matrix.mul_sub, Matrix.mul_one, Matrix.mul_smul, sub_add_cancel] at j
  exact j.nonneg

end
section
variable {v w : Type*} [Fintype v] [Fintype w] [DecidableEq v] [DecidableEq w]

theorem frame_projection (V : Matrix v w ℂ) (k : ℝ) (hk : 0 < k)
    (bound : k • (1 : Matrix w w ℂ) ≤ Vᴴ*V) :
    ∃ J : Matrix w w ℂ,
      tr (V*J*Vᴴ) = tr (1 : Matrix w w ℂ) ∧ V*J*Vᴴ ≤ 1 ∧
      k • (V*J*Vᴴ) ≤ V*Vᴴ := by
  obtain ⟨inv, sym, lo⟩ := inverse_gap _ k hk bound
  let J := (Vᴴ*V)⁻¹
  let P := V*J*Vᴴ
  have pp : P*P = P := by
    have fix : P*V=V := by
      rw [show P=V*J*Vᴴ from rfl, Matrix.mul_assoc, Matrix.mul_assoc, inv, Matrix.mul_one]
    calc
      _ = P*(V*J*Vᴴ) := rfl
      _ = P := by rw [← Matrix.mul_assoc, ← Matrix.mul_assoc, fix]
  have ph : Pᴴ=P := by
    unfold P J
    rw [conjTranspose_mul, conjTranspose_mul, sym, conjTranspose_conjTranspose,
      ← Matrix.mul_assoc]
  refine ⟨J, ?_, ?_, ?_⟩
  · rw [Matrix.mul_assoc, tr_swap, Matrix.mul_assoc, inv]
  · change P ≤ 1
    have pos := posSemidef_conjTranspose_mul_self (1-P)
    rw [conjTranspose_sub, conjTranspose_one, ph, Matrix.sub_mul, Matrix.one_mul,
      Matrix.mul_sub, Matrix.mul_one, pp, sub_self, sub_zero] at pos
    exact sub_nonneg.mp pos.nonneg
  · have pos := lo.posSemidef.mul_mul_conjTranspose_same V
    rw [Matrix.mul_sub, Matrix.mul_one, Matrix.mul_smul, Matrix.sub_mul,
      Matrix.smul_mul] at pos
    exact sub_nonneg.mp pos.nonneg

/-- One actual pinching. No reference age basis and no bound on the
number of earlier pinches is required. The dimension of the tested
subspace is the number of columns of Y. -/
theorem compression (S X : Matrix v v ℂ) (Y : Matrix v w ℂ)
    (k : ℝ) (hk : 0 < k) (s0 : 0 ≤ S) (s1 : S ≤ 1)
    (size : tr S ≤ tr (1 : Matrix w w ℂ)) (x1 : X ≤ 1)
    (comm : X*S=S*X) (tag : X*Y=0) (y1 : Y*Yᴴ ≤ 1)
    (bound : k • (1 : Matrix w w ℂ) ≤ Yᴴ*S*Y) :
    k*tr (X*S) ≤ tr S - hs S := by
  obtain ⟨R, rh, rr⟩ : ∃ R : Matrix v v ℂ, Rᴴ=R ∧ R*R=S :=
    ⟨CFC.sqrt S, (CFC.sqrt_nonneg S).posSemidef.isHermitian.eq, CFC.sqrt_mul_sqrt_self S s0⟩
  let V := R*Y
  have gram : Vᴴ*V=Yᴴ*S*Y := by
    unfold V
    rw [conjTranspose_mul, rh, ← Matrix.mul_assoc, Matrix.mul_assoc _ R R, rr]
  obtain ⟨J, mass, upper, lower⟩ := frame_projection V k hk (gram.symm ▸ bound)
  let P := V*J*Vᴴ
  have comp : V*Vᴴ ≤ S := by
    have t := (sub_nonneg.mpr y1).posSemidef.mul_mul_conjTranspose_same R
    rw [Matrix.mul_sub, Matrix.mul_one, Matrix.sub_mul, rh, rr,
      ← Matrix.mul_assoc R Y, Matrix.mul_assoc (R*Y)] at t
    unfold V
    rw [conjTranspose_mul, rh]
    exact sub_nonneg.mp t.nonneg
  have rest : 0 ≤ S-R*P*R := by
    have t := (sub_nonneg.mpr upper).posSemidef.mul_mul_conjTranspose_same R
    rw [Matrix.mul_sub, Matrix.mul_one, Matrix.sub_mul, rh, rr] at t
    exact t.nonneg
  have off : X*(R*P*R)=0 := by
    have clear : X*(R*V)=0 := by
      unfold V
      rw [← Matrix.mul_assoc R, rr, ← Matrix.mul_assoc, comm,
        Matrix.mul_assoc, tag, Matrix.mul_zero]
    unfold P
    rw [← Matrix.mul_assoc R (V*J), ← Matrix.mul_assoc R V, ← Matrix.mul_assoc X,
      ← Matrix.mul_assoc X, ← Matrix.mul_assoc X, clear, Matrix.zero_mul, Matrix.zero_mul,
      Matrix.zero_mul]
  have left := tr_effect x1 rest
  rw [Matrix.mul_sub, off, sub_zero, tr_sub, tr_swap (R*P), ← Matrix.mul_assoc, rr,
    tr_swap S P] at left
  have right := tr_pos_mul (sub_nonneg.mpr (lower.trans comp)) (sub_nonneg.mpr s1)
  change 0 ≤ tr ((S-k • P)*(1-S)) at right
  rw [Matrix.sub_mul, Matrix.smul_mul, tr_sub, tr_smul, Matrix.mul_sub,
      Matrix.mul_one, tr_sub, Matrix.mul_sub, Matrix.mul_one, tr_sub] at right
  change tr P = _ at mass
  rw [hs, s0.posSemidef.isHermitian.eq]
  exact (mul_le_mul_of_nonneg_left (left.trans (sub_le_sub (size.trans_eq mass.symm) le_rfl))
    hk.le).trans (sub_nonneg.mp right)

end

section
variable {v : Type*} [Fintype v]

/-- Recover the predecessor using either the whole adjoint channel
or only the adjoint of its last part. R is the cropped output. -/
theorem reverse_estimate (F G : Matrix v v ℂ → Matrix v v ℂ)
    (P A R : Matrix v v ℂ) (crop : P*F A*P=R)
    (pr : P*R=R) (rp : R*P=R) (herm : Rᴴ=R)
    (dual : tr ((G R)ᴴ*A) = tr (Rᴴ*F A)) (contract : hs (G R) ≤ hs R) :
    hs (G R-A) ≤ hs A - hs R := by
  have z : tr (R*F A) = tr (R*R) := by
    calc
      _ = tr (R*(P*F A*P)) := by
        rw [← Matrix.mul_assoc, tr_swap _ P, ← Matrix.mul_assoc P, pr,
          ← Matrix.mul_assoc, rp]
      _ = _ := by rw [crop]
  have h : tr (Rᴴ*F A) = hs R := by rw [hs, herm, z]
  rw [difference, dual, h]
  linarith

variable [DecidableEq v]

theorem earlier_late (S T : Matrix v v ℂ) (s : 0 ≤ S) (room : S+T ≤ 1) :
    tr (T*S) ≤ tr S-hs S := by
  have h := tr_pos_mul (sub_nonneg.mpr room) s
  rw [Matrix.sub_mul, Matrix.one_mul, Matrix.add_mul, tr_sub, tr_add] at h
  rw [hs, s.posSemidef.isHermitian.eq]
  linarith

/-- The last mass may have been pinched after all ages were compared.
Its impurity is paid by the preceding impurities and the missing trace. -/
theorem last_deficit (T : Matrix v v ℂ) (S : ℕ → Matrix v v ℂ) (n : ℕ)
    (t : 0 ≤ T) (s : ∀ i < n, 0 ≤ S i)
    (whole : (∑ i ∈ Finset.range n, S i)+T ≤ 1) (a b : ℝ)
    (previous : ∀ i < n, tr (S i) - hs (S i) ≤ a)
    (slack : tr (1-((∑ i ∈ Finset.range n, S i)+T)) ≤ b) :
    tr T-hs T ≤ b+n*a := by
  have u (i) (hi : i ∈ Finset.range n) : S i ≤ ∑ j ∈ Finset.range n, S j :=
    Finset.single_le_sum (fun j hj => s j (Finset.mem_range.mp hj)) hi
  have lim : T ≤ 1 := le_trans (le_add_of_nonneg_left
    (Finset.sum_nonneg (fun i hi => s i (Finset.mem_range.mp hi)))) whole
  have c := (tr_effect lim (sub_nonneg.mpr whole)).trans slack
  rw [Matrix.mul_sub, Matrix.mul_one, Matrix.mul_add, tr_sub, tr_add] at c
  have seen : tr (T * ∑ i ∈ Finset.range n, S i) ≤ n*a := by
    rw [Matrix.mul_sum, tr_sum]
    calc
      _ ≤ ∑ _i ∈ Finset.range n, a := by
        refine Finset.sum_le_sum fun i hi => ?_
        exact (earlier_late _ _ (s i (Finset.mem_range.mp hi))
          ((add_le_add_left (u i hi) T).trans whole)).trans (previous i (Finset.mem_range.mp hi))
      _ = _ := by simp
  rw [hs, t.posSemidef.isHermitian.eq]
  linarith

end

section
variable {v w : Type*} [Fintype v] [Fintype w] [DecidableEq v] [DecidableEq w]

/-- On the complement of the two old groups. We write the last state
as T and the earlier n states as S, so the experiment has n+1 ages.
The final strict inequality contains no duration factor. -/
theorem selected (X T : Matrix v v ℂ) (S : ℕ → Matrix v v ℂ) (n : ℕ)
    (Y : Matrix v w ℂ) (k a b : ℝ) (hk : 0 < k)
    (proj : X*X=X) (unit : X ≤ 1) (tag : X*Y=0) (isom : Y*Yᴴ ≤ 1)
    (all : ∀ A : Matrix v v ℂ, (A=T ∨ ∃ i < n, A=S i) →
      0 ≤ A ∧ A ≤ 1 ∧ tr A ≤ tr (1 : Matrix w w ℂ) ∧ X*A=A*X ∧
      k • (1 : Matrix w w ℂ) ≤ Yᴴ*A*Y)
    (whole : (∑ i ∈ Finset.range n, S i)+T ≤ 1)
    (previous : ∀ i < n, tr (S i) - hs (S i) ≤ a)
    (slack : tr (1-((∑ i ∈ Finset.range n, S i)+T)) ≤ b)
    (small : 2*n*a+b < k*(1-b)) : X=0 := by
  have first (i) (hi : i < n) := all (S i) (.inr ⟨i, hi, rfl⟩)
  have last := all T (.inl rfl)
  have deficit := last_deficit T S n last.1 (fun i hi => (first i hi).1)
    whole a b previous slack
  have before : k * tr (X * ∑ i ∈ Finset.range n, S i) ≤ n*a := by
    rw [Matrix.mul_sum, tr_sum, Finset.mul_sum]
    calc
      _ ≤ ∑ _i ∈ Finset.range n, a := by
        refine Finset.sum_le_sum fun i hi => ?_
        obtain ⟨lo, up, size, comm, gram⟩ := first i (Finset.mem_range.mp hi)
        exact (compression _ _ _ _ hk lo up size unit comm tag isom gram).trans
          (previous i (Finset.mem_range.mp hi))
      _ = _ := by simp
  obtain ⟨lo, up, size, comm, gram⟩ := last
  have after := (compression _ _ _ _ hk lo up size unit comm tag isom gram).trans deficit
  have rem := (tr_effect unit (sub_nonneg.mpr whole)).trans slack
  rw [Matrix.mul_sub, Matrix.mul_one, Matrix.mul_add, tr_sub, tr_add] at rem
  apply tiny_idempotent X proj
  apply lt_of_mul_lt_mul_left _ hk.le
  linarith only [small, before, after, mul_le_mul_of_nonneg_left rem hk.le]

end

section
variable {v : Type*} [Fintype v] [DecidableEq v]

theorem one_turn (A G U V J : Matrix v v ℂ) (aa : A*Aᴴ=1) (gg : Gᴴ*G=1) :
    A * (Aᴴ * Uᴴ * V * J * Vᴴ * U * Gᴴ) * G = (Uᴴ * V) * J * (Uᴴ * V)ᴴ := by
  rw [conjTranspose_mul, conjTranspose_conjTranspose]
  simp only [← Matrix.mul_assoc, aa, Matrix.one_mul]
  rw [Matrix.mul_assoc _ Gᴴ, gg, Matrix.mul_one]

theorem power_conjugate (R J : Matrix v v ℂ)
    (u : Rᴴ*R=1) (v0 : R*Rᴴ=1) (m : ℕ) :
    (R*J*Rᴴ)^m = R*(J^m)*Rᴴ := by
  induction m with
  | zero => rw [pow_zero, pow_zero, Matrix.mul_one, v0]
  | succ m ih =>
    rw [pow_succ, pow_succ, ih, ← Matrix.mul_assoc _ (R*J),
      ← Matrix.mul_assoc _ R J, Matrix.mul_assoc _ Rᴴ R, u, Matrix.mul_one, Matrix.mul_assoc R]

theorem moments (R J : Matrix v v ℂ)
    (u : Rᴴ*R=1) (v0 : R*Rᴴ=1) (m : ℕ) :
    trace ((R*J*Rᴴ)^m) = trace (J^m) := by
  rw [power_conjugate R J u v0, trace_mul_comm, ← Matrix.mul_assoc, u, Matrix.one_mul]

end

end D0GoldenCompletion
