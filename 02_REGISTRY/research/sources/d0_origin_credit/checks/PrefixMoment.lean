import PrefixCount

/-!
Control all words of one length for the cost of one second moment.
The bound keeps the probability of each individual prefix in the
auxiliary count, rather than paying once per word.
-/
noncomputable section
namespace D0.Origin.OneReader
open D0.ScenePrice D0.Bias D0.Stationary D0.Far
open D0.Foundation.EndogenousActionQuantum D0.Foundation.VerifiabilityNecessity
open MeasureTheory Filter
open scoped Classical Topology

variable {p r k : ℝ} {d q : ℕ} {z : Zone}

theorem single (h : Scale p r k) (hd : q ≤ d) (u : Orders q z) (s : Zone) :
    ∑ w, weight r d s w * (D0.Bias.score r (mark d z u) s w)^2 ≤ weight r q z u := by
  let m := forecast r (mark d z u) s
  let f := mark d z u
  have lo : m ≤ weight r q z u := by
    unfold m
    rw [centered h _ _ hd]
    split
    · exact le_rfl
    · exact (weight_pos h _ _ _).le
  have step (w : Orders d s) : weight r d s w * (D0.Bias.score r f s w)^2 ≤
      weight r d s w * f.count s w - 2*m*(weight r d s w*f.count s w) + m^2*weight r d s w := by
    have one := f.small s w
    have b : (f.count s w)^2 ≤ f.count s w := by nlinarith [one.1,one.2]
    change weight r d s w * (f.count s w - m)^2 ≤ _
    linarith only [mul_le_mul_of_nonneg_left b (weight_pos h d s w).le]
  have sum := Finset.sum_le_sum (s:=Finset.univ) (fun w _ => step w)
  rw [Finset.sum_add_distrib,Finset.sum_sub_distrib,← Finset.mul_sum,← Finset.mul_sum,
    weight_sum h] at sum
  have b : (∑ w, weight r d s w * f.count s w) = m := rfl
  rw [b] at sum
  change (∑ w, weight r d s w * (D0.Bias.score r f s w)^2) ≤ _
  linarith [sq_nonneg m]

theorem one_word (h : Scale p r k) (hd : q ≤ d) (u : Orders q z)
    (m : ℕ) (s : Zone) (c : ℝ) :
    ∑ t, law r d m s t * (c + tally r (mark d z u) m s t)^2 ≤ c^2 + m*weight r q z u := by
  induction m generalizing s c with
  | zero => simp [tally,← Finset.sum_mul,D0.Bias.probability h]
  | succ m ih =>
    rw [D0.Bias.peel]
    let a := fun t => D0.Bias.score r (mark d z u) s t
    let v := weight r d s
    let b := weight r q z u
    calc
      _ ≤ ∑ t, v t * ((c + a t)^2 + m*b) := by
        refine Finset.sum_le_sum fun t _ => ?_
        simp only [law,tally,← add_assoc,mul_assoc,← Finset.mul_sum]
        exact mul_le_mul_of_nonneg_left (ih _ _) (weight_pos h d s t).le
      _ = ∑ t, ((c^2 + m*b)*v t + 2*c*(v t*a t) + v t*(a t)^2) :=
        Finset.sum_congr rfl fun t _ => by ring
      _ ≤ _ := by
        simp only [Finset.sum_add_distrib,← Finset.mul_sum,a,v,b,weight_sum h,
          center h,Nat.cast_succ]
        linarith [single h hd u s]

def squares (r : ℝ) (z : Zone) (q : ℕ) {d m : ℕ} {s : Zone} (t : Packet d m s) :=
  ∑ u : Orders q z, (tally r (mark d z u) m s t)^2

theorem moment (h : Scale p r k) (hd : q ≤ d) (z : Zone) (m : ℕ) (s : Zone) :
    ∑ t, law r d m s t * squares r z q t ≤ m := by
  simp only [squares,Finset.mul_sum]
  rw [Finset.sum_comm]
  have a := Finset.sum_le_sum (s:=Finset.univ) (fun u _ => one_word h hd (z:=z) u m s 0)
  simpa only [zero_add,zero_pow (by decide : 2 ≠ 0),← Finset.mul_sum,weight_sum h,mul_one] using a

theorem pair_bound (r : ℝ) (z : Zone) (u v : Orders q z) {m : ℕ} {s : Zone}
    (t : Packet d m s) :
    (tally r (mark d z u) m s t - tally r (mark d z v) m s t)^2 ≤ 2*squares r z q t := by
  let a := fun w : Orders q z => tally r (mark d z w) m s t
  by_cases eq : u=v
  · subst v
    simp only [sub_self,squares,zero_pow (by decide : 2 ≠ 0)]
    positivity
  have e : (a u)^2 + (a v)^2 ≤ squares r z q t := by
    have b := Finset.sum_le_sum_of_subset_of_nonneg (Finset.subset_univ {u,v})
      (fun w _ _ => sq_nonneg (a w))
    simpa [eq,squares,a] using b
  change (a u - a v)^2 ≤ _
  nlinarith [sq_nonneg (a u + a v)]

#print axioms D0.Origin.OneReader.single
#print axioms D0.Origin.OneReader.one_word
#print axioms D0.Origin.OneReader.moment
#print axioms D0.Origin.OneReader.pair_bound
end D0.Origin.OneReader
