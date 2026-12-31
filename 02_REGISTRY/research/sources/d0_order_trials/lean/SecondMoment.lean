import Packets

/-!
Count all complete packets and the subset where a single feature
deviates. No independence assumptions on any physical source.
-/
noncomputable section
namespace D0.Bias
open D0.Stationary D0.ScenePrice D0.Far
open scoped Classical

def steps (L : ℕ) := L^2 * 2^L
def cheap {d : ℕ} (r : ℝ) (f : Feature d) (L : ℕ) (s : Zone) :=
  Finset.univ.filter (fun u : Packet d (steps L) s =>
    (steps L:ℝ) ≤ L*|tally r f (steps L) s u|)

variable {p r k : ℝ} {d : ℕ} (h : Scale p r k)
include h

theorem law_nn (d m : ℕ) (s : Zone) (u : Packet d m s) :
    0 ≤ law r d m s u := by
  have e := law_price h d m s u
  exact (pos_of_mul_pos_left (e.symm ▸ amp_pos h (otherEnd d m s u))
    (mul_pos (pow_pos (by linarith [h.left]) _) (amp_pos h s)).le).le

theorem variance (f : Feature d) (m : ℕ) (s : Zone) (x : ℝ) :
    ∑ t, law r d m s t * (x + tally r f m s t)^2 ≤ x^2 + m := by
  induction m generalizing s x with
  | zero =>
    simp only [tally, add_zero,← Finset.sum_mul,probability h,Nat.cast_zero,one_mul,
      le_refl]
  | succ m ih =>
    rw [peel]
    let z := fun u => score r f s u
    let q := weight r d s
    calc
      _ ≤ ∑ u, q u * ((x+z u)^2 + m) := by
        refine Finset.sum_le_sum fun u _ => ?_
        simp only [law,tally,← add_assoc,mul_assoc,← Finset.mul_sum]
        exact mul_le_mul_of_nonneg_left (ih _ _) (weight_pos h d s u).le
      _ ≤ ∑ u, ((x^2+1+m)*q u + 2*x*(q u*z u)) := by
        refine Finset.sum_le_sum fun u _ => ?_
        have one : (z u)^2 ≤ 1 := by
          have e := pow_le_pow_left₀ (abs_nonneg _) (unit h f s u) 2
          simpa [z] using e
        have pos : 0 ≤ q u := (weight_pos h d s u).le
        linarith [mul_nonneg pos (sub_nonneg.mpr one)]
      _ = _ := by
        simp only [Finset.sum_add_distrib,← Finset.mul_sum,q,z,weight_sum h,center h,
          Nat.cast_succ]
        ring

theorem count_all (m d : ℕ) (s : Zone) :
    (Fintype.card (Packet d m s):ℝ) ≤ 2*r^(d*m) := by
  have b := Finset.sum_le_sum (s:=Finset.univ) (fun t _ => enough h d m s t)
  simpa only [Finset.sum_const,Finset.card_univ,nsmul_eq_mul,mul_one,← Finset.sum_mul,
    probability h,one_mul] using b

theorem count_rare (f : Feature d) {L : ℕ} (big : 0 < L) (s : Zone) :
    ((cheap r f L s).card:ℝ)*2^L ≤ 2*r^(d*steps L) := by
  let m := steps L
  have pos : 0 < (m:ℝ) := by exact_mod_cast (show 0 < steps L by unfold steps; positivity)
  let S := cheap r f L s
  let q := law r d m s
  let z := tally r f m s
  have v : ∑ t, q t * z t ^2 ≤ m := by
    simpa [q,z] using
      variance h f m s 0
  have b : (∑ t ∈ S, q t) * (2:ℝ)^L ≤ 1 := by
    apply le_of_mul_le_mul_left _ pos
    rw [mul_one,mul_comm (m:ℝ),Finset.sum_mul,Finset.sum_mul]
    apply le_trans _ v
    apply le_trans _ (Finset.sum_le_sum_of_subset_of_nonneg (Finset.subset_univ S)
      (fun u _ _ => mul_nonneg (law_nn h d m s u) (sq_nonneg (z u))))
    refine Finset.sum_le_sum fun u hu => ?_
    have bigz : (m:ℝ) ≤ L*|z u| := (Finset.mem_filter.mp hu).2
    have e := pow_le_pow_left₀ pos.le bigz 2
    rw [mul_pow,sq_abs] at e
    have e' : (2:ℝ)^L*m ≤ (z u)^2 := by
      apply le_of_mul_le_mul_left _ (show 0 < (L:ℝ)^2 by positivity)
      rw [← mul_assoc, show (L:ℝ)^2 * 2^L = (m:ℝ) by simp [m,steps],← sq]
      exact e
    rw [mul_assoc]
    exact mul_le_mul_of_nonneg_left e' (law_nn h _ _ _ _)
  have each := Finset.sum_le_sum (s:=S) (fun t _ => enough h d m s t)
  simp only [Finset.sum_const,nsmul_eq_mul,mul_one,← Finset.sum_mul] at each
  have rr : 0 < r := by linarith [h.left]
  apply le_trans (mul_le_mul_of_nonneg_right each (by positivity : (0:ℝ) ≤ 2^L))
  rw [mul_right_comm]
  exact mul_le_of_le_one_left (by positivity) b

#print axioms variance
#print axioms count_all
#print axioms count_rare
end D0.Bias
