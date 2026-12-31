import PrefixMoment

/-!
One preannounced table. Index zero covers entire words at the old
threshold. Every proper nonempty prefix is covered as well.
-/
noncomputable section
namespace D0.Origin.OneReader
open D0.ScenePrice D0.Bias D0.Stationary D0.Far
open D0.Foundation.EndogenousActionQuantum D0.Foundation.VerifiabilityNecessity
open MeasureTheory Filter
open scoped Classical Topology

variable {p r k : ℝ} {d q m L : ℕ} {z s : Zone}

def width (d j : ℕ) := if j=0 then d else j

theorem short {j : ℕ} (inside : j < d) : width d j ≤ d := by
  unfold width; split <;> omega

def alarm (z : Zone) (L : ℕ) {d : ℕ} {s : Zone} (a : Packet d (steps L) s) :=
  ∃ j : ℕ, j < d ∧ ∃ u v : Orders (width d j) z,
    arriving (width d j) z u = arriving (width d j) z v ∧
    2*(j+1)*steps L + L*count d z u (steps L) s a ≤ L*count d z v (steps L) s a

def discounted (d : ℕ) (z : Zone) (L : ℕ) (s : Zone) :=
  Finset.univ.filter (fun a : Packet d (steps L) s => alarm z L a)

def total (r : ℝ) (z : Zone) {d m : ℕ} {s : Zone} (a : Packet d m s) :=
  ∑ j ∈ Finset.range d, squares r z (width d j) a / ((j:ℝ)+1)^2

theorem coefficients (d : ℕ) :
    ∑ j ∈ Finset.range d, 1/((j:ℝ)+1)^2 ≤ 2 := by
  have all (n : ℕ) :
      ∑ j ∈ Finset.range (n+1), 1/((j:ℝ)+1)^2 ≤ 2 - 1/((n:ℝ)+1) := by
    induction n with
    | zero => norm_num
    | succ n ih =>
      rw [Finset.sum_range_succ,Nat.cast_succ]
      refine (add_le_add_left ih _).trans ?_
      have pos : 0 < (n:ℝ)+1 := by positivity
      field_simp
      linarith
  cases d with
  | zero => norm_num
  | succ n => exact (all n).trans (sub_le_self _ (by positivity))

theorem all_lengths (h : Scale p r k) (d m : ℕ) (z s : Zone) :
    ∑ a, law r d m s a * total r z a ≤ 2*(m:ℝ) := by
  simp only [total,Finset.mul_sum]
  rw [Finset.sum_comm]
  calc
    _ ≤ ∑ j ∈ Finset.range d, (1/((j:ℝ)+1)^2)*m := by
      refine Finset.sum_le_sum fun j hj => ?_
      simp only [← mul_div_assoc,← Finset.sum_div,one_div,inv_mul_eq_div]
      exact div_le_div_of_nonneg_right (moment h (short (Finset.mem_range.mp hj)) z m s)
        (by positivity)
    _ ≤ _ := by
      rw [← Finset.sum_mul]
      exact mul_le_mul_of_nonneg_right (coefficients _) (Nat.cast_nonneg _)

theorem on_alarm (h : Scale p r k) (hi : 0 < L) (a : Packet d (steps L) s)
    (yes : alarm z L a) : (2:ℝ)*2^L*steps L ≤ total r z a := by
  obtain ⟨j,hj,u,v,eq,big⟩ := yes
  have test : 2*((j:ℝ)+1)*steps L+(L:ℝ)*count d z u (steps L) s a ≤
      (L:ℝ)*count d z v (steps L) s a := by exact_mod_cast big
  let U := tally r (mark d z v) (steps L) s a - tally r (mark d z u) (steps L) s a
  have hit : 2*((j:ℝ)+1)*steps L ≤ (L:ℝ) * U := by
    unfold U
    rw [diff_count h eq.symm (short hj)]
    linarith
  have sq := pow_le_pow_left₀ (by positivity) hit 2
  have bound := pair_bound r z v u a
  change U^2 ≤ _ at bound
  have mul : (L:ℝ)^2 * 2^L = steps L := by simp [steps]
  have lower : (2:ℝ)*2^L*steps L ≤ squares r z (width d j) a / ((j:ℝ)+1)^2 := by
    rw [le_div_iff₀ (by positivity : 0 < ((j:ℝ)+1)^2)]
    apply le_of_mul_le_mul_left _ (by positivity : 0 < 2*(L:ℝ)^2)
    calc
      _ = (2*((j:ℝ)+1)*steps L)^2 := by
        rw [← mul]; ring
      _ ≤ _ := sq
      _ ≤ _ := by
        rw [mul_pow]
        linarith only [mul_le_mul_of_nonneg_left bound (sq_nonneg (L:ℝ))]
  unfold total
  refine lower.trans (Finset.single_le_sum (f:=fun i => squares r z (width d i) a /
    ((i:ℝ)+1)^2) ?_ (Finset.mem_range.mpr hj))
  intro i _
  unfold squares
  positivity

theorem population (h : Scale p r k) (hi : 0 < L) (d : ℕ) (z s : Zone) :
    ((discounted d z L s).card:ℝ)*2^L ≤ 2*r^(d*steps L) := by
  let m := steps L
  have pos : 0 < (m:ℝ) := by unfold m steps; positivity
  let S := discounted d z L s
  let w := law r d m s
  have b : (∑ a ∈ S, w a) * (2:ℝ)^L ≤ 1 := by
    apply le_of_mul_le_mul_right _ (by positivity : 0 < 2*(m:ℝ))
    rw [one_mul,Finset.sum_mul,Finset.sum_mul]
    apply le_trans _ (all_lengths h d m z s)
    have sub : ∑ a ∈ S, w a * total r z a ≤ ∑ a, w a * total r z a := by
      refine Finset.sum_le_sum_of_subset_of_nonneg (Finset.subset_univ S) ?_
      intro a _ _
      refine mul_nonneg (law_nn h d m s a) ?_
      unfold total squares
      positivity
    apply le_trans _ sub
    refine Finset.sum_le_sum fun a ha => ?_
    have live := on_alarm h hi a (z:=z) (Finset.mem_filter.mp ha).2
    rw [mul_assoc,show (2:ℝ)^L*(2*m)=2*2^L*m by ring]
    exact mul_le_mul_of_nonneg_left live (law_nn h d m s _)
  have each := Finset.sum_le_sum (s:=S) (fun a _ => enough h d m s a)
  simp only [Finset.sum_const,nsmul_eq_mul,mul_one,← Finset.sum_mul] at each
  have posr : 0 < r := by linarith [h.left]
  apply le_trans (mul_le_mul_of_nonneg_right each (by positivity : (0:ℝ) ≤ 2^L))
  rw [mul_right_comm]
  exact mul_le_of_le_one_left (by positivity) b

open D0.OneReader D0.TwoPrices

def fits_all (d : ℕ) (z : Zone) (L : ℕ) (t : Dictionary d L) :=
  ∀ s, (t s).work ≤ ceiling d L s ∧
    (∀ a, Fits (fun q => a = q) (t s) (ceiling d L s)) ∧
    (∀ a, alarm z L a → Fits (fun q => a = q) (t s) (ceiling d L s - L))

/-- One dictionary per known initial zone. Its specification is entirely
integer-valued, even though the proof counts with auxiliary weights. -/
theorem table (h : Scale p r k) (hd : 0 < d) (hi : 0 < L) (z : Zone) :
    ∃ t, fits_all d z L t := by
  have enough (s : Zone) : 2 * Fintype.card (Packet d (steps L) s) ≤ cap (ceiling d L s) := by
    have x : 2*(Fintype.card (Packet d (steps L) s):ℝ) ≤ cap (ceiling d L s) := by
      unfold ceiling
      linarith [count_all h (steps L) d s,headroom h (d*steps L) s]
    exact_mod_cast x
  have space (s : Zone) :
      2*((discounted d z L s).card*2^L) ≤ cap (ceiling d L s) := by
    have x : 2*(((discounted d z L s).card:ℝ)*2^L) ≤ cap (ceiling d L s) := by
      unfold ceiling
      linarith [population h hi d z s,headroom h (d*steps L) s]
    exact_mod_cast x
  choose t full using fun s =>
    D0.Bias.tree (discounted d z L s) hi (D0.Bias.length h hd hi s).1 (enough s) (space s)
  exact ⟨t,fun s => ⟨(full s).1,(full s).2.1,fun a yes =>
    (full s).2.2 a (Finset.mem_filter.mpr ⟨Finset.mem_univ _,yes⟩)⟩⟩

#print axioms D0.Origin.OneReader.short
#print axioms D0.Origin.OneReader.coefficients
#print axioms D0.Origin.OneReader.all_lengths
#print axioms D0.Origin.OneReader.on_alarm
#print axioms D0.Origin.OneReader.population
#print axioms D0.Origin.OneReader.table
end D0.Origin.OneReader
