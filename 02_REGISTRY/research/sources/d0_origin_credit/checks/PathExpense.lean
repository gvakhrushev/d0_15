import PathLimit

/-!
A bound on the full physical amount available to the old input,
uniform in a start up to any fixed multiple of the tested length.
No stationarity, pricing estimate for a rival, or per-pair lower
bound on additional handling is needed.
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


def pace (x : Run D Ω) (v : Ω) (k : ℝ) :=
  ∀ ε : ℝ, 0 < ε → ∃ B : ℝ, ∀ n : ℕ, x.priceAt v 0 n ≤ 2*k*n+ε*n+B

theorem pace_of_limit
    (lim : Tendsto (fun n : ℕ => x.priceAt v 0 n/(n:ℝ)) atTop (𝓝 (2*k))) :
    pace x v k := by
  intro ε pos
  have cap := lim.eventually (gt_mem_nhds (show 2*k < 2*k+ε by linarith))
  obtain ⟨L,late⟩ := eventually_atTop.mp (cap.and (eventually_gt_atTop (0:ℕ)))
  let delta (n : ℕ) := x.priceAt v 0 n-(2*k*n+ε*n)
  let B := ∑ j ∈ Finset.range L, |delta j|
  refine ⟨B,fun n => ?_⟩
  rcases lt_or_ge n L with small|large
  · have high : |delta n| ≤ B :=
      Finset.single_le_sum (f:=fun j => |delta j|) (fun j _ => abs_nonneg _) (Finset.mem_range.mpr small)
    have less := (le_abs_self _).trans high
    unfold delta at less
    linarith
  obtain ⟨hi,hn⟩ := late n large
  have exactN := (div_lt_iff₀ (Nat.cast_pos.mpr hn : 0 < (n:ℝ))).mp hi
  linarith [show 0 ≤ B from Finset.sum_nonneg (fun _ _ => abs_nonneg _)]

theorem elapsed (h : Scale p r k) (old : SingleBill.retest x) (speed : pace x v k)
    (K N M : ℕ) :
    ∀ᶠ n : ℕ in atTop, ∀ i ≤ M*K*n, ∀ a ≤ K*n+2*N,
      x.priceAt v i a ≤ (2*k*K+1/2)*n := by
  let ε := 1/(4*(((M:ℝ)+1)*K+1))
  have eps : 0 < ε := by unfold ε; positivity
  have small : ε*(((M:ℝ)+1)*K+1)=1/4 := by unfold ε; field_simp
  obtain ⟨B,above⟩ := speed ε eps
  obtain ⟨L,high⟩ := exists_nat_gt (4*(32/11+(2*k+ε)*(2*N)+B))
  filter_upwards [eventually_ge_atTop L] with n le
  intro i hi a ha
  have bill := above (i+a)
  rw [forward,Nat.cast_add] at bill
  have t : (i:ℝ) ≤ M*(K:ℝ)*n := by exact_mod_cast hi
  have b : (a:ℝ) ≤ K*(n:ℝ)+2*N := by exact_mod_cast ha
  have rate : 0 < 2*k+ε := by linarith [D0.Bias.strict h]
  have low : (L:ℝ) ≤ n := by exact_mod_cast le
  linarith [SingleBill.payment h old v 0 i,
    mul_le_mul_of_nonneg_left t eps.le,mul_le_mul_of_nonneg_left b rate.le,
    congrArg (fun y : ℝ => y*(n:ℝ)) small,mul_nonneg eps.le (Nat.cast_nonneg n)]

theorem available_cap (h : Scale p r k) (old : SingleBill.retest x) (speed : pace x v k)
    (hd : 0 < d) (fit : Calendar.fitsAt N w d) (work : Expenses ℕ) (M : ℕ) :
    ∀ᶠ n : ℕ in atTop, ∀ i ≤ M*Calendar.width d*n,
      Serial.available work (cuts x v) N w d i (n-1) ≤ (2*k*Calendar.width d+5/2)*n := by
  let K := Calendar.width d
  have pos := Calendar.width_pos hd
  have enough := (Calendar.afford fit hd).1
  filter_upwards [elapsed h old speed K N M,eventually_gt_atTop (0:ℕ)] with n cap hn
  intro i before
  obtain ⟨m,rfl⟩ := Nat.exists_eq_succ_of_ne_zero hn.ne'
  let j := Calendar.frame N K m
  have time : N*(j+2) ≤ K*(m+1)+2*N := by
    have high : N*(j+1) ≤ K*(m+1)+N := (Calendar.dates m pos enough).2.1
    rw [Nat.mul_succ N (j+1)]
    omega
  have signs : (Batch.saved (Calendar.keep N K) (m+1):ℝ)+2*(j+1:ℕ) = 2*(m+1:ℕ) := by
    exact_mod_cast Calendar.signs pos enough m
  have amount := cap i before _ time
  rw [Nat.succ_sub_one,Serial.available,free,same_work,Nat.add_zero]
  change _ - _ - (w:ℝ)*(j+1:ℕ) + (Batch.saved (Calendar.keep N K) (m+1):ℝ) - _ ≤ _
  unfold j K at *
  linarith [Nat.cast_nonneg (α:=ℝ) (D0.Shared.joint .a N),
    mul_nonneg (Nat.cast_nonneg (α:=ℝ) w)
      (Nat.cast_nonneg (α:=ℝ) (Calendar.frame N (Calendar.width d) m+1)),
    Nat.cast_nonneg (α:=ℝ) (work.total N d i (m+1)),
    Nat.cast_nonneg (α:=ℝ) (Calendar.frame N (Calendar.width d) m+1)]

#print axioms D0.Origin.Path.pace_of_limit
#print axioms D0.Origin.Path.elapsed
#print axioms D0.Origin.Path.available_cap
end D0.Origin.Path
