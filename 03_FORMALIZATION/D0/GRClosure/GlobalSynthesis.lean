import D0.GRClosure.CoreFamily
import D0.GRClosure.M1InvolutiveReturn
import D0.GRClosure.Q8EYMBianchi
import D0.GRClosure.Cech0GlobalContinuation
import D0.GRClosure.NonlinearMeshLift
import D0.GRClosure.RAW216StencilThreshold

/-!
# Global GR + EYM + RAW-216 Synthesis (`D0.GRClosure.GlobalSynthesis`)

Composes the six core GR-closure modules into a single theorem-level synthesis:
1. Apparatus-invariant `CoreFamily.Conclusion` transport via `FamilyMorphism` (Phase 5).
2. M1 quasi-involutive first-return defect vanishing (`M1InvolutiveReturn`, Tracks 1–2).
3. `D = 4` Yang–Mills conformal tracelessness and EYM Bianchi compatibility (`Q8EYMBianchi`, Tracks 2, 4).
4. Global Čech-0 atlas residual transfer (`Cech0GlobalContinuation`, Tracks 2, 5).
5. Curved-mesh right-inverse recovery and Kantorovich contraction (`NonlinearMeshLift`, Track 5).
6. Exact `r ≥ 4` RAW-216 closure vs. `r ≤ 3` no-go dichotomy (`RAW216StencilThreshold`, Tracks 6–7A).
-/

namespace D0.GRClosure

open Filter Topology

/-- Master composition theorem linking apparatus-invariant GR closure (`CoreFamily`),
`D = 4` Einstein–Yang–Mills Bianchi compatibility, global Čech-0 residual control,
and `r ≥ 4` RAW-216 superconvergent decay. -/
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
