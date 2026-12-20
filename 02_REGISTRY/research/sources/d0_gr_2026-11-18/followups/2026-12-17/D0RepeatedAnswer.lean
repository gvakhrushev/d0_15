import Mathlib.Analysis.Matrix.Order
import Mathlib.Analysis.Matrix.PosDef
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.LinearCombination
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Ring

/-! Repeated old answers on a full finite port.
The matrices in the capacity argument act on the complement of the
two old groups. The physical calibration, assignment of tasks and
the field limit are outside these finite statements. -/

namespace D0RepeatedAnswer

open Matrix
open scoped ComplexOrder MatrixOrder

section
variable {v : Type*} [Fintype v]

noncomputable def tr (A : Matrix v v ℂ) : ℝ := (trace A).re
noncomputable def hs (A : Matrix v v ℂ) : ℝ := tr (Aᴴ * A)

theorem tr_add (A B : Matrix v v ℂ) : tr (A+B) = tr A + tr B := by
  rw [tr, trace_add, Complex.add_re]
  rfl

theorem tr_sub (A B : Matrix v v ℂ) : tr (A-B) = tr A - tr B := by
  rw [tr, trace_sub, Complex.sub_re]
  rfl

theorem tr_sum {ι : Type*} (s : Finset ι) (R : ι → Matrix v v ℂ) :
    tr (∑ i ∈ s, R i) = ∑ i ∈ s, tr (R i) := by
  simp only [tr, trace_sum, Complex.re_sum]

theorem hs_zero (A : Matrix v v ℂ) (h : hs A = 0) : A = 0 := by
  exact trace_conjTranspose_mul_self_eq_zero_iff.mp
    (Complex.ext h (posSemidef_conjTranspose_mul_self A).trace_nonneg.2.symm)

theorem gap (A B : Matrix v v ℂ) :
    hs (A-B) = hs A + hs B - 2*tr (Aᴴ * B) := by
  have eq : tr (Bᴴ*A) = tr (Aᴴ*B) := by
    unfold tr
    rw [show Bᴴ*A = (Aᴴ*B)ᴴ by rw [conjTranspose_mul, conjTranspose_conjTranspose],
        trace_conjTranspose, Complex.star_def, Complex.conj_re]
  unfold hs
  rw [conjTranspose_sub, Matrix.sub_mul, Matrix.mul_sub, Matrix.mul_sub,
    tr_sub, tr_sub, tr_sub, eq]
  ring

theorem tr_mono {A B : Matrix v v ℂ} (h : A ≤ B) : tr A ≤ tr B := by
  have t : 0 ≤ tr (B-A) := (Matrix.le_iff.mp h).trace_nonneg.1
  rwa [tr_sub, sub_nonneg] at t

variable [DecidableEq v]

theorem tr_pos_mul {A B : Matrix v v ℂ} (a : 0 ≤ A) (b : 0 ≤ B) :
    0 ≤ tr (A*B) := by
  obtain ⟨C, rfl⟩ := CStarAlgebra.nonneg_iff_eq_star_mul_self.mp a
  change 0 ≤ (trace (Cᴴ * C * B)).re
  rw [Matrix.mul_assoc, trace_mul_comm]
  exact (b.posSemidef.mul_mul_conjTranspose_same C).trace_nonneg.1

theorem hs_effect {A : Matrix v v ℂ} (a : 0 ≤ A) (b : A ≤ 1) :
    hs A ≤ tr A := by
  have t := tr_pos_mul a (sub_nonneg.mpr b)
  rw [Matrix.mul_sub, Matrix.mul_one, tr_sub, sub_nonneg] at t
  rwa [hs, a.posSemidef.isHermitian.eq]

theorem tr_effect {A B : Matrix v v ℂ} (a : A ≤ 1) (b : 0 ≤ B) :
    tr (A*B) ≤ tr B := by
  have t := tr_pos_mul (sub_nonneg.mpr a) b
  rwa [Matrix.sub_mul, Matrix.one_mul, tr_sub, sub_nonneg] at t

/-- A subunital return with a disjoint injection fits all the
successive densities in the same physical complement. -/
theorem capacity (K : Matrix v v ℂ →+ Matrix v v ℂ) (R : ℕ → Matrix v v ℂ)
    (mono : Monotone K) (supply : R 0 + K 1 ≤ 1)
    (next : ∀ i, R (i+1) = K (R i)) (n : ℕ) :
    ∑ i ∈ Finset.range n, R i ≤ 1 := by
  induction n with
  | zero => simp
  | succ n ih =>
    rw [Finset.sum_range_succ', add_comm]
    simp_rw [next]
    rw [← map_sum]
    exact (add_le_add_right (mono ih) _).trans supply

theorem covers (K : Matrix v v ℂ →+ Matrix v v ℂ) (R : ℕ → Matrix v v ℂ)
    (mono : Monotone K) (supply : R 0 + K 1 ≤ 1)
    (next : ∀ i, R (i+1) = K (R i)) (n : ℕ) (r : ℝ)
    (width : tr (1 : Matrix v v ℂ) = n*r)
    (all : ∀ i < n, tr (R i) = r) : ∑ i ∈ Finset.range n, R i = 1 := by
  have a := Matrix.le_iff.mp (capacity K R mono supply next n)
  have z : tr (1-∑ i ∈ Finset.range n, R i) = 0 := by
    rw [tr_sub, width, tr_sum, Finset.sum_congr rfl
      (g := fun _ => r) (fun i hi => all i (Finset.mem_range.mp hi))]
    simp
  exact (sub_eq_zero.mp (a.trace_eq_zero_iff.mp
    (Complex.ext z a.trace_nonneg.2.symm))).symm

end

section
variable {v : Type*} [Fintype v] [DecidableEq v]

/-- At the last occupied time the exit effect has high overlap with
the actual state. No purity of an earlier history is presupposed. -/
theorem purity (K : Matrix v v ℂ →+ Matrix v v ℂ) (R : ℕ → Matrix v v ℂ)
    (E : Matrix v v ℂ) (mono : Monotone K) (supply : R 0 + K 1 ≤ 1)
    (next : ∀ i, R (i+1) = K (R i))
    (e0 : 0 ≤ E) (e1 : E ≤ 1) (exit : ∀ i, tr (E*R i) = tr (R i)-tr (R (i+1)))
    (n : ℕ) (hn : 0 < n) (r loss : ℝ)
    (width : tr (1 : Matrix v v ℂ) = n*r) (first : tr (R 0) ≤ r)
    (last : 0 ≤ R n) (lower : ∀ i < n, r-loss ≤ tr (R i)) :
    r - hs (R (n-1)) ≤ (3*n+2)*loss := by
  let S := ∑ i ∈ Finset.range n, R i
  have sn : S ≤ 1 := capacity K R mono supply next n
  have overflow : S + R n ≤ 1 := by
    simpa only [Finset.sum_range_succ, S] using capacity K R mono supply next (n+1)
  have big : n * (r-loss) ≤ tr S := by
    simp only [S, tr_sum]
    have h := Finset.sum_le_sum (s := Finset.range n)
      (f := fun _ => r-loss) (g := fun i => tr (R i))
      (fun i hi => lower i (Finset.mem_range.mp hi))
    simpa only [Finset.sum_const, Finset.card_range, nsmul_eq_mul] using h
  have miss : tr (R n) ≤ n * loss := by
    have h := tr_mono overflow
    rw [tr_add, width] at h
    linarith
  have spent : tr (E*S) = tr (R 0) - tr (R n) := by
    simp only [S, Matrix.mul_sum, tr_sum, exit]
    exact Finset.sum_range_sub' (fun i => tr (R i)) n
  have small : tr E ≤ r+n*loss := by
    have h := tr_effect e1 (sub_nonneg.mpr sn)
    rw [Matrix.mul_sub, Matrix.mul_one, tr_sub, spent, tr_sub, width] at h
    have p : 0 ≤ tr (R n) := last.posSemidef.trace_nonneg.1
    linarith
  have good : r - loss - n * loss ≤ tr (E*R (n-1)) := by
    rw [exit, Nat.sub_add_cancel hn]
    exact sub_le_sub (lower _ (Nat.sub_lt hn Nat.one_pos)) miss
  have h : 0 ≤ hs (E-R (n-1)) :=
    (posSemidef_conjTranspose_mul_self (E-R (n-1))).trace_nonneg.1
  rw [gap, e0.posSemidef.isHermitian.eq] at h
  linarith only [h, hs_effect e0 e1, small, good]

end

section
variable {v : Type*} [Fintype v]

theorem left_split (P X : Matrix v v ℂ) (ph : Pᴴ = P) (pp : P*P=P) :
    hs (P*X) + hs (X-P*X) = hs X := by
  have e : tr ((P*X)ᴴ * X) = hs (P*X) := by
    rw [hs, conjTranspose_mul, ph, ← Matrix.mul_assoc _ P, Matrix.mul_assoc Xᴴ P P, pp]
  rw [show hs (X-P*X) = hs (P*X-X) by
      rw [← neg_sub, hs, conjTranspose_neg, Matrix.neg_mul, Matrix.mul_neg, neg_neg, hs],
      gap, e]
  ring

theorem twice (A B : Matrix v v ℂ) :
    2*hs A + hs B ≤ 4*hs A + 2*hs (A-B) := by
  have h : 0 ≤ hs (A+A-B) :=
    (posSemidef_conjTranspose_mul_self (A+A-B)).trace_nonneg.1
  rw [gap, hs, conjTranspose_add, Matrix.add_mul, Matrix.mul_add,
    tr_add, tr_add, Matrix.add_mul, tr_add] at h
  rw [gap]
  unfold hs at *
  linarith

/-- A projection on the artificial history only. The other history
can be arbitrary and is used to bound the cost of this deletion. -/
theorem delete_once (P X Y : Matrix v v ℂ) (ph : Pᴴ=P) (pp : P*P=P) :
    2*hs (X-P*Y) + hs (Y-P*Y) ≤ 2*hs (X-Y) + 4*hs (X-P*X) := by
  have left := left_split P (X-P*Y) ph pp
  rw [Matrix.mul_sub, ← Matrix.mul_assoc, pp, sub_sub_sub_cancel_right] at left
  have right := left_split P (X-Y) ph pp
  rw [Matrix.mul_sub, sub_sub_sub_comm] at right
  linarith only [left, right, twice (X-P*X) (Y-P*Y)]

end

theorem delete_all (n : ℕ) (error drop seen : ℕ → ℝ) (start : error 0 = 0)
    (finish : 0 ≤ error n)
    (step : ∀ i < n, 2*error (i+1)+drop i ≤ 2*error i+4*seen i) :
    ∑ i ∈ Finset.range n, drop i ≤ 4 * ∑ i ∈ Finset.range n, seen i := by
  have h := Finset.sum_le_sum (s := Finset.range n) (fun i hi =>
    show drop i ≤ 2*(error i-error (i+1))+4*seen i by
      linarith only [step i (Finset.mem_range.mp hi)])
  rw [Finset.sum_add_distrib, ← Finset.mul_sum, ← Finset.mul_sum,
    Finset.sum_range_sub', start] at h
  linarith

section
variable {v : Type*} [Fintype v] [DecidableEq v]

noncomputable def split (P X : Matrix v v ℂ) := P*X*P + (1-P)*X*(1-P)

theorem split_comm (P X : Matrix v v ℂ) (pp : P*P=P) :
    P * split P X = split P X * P := by
  have pq : P*(1-P)=0 := by rw [Matrix.mul_sub, Matrix.mul_one, pp, sub_self]
  have qp : (1-P)*P=0 := by rw [Matrix.sub_mul, Matrix.one_mul, pp, sub_self]
  rw [split, Matrix.mul_add, Matrix.add_mul, ← Matrix.mul_assoc P (P*X),
    ← Matrix.mul_assoc P P, pp, ← Matrix.mul_assoc P ((1-P)*X),
    ← Matrix.mul_assoc P (1-P), pq, Matrix.zero_mul, Matrix.zero_mul,
    Matrix.mul_assoc _ P P, pp, Matrix.mul_assoc _ (1-P) P, qp, Matrix.mul_zero]

theorem self_split (P A B : Matrix v v ℂ) (ph : Pᴴ=P) :
    tr (Aᴴ * split P B) = tr ((split P A)ᴴ * B) := by
  unfold split tr
  rw [Matrix.mul_add, trace_add, conjTranspose_add, Matrix.add_mul,
    trace_add, conjTranspose_mul, conjTranspose_mul, conjTranspose_mul,
    conjTranspose_mul, conjTranspose_sub, conjTranspose_one, ph,
    ← Matrix.mul_assoc Aᴴ (P*B) P, trace_mul_comm _ P,
    ← Matrix.mul_assoc Aᴴ ((1-P)*B) (1-P), trace_mul_comm _ (1-P)]
  simp only [Matrix.mul_assoc]

theorem split_loss (P X : Matrix v v ℂ) (ph : Pᴴ=P) (pp : P*P=P) :
    hs (split P X) + hs (split P X-X) = hs X := by
  have idem : split P (split P X) = split P X := by
    let Y := split P X
    have comm : P*Y = Y*P := split_comm P X pp
    have cc : (1-P)*Y = Y*(1-P) := by
      rw [Matrix.sub_mul, Matrix.one_mul, comm, Matrix.mul_sub, Matrix.mul_one]
    have qq : (1-P)*(1-P) = 1-P := by
      rw [Matrix.sub_mul, Matrix.one_mul, Matrix.mul_sub, Matrix.mul_one, pp,
        sub_self, sub_zero]
    change P*Y*P+(1-P)*Y*(1-P)=Y
    rw [comm, cc, Matrix.mul_assoc, Matrix.mul_assoc Y, pp, qq,
      ← Matrix.mul_add, add_sub_cancel, Matrix.mul_one]
  have eq : tr ((split P X)ᴴ * X) = hs (split P X) := by
    rw [hs, self_split _ _ _ ph, idem]
  rw [gap, eq]
  ring

omit [DecidableEq v] in
theorem crop_loss (P X : Matrix v v ℂ) (ph : Pᴴ=P) (pp : P*P=P) :
    hs (P*X*P) + hs (P*X*P-X) = hs X := by
  have eq : tr ((P*X*P)ᴴ * X) = hs (P*X*P) := by
    rw [hs, conjTranspose_mul, conjTranspose_mul, ph]
    unfold tr
    rw [← Matrix.mul_assoc _ (P*X) P, trace_mul_comm _ P]
    simp only [← Matrix.mul_assoc, pp]
    rw [Matrix.mul_assoc _ P P, pp]
  rw [gap, eq]
  ring

end

section
variable {v : Type*} [Fintype v]

/-- The densities in a freely transported frame. At equal endpoint
purity each of the actual projections fixed the incident density. -/
theorem no_change (A : ℕ → Matrix v v ℂ) (n : ℕ)
    (step : ∀ i < n, hs (A (i+1))+hs (A (i+1)-A i) = hs (A i))
    (paid : hs (A 0) ≤ hs (A n)) (j : ℕ) (hj : j ≤ n) : A j = A 0 := by
  have h0 (i : ℕ) : 0 ≤ hs (A (i+1)-A i) :=
    (posSemidef_conjTranspose_mul_self (A (i+1)-A i)).trace_nonneg.1
  have total : ∑ i ∈ Finset.range n, hs (A (i+1)-A i) = 0 := by
    apply le_antisymm _ (Finset.sum_nonneg (fun i _ => h0 i))
    rw [Finset.sum_congr rfl (g := fun i => hs (A i)-hs (A (i+1)))
        (fun i hi => eq_sub_of_add_eq' (step i (Finset.mem_range.mp hi))),
        Finset.sum_range_sub']
    exact sub_nonpos.mpr paid
  have all := (Finset.sum_eq_zero_iff_of_nonneg (s := Finset.range n)
    (fun i _ => h0 i)).mp total
  induction j with
  | zero => rfl
  | succ j ih =>
    have e := sub_eq_zero.mp (hs_zero _ (all j (Finset.mem_range.mpr hj)))
    exact e.trans (ih (Nat.le_of_succ_le hj))

/-- One last unobserved block can be filled by subtraction. -/
theorem all_blocks (N X : Matrix v v ℂ) (A : ℕ → Matrix v v ℂ)
    (n : ℕ) (whole : ∑ i ∈ Finset.range (n+1), A i = N)
    (xn : X*N = X) (nx : N*X = X)
    (early : ∀ i < n, X*A i = A i*X) :
    ∀ i < n+1, X*A i = A i*X := by
  have e : X * (∑ i ∈ Finset.range (n+1), A i) =
      (∑ i ∈ Finset.range (n+1), A i) * X := by rw [whole, xn, nx]
  rw [Matrix.mul_sum, Matrix.sum_mul, Finset.sum_range_succ,
    Finset.sum_range_succ, Finset.sum_congr rfl (g := fun i => A i*X)
      (fun i hi => early i (Finset.mem_range.mp hi)), add_right_inj] at e
  intro i hi
  rcases Nat.lt_or_eq_of_le (Nat.le_of_lt_succ hi) with h|h
  · exact early i h
  · rwa [h]

/-- Select a whole physical site from the actual surviving blocks,
including the last block when the run ends at the preceding b. -/
theorem selected {w : Type*} [Fintype w]
    (N P E : Matrix v v ℂ) (A : ℕ → Matrix v v ℂ) (Y : Matrix v w ℂ)
    (J : ℕ → Matrix w v ℂ) (n : ℕ)
    (whole : ∑ i ∈ Finset.range (n+1), A i = N)
    (pn : (P-E)*N = P-E) (np : N*(P-E) = P-E)
    (early : ∀ i < n, (P-E)*A i = A i*(P-E))
    (tag : (P-E)*Y = 0)
    (cover : ∀ i < n+1, A i * Y * J i = A i) :
    P = E := by
  have h := all_blocks N _ A n whole pn np early
  have z (i) (hi : i < n+1) : (P-E)*A i = 0 := by
    calc
      _ = (P-E)*(A i * Y * J i) := by rw [cover i hi]
      _ = 0 := by rw [← Matrix.mul_assoc, ← Matrix.mul_assoc, h i hi,
        Matrix.mul_assoc _ (P-E) Y, tag, Matrix.mul_zero, Matrix.zero_mul]
  apply sub_eq_zero.mp
  calc
    _ = (P-E)*N := pn.symm
    _ = 0 := by
      rw [← whole, Matrix.mul_sum]
      exact Finset.sum_eq_zero (fun i hi => z i (Finset.mem_range.mp hi))

end

section
variable {v w a : Type*} [Fintype v] [Fintype w] [DecidableEq w]

/-- On either answer of the actual forelast site, absence of L
excludes T as well. C and S are the two old amplitude diagonals. -/
theorem forelast (P U : Matrix v v ℂ) (H L T J : Matrix v w ℂ)
    (C S Ci Si : Matrix w w ℂ) (X : Matrix v a ℂ)
    (c : Ci*C=1) (s : Si*S=1)
    (old : Hᴴ = C*Lᴴ + S*Tᴴ) (prep : Hᴴ*U=Jᴴ)
    (keep : Jᴴ*P=Jᴴ) (mark : Lᴴ*U*P=C*Jᴴ)
    (branch : P*X=X ∨ P*X=0) (quiet : Lᴴ*(U*X)=0) :
    Hᴴ*(U*X)=0 ∧ Tᴴ*(U*X)=0 := by
  have hz : Hᴴ*(U*X)=0 := by
    rw [← Matrix.mul_assoc, prep]
    rcases branch with yes | no
    · have h : C*(Jᴴ*X)=0 := by
        rw [← Matrix.mul_assoc, ← mark, Matrix.mul_assoc, yes, Matrix.mul_assoc, quiet]
      have clear := congrArg (fun z => Ci*z) h
      dsimp only at clear
      rwa [← Matrix.mul_assoc, c, Matrix.one_mul, Matrix.mul_zero] at clear
    · rw [← keep, Matrix.mul_assoc, no, Matrix.mul_zero]
  refine ⟨hz, ?_⟩
  rw [old, Matrix.add_mul, Matrix.mul_assoc C, quiet, Matrix.mul_zero, zero_add,
    Matrix.mul_assoc] at hz
  have clear := congrArg (fun z => Si*z) hz
  dsimp only at clear
  rwa [← Matrix.mul_assoc, s, Matrix.one_mul, Matrix.mul_zero] at clear

end

section
variable {v : Type*} [Fintype v] [DecidableEq v]

/-- Join the occupied groups and the two originally measured groups.
B here is the squared command on one turn, before the normalization
has been established. -/
theorem mass_covers (B W N : Matrix v v ℂ) (A : ℕ → Matrix v v ℂ) (n : ℕ)
    (whole : ∑ j ∈ Finset.range n, A j = N) (full : W+N=1)
    (initial : B*W=W) (old : ∀ j < n, B*A j=A j) : B = 1 := by
  have rest : B*N=N := by
    rw [← whole, Matrix.mul_sum]
    exact Finset.sum_congr rfl (fun j hj => old j (Finset.mem_range.mp hj))
  calc
    B = B*(W+N) := by rw [full, Matrix.mul_one]
    _ = 1 := by rw [Matrix.mul_add, initial, rest, full]

/-- The capacity and exit identities suffice for rigidity of a
complete list of measurements in freely transported coordinates. -/
theorem saturated (K : Matrix v v ℂ →+ Matrix v v ℂ) (R : ℕ → Matrix v v ℂ)
    (E : Matrix v v ℂ) (mono : Monotone K) (supply : R 0 + K 1 ≤ 1)
    (next : ∀ i, R (i+1) = K (R i))
    (e0 : 0 ≤ E) (e1 : E ≤ 1) (exit : ∀ i, tr (E*R i) = tr (R i)-tr (R (i+1)))
    (n : ℕ) (hn : 0 < n) (r : ℝ) (width : tr (1 : Matrix v v ℂ) = n*r)
    (last : 0 ≤ R n) (quiet : ∀ i < n, tr (R i)=r)
    {d : Type*} [Fintype d] (A : ℕ → Matrix d d ℂ) (m : ℕ)
    (step : ∀ i < m, hs (A (i+1))+hs (A (i+1)-A i) = hs (A i))
    (initial : hs (A 0)=r) (final : hs (A m)=hs (R (n-1))) :
    (∑ i ∈ Finset.range n, R i = 1) ∧ ∀ i ≤ m, A i = A 0 := by
  have h := purity K R E mono supply next e0 e1 exit n hn r 0 width
    (quiet 0 hn).le last (fun i hi => by rw [quiet i hi, sub_zero])
  refine ⟨covers K R mono supply next n r width quiet,
    no_change A m step ?_⟩
  rw [initial, final]
  linarith

end

section
variable {v w : Type*} [Fintype v] [Fintype w] [DecidableEq w]

/-- The real part of a single averaged comparison suffices, also for
complex frames of arbitrary rank. -/
theorem phase (X Y : Matrix v w ℂ) (xx : Xᴴ*X=1) (yy : Yᴴ*Y=1)
    (bright : tr (Xᴴ*Y) = tr (1 : Matrix w w ℂ)) : Y=X := by
  have eq : tr (Yᴴ*X) = tr (Xᴴ*Y) := by
    unfold tr
    rw [show Yᴴ*X = (Xᴴ*Y)ᴴ by rw [conjTranspose_mul, conjTranspose_conjTranspose],
        trace_conjTranspose, Complex.star_def, Complex.conj_re]
  have z : tr ((Y-X)ᴴ*(Y-X))=0 := by
    rw [conjTranspose_sub, Matrix.sub_mul, Matrix.mul_sub, Matrix.mul_sub,
      tr_sub, tr_sub, tr_sub, xx, yy, eq, bright]
    ring
  exact sub_eq_zero.mp (trace_conjTranspose_mul_self_eq_zero_iff.mp
    (Complex.ext z (posSemidef_conjTranspose_mul_self (Y-X)).trace_nonneg.2.symm))

/-- F is the first free arrival in the two old groups. -/
theorem last_pair (M : Matrix v v ℂ) (L T F : Matrix v w ℂ)
    (norm : Fᴴ*F=1) (live : Lᴴ*L=1)
    (arrive : F=L*(Lᴴ*F)+T*(Tᴴ*F)) (quiet : (M*T)ᴴ*T=0)
    (back : Mᴴ*T=F) (loop : M*F=T) :
    ∃ R : Matrix w w ℂ, Rᴴ*R=1 ∧ R*Rᴴ=1 ∧ F=L*R ∧ M*L=T*Rᴴ := by
  rw [conjTranspose_mul, Matrix.mul_assoc, back] at quiet
  let R := Lᴴ*F
  have lf : F=L*R := by rwa [quiet, Matrix.mul_zero, add_zero] at arrive
  have rr : Rᴴ*R=1 := by
    rw [lf, conjTranspose_mul, Matrix.mul_assoc, ← Matrix.mul_assoc Lᴴ,
      live, Matrix.one_mul] at norm
    exact norm
  have right := mul_eq_one_comm.mp rr
  refine ⟨R, rr, right, lf, ?_⟩
  rw [← loop, lf, Matrix.mul_assoc, Matrix.mul_assoc, right, Matrix.mul_one]

variable [DecidableEq v]

theorem pow_isometry (M : Matrix v v ℂ) (h : Mᴴ*M=1) (k : ℕ) :
    (M^k)ᴴ*M^k = 1 := by
  induction k with
  | zero => simp
  | succ k ih =>
    rw [pow_succ', conjTranspose_mul, Matrix.mul_assoc, ← Matrix.mul_assoc Mᴴ,
      h, Matrix.one_mul, ih]

omit [DecidableEq w] in
/-- Every power trace of the full command is recovered from the old
columns if the consecutive groups fill the port. -/
theorem moments (M : Matrix v v ℂ) (T : Matrix v w ℂ) (m k : ℕ)
    (iso : Mᴴ*M=1)
    (full : ∑ i ∈ Finset.range m, (M^i*T)*(M^i*T)ᴴ = 1) :
    trace (M^k) = (m:ℂ)*trace (Tᴴ*M^k*T) := by
  have h (i : ℕ) : trace (M^k * (M^i*T * (M^i*T)ᴴ)) = trace (Tᴴ*M^k*T) := by
    rw [← Matrix.mul_assoc _ _ (M^i*T)ᴴ, trace_mul_comm, conjTranspose_mul,
      ← Matrix.mul_assoc (M^k), ← pow_add, Nat.add_comm k i, pow_add,
      Matrix.mul_assoc, Matrix.mul_assoc _ (M^k), ← Matrix.mul_assoc (M^i)ᴴ,
      pow_isometry M iso, Matrix.one_mul, ← Matrix.mul_assoc]
  calc
    _ = trace (M^k * ∑ i ∈ Finset.range m, (M^i*T)*(M^i*T)ᴴ) := by
      rw [full, Matrix.mul_one]
    _ = _ := by simp only [Matrix.mul_sum, trace_sum, h, Finset.sum_const,
      Finset.card_range, nsmul_eq_mul]

end

section
variable {v : Type*} [Fintype v] [DecidableEq v]

/-- Zero cross-errors of a general effect with two positive states
imply their orthogonality. -/
theorem zero_product (A B : Matrix v v ℂ) (a : 0 ≤ A) (b : 0 ≤ B)
    (z : tr (A*B) = 0) : A*B=0 := by
  obtain ⟨X, rfl⟩ := CStarAlgebra.nonneg_iff_eq_star_mul_self.mp a
  obtain ⟨Y, rfl⟩ := CStarAlgebra.nonneg_iff_eq_star_mul_self.mp b
  have h : hs (X*Yᴴ)=0 := by
    unfold hs tr
    rw [conjTranspose_mul, conjTranspose_conjTranspose, Matrix.mul_assoc, trace_mul_comm Y]
    simp only [Matrix.mul_assoc] at z ⊢
    exact z
  change Xᴴ*X*(Yᴴ*Y) = 0
  rw [Matrix.mul_assoc, ← Matrix.mul_assoc X Yᴴ, hs_zero _ h, Matrix.zero_mul,
    Matrix.mul_zero]

theorem distinct (F A B : Matrix v v ℂ) (a : 0 ≤ A) (b : 0 ≤ B)
    (f0 : 0 ≤ F) (f1 : F ≤ 1) (first : tr ((1-F)*A)=0)
    (old : tr (F*B)=0) : A*B=0 := by
  have id := zero_product _ _ (sub_nonneg.mpr f1) a first
  rw [Matrix.sub_mul, Matrix.one_mul, sub_eq_zero] at id
  have adj := congrArg conjTranspose id
  rw [conjTranspose_mul, a.posSemidef.isHermitian.eq, f0.posSemidef.isHermitian.eq] at adj
  calc
    _ = A*F*B := by rw [← adj]
    _ = 0 := by rw [Matrix.mul_assoc, zero_product F B f0 b old, Matrix.mul_zero]

theorem reader (F W : Matrix v v ℂ) (R : ℕ → Matrix v v ℂ) (n : ℕ)
    (f0 : 0 ≤ F) (keep : F*W=W)
    (old : ∀ i < n, tr (F*R i) = 0) (positive : ∀ i < n, 0 ≤ R i)
    (filled : W + ∑ i ∈ Finset.range n, R i = 1) : F=W := by
  have drop : F*(∑ i ∈ Finset.range n, R i)=0 := by
    rw [Matrix.mul_sum]
    refine Finset.sum_eq_zero (fun i hi => ?_)
    have e := Finset.mem_range.mp hi
    exact zero_product _ _ f0 (positive i e) (old i e)
  calc
    F = F*(W+∑ i ∈ Finset.range n, R i) := by rw [filled, Matrix.mul_one]
    _ = W := by rw [Matrix.mul_add, keep, drop, add_zero]

end

/-- Separate terminal runs suffice for the two marginal effects. R i k
is the density effect of block i at time k, counting i backwards.
The input may already have coherent off-diagonal entries. -/
theorem marginal {v : Type*} (current held : ℕ → Matrix v v ℂ)
    (R : ℕ → ℕ → Matrix v v ℂ) (n : ℕ)
    (balance : ∀ i < n, current (i+1) = held i + R 0 i)
    (shift : ∀ j k, j+k+1 < n → R j (k+1) = R (j+1) k)
    (i : ℕ) (hi : i < n) : current (i+1)-held i=R i 0 := by
  have h (k j : ℕ) (hj : j+k < n) : R j k = R (j+k) 0 := by
    induction k generalizing j with
    | zero => rfl
    | succ k ih =>
      rw [shift j k (by rwa [Nat.add_assoc]), ih (j+1) (by
        simpa only [Nat.add_assoc, Nat.add_comm 1 k] using hj)]
      rw [Nat.add_assoc, Nat.add_comm 1 k]
  rw [balance i hi, add_sub_cancel_left, h i 0 (by simpa only [zero_add] using hi),
      zero_add]

end D0RepeatedAnswer
