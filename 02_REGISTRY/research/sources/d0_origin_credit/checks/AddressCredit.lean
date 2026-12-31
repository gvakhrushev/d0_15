import Fibres

/-!
One pre-existing equality service, at one fixed setting of the paid slots.
The reader is set before an arbitrary late reference. We count all legal
completions of each compatible old prefix, without assuming a singleton.
-/
noncomputable section
namespace D0.Origin
open D0.ScenePrice D0.Stationary D0.Far D0.Bias Filter
open scoped Topology Classical

variable {d : ℕ} {s : Zone}
variable {p r k : ℝ}

abbrev Completions (A : Finset (Orders d s)) (K n : ℕ) :=
  (v : {u // u ∈ A}) × Orders (3*n+K) (arriving d s v.val)

def total (A : Finset (Orders d s)) (K n : ℕ) :=
  ∑ v ∈ A, labels (arriving d s v) K n

def placesNeeded (A : Finset (Orders d s)) (x : Zone) (K n : ℕ) :=
  ⌈(total A K n : ℝ) / places x n⌉₊

def charge (A : Finset (Orders d s)) (x : Zone) (K n : ℕ) :=
  fee (placesNeeded A x K n)

def released (A : Finset (Orders d s)) (x : Zone) (K : ℕ) :=
  diff (old s x (d+K)) (charge A x K)

def mass (r : ℝ) (A : Finset (Orders d s)) := ∑ v ∈ A, D0.Bias.weight r d s v

theorem count (A : Finset (Orders d s)) (K n : ℕ) :
    Fintype.card (Completions A K n) = total A K n := by
  unfold Completions
  rw [Fintype.card_sigma]
  simp only [Fintype.card_congr (number _ _),Fintype.card_fin]
  exact Finset.sum_coe_sort A (fun v => labels (arriving d s v) K n)

theorem capacity (A : Finset (Orders d s)) (x : Zone) (K n w : ℕ) :
    charge A x K n ≤ w ↔ total A K n ≤ Nat.fib (w+1) * places x n := by
  rw [charge,exact_price,placesNeeded,Nat.ceil_le,
    div_le_iff₀ (by exact_mod_cast room x n : 0 < (places x n : ℝ))]
  norm_cast

theorem old_test (A : Finset (Orders d s)) (x : Zone) (K n w : ℕ) :
    Addressable (Completions A K n) (Orders n x × Orders n x) w ↔
      charge A x K n ≤ w := by
  rw [equivalent (Fintype.equivFin _) (paired x n) (room x n),count,capacity]

/-- Two independent observations at the boundary rule out both signs
of a wrong quote. Zero is tested by feasibility alone. -/
theorem quote (A : Finset (Orders d s)) (x : Zone) (K n w : ℕ) :
    (Addressable (Completions A K n) (Orders n x × Orders n x) w ∧
      (0 < w → ¬Addressable (Completions A K n) (Orders n x × Orders n x) (w-1))) ↔
    w = charge A x K n := by
  simp only [old_test]
  omega

theorem singleton (u : Orders d s) (x : Zone) (K : ℕ) :
    charge {u} x K = old (arriving d s u) x K := by
  funext n
  simp [charge,old,placesNeeded,total,address,D0.Far.split]

/-- The ceiling is taken once, after the disjoint completions are pooled. -/
theorem scale_limit (h : Scale p r k) (A : Finset (Orders d s)) (x : Zone) (K : ℕ) :
    Tendsto (fun n => (placesNeeded A x K n : ℝ)/r^n) atTop
      (𝓝 (∑ v ∈ A, contribution r (arriving d s v) x K)) := by
  have pr : 1 < r := by linarith [h.left]
  have pr' : 0 < r := by linarith
  have vanishes : Tendsto (fun n : ℕ => (1:ℝ)/r^n) atTop (𝓝 0) := by
    simpa only [one_div,inv_pow] using
      (tendsto_pow_atTop_nhds_zero_of_lt_one (inv_nonneg.mpr pr'.le) (inv_lt_one_of_one_lt₀ pr))
  have low : Tendsto (fun n => ((total A K n:ℝ)/places x n)/r^n) atTop
      (𝓝 (∑ v ∈ A, contribution r (arriving d s v) x K)) := by
    have z := tendsto_finsetSum (f:=fun v n => D0.Far.split (arriving d s v) x K n / r^n)
      (a:=fun v => contribution r (arriving d s v) x K) A
      (fun v _ => unsplit h (arriving d s v) x K)
    simp only [total,Nat.cast_sum,Finset.sum_div]
    exact z
  have high := low.add vanishes
  rw [add_zero] at high
  apply tendsto_of_tendsto_of_tendsto_of_le_of_le low high
  · exact fun n => div_le_div_of_nonneg_right (Nat.le_ceil _) (pow_nonneg pr'.le n)
  · intro n
    change _ ≤ _ / _ + _ / _
    rw [← add_div]
    exact div_le_div_of_nonneg_right (Nat.ceil_lt_add_one (by positivity)).le
      (pow_nonneg pr'.le n)

theorem mass_pos (h : Scale p r k) {A : Finset (Orders d s)} (ha : A.Nonempty) :
    0 < mass r A := Finset.sum_pos (fun u _ => weight_pos h d s u) ha

theorem quota (h : Scale p r k) (A : Finset (Orders d s)) (x : Zone) (K : ℕ) :
    (∑ v ∈ A, contribution r (arriving d s v) x K) =
      contribution r s x (d+K) * mass r A := by
  have pr : 0 < r := by linarith [h.left]
  have ax := amp_pos h x
  have first := amp_pos h s
  rw [mass,Finset.mul_sum]
  apply Finset.sum_congr rfl
  intro v _
  rw [contribution,contribution,D0.Bias.weight,pow_add]
  field_simp

/-- The absolute saving follows from the two integer frontiers. The
physical observation law and the net score are not used here. -/
theorem saving (h : Scale p r k) {A : Finset (Orders d s)} (ha : A.Nonempty)
    (x : Zone) (K : ℕ) :
    Tendsto (mean (released A x K)) atTop (𝓝 (-Real.logb p (mass r A))) := by
  have top := discrete h (D0.Far.weight h s x (d+K)) (order_count h s x (d+K))
  have lim := scale_limit h A x K
  rw [quota h] at lim
  have w := D0.Far.weight h s x (d+K)
  have m := mass_pos h ha
  have bottom := discrete h (mul_pos w m) lim
  have v := difference (irrational h) top bottom
  rw [Real.logb_mul w.ne' m.ne'] at v
  unfold released charge old
  convert v using 2
  ring

end D0.Origin

#print axioms D0.Origin.count
#print axioms D0.Origin.capacity
#print axioms D0.Origin.old_test
#print axioms D0.Origin.quote
#print axioms D0.Origin.singleton
#print axioms D0.Origin.scale_limit
#print axioms D0.Origin.mass_pos
#print axioms D0.Origin.quota
#print axioms D0.Origin.saving
