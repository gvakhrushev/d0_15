import SceneLimit

/-!
Keep a single old request. The prepared pair can take any one of
U positions; a second, separately billed question supplies the quotient.
A free mode not counted among these positions would change the inequality.
-/
noncomputable section
namespace D0.Far
open D0.Stationary D0.ScenePrice Filter
open scoped Topology

def labels (s : Zone) (T n : ℕ) := entries (3*n+T) s
def places (x : Zone) (n : ℕ) := (entries n x)^2
def split (s x : Zone) (T n : ℕ) := (labels s T n : ℝ) / places x n
def address (s x : Zone) (T n : ℕ) := ⌈split s x T n⌉₊

theorem room (x : Zone) (n : ℕ) : 0 < places x n :=
  pow_pos (nonempty n x) _

theorem split_pos (s x : Zone) (T n : ℕ) : 0 < split s x T n := by
  have l : 0 < labels s T n := nonempty _ _
  have p := room x n
  unfold split
  positivity

theorem invoice (s x : Zone) (T n t : ℕ) :
    address s x T n ≤ t ↔ labels s T n ≤ t * places x n := by
  rw [address,Nat.ceil_le,split,div_le_iff₀ (by exact_mod_cast room x n : 0 < (places x n:ℝ))]
  norm_cast

variable {p r k : ℝ} (h : Scale p r k)
include h

def contribution (r : ℝ) (s x : Zone) (T : ℕ) := amp r s * r^T / amp r x ^ 2

theorem weight (s x : Zone) (T : ℕ) : 0 < contribution r s x T := by
  have a := amp_pos h s
  have b := amp_pos h x
  have o : 0 < r := by linarith [h.left]
  unfold contribution
  positivity

theorem unsplit (s x : Zone) (T : ℕ) :
    Tendsto (fun n => split s x T n / r^n) atTop (𝓝 (contribution r s x T)) := by
  have indices : Tendsto (fun n : ℕ => 3*n+T) atTop atTop := by
    apply tendsto_atTop.2
    intro n
    filter_upwards [eventually_ge_atTop n] with m large
    omega
  have top := ((ratio h s).comp indices).mul_const (r^T)
  have bottom := (ratio h x).pow 2
  have pos := amp_pos h x
  refine (top.div bottom (pow_ne_zero _ pos.ne')).congr' (Eventually.of_forall ?_)
  intro n
  have pr : 0 < r := by linarith [h.left]
  simp only [Pi.div_apply,Function.comp_apply,mass,split,places,labels,Nat.cast_pow]
  rw [pow_add, mul_comm 3 n, pow_mul]
  field_simp

theorem order_count (s x : Zone) (T : ℕ) :
    Tendsto (fun n => (address s x T n:ℝ) / r^n) atTop (𝓝 (contribution r s x T)) := by
  have pr : 1 < r := by linarith [h.left]
  have pr' : 0 < r := by linarith
  have vanishes : Tendsto (fun n : ℕ => (1:ℝ)/r^n) atTop (𝓝 0) := by
    simpa only [one_div,inv_pow] using
      (tendsto_pow_atTop_nhds_zero_of_lt_one (inv_nonneg.mpr pr'.le) (inv_lt_one_of_one_lt₀ pr))
  have low := unsplit h s x T
  have high := low.add vanishes
  rw [add_zero] at high
  apply tendsto_of_tendsto_of_tendsto_of_le_of_le low high
  · exact fun n => div_le_div_of_nonneg_right (Nat.le_ceil _) (pow_nonneg pr'.le n)
  · intro n
    change _ ≤ _ / _ + _ / _
    rw [← add_div]
    exact div_le_div_of_nonneg_right (Nat.ceil_lt_add_one (split_pos _ _ _ _).le).le
      (pow_nonneg pr'.le n)

#print axioms invoice
#print axioms weight
#print axioms unsplit
#print axioms order_count
end D0.Far
