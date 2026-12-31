import Pruning
import Rare

/-!
One shared non-vanishing population is enough. The theorem does not
input a probability for any particular surviving cell, a mean credit,
a source-injective record, or the persistence of all suffixes.
-/
noncomputable section
namespace D0.Origin.Ledger
open D0.Origin.Pruning D0.ScenePrice D0.Far D0.Bias D0.Stationary Filter
open scoped Topology Classical

variable {p r k : ℝ} {d K : ℕ} {s : Zone} (L : Ledger d s K)

/-- The old pool, as a whole, occupies a positive fraction along an
unbounded sequence. A positive probability of one retained preparation
at all resolutions suffices. -/
def large (r : ℝ) := ∃ ε : ℝ, 0 < ε ∧ ∀ N, ∃ n ≥ N, ε ≤ (L.allCount n:ℝ) / r^(3*n)

theorem shared (h : Scale p r k) {a : ℝ}
    (rate : Tendsto (fun n => (L.allCount n:ℝ)/r^(3*n)) atTop (𝓝 a))
    (x : Zone) : Tendsto (fun n => ((L.allCount n:ℝ)/places x n)/r^n)
      atTop (𝓝 (a / (amp r x)^2)) := by
  have hr : 0 < r := by linarith [h.left]
  have good := pow_pos (amp_pos h x) 2
  refine (rate.div ((ratio h x).pow 2) good.ne').congr' (Eventually.of_forall ?_)
  intro n
  have nz : (entries n x : ℝ) ≠ 0 := by
    exact_mod_cast (show 0 < entries n x from D0.ScenePrice.nonempty n x).ne'
  change (L.allCount n:ℝ) / r^(3*n) / ((entries n x : ℝ)/r^n)^2 =
    (L.allCount n:ℝ) / places x n / r^n
  rw [places,Nat.cast_pow,mul_comm 3 n,pow_mul]
  field_simp

def mixAt (r : ℝ) (X : Orders d s → ℕ → Row) (u : Orders d s) (n : ℕ) :=
  volume r (X u) n / ∑ v, volume r (X v) n

/-- The weighted frequencies and raw counts on the retained domain converge
to the same distribution. No proportionality law for Cost minus Info. -/
theorem distribution (h : Scale p r k) (hd : 0 < d) (big : L.large r)
    (X : Orders d s → ℕ → Row)
    (tally : ∀ u n, L.leftCount u n = Pruning.count (X u n))
    (cuts : ∀ u, kept (X u)) :
    (∃ a : ℝ, 0 < a ∧ Tendsto (fun n => (L.allCount n:ℝ)/r^(3*n)) atTop (𝓝 a)) ∧
    (∀ u, L.ScaleAt r u) ∧ ∃ f : Orders d s → ℝ, (∑ u, f u) = 1 ∧
      ∀ u, Tendsto (proportion (L.leftCount u) L.allCount) atTop (𝓝 (f u)) ∧
           Tendsto (mixAt r X u) atTop (𝓝 (f u)) := by
  let B (u) := ⨅ n, volume r (X u) n
  let A := ∑ u, B u
  have each (u) : Tendsto (fun n => (L.leftCount u n : ℝ)/r^(3*n)) atTop (𝓝 (B u)) := by
    simp only [tally]
    exact Pruning.limit h (cuts u)
  have all : Tendsto (fun n => (L.allCount n:ℝ)/r^(3*n)) atTop (𝓝 A) := by
    simp only [L.once hd,Nat.cast_sum,Finset.sum_div]
    exact tendsto_finsetSum _ (fun i _ => each i)
  have pos : 0 < A := by
    obtain ⟨ε,ep,hi⟩ := big
    by_contra! no
    obtain ⟨N,hN⟩ := eventually_atTop.1 (all.eventually (gt_mem_nhds (no.trans_lt ep)))
    obtain ⟨n,largeN,hx⟩ := hi N
    exact (hN n largeN).not_ge hx
  have rate (u : Orders d s) : L.ScaleAt r u :=
    ⟨_,div_pos pos (pow_pos (amp_pos h _) 2),L.shared h all (arriving d s u)⟩
  let f (u) := B u / A
  have part (u) : Tendsto (proportion (L.leftCount u) L.allCount) atTop (𝓝 (f u)) := by
    refine ((each u).div all pos.ne').congr' (Eventually.of_forall ?_)
    intro n
    have rp : 0 < r := by linarith [h.left]
    change (L.leftCount u n:ℝ)/r^(3*n) / ((L.allCount n:ℝ)/r^(3*n)) = _
    rw [div_div_div_cancel_right₀ (pow_pos rp _).ne']
    rfl
  have vlim (u) : Tendsto (volume r (X u)) atTop (𝓝 (B u)) := volume_limit h (cuts u)
  have zlim : Tendsto (fun n => ∑ v, volume r (X v) n) atTop (𝓝 A) :=
    tendsto_finsetSum _ (fun v _ => vlim v)
  exact ⟨⟨A,pos,all⟩,rate,f,conserved L.positive (L.once hd) part,fun u =>
    ⟨part u,(vlim u).div zlim pos.ne'⟩⟩

/-- Relative prices are tested on the layer of all named words.
The shift is left entirely free. -/
theorem recovery (h : Scale p r k) (hd : 0 < d) (big : L.large r)
    (X : Orders d s → ℕ → Row)
    (tally : ∀ u n, L.leftCount u n = Pruning.count (X u n))
    (cuts : ∀ u, kept (X u))
    {δ : ℝ} (relative : ∀ u, Tendsto (mean (L.units u)) atTop (𝓝 (J p r u - δ))) :
    δ = 0 ∧ ∀ u,
      (∀ n, ∀ a ∈ L.live u n, a.1 = u) ∧
      Tendsto (proportion (L.leftCount u) L.allCount) atTop (𝓝 (D0.Bias.weight r d s u)) ∧
      Tendsto (mean (L.units u)) atTop (𝓝 (k*d + potential p r s (arriving d s u))) := by
  obtain ⟨_,rate,f,_,each⟩ := L.distribution h hd big X tally cuts
  have part (u) := (each u).1
  have live (u) : 0 < f u := by
    obtain ⟨a,ha,sc⟩ := rate u
    have bill := relative u
    have b := funext fun n => (L.verified hd u n).2.1
    have v := funext fun n => (L.verified hd u n).2.2
    rw [units,b,v] at bill
    exact Rare.positive h L.positive ha sc (part u) bill
  obtain ⟨zero,applied⟩ := L.calibrate hd h rate live part relative
  refine ⟨zero,fun u => ⟨fun n => (L.verified hd u n).1,?_,?_⟩⟩
  · rw [← (applied u).1]
    exact part u
  · rw [← points h]
    exact (applied u).2

end D0.Origin.Ledger

#print axioms D0.Origin.Ledger.shared
#print axioms D0.Origin.Ledger.distribution
#print axioms D0.Origin.Ledger.recovery
