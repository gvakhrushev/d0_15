import TailWinner

/-!
A direct measurement takes the difference of the old and a fresh quote,
not the difference of two independently chosen histories.
-/
noncomputable section
namespace D0.Origin.Path
open D0.ScenePrice D0.Stationary D0.Far D0.Bias D0.JointTest D0.Origin.Competition
open D0.Foundation.VerifiabilityNecessity D0.Foundation.EndogenousActionQuantum
open D0.Meter D0.Shared Filter Serial
open scoped Classical Topology

variable {p r k : ℝ} {i j n l d t M N c : ℕ} {s u : Zone}
  {y : ℕ → Vertex} {f : ℕ → ℕ} {F : ∀ d, D0.Bias.Stream d ℕ}
  {P : VerificationProtocol} {R : Type} {emit : R → List Bool} {work : Expenses ℕ}

def askPrice (fund : Funded y f) (i n : ℕ) := (account fund).quote i n ()

theorem carry_prices (fund : Funded y f) (i n : ℕ) :
    joint (y i).1 n ≤ askPrice fund i n ∧ askPrice fund i n ≤ joint (y i).1 n + 2 := by
  unfold askPrice
  have base := inherited_bound fund (le_refl i) n
  rw [Nat.sub_self,zero_add] at base
  obtain ⟨t,le,eq⟩ := inherited_charge fund i n
  rcases le.eq_or_lt with rfl|lt
  · rw [Nat.sub_self,zero_add] at eq
    omega
  have enough : f t + joint (y t).1 (i-t) ≤ f i := fund.old i t le
  have up := two_more (y t).1 (y i).1 (show 0 < i-t by omega) n
  omega

theorem carry_mean (h : Scale p r k) (fund : Funded y f) (i : ℕ) :
    Tendsto (mean (diff (askPrice fund i) (joint (y i).1))) atTop
      (𝓝 (carryDue p r k y f i)) := by
  have irr : Irrational (2*k) := by
    simpa using (irrational h).natCast_mul (m:=2) (by decide)
  have result := difference irr (quote_band h fund i) (joint_band h (y i).1)
  rwa [add_sub_cancel_left] at result

theorem carry_ceiling (h : Scale p r k) (fund : Funded y f) (i : ℕ) :
    carryDue p r k y f i ≤ 2 := by
  apply le_of_tendsto (carry_mean h fund i)
  filter_upwards [eventually_gt_atTop 0] with n pos
  rw [mean,div_le_iff₀ (by positivity : (0:ℝ) < n)]
  have hit := Finset.sum_le_sum (s:=Finset.range n)
    (f:=fun m => diff (askPrice fund i) (joint (y i).1) (m+1)) (g:=fun _ => (2:ℝ))
    (fun m _ => by
      simp only [diff]
      apply sub_le_iff_le_add.mpr
      rw [add_comm (2:ℝ)]
      exact_mod_cast (carry_prices fund i (m+1)).2)
  simp only [Finset.sum_const,Finset.card_range,nsmul_eq_mul] at hit
  rw [mul_comm]
  exact hit

theorem observer_unique (h : Scale p r k) (fund : Funded y f)
    (tape : Funded y g) (i : ℕ)
    (same : ∀ᶠ n in atTop, askPrice fund i n = askPrice tape i n) :
    carryDue p r k y f i = carryDue p r k y g i := by
  have bound {a b : ℕ → ℝ} {x z : ℝ} (eq : ∀ᶠ n in atTop, a n = b n)
      (la : Tendsto (mean a) atTop (𝓝 x)) (lb : Tendsto (mean b) atTop (𝓝 z)) :
      x = z := by
    have part {c e : ℕ → ℝ} {u v : ℝ} (le : ∀ᶠ n in atTop, c n ≤ e n)
        (ul : Tendsto (mean c) atTop (𝓝 u)) (vl : Tendsto (mean e) atTop (𝓝 v)) :
        u ≤ v := by
      by_contra! high
      obtain ⟨w,l,r⟩ := exists_between high
      obtain ⟨_,lower,upper⟩ := ((ul.eventually (lt_mem_nhds r)).and (below le vl l)).exists
      exact (not_lt_of_ge upper.le) lower
    exact le_antisymm (part (eq.mono fun _ a => a.le) la lb)
      (part (eq.mono fun _ a => a.ge) lb la)
  refine bound ?_ (carry_mean h fund i) (carry_mean h tape i)
  filter_upwards [same] with n eq
  simp only [diff,eq]

#print axioms D0.Origin.Path.carry_prices
#print axioms D0.Origin.Path.carry_mean
#print axioms D0.Origin.Path.carry_ceiling
#print axioms D0.Origin.Path.observer_unique
end D0.Origin.Path
