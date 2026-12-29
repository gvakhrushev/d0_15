import D0.GRClosure.ConnesSpectralTripleTorus
import D0.Condensed.LatremoliereBridgePropinquity

/- Controls on the exact Track 19 structures at fa242b432. -/
open D0.Condensed D0.GRClosure Filter Topology
namespace D0Audit
noncomputable section

def two : DiffAlg4 where
  Carrier := Fin 2 → ℂ
  deriv := fun _ _ => 0
  deriv_add := by intros; simp
  deriv_mul := by intros; simp

theorem zero_dirac (ψ : Fin 4 → two.Carrier) : diracOp two ψ = 0 := by
  funext i
  change (∑ μ : Fin 4, ∑ j : Fin 4, diracGamma μ i j • (0 : Fin 2 → ℂ)) = 0
  simp

theorem commutator_cannot_bound_separation (r : ℝ) (hr : 0 < r) :
    ∃ a : Fin 2 → ℂ, ‖a 0 - a 1‖ = r ∧ ∀ ψ, diracComm two a ψ = 0 := by
  refine ⟨fun i => if i = 0 then (r:ℂ) else 0, ?_, ?_⟩
  · simp [abs_of_pos hr]
  · intro ψ
    funext i
    simp only [diracComm, zero_dirac, spinorMul]
    simp

def uniformScale (x : ℝ) (hx : 1 ≤ x) : CurvedFiberBundle where
  cMin := 1
  cMax := x
  cMin_pos := zero_lt_one
  cMin_le_cMax := hx
  scale := fun _ => x
  scale_ge := fun _ => hx
  scale_le := fun _ => le_rfl
  diracFib := fun _ => carFiberDirac

def growing (n : ℕ) := uniformScale (↑(n+1 : ℕ)) (by exact_mod_cast Nat.succ_pos n)

theorem unbounded_distortion :
    Tendsto (fun n : ℕ => (growing n).cMax) atTop atTop := by
  change Tendsto (fun n : ℕ => (↑(n+1 : ℕ) : ℝ)) atTop atTop
  exact tendsto_natCast_atTop_atTop.comp (tendsto_add_atTop_nat 1)

theorem length_formula (n : ℕ) :
    (curvedStageBridge (growing n) ((n+1)^2)).length =
      Real.pi / (growing n).cMax := by
  rw [curvedStageBridge_length_eq]
  unfold D0.Geometry.propinquityPolynomialBound growing uniformScale
  simp only [Nat.cast_pow,Nat.cast_add,Nat.cast_one]
  field_simp

theorem length_still_vanishes :
    Tendsto (fun n : ℕ => (curvedStageBridge (growing n) ((n+1)^2)).length) atTop (𝓝 0) := by
  simp_rw [length_formula]
  exact tendsto_const_nhds.div_atTop unbounded_distortion

theorem loose_upper_bound (r : ℝ) (hr : 0 ≤ r) (L : ℕ) (hL : 0 < L) :
    ∃ B : CurvedFiberBundle, (∀ x, B.scale x = 1) ∧
      (∀ x, B.diracFib x = carFiberDirac) ∧ r < (curvedStageBridge B L).length := by
  let C := max 1 ((r+1)*L/Real.pi)
  have hc : 1 ≤ C := le_max_left _ _
  let B : CurvedFiberBundle := {uniformScale C hc with
    scale := fun _ => 1
    scale_ge := fun _ => le_rfl
    scale_le := fun _ => hc }
  exact ⟨B, fun _ => rfl, fun _ => rfl, degenerate_metric_bridge_blowup B r hr hL (le_max_right _ _)⟩

#print axioms commutator_cannot_bound_separation
#print axioms unbounded_distortion
#print axioms length_still_vanishes
#print axioms loose_upper_bound
end
end D0Audit
