import PathBurst

/-!
Even when the price jumps have long-range dependence and overlapping
windows, a fixed strictly positive excess over the full recoverable
slack must have density zero.
-/
noncomputable section
namespace D0.Origin.Path
open D0.ScenePrice D0.Stationary D0.Far D0.Bias D0.JointTest D0.Origin.Competition
open D0.Foundation.VerifiabilityNecessity D0.Foundation.EndogenousActionQuantum
open Filter
open scoped Classical Topology

variable {Ω : Type} {D : ProspectiveDynamics} {x : Run D Ω} {v : Ω}
  {p r k : ℝ} {N w d i j n K L M c b : ℕ} {P : VerificationProtocol}
  {t u : Dictionary d d} {z z' : Zone}

open Serial
variable {R : Type} {emit : R → List Bool} {A : Stream d ℕ} {work : Expenses ℕ}

variable {F : ∀ d : ℕ, D0.Bias.Stream d ℕ} {s : Zone} {g q : ℕ}


variable (h : Scale p r k) (V : VerificationContract P) (ready : supplies emit)
  (old : SingleBill.retest x) (live : tests x v P emit work F c)
include h V ready old live

theorem rare (i d : ℕ) (f : ℕ → ℝ) (freq : frequent f) :
    ¬ ∀ j, f j ≤ 0 ∨ 2*k*d+32/11+f j ≤ x.priceAt v (i+j) d := by
  intro gain
  obtain ⟨α,pos,often⟩ := freq
  let ε := α/((d:ℝ)*2+1)
  have paid : 0 < ε := by unfold ε; positivity
  have slope : (d:ℝ)*2*ε < α := by
    have eq : (d*2+1:ℝ)*ε = α := mul_div_cancel₀ _ (by positivity)
    linarith
  have hi := (deviation h V ready old live 0).eventually (gt_mem_nhds (half_pos paid))
  have low := (tendsto_const_div_atTop_nhds_zero_nat (32/11:ℝ)).eventually
    (gt_mem_nhds (half_pos paid))
  obtain ⟨M,large⟩ := eventually_atTop.1 (hi.and low)
  obtain ⟨n,many,big,late⟩ := (often.and ((eventually_ge_atTop M).and
    (eventually_gt_atTop (i+d)))).exists
  have nz : (0:ℝ) < n := Nat.cast_pos.mpr (by omega)
  have le : ((i+n+d:ℕ):ℝ) ≤ 2*(n:ℝ) := by
    exact_mod_cast (by omega : i+n+d ≤ 2*n)
  have len : 0 < ((i+n+d:ℕ):ℝ) := Nat.cast_pos.mpr (by omega)
  obtain ⟨go,stop⟩ := large (i+n+d) (by omega)
  have upper : drift x v k (i+n+d) + 32/11 ≤ ε*(2*n) := by
    unfold drift
    linarith [(div_lt_iff₀ len).mp go,(div_lt_iff₀ len).mp stop,
      mul_le_mul_of_nonneg_left le paid.le]
  have final := (many.trans (finite_excess h old v i d n f (fun j _ => gain j))).trans
    (mul_le_mul_of_nonneg_left upper (Nat.cast_nonneg d))
  linarith [mul_lt_mul_of_pos_right slope nz]

variable (rec : Record F)
include rec

theorem no_word (a : Orders q z) (i d : ℕ) :
    ¬ ∀ j, item F q j = ⟨z,a⟩ → cheaper x v (i+j) d := by
  intro all
  obtain ⟨m,big,fine⟩ := spacing h (q+d+1)
  obtain ⟨L,w,repeats⟩ := echo rec a (d:=m) (by omega) 60
  let f j := occurs F z w j / 11
  have many : frequent f := by
    obtain ⟨α,pos,more⟩ := frequent_word h V ready old live rec w
    refine ⟨α/11,by positivity,?_⟩
    filter_upwards [more] with n enough
    unfold f
    rw [← Finset.sum_div]
    linarith
  apply rare h V ready old live (i+d) (m*60) f many
  intro j
  by_cases hit : item F L j = ⟨z,w⟩
  · have pay := sixty (d:=d) old (i+j) (by omega) fine (fun l hl => by
      rw [Nat.add_assoc]
      exact all _ (repeats j hit (l+1) hl))
    right
    rw [show i+d+j = i+j+d by omega]
    unfold f
    rw [occurs,if_pos hit]
    linarith
  · left
    unfold f
    rw [occurs,if_neg hit]
    norm_num

#print axioms D0.Origin.Path.rare
#print axioms D0.Origin.Path.no_word
end D0.Origin.Path
