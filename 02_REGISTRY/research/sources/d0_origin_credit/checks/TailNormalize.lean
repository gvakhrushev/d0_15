import TailCarry

/-!
Even allowing an arbitrary common normalization, no nonminimal
choice of measured next-name scores can reproduce all observed ratios.
The observed ratios come from the original tests, not from this law.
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

open D0.Bias.EdgeBill

theorem equal_offsets {A : Type} (hp : 1 < p) {J w : A → ℝ} {Z : ℝ}
    (same : ∀ e, p ^ (-(w e)) = Z * p ^ (-(J e))) (e t : A) :
    w e - J e = w t - J t := by
  have pos : 0 < p := by linarith
  have eq : p ^ (-(w e)+J e) = p ^ (-(w t)+J t) := by
    rw [Real.rpow_add pos,Real.rpow_add pos,same,same, mul_assoc,mul_assoc,
      ← Real.rpow_add pos,← Real.rpow_add pos,neg_add_cancel,neg_add_cancel]
  have hlt {x y : ℝ} (val : p^x = p^y) : y ≤ x :=
    le_of_not_gt fun lt => (Real.rpow_lt_rpow_of_exponent_lt hp lt).ne val
  linarith [hlt eq,hlt eq.symm]

variable {a : Orders i s} {m : ℕ}
variable (h : Scale p r k) (fund : Funded (routeOf F) f) (rec : Record F)
  (V : VerificationContract P) (ready : supplies emit)
include h fund rec V ready

theorem normalization (read : item F i 0 = ⟨s,a⟩)
    (w : Orders 1 (arriving i s a) → ℝ)
    (covered : ∀ e, offersPrice fund P emit work a e m (w e)) (Z : ℝ) :
    (∀ e, p ^ (-(w e)) = Z * D0.Bias.weight r 1 (arriving i s a) e) ↔
      Z = 1 ∧ w = stepPrice p r k (arriving i s a) := by
  have formula := (Forecast.predicted_law h (arriving i s a)).2.1
  refine ⟨fun yes => ?_,?_⟩
  · let J := stepPrice p r k (arriving i s a)
    have eq (e) : p ^ (-(w e)) = Z * p ^ (-(J e)) := (yes e).trans (by rw [formula])
    have hp : 1 < p := by linarith [h.lo]
    have fixed : w = J := by
      funext e
      have low : J e ≤ w e := (least_offer h fund rec V ready work read e m).2 (covered e)
      by_contra bad
      have high : 0 < w e - J e := sub_pos.mpr (lt_of_le_of_ne low (Ne.symm bad))
      apply no_common_shift h (arriving i s a) (carryDue p r k (routeOf F) f i + (w e-J e))
      intro t
      have same := equal_offsets hp eq t e
      have costly : J t < w t := by linarith
      obtain ⟨b,paid⟩ := costly_offer h V ready fund (covered t) costly
      exact ⟨b, by change (b:ℝ) = 2 * J t + _; change (b:ℝ) = 2*J t + _ at paid; linarith⟩
    refine ⟨?_,fixed⟩
    obtain ⟨e,_,_⟩ := split_names (arriving i s a)
    have z := eq e
    rw [fixed] at z
    exact mul_right_cancel₀ (Real.rpow_pos_of_pos (by linarith : 0 < p) _).ne' (z.symm.trans (one_mul _).symm)
  · rintro ⟨rfl,rfl⟩ e
    rw [one_mul,formula]

theorem fit_frequencies (live : tests (account fund) () P emit work F c)
    (read : item F i 0 = ⟨s,a⟩) (w : Orders 1 (arriving i s a) → ℝ)
    (covered : ∀ e, offersPrice fund P emit work a e m (w e)) (Z : ℝ) :
    (∀ e, Tendsto (fun n => Z*(empirical F s (D0.Bias.attach i s a e) n /
          empirical F s a n)) atTop (𝓝 (p ^ (-(w e))))) ↔
      Z = 1 ∧ w = stepPrice p r k (arriving i s a) := by
  have all := (envelope_law h fund rec V ready live read m).2.1
  rw [← normalization h fund rec V ready read w covered Z]
  exact ⟨fun fits e => tendsto_nhds_unique (fits e) ((all e).const_mul Z),
    fun fits e => by rw [fits e]; exact (all e).const_mul Z⟩

#print axioms D0.Origin.Path.equal_offsets
#print axioms D0.Origin.Path.normalization
#print axioms D0.Origin.Path.fit_frequencies
end D0.Origin.Path
