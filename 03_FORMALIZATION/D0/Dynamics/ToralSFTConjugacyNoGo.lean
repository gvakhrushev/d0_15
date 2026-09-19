import Mathlib.Tactic
import Mathlib.Topology.Instances.AddCircle.Real
import Mathlib.Topology.Connected.TotallyDisconnected
import Mathlib.Topology.Homeomorph.Defs
import D0.Dynamics.ToralAutomorphism

/-!
# D0.Dynamics.ToralSFTConjugacyNoGo

**D0-TORAL-SFT-TOPOLOGICAL-CONJUGACY-NOGO-001 (NO-GO).**  Closes, negatively, the open
target `D0-TORAL-TIME-MARKOV-CONJUGACY-001`, whose missing artifact was stated as
"a Williams shift-equivalence witnessing full **topological** conjugacy `T ≅ golden SFT`".

That artifact cannot exist, for a reason that has nothing to do with Williams'
shift-equivalence classification and everything to do with connectedness:

* the phase space of the toral time automorphism `T = [[0,1],[1,-1]]` is the torus
  `𝕋² = (ℝ/ℤ)²`, a **connected** space;
* the phase space of any subshift of finite type — in particular the golden-mean shift
  `X_φ = {x ∈ {0,1}^ℕ : no two consecutive 1s}` — is a closed subspace of a Cantor space,
  hence **totally disconnected**.

A homeomorphism (indeed any continuous injection) from a connected space with two distinct
points into a totally disconnected space is impossible: the image of a connected space is
connected, connected subsets of a totally disconnected space are subsingletons, and injectivity
forbids a subsingleton image when the source has two points.  So the "shift-equivalence" was the
wrong missing artifact: no shift-equivalence matrix can produce a homeomorphism `𝕋² → X_φ`.

What *is* true and remains the honest positive obligation (unchanged, external owner
`D0-ADLER-WEISS-PARTITION-OWNER-001`): the golden SFT **factors onto** the torus by a
finite-to-one, measure-theoretically one-to-one semiconjugacy built from a Markov partition
(Adler–Weiss).  Factor ≠ conjugacy; the registry text is corrected accordingly.

A second, independent obstruction is recorded at the algebraic level: conjugacy of hyperbolic
toral automorphisms is `GL(2,ℤ)`-similarity (Adler–Palais), and similarity preserves the trace.
`Tr T = −1` while the golden Fibonacci matrix `N = [[1,1],[1,0]]` has `Tr N = 1`, so `T` is
**not** conjugate to `N` (it is conjugate to `−N`, already CORE in
`D0-ADLER-WEISS-INTERNAL-CONSTRUCTION-001`; here we also record `T² = D N² D`, `D = diag(1,−1)`,
so the *second iterate* of the time map is literally the square of the golden generator).

No external theorem is imported as an axiom; the topological argument is Mathlib-internal.
-/

namespace D0.Dynamics.ToralSFTConjugacyNoGo

open D0.Dynamics

/-! ## Part A — abstract obstruction: connected ↛ totally disconnected -/

section Abstract

variable {X Y : Type*} [TopologicalSpace X] [TopologicalSpace Y]

/-- Any continuous map from a preconnected space into a totally disconnected space has a
subsingleton range. -/
theorem range_subsingleton_of_continuous [PreconnectedSpace X] [TotallyDisconnectedSpace Y]
    (f : X → Y) (hf : Continuous f) : (Set.range f).Subsingleton :=
  (isPreconnected_range hf).subsingleton

/-- A continuous **injection** from a preconnected space into a totally disconnected space
forces the source to be a subsingleton. -/
theorem subsingleton_of_continuous_injective [PreconnectedSpace X] [TotallyDisconnectedSpace Y]
    (f : X → Y) (hf : Continuous f) (hinj : Function.Injective f) : Subsingleton X := by
  refine ⟨fun a b => hinj ?_⟩
  exact range_subsingleton_of_continuous f hf ⟨a, rfl⟩ ⟨b, rfl⟩

/-- **No homeomorphism** between a preconnected space with two distinct points and a totally
disconnected space. -/
theorem no_homeomorph_connected_totallyDisconnected [PreconnectedSpace X]
    [TotallyDisconnectedSpace Y] (a b : X) (hab : a ≠ b) : IsEmpty (X ≃ₜ Y) := by
  refine ⟨fun e => ?_⟩
  haveI := subsingleton_of_continuous_injective (e : X → Y) e.continuous e.injective
  exact hab (Subsingleton.elim a b)

end Abstract

/-! ## Part B — the concrete spaces -/

/-- The 2-torus `𝕋² = (ℝ/ℤ) × (ℝ/ℤ)`, the phase space of the toral time automorphism. -/
abbrev Torus2 := AddCircle (1 : ℝ) × AddCircle (1 : ℝ)

instance : PreconnectedSpace Torus2 := inferInstance

/-- The golden-mean shift space: binary sequences with no two consecutive `1`s.  Its
topology is the subspace topology from the Cantor space `ℕ → Bool`. -/
def GoldenShift : Type := { x : ℕ → Bool // ∀ n, ¬ (x n = true ∧ x (n + 1) = true) }

instance : TopologicalSpace GoldenShift := inferInstanceAs (TopologicalSpace {x : ℕ → Bool // _})

/-- The golden shift is totally disconnected (closed subspace of a Cantor space). -/
instance : TotallyDisconnectedSpace GoldenShift :=
  inferInstanceAs (TotallyDisconnectedSpace {x : ℕ → Bool // _})

/-- The torus has two distinct points. -/
theorem torus_two_points : ((0 : AddCircle (1 : ℝ)), (0 : AddCircle (1 : ℝ))) ≠
    (((1/2 : ℝ) : AddCircle (1 : ℝ)), (0 : AddCircle (1 : ℝ))) := by
  intro h
  have h1 : ((0 : ℝ) : AddCircle (1 : ℝ)) = ((1/2 : ℝ) : AddCircle (1 : ℝ)) := by
    have := congrArg Prod.fst h
    simpa using this
  rw [AddCircle.coe_eq_coe_iff_of_mem_Ico (hp := ⟨by norm_num⟩)] at h1
  · norm_num at h1
  · simp
  · constructor <;> norm_num

/-- **The toral time map is not topologically conjugate to the golden SFT** (nor to any
subshift): there is no homeomorphism `𝕋² ≃ₜ X_φ`. -/
theorem no_toral_golden_sft_homeomorph : IsEmpty (Torus2 ≃ₜ GoldenShift) :=
  no_homeomorph_connected_totallyDisconnected _ _ torus_two_points

/-- Strengthening: not even a continuous injection `𝕋² → X_φ` exists. -/
theorem no_continuous_injection_torus_to_golden_shift :
    ¬ ∃ f : Torus2 → GoldenShift, Continuous f ∧ Function.Injective f := by
  rintro ⟨f, hf, hinj⟩
  haveI := subsingleton_of_continuous_injective f hf hinj
  exact torus_two_points (Subsingleton.elim _ _)

/-! ## Part C — algebraic obstruction and the correct positive statement -/

/-- The golden (Fibonacci) matrix `N = [[1,1],[1,0]]`. -/
def N : ZMat2 := !![1, 1; 1, 0]

/-- The reflection `D = diag(1, −1)`. -/
def Dref : ZMat2 := !![1, 0; 0, -1]

theorem trace_N : Matrix.trace N = 1 := by
  simp [N, Matrix.trace, Fin.sum_univ_two]

/-- Similar integer matrices have equal trace. -/
theorem trace_eq_of_similar (A B P : ZMat2) (hP : IsUnit P.det) (h : P * A = B * P) :
    Matrix.trace A = Matrix.trace B := by
  have hPinv : P * P⁻¹ = 1 := Matrix.mul_nonsing_inv P hP
  have hB : B = P * A * P⁻¹ := by
    calc B = B * (P * P⁻¹) := by rw [hPinv, mul_one]
      _ = (B * P) * P⁻¹ := by rw [mul_assoc]
      _ = (P * A) * P⁻¹ := by rw [h]
  rw [hB, Matrix.trace_mul_cycle, ← mul_assoc]
  have hPinvP : P⁻¹ * P = 1 := Matrix.nonsing_inv_mul P hP
  rw [hPinvP, one_mul]

/-- **Adler–Palais obstruction.**  No `GL(2,ℤ)` similarity carries `T` to `N`: their traces
differ (`−1 ≠ 1`).  Hence the toral automorphism of `T` is not algebraically (equivalently,
not topologically) conjugate to the golden automorphism of `N`. -/
theorem T_not_similar_to_N : ¬ ∃ P : ZMat2, IsUnit P.det ∧ P * T = N * P := by
  rintro ⟨P, hP, h⟩
  have := trace_eq_of_similar T N P hP h
  rw [trace_T1, trace_N] at this
  norm_num at this

/-- The positive algebraic fact: `T = −D N D` (equivalently `D T D = −N`). -/
theorem T_eq_neg_DND : T = -(Dref * N * Dref) := by
  ext i j; fin_cases i <;> fin_cases j <;> simp [T, N, Dref, Matrix.mul_apply, Fin.sum_univ_two]

/-- Hence the **second iterate** of the time map is exactly conjugate to the square of the
golden generator: `T² = D N² D`.  This is the honest "golden" statement at the algebraic level:
`T` itself is the golden generator composed with the central involution `−I`. -/
theorem T_sq_eq_DN2D : T ^ 2 = Dref * (N ^ 2) * Dref := by
  ext i j; fin_cases i <;> fin_cases j <;>
    simp [T, N, Dref, pow_two, Matrix.mul_apply, Fin.sum_univ_two]

/-- **D0-TORAL-SFT-TOPOLOGICAL-CONJUGACY-NOGO-001 (NO-GO).**
(i) no homeomorphism `𝕋² ≃ₜ X_φ`; (ii) no continuous injection `𝕋² → X_φ`;
(iii) `T` is not `GL(2,ℤ)`-similar to `N`; (iv) `T = −DND` and `T² = DN²D`.
The Williams shift-equivalence artifact named in `D0-TORAL-TIME-MARKOV-CONJUGACY-001` is
therefore not the missing piece; the remaining positive obligation is the finite-to-one
Adler–Weiss **factor** map (external owner unchanged). -/
theorem toral_sft_topological_conjugacy_nogo :
    IsEmpty (Torus2 ≃ₜ GoldenShift) ∧
    (¬ ∃ f : Torus2 → GoldenShift, Continuous f ∧ Function.Injective f) ∧
    (¬ ∃ P : ZMat2, IsUnit P.det ∧ P * T = N * P) ∧
    T = -(Dref * N * Dref) ∧ T ^ 2 = Dref * (N ^ 2) * Dref :=
  ⟨no_toral_golden_sft_homeomorph, no_continuous_injection_torus_to_golden_shift,
   T_not_similar_to_N, T_eq_neg_DND, T_sq_eq_DN2D⟩

end D0.Dynamics.ToralSFTConjugacyNoGo
