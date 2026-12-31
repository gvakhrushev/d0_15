import PathOrigins

/-!
All limits below hold on one actual sequence of observed names and
charges. No existence or uniqueness of empirical limits was assumed.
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
  (old : SingleBill.retest x) (rec : Record F) (live : tests x v P emit work F c)
include h V ready old rec live

theorem entire (a : Orders q z) :
    Tendsto (empirical F z a) atTop (𝓝 (D0.Bias.weight r q z a * share r z)) := by
  rw [tendsto_iff_ultrafilter]
  intro U later
  have fair := all_zones h V ready old rec live later
  simpa only [proportional h rec (fair z) a,determines h rec later fair z] using follows F U a

theorem present (a : Orders q z) :
    ∀ᶠ n in atTop, 0 < empirical F z a n :=
  (entire h V ready old rec live a).eventually
    (lt_mem_nhds (mul_pos (weight_pos h _ _ _) (normalized h z)))

theorem again (a : Orders q z) (M : ℕ) : ∃ i ≥ M, item F q i = ⟨z,a⟩ := by
  by_contra! no
  have pos := mul_pos (weight_pos h q z a) (normalized h z)
  have ok := (entire h V ready old rec live a).eventually
    (lt_mem_nhds (half_lt_self pos))
  have low := (tendsto_const_div_atTop_nhds_zero_nat (M:ℝ)).eventually
    (gt_mem_nhds (half_pos pos))
  obtain ⟨n,hi,lo,late⟩ := (ok.and (low.and (eventually_ge_atTop M))).exists
  have upper : ∑ i ∈ Finset.range n, occurs F z a i ≤ M := by
    obtain ⟨s,rfl⟩ := Nat.exists_eq_add_of_le late
    have miss (i) : occurs F z a (M+i) = 0 := if_neg (no _ (by omega))
    rw [Finset.sum_range_add]
    simp only [miss,Finset.sum_const_zero,add_zero]
    apply le_trans (Finset.sum_le_sum (s:=Finset.range M) (fun i _ => (possible F a i).2))
    simp
  exact hi.not_ge ((div_le_div_of_nonneg_right upper (Nat.cast_nonneg _)).trans lo.le)

open D0.Bias.EdgeBill

theorem law (a : Orders q z) (e : Orders 1 (arriving q z a)) :
    Tendsto (fun n => empirical F z (D0.Bias.attach q z a e) n / empirical F z a n)
      atTop (𝓝 (p ^ (-stepPrice p r k _ e))) := by
  have enough := mul_pos (weight_pos h q z a) (normalized h z)
  have t := (entire h V ready old rec live (D0.Bias.attach q z a e)).div
    (entire h V ready old rec live a) enough.ne'
  rw [← (Forecast.predicted_law h _).2.1 e]
  have pos : 0 < r := by linarith [h.left]
  have first := amp_pos h z
  have last := amp_pos h (arriving q z a)
  have s := normalized h z
  convert t using 2
  simp only [D0.Bias.weight,D0.Bias.complete,pow_succ]
  field_simp

#print axioms D0.Origin.Path.entire
#print axioms D0.Origin.Path.present
#print axioms D0.Origin.Path.again
#print axioms D0.Origin.Path.law
end D0.Origin.Path
