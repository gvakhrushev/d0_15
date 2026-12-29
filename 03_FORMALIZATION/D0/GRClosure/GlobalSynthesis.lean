import D0.GRClosure.CoreFamily
import D0.GRClosure.M1InvolutiveReturn
import D0.GRClosure.Q8EYMBianchi
import D0.GRClosure.Cech0GlobalContinuation
import D0.GRClosure.NonlinearMeshLift
import D0.GRClosure.RAW216StencilThreshold

/-!
# A conjunction of conditional estimates

Research draft. The family morphism, the family hypotheses, the two divergence identities
and the mesh are supplied separately. No equality of physical carriers,
sources or gains follows by conjoining the four conclusions.
-/

namespace D0.GRClosure

open Filter Topology

/-- Combine transport, the specified trace and divergence identities and scalar decay. -/
theorem global_eym_raw216_closure
    {E₁ P₁ E₂ P₂ : Type}
    {F₁ : CoreFamily E₁ P₁} {F₂ : CoreFamily E₂ P₂}
    (Φ : FamilyMorphism F₁ F₂)
    (hLim : F₁.Limits) (hAdm : F₁.Admission) (hWork : F₁.Work)
    (r : ℕ) (hr : 4 ≤ r)
    (hMesh : ℕ → ℝ) (hPos : ∀ n, 0 < hMesh n) (hZero : Tendsto hMesh atTop (𝓝 0))
    {V : Type*} [AddCommGroup V] [Module ℝ V]
    (divOp : V →ₗ[ℝ] V) (G T : V) (κ Fsq : ℝ)
    (hDivG : divOp G = 0) (hDivT : divOp T = 0) :
    F₂.Conclusion ∧
    ymStressTrace 4 Fsq = 0 ∧
    divOp (G - κ • T) = 0 ∧
    Tendsto (fun n => (hMesh n) ^ (2 * r) / (hMesh n) ^ 6) atTop (𝓝 0) := by
  refine ⟨Φ.transportConclusion (F₁.sameFamily hLim hAdm hWork),
    ym_traceless_D4 Fsq,
    eym_bianchi_compatibility divOp G T κ hDivG hDivT,
    raw216_closure_of_r_ge_4 r hr hMesh hPos hZero⟩

end D0.GRClosure
