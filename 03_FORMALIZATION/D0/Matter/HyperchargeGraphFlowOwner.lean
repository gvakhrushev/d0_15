import D0.Gauge.AnomalySums
import D0.Synthesis.EquivariantHyperchargeCarrier

/-!
# What can a signed current on K(9,11,13) supply?

Book 04 §04.11. The 327-dimensional cycle space has a one-parameter
invariant part. Even a nonlinear odd scalar on its oriented edges cannot
supply the five nonzero hypercharges. A representation or a different
readout still has to be derived. The anomaly calculation at the end
uses the given Weyl charges independently of this graph.
-/

namespace D0.Matter

open D0

/-- The complete tripartite carrier `K(9,11,13)` (zones 9, 11, 13). -/
structure TripartiteGraph where
  n9 : Nat
  n11 : Nat
  n13 : Nat
  h9 : n9 = 9
  h11 : n11 = 11
  h13 : n13 = 13

/-- The scene graph. -/
def sceneGraph : TripartiteGraph := ⟨9, 11, 13, rfl, rfl, rfl⟩

/-- Total vertex count `9 + 11 + 13 = 33`. -/
theorem scene_vertex_count : sceneGraph.n9 + sceneGraph.n11 + sceneGraph.n13 = 33 := by decide

open D0.Spectral.DarkArchiveStructure
open D0.Synthesis.EquivariantSeamNoGo D0.Synthesis.EquivariantHyperchargeCarrier

/-- A rational signed current supported on edges. -/
structure EdgeCurrent where
  flow : Fin 33 → Fin 33 → ℚ
  support : ∀ i j, zone i = zone j → flow i j = 0
  reversed : ∀ i j, flow j i = -flow i j
  divergenceFree : ∀ i, ∑ j, flow i j = 0

def zoneCycle (t : ℚ) : Fin 3 → Fin 3 → ℚ :=
  !![0, 13*t, -11*t; -13*t, 0, 9*t; 11*t, -9*t, 0]

private theorem sum_by_zone (f : Fin 3 → ℚ) :
    (∑ j : Fin 33, f (zone j)) = f 0 * 9 + f 1 * 11 + f 2 * 13 := by
  have he := weight_collapse (fun j => f (zone j)) (fun _ => 1)
    (fun _ _ h => congrArg f h)
  simpa [Fin.sum_univ_three, zone_rep, zoneSum, zone_card.1, zone_card.2.1, zone_card.2.2] using he

def invariantCycle (t : ℚ) : EdgeCurrent where
  flow i j := zoneCycle t (zone i) (zone j)
  support i j h := by rw [h]; generalize zone j = a; fin_cases a <;> rfl
  reversed i j := by
    generalize zone i = a, zone j = b
    fin_cases a <;> fin_cases b <;> simp [zoneCycle]
  divergenceFree i := by
    rw [sum_by_zone (zoneCycle t (zone i))]
    generalize zone i = a
    fin_cases a <;> simp [zoneCycle] <;> ring

/-- Within the cycle space these symmetries leave one parameter. At 0→1, 1→2, 2→0 the edge weights are 13t, 9t, 11t. -/
theorem invariant_current_iff (J : EdgeCurrent) :
    Equivariant J.flow ↔ ∃! t : ℚ, J.flow = (invariantCycle t).flow := by
  constructor
  · intro he
    let f := fun i j => J.flow (rep i) (rep j)
    have fact (i j : Fin 33) : J.flow i j = f (zone i) (zone j) := by
      by_cases h : zone i = zone j
      · exact (J.support i j h).trans (J.support _ _ (by rwa [zone_rep,zone_rep])).symm
      · exact equivariant_cross_constant J.flow he _ _ _ _ (zone_rep _).symm (zone_rep _).symm h
    have diag (i) : f i i = 0 := J.support _ _ rfl
    have rev (i j) : f j i = -f i j := J.reversed _ _
    have sum (i) : f i 0 * 9 + f i 1 * 11 + f i 2 * 13 = 0 := by
      rw [← sum_by_zone (f i)]
      simpa only [fact, zone_rep] using J.divergenceFree (rep i)
    have h02 : f 0 2 = -11 * (f 0 1 / 13) := by
      have h := sum 0
      rw [diag] at h
      linarith
    have h12 : f 1 2 = 9 * (f 0 1 / 13) := by
      have h := sum 1
      rw [diag, rev 0 1] at h
      linarith
    refine ⟨f 0 1 / 13, ?_, ?_⟩
    · funext i j
      rw [fact]
      change _ = zoneCycle _ (zone i) (zone j)
      generalize zone i = a, zone j = b
      fin_cases a <;> fin_cases b <;> simp [zoneCycle, diag, rev 0 1, rev 0 2, rev 1 2, h02, h12] <;> ring
    · intro t ht
      have h := congrFun (congrFun ht (rep 0)) (rep 1)
      change f 0 1 = zoneCycle t (zone (rep 0)) (zone (rep 1)) at h
      rw [zone_rep,zone_rep] at h
      change f 0 1 = 13*t at h
      linarith
  · rintro ⟨t,ht,_⟩
    rw [ht]
    intro a b h i j
    simp only [invariantCycle, zone_swap a b h]

theorem no_odd_charge_readout (J : EdgeCurrent) (hJ : Equivariant J.flow)
    (q : ℚ → ℚ) (hq : ∀ x, q (-x) = -q x) :
    ¬ (({1/6, -2/3, 1/3, -1/2, 1} : Finset ℚ) ⊆
        crossPairs.image (fun p => q (J.flow p.1 p.2))) :=
  reversed_edge_nogo (fun i j => q (J.flow i j))
    (fun a b h i j => congrArg q (hJ a b h i j))
    (fun i j => (congrArg q (J.reversed i j)).trans (hq _))

/-- The graph size and the four anomaly sums of the fixed ledger. -/
theorem sm_anomaly_cancellation_owner :
    (sceneGraph.n9 + sceneGraph.n11 + sceneGraph.n13 = 33)
      ∧ gravU1Sum = 0
      ∧ cubicU1Sum = 0
      ∧ su2su2u1Sum = 0
      ∧ su3su3u1Sum = 0 :=
  ⟨scene_vertex_count, grav_U1_anomaly_sum, U1_cubic_anomaly_sum,
   SU2_SU2_U1_anomaly_sum, SU3_SU3_U1_anomaly_sum⟩

end D0.Matter
