import Conservation

/-!
A single old domain may have arbitrarily correlated suffixes. Exercise
the mask on the same old equality apparatus. Coverage, not uniqueness,
is the input. Disjointness of the observed classes is a conclusion.
-/
noncomputable section
namespace D0.Origin
open D0.ScenePrice D0.Far D0.Bias D0.Stationary Filter
open scoped Topology Classical
variable {d K : ℕ} {s : Zone} {p r k : ℝ}

structure Ledger (d : ℕ) (s : Zone) (K : ℕ) where
  oldSet : (n : ℕ) → Finset (Whole d s K n)
  live : Orders d s → (n : ℕ) → Finset (Whole d s K n)
  inhabited : ∀ n, (oldSet n).Nonempty
  covers : ∀ n w, w ∈ oldSet n ↔ ∃ u, w ∈ live u n
  before : Orders d s → ℕ → ℕ
  after : Orders d s → ℕ → ℕ
  first : ∀ u n, let x := arriving d s u
    AtLimit (Using (fun q : {a // a ∈ oldSet n} => q.val) id
      (Orders n x × Orders n x)) (before u n)
  last : ∀ u n, let x := arriving d s u
    ∃ z : Whole d s K n, z.1 ≠ u ∧
      AtLimit (Using (fun q : {a // a ∈ live u n} => q.val) (mask u z)
        (Orders n x × Orders n x)) (after u n)

namespace Ledger
variable (L : Ledger d s K)

def allCount (n : ℕ) := (L.oldSet n).card
def leftCount (u : Orders d s) (n : ℕ) := (L.live u n).card
def units (u : Orders d s) := diff (L.before u) (L.after u)

theorem verified (hd : 0 < d) (u : Orders d s) (n : ℕ) :
    (∀ a ∈ L.live u n, a.1 = u) ∧
    L.before u n = priceOf L.allCount (arriving d s u) n ∧
    L.after u n = priceOf (L.leftCount u) (arriving d s u) n := by
  obtain ⟨z,off,after⟩ := L.last u n
  obtain ⟨sep,eq⟩ := (general_quote _ _ _ _ _).mp after
  have b := ((general_quote _ _ _ _ _).mp (L.first u n)).2
  exact ⟨fun a ha => (isolated_iff hd off a).mp (sep a ha),b,eq⟩

theorem once (hd : 0 < d) (n : ℕ) : L.allCount n = ∑ u, L.leftCount u n := by
  have total : (↑(L.oldSet n) : Set (Whole d s K n)).MapsTo Sigma.fst
      (↑(Finset.univ : Finset (Orders d s)) : Set (Orders d s)) := fun _ _ => Finset.mem_univ _
  unfold allCount leftCount
  rw [Finset.card_eq_sum_card_fiberwise total]
  apply Finset.sum_congr rfl
  intro u _
  congr 1
  ext a
  rw [Finset.mem_filter]
  constructor
  · rintro ⟨ha,eq⟩
    obtain ⟨v,hv⟩ := (L.covers n a).mp ha
    rwa [← eq, (L.verified hd v n).1 a hv]
  · intro ha
    exact ⟨(L.covers n a).mpr ⟨u,ha⟩,(L.verified hd u n).1 a ha⟩

theorem positive (n : ℕ) : 0 < L.allCount n := Finset.card_pos.mpr (L.inhabited n)

def ScaleAt (r : ℝ) (u : Orders d s) :=
  ∃ c : ℝ, 0 < c ∧ Tendsto
    (fun n => ((L.allCount n : ℝ) / places (arriving d s u) n) / r^n) atTop (𝓝 c)

theorem measured_price (hd : 0 < d) (h : Scale p r k) (u : Orders d s)
    (rate : L.ScaleAt r u) {f : ℝ} (pos : 0 < f)
    (share : Tendsto (proportion (L.leftCount u) L.allCount) atTop (𝓝 f)) :
    Tendsto (mean (L.units u)) atTop (𝓝 (-Real.logb p f)) := by
  obtain ⟨c,hc,sc⟩ := rate
  have b := funext fun n => (L.verified hd u n).2.1
  have a := funext fun n => (L.verified hd u n).2.2
  unfold units
  rw [b,a]
  exact fractions h L.positive hc pos sc share

/-- The offset of the normalized price is fixed by counting the old
orders once. No reference ordinate, mean Info, or free-tail hypothesis. -/
theorem calibrate (hd : 0 < d) (h : Scale p r k)
    (rate : ∀ u, L.ScaleAt r u) {f : Orders d s → ℝ} (pos : ∀ u, 0 < f u)
    (share : ∀ u, Tendsto (proportion (L.leftCount u) L.allCount) atTop (𝓝 (f u)))
    {δ : ℝ} (relative : ∀ u, Tendsto (mean (L.units u)) atTop (𝓝 (J p r u - δ))) :
    δ = 0 ∧ ∀ u, f u = D0.Bias.weight r d s u ∧
      Tendsto (mean (L.units u)) atTop (𝓝 (J p r u)) := by
  have sum := conserved L.positive (L.once hd) share
  have gap (u : Orders d s) : J p r u - (-Real.logb p (f u)) = δ := by
    have eq := tendsto_nhds_unique (relative u)
      (L.measured_price hd h u (rate u) (pos u) (share u))
    linarith
  obtain ⟨eq,each⟩ := sum_factor h pos gap
  have unit : p ^ δ = 1 := eq.symm.trans sum
  have zero := congrArg (Real.logb p) unit
  rw [Real.logb_rpow (by linarith [h.lo] : 0 < p) (by linarith [h.lo]),
      Real.logb_one] at zero
  exact ⟨zero,fun u => ⟨by rw [each,unit,one_mul],by simpa [zero] using relative u⟩⟩

end Ledger
end D0.Origin

#print axioms D0.Origin.Ledger.verified
#print axioms D0.Origin.Ledger.once
#print axioms D0.Origin.Ledger.positive
#print axioms D0.Origin.Ledger.measured_price
#print axioms D0.Origin.Ledger.calibrate
