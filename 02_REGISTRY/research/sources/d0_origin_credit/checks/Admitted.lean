import WholeOrder

/-!
When the old service covers the realized history of the same book,
the full candidate population is a consequence of the local probes.
This implication concerns that particular old service, not M1 alone.
-/
noncomputable section
namespace D0.Origin.Ledger
open D0.ScenePrice D0.Far D0.Bias D0.Stationary D0.Bias.EdgeBill
open D0.Foundation.EndogenousActionQuantum D0.Foundation.VerifiabilityNecessity
open MeasureTheory Filter
open scoped Topology Classical

variable {d K : ℕ} {s : Zone} {p r k : ℝ} (L : Ledger d s K)

theorem complete_count (hd : 0 < d) (u : Orders d s) (n : ℕ)
    (pop : L.oldSet n = Finset.univ) :
    L.allCount n = entries (3*n+(d+K)) s ∧
    L.leftCount u n = entries (3*n+K) (arriving d s u) := by
  let f := fun t : Orders (3*n+K) (arriving d s u) => (⟨u,t⟩ : Whole d s K n)
  have inj : Function.Injective f := by
    intro a b eq
    exact eq_of_heq (Sigma.mk.inj eq).2
  have eq : L.live u n = Finset.univ.image f := by
    ext y
    constructor
    · intro member
      have z := (L.verified hd u n).1 y member
      rcases y with ⟨v,t⟩
      change v = u at z
      subst v
      exact Finset.mem_image.mpr ⟨t,Finset.mem_univ _,rfl⟩
    · intro hit
      obtain ⟨t,_,rfl⟩ := Finset.mem_image.mp hit
      obtain ⟨v,hv⟩ := (L.covers n (f t)).mp (by rw [pop]; exact Finset.mem_univ _)
      have z : u = v := (L.verified hd v n).1 _ hv
      subst v
      exact hv
  constructor
  · rw [allCount,pop,Finset.card_univ,
      Fintype.card_congr (orderEquiv (3*n+K) d s),Fintype.card_congr (number _ _),Fintype.card_fin]
    congr 1
    omega
  · rw [leftCount,eq,Finset.card_image_of_injective _ inj,Finset.card_univ,
      Fintype.card_congr (number _ _),Fintype.card_fin]

variable {Ω : Type} [MeasurableSpace Ω] {μ : Measure Ω} [IsProbabilityMeasure μ]
  {H : HistoryBook μ s} {D E : ProspectiveDynamics} {x : Run D Ω} {y : Run E Ω}
  {Y Z : Ω → Ω} {P : VerificationProtocol}

/-- The old appointment accepts the original order of almost every
execution. No virtual substitutions at a chosen end zone are assumed. -/
def Admitted (H : HistoryBook μ s) : Prop :=
  ∀ n, ∀ᵐ a ∂μ, ∀ q : Whole d s K n,
    a ∈ (H.frame (3*n+K+d)).named s (orderEquiv (3*n+K) d s q) → q ∈ L.oldSet n

variable (h : Scale p r k) (V : VerificationContract P)
  (first : Instrument x H Y) (tests : LocalMoves.Sparse x H P)
  (active : 0 < μ.real ((H.frame d).atZone s))
  (adm : L.Admitted H)

include h V first tests active adm

theorem population (n : ℕ) : L.oldSet n = Finset.univ := by
  have same (t : ℕ) : (H.frame t).atZone s = (H.frame 0).atZone s := by
    induction t with
    | zero => rfl
    | succ t ih => exact (H.same t).trans ih
  have ok : 0 < μ.real ((H.frame (3*n+K+d)).atZone s) := by
    rw [same,← same d]
    exact active
  apply Finset.eq_univ_of_forall
  intro q
  let w := orderEquiv (3*n+K) d s q
  have pos := (measured h ok (LocalMoves.law h V first tests (3*n+K+d) w)).1
  have nz : μ ((H.frame (3*n+K+d)).named s w) ≠ 0 := by
    intro zero
    simp [Measure.real,zero] at pos
  obtain ⟨a,ha,ae⟩ := Measure.exists_mem_of_measure_ne_zero_of_ae nz
    (ae_restrict_of_ae (adm n))
  exact ae q ha

/-- Exact equality before any mean. Both the advertised name and all
tails are recovered, including scales with a rounding surplus. -/
theorem exact_units (hd : 0 < d) (u : Orders d s) :
    L.units u = saved s (arriving d s u) (d+K) d := by
  funext n
  have all := L.population h V first tests active adm n
  obtain ⟨b,a⟩ := L.complete_count hd u n all
  obtain ⟨_,leftPrice,rightPrice⟩ := L.verified hd u n
  unfold units saved diff
  rw [leftPrice,rightPrice,priceOf,priceOf,quotient,quotient,b,a,
      Nat.add_sub_cancel_left]
  rfl

variable (second : Instrument y H Z) (other : Probes y μ P r k Z)
include second other

/-- No normalized law of the net score, common offset, or convergence
of observed shares is used on this route. -/
theorem physical (hd : 0 < d) (u : Orders d s) :
    let j := -Real.logb p (observed (H.frame d) μ s u)
    (∀ n, ∀ a ∈ L.live u n, a.1 = u) ∧
    Tendsto (mean (L.units u)) atTop (𝓝 j) ∧
    ∀ᵐ a ∂μ, a ∈ (H.frame d).named s u →
      let gross := cost (raw x a 0) (raw y a 0) s (arriving d s u) (d+K) d
      Tendsto gross atTop (𝓝 (2*j)) ∧
      Tendsto (fun N => gross N - mean (L.units u) N) atTop (𝓝 j) := by
  have amount := one_answer h s (arriving d s u) (show d ≤ d+K by omega)
  have law := (measured h active (LocalMoves.law h V first tests d u)).2
  rw [← L.exact_units h V first tests active adm hd u,← law] at amount
  refine ⟨fun n => (L.verified hd u n).1,amount,?_⟩
  filter_upwards [(LocalMoves.book h V first tests second other d u active).2] with a yes
  intro here
  have gross := ((yes here).2.2 (d+K) (by omega)).1
  have net := gross.sub amount
  rw [show ∀ j : ℝ, 2*j-j=j from fun j => by ring] at net
  exact ⟨gross,net⟩

end D0.Origin.Ledger

#print axioms D0.Origin.Ledger.complete_count
#print axioms D0.Origin.Ledger.population
#print axioms D0.Origin.Ledger.exact_units
#print axioms D0.Origin.Ledger.physical
