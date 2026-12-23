import D0PhiVerdict

/-! Transfer to the physical consumer. On a convergent regular tape
a subsequence with a vanishing allowance is enough for all the weak field
equations. It need not make the whole paid norm tend to zero. The selected
indices are used in the PROOF. All old releases are still charged in each
stage, and the history and the field remain the original ones. -/
namespace D0.PhiTest
open D0.GRFinish D0.Physical D0.Resolution Filter Topology
noncomputable section

variable {F : Family} {V : ℝ} {q : ℕ → ℕ}
  {σ : ℕ → ℕ} {u : ℕ → ℝ}

/-- A restriction of a proof to selected releases. Physical execution,
the issued predicate and all data at those releases are unchanged. -/
def along (F : Family) (σ : ℕ → ℕ) : Family :=
  { F with
    extraCopies := fun t n => F.extraCopies t (σ n)
    question := fun t n => F.question t (σ n)
    stage := fun t n => F.stage t (σ n) }

theorem along_work (w : F.Work) (go : Tendsto σ atTop atTop) : (along F σ).Work :=
  ⟨fun t n => w.positive t (σ n),fun t n => w.right t (σ n),
    fun t => (w.residual t).comp go⟩

theorem along_observed {s : ℕ → Stage} {z : ℝ} (h : observed s z)
    (go : Tendsto σ atTop atTop) : observed (s ∘ σ) z := by
  obtain ⟨v,C,unit,truth⟩ := h
  exact ⟨fun n => v (σ n),C,go.eventually unit,truth.comp go⟩

def along_chart (c : ChartData F) (go : Tendsto σ atTop atTop) :
    ChartData (along F σ) where
  Point := c.Point
  Test := c.Test
  Y := c.Y
  internal := c.internal
  separates := c.separates
  E := c.E
  correction := c.correction
  zero := c.zero
  names := c.names
  auxiliary t x tx i v := along_observed (s := F.stage t) (σ := σ) (c.auxiliary t x tx i v) go
  joint t x tx i v := along_observed (s := F.stage t) (σ := σ) (c.joint t x tx i v) go
  curved := c.curved
  probe := c.probe

def smallCuts (u : ℕ → ℝ) :=
  ∀ ε : ℝ, 0 < ε → ∀ n, ∃ k ≥ n, u k < ε

theorem late_cuts (ok : smallCuts u) :
    ∃ σ : ℕ → ℕ, Tendsto σ atTop atTop ∧ ∀ n, u (σ n) < (1/2:ℝ)^n := by
  choose σ above tiny using fun n => ok ((1/2:ℝ)^n) (by positivity) n
  exact ⟨σ,tendsto_atTop_mono above tendsto_id,tiny⟩

def passed (b : Blocks F) (t : F.Tape) :=
  ∀ᶠ k in atTop, ∀ i, checked _ (b.zone t k i)

theorem passed_iff (b : Blocks F) (a : Sequence F q V) (t : F.Tape) :
    passed b t ↔ ∀ᶠ k in atTop, ∀ i,
      |(a.panels t k).dK i / (a.panels t k).U| ≤ allowance b q V t k i := by
  apply eventually_congr
  exact Eventually.of_forall fun k => forall_congr' fun i =>
    (cut_iff _ _ (b.near t k i)).trans (narrow_iff (a.panels t k) i (b.zone t k i))

/-- Here u need not be the same for different histories, nor the exact
bound for an individual sign. All the signs and copies remain present. -/
theorem field_from_cuts (b : Blocks F) (a : Sequence F q V) (c : ChartData F)
    (t : F.Tape) (x : F.Field) (tx : F.tends t x) (ok : passed b t)
    (high : ∀ᶠ k in atTop, ∀ i, allowance b q V t k i ≤ u k)
    (small : smallCuts u) : c.Y t x = 0 ∧ F.solves x := by
  obtain ⟨σ,go,cap⟩ := late_cuts small
  obtain ⟨A,e,positive,error,old⟩ := measured a t
  have hi : Tendsto (fun n => A * (1/2:ℝ)^n + e (σ n)) atTop (𝓝 0) := by
    have pr := tendsto_pow_atTop_nhds_zero_of_lt_one
      (by norm_num : (0:ℝ) ≤ 1/2) (by norm_num)
    simpa [Function.comp_def] using (pr.const_mul A).add (error.comp go)
  have paid : (along F σ).stationary t := by
    apply tendsto_of_tendsto_of_tendsto_of_le_of_le' tendsto_const_nhds hi
    · exact Eventually.of_forall fun n => by positivity
    filter_upwards [go.eventually ((passed_iff b a t).mp ok),
      go.eventually high,go.eventually old] with n test inside full
    have low : peak V (q (σ n)) F t (σ n) ≤ (1/2:ℝ)^n := by
      rw [peak,Finset.sup'_le_iff]
      intro i _
      rw [← magnitude (a.panels t (σ n)) i]
      exact (test i).trans ((inside i).trans (cap n).le)
    exact full.trans (add_le_add_left (mul_le_mul_of_nonneg_left low positive) _)
  exact eliminate (along_chart c go) t x tx
    ((along F σ).recoverSource (along_work (work a) go) t paid)

end
end D0.PhiTest
