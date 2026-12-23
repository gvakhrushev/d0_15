import Toll

/-!
Equality of costs for the three possible numbers of confirmations.
Only the given logarithm and scale are used. No premise giving the
multiplicities from observations is built into the arithmetic.
-/
namespace D0.Independent.Toll
noncomputable section

theorem separate {x u v m n : ℕ} (h : 1 < x) (a : x.Coprime u) (b : x.Coprime v)
    (eq : x^m*u = x^n*v) : m = n := by
  apply le_antisymm
  · apply (Nat.pow_dvd_pow_iff_le_right h).mp
    apply ((b.pow_left m).dvd_mul_right).mp
    rw [← eq]
    exact dvd_mul_right _ _
  apply (Nat.pow_dvd_pow_iff_le_right h).mp
  apply ((a.pow_left n).dvd_mul_right).mp
  rw [eq]
  exact dvd_mul_right _ _

theorem recover {i j k r s t : ℕ}
    (h : A^i*B^j*C^k = A^r*B^s*C^t) : i = r ∧ j = s ∧ k = t := by
  have ab : A.Coprime B := by decide
  have ac : A.Coprime C := by decide
  have bc : B.Coprime C := by decide
  refine ⟨separate (by decide : 1 < A) ((ab.pow_right j).mul_right (ac.pow_right k))
    ((ab.pow_right s).mul_right (ac.pow_right t)) ?_,
    separate (by decide : 1 < B) ((ab.symm.pow_right i).mul_right (bc.pow_right k))
      ((ab.symm.pow_right r).mul_right (bc.pow_right t)) ?_,
    separate (by decide : 1 < C) ((ac.symm.pow_right i).mul_right (bc.symm.pow_right j))
      ((ac.symm.pow_right r).mul_right (bc.symm.pow_right s)) ?_⟩ <;>
    convert h using 1 <;> ring

def raw (x : ℝ) (i j k : ℕ) := num x 1 ^ i * num x 2 ^ j * num x 3 ^ k

theorem rawpair (i j k : ℕ) : pair (raw p i j k) (raw other i j k) :=
  (((numerator 1).pow i).mul ((numerator 2).pow j)).mul ((numerator 3).pow k)

theorem norm (i j k : ℕ) :
    raw p i j k * raw other i j k = ((A^i*B^j*C^k:ℕ):ℝ) := by
  push_cast
  rw [← normOne,← normTwo,← normThree]
  simp only [raw,mul_pow]
  ring

theorem raw_eq {i j k r s t : ℕ} (e : raw p i j k = raw p r s t) :
    i = r ∧ j = s ∧ k = t := by
  have eq : pair (raw p i j k) (raw other r s t) := by rw [e]; exact rawpair _ _ _
  have h := (rawpair _ _ _).unique eq
  have u := norm i j k
  rw [e,h,norm] at u
  exact recover (by exact_mod_cast u.symm)

def add (i j k : ℕ) := i * J 1 + j * J 2 + k * J 3

theorem cost (i j k : ℕ) : add i j k =
    (i+j+k:ℕ) * Real.log scale - Real.log (raw p i j k) := by
  have a := positive 1
  have b := positive 2
  have c := positive 3
  simp only [raw,Real.log_mul (show num p 1^i * num p 2^j ≠ 0 by positivity)
    (show num p 3^k ≠ 0 by positivity),
    Real.log_mul (show num p 1^i ≠ 0 by positivity) (show num p 2^j ≠ 0 by positivity),
    Real.log_pow, add,amount,Nat.cast_add]
  ring

theorem nat_counts {i j k r s t : ℕ} (slots : i+j+k = r+s+t)
    (paid : add i j k = add r s t) : i = r ∧ j = s ∧ k = t := by
  rw [cost,cost,slots] at paid
  have e : Real.log (raw p i j k) = Real.log (raw p r s t) := by linarith only [paid]
  have a := positive 1
  have b := positive 2
  have c := positive 3
  have v := congrArg Real.exp e
  rw [Real.exp_log (show 0 < raw p i j k by unfold raw; positivity),
      Real.exp_log (show 0 < raw p r s t by unfold raw; positivity)] at v
  exact raw_eq v

def bill (a b c : ℤ) : ℝ := a * J 1 + b * J 2 + c * J 3

theorem split_pay (i j k : ℤ) :
    add i.toNat j.toNat k.toNat - add (-i).toNat (-j).toNat (-k).toNat = bill i j k := by
  have e (a : ℤ) : (a.toNat:ℝ) - (-a).toNat = a := by
    exact_mod_cast Int.toNat_sub_toNat_neg a
  unfold add bill
  linear_combination J 1*e i + J 2*e j + J 3*e k

theorem signed_counts {i j k : ℤ} (slots : i+j+k = 0)
    (paid : bill i j k = 0) : i = 0 ∧ j = 0 ∧ k = 0 := by
  have e := nat_counts (i := i.toNat) (j := j.toNat) (k := k.toNat)
    (r := (-i).toNat) (s := (-j).toNat) (t := (-k).toNat) (by omega)
    (sub_eq_zero.mp ((split_pay _ _ _).trans paid))
  omega

end
end D0.Independent.Toll
