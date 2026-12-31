import Ledger

/-!
An observed restriction on the numbers of legal successors suffices for
the existence of the limits. No independence of successive suffixes.
-/
noncomputable section
namespace D0.Origin.Pruning
open D0.ScenePrice D0.ScenePrice.Zone D0.Far D0.Bias D0.Stationary Filter
open scoped Topology Classical
variable {p r k : ℝ}

abbrev Row := Zone → ℕ
def count (v : Row) := v a + v b + v c
def W (r : ℝ) (v : Row) := v a * amp r a + v b * amp r b + v c * amp r c
def kept (X : ℕ → Row) := ∀ n, X (n+1) ≤ advance^[3] (X n)
def volume (r : ℝ) (X : ℕ → Row) (n : ℕ) := W r (X n) / r^(3*n)
def amount (r : ℝ) (X : ℕ → Row) (n : ℕ) := (count (X n):ℝ) / r^(3*n)
def free (r : ℝ) (X : ℕ → Row) (n j : ℕ) :=
  (count (advance^[3*j] (X n)):ℝ) / r^(3*(n+j))

theorem more : Monotone advance := by
  intro f g e i
  cases i <;> simp only [advance] <;> exact Nat.mul_le_mul_left _ (Nat.add_le_add (e _) (e _))

theorem restriction {X : ℕ → Row} (cut : kept X) (n j : ℕ) :
    X (n+j) ≤ advance^[3*j] (X n) := by
  induction j with
  | zero => simp
  | succ j ih =>
    rw [Nat.mul_succ,Nat.add_comm (3*j),Function.iterate_add_apply]
    exact (cut (n+j)).trans (more.iterate 3 ih)

theorem unrestricted (v : Row) (m : ℕ) :
    count (advance^[m] v) = v a * entries m a + v b * entries m b + v c * entries m c := by
  induction m generalizing v with
  | zero => simp [count,entries,D0.Fourteen.counts]
  | succ m ih =>
    rw [Function.iterate_succ_apply,ih,next_a,next_b,next_c]
    simp only [advance]
    ring

theorem conservation (h : Scale p r k) (v : Row) (m : ℕ) :
    W r (advance^[m] v) = W r v * r^m := by
  induction m with
  | zero => simp
  | succ m ih =>
    rw [Function.iterate_succ_apply',pow_succ,← mul_assoc,← ih]
    generalize advance^[m] v = w
    have z := root_sums h
    simp only [W,advance]
    push_cast
    linear_combination (w a : ℝ) * z.1 + (w b : ℝ) * z.2.1 + (w c : ℝ) * z.2.2

theorem control (h : Scale p r k) {v y : Row} (smaller : y ≤ v) :
    count y ≤ count v ∧
    (count v:ℝ) - count y ≤ (2/amp r a) * (W r v - W r y) := by
  have m (i : Zone) : 0 ≤ (v i:ℝ) - y i :=
    sub_nonneg.mpr (Nat.cast_le.mpr (smaller i))
  refine ⟨Nat.add_le_add (Nat.add_le_add (smaller _) (smaller _)) (smaller _),?_⟩
  rw [div_mul_eq_mul_div,le_div_iff₀ (amp_pos h a)]
  have atZone i := mul_le_mul_of_nonneg_right (amp_close h a i) (m i)
  unfold count W
  push_cast
  linarith only [atZone a,atZone b,atZone c]

theorem bounds (h : Scale p r k) {X : ℕ → Row} (cut : kept X) (n j : ℕ) :
    amount r X (n+j) ≤ free r X n j ∧
    free r X n j - amount r X (n+j) ≤ (2/amp r a) * (volume r X n - volume r X (n+j)) := by
  obtain ⟨low,cost⟩ := control h (restriction cut n j)
  have pos : 0 < r := by linarith [h.left]
  have hb := pow_pos pos (3*(n+j))
  refine ⟨div_le_div_of_nonneg_right (Nat.cast_le.mpr low) hb.le,?_⟩
  have eq : volume r X n = W r (advance^[3*j] (X n)) / r^(3*(n+j)) := by
    rw [conservation h,volume,mul_add,pow_add]
    field_simp
  rw [eq,volume,free,amount,← sub_div,← sub_div,← mul_div_assoc]
  exact div_le_div_of_nonneg_right cost hb.le

theorem free_limit (h : Scale p r k) (X : ℕ → Row) (n : ℕ) :
    Tendsto (free r X n) atTop (𝓝 (volume r X n)) := by
  have step : Tendsto (fun j : ℕ => 3*j) atTop atTop := by
    apply tendsto_atTop.2
    intro t
    filter_upwards [eventually_ge_atTop t] with j hj
    omega
  have z (i : Zone) := ((ratio h i).comp step).const_mul (X n i:ℝ)
  have base := (((z a).add (z b)).add (z c)).div_const (r^(3*n))
  refine base.congr' (Eventually.of_forall ?_)
  intro j
  have pos : 0 < r := by linarith [h.left]
  simp only [Function.comp_apply,D0.Far.mass,free,unrestricted,Nat.cast_add,Nat.cast_mul]
  rw [mul_add,pow_add]
  field_simp

theorem volume_limit (h : Scale p r k) {X : ℕ → Row} (cut : kept X) :
    Tendsto (volume r X) atTop (𝓝 (⨅ n, volume r X n)) := by
  let C := 2/amp r a
  have pos : 0 < C := div_pos (by norm_num) (amp_pos h a)
  have anti : Antitone (volume r X) := by
    intro i j le
    obtain ⟨j,rfl⟩ := Nat.exists_eq_add_of_le le
    obtain ⟨f,g⟩ := bounds h cut i j
    exact sub_nonneg.mp (nonneg_of_mul_nonneg_right ((sub_nonneg.mpr f).trans g) pos)
  have bounded : BddBelow (Set.range (volume r X)) := by
    have posr : 0 < r := by linarith [h.left]
    have aa := amp_pos h a
    have ab := amp_pos h b
    have ac := amp_pos h c
    refine ⟨0,?_⟩
    rintro _ ⟨n,rfl⟩
    unfold volume W
    positivity
  exact tendsto_atTop_ciInf anti bounded

/-- The lost normalized count is controlled by the lost weighted mass.
Consequently its limit is fixed even for irreversible nonuniform pruning. -/
theorem limit (h : Scale p r k) {X : ℕ → Row} (cut : kept X) :
    Tendsto (amount r X) atTop (𝓝 (⨅ n, volume r X n)) := by
  let C := 2/amp r a
  have pos : 0 < C := div_pos (by norm_num) (amp_pos h a)
  have bounded : BddBelow (Set.range (volume r X)) := by
    have posr : 0 < r := by linarith [h.left]
    have aa := amp_pos h a
    have ab := amp_pos h b
    have ac := amp_pos h c
    refine ⟨0,?_⟩
    rintro _ ⟨n,rfl⟩
    unfold volume W
    positivity
  let L := ⨅ n, volume r X n
  have down : Tendsto (volume r X) atTop (𝓝 L) := volume_limit h cut
  have approach : Tendsto (fun n => volume r X n - C*(volume r X n-L)) atTop (𝓝 L) := by
    simpa using down.sub ((down.sub_const L).const_mul C)
  apply tendsto_order.2
  constructor
  · intro l lt
    obtain ⟨n,hn⟩ := (approach.eventually (lt_mem_nhds lt)).exists
    have ev := ((free_limit h X n).sub_const (C*(volume r X n-L))).eventually
      (lt_mem_nhds hn)
    filter_upwards [eventually_ge_atTop n,(tendsto_sub_atTop_nat n).eventually ev] with i hi good
    have b := (bounds h cut n (i-n)).2
    rw [Nat.add_sub_of_le hi] at b
    have low : L ≤ volume r X i := ciInf_le bounded i
    have rem := mul_le_mul_of_nonneg_left (sub_le_sub_left low (volume r X n)) pos.le
    exact lt_of_lt_of_le good (sub_le_comm.mp (b.trans rem))
  · intro t gt
    obtain ⟨n,hn⟩ := (down.eventually (gt_mem_nhds gt)).exists
    have ev := (free_limit h X n).eventually (gt_mem_nhds hn)
    filter_upwards [eventually_ge_atTop n,(tendsto_sub_atTop_nat n).eventually ev] with i hi good
    have b := (bounds h cut n (i-n)).1
    rw [Nat.add_sub_of_le hi] at b
    exact lt_of_le_of_lt b good

end D0.Origin.Pruning

#print axioms D0.Origin.Pruning.more
#print axioms D0.Origin.Pruning.restriction
#print axioms D0.Origin.Pruning.unrestricted
#print axioms D0.Origin.Pruning.conservation
#print axioms D0.Origin.Pruning.control
#print axioms D0.Origin.Pruning.bounds
#print axioms D0.Origin.Pruning.free_limit
#print axioms D0.Origin.Pruning.volume_limit
#print axioms D0.Origin.Pruning.limit
