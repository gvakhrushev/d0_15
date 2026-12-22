import Mathlib.Data.Fin.VecNotation
import Mathlib.Tactic
import D0.Matter.HyperchargeBLDirectionBridge

/-!
# The charge of a Majorana pair

Book 04 §04.8 fixes the Y, B−L branch of the six-field locus. On this
branch an uncompensated neutral pair removes B−L. A scalar can carry the
opposite charge. The theorem `normalized_neutral_iff` starts from the
whole locus and makes the normalization and label order explicit.

The dimensions below are reference values. There is no group embedding,
octonion calculation or dynamical derivation of a Majorana mass here.
-/

namespace D0.Algebra.AlbertJordan

open D0.Matter.HyperchargeBLDirectionBridge

/-- Real dimension of the exceptional Jordan algebra $J_3(\mathbb{O})$:
$3 \times 1$ (real diagonal) $+ 3 \times 8$ (three off-diagonal octonions) $= 27$. -/
def albertAlgebraDim : ℕ := 27

/-- Real dimension of the automorphism group $\operatorname{Aut}(J_3(\mathbb{O})) = F_4$: 52. -/
def f4Dim : ℕ := 52

/-- Dimension formula: $3 + 3 \times 8 = 27$. -/
theorem albert_algebra_dim_eq : albertAlgebraDim = 3 + 3 * 8 := by
  rfl

/-- Dimension of the fundamental representation of $E_6$ matching the complexified Albert algebra: 27. -/
def e6FundamentalDim : ℕ := 27

theorem e6_fundamental_eq_albert : e6FundamentalDim = albertAlgebraDim := by
  rfl

/-- A Majorana bilinear coupling $\nu^c \nu^c$ has total gauge charge $2 \cdot q(\nu^c)$
under a gauge generator with charge assignments $q$. -/
def majoranaBilinearCharge (q : Fin 6 → ℚ) : ℚ := 2 * q 5

/-- Gauge invariance of the Majorana singlet: the action or vacuum expectation value
must be neutral under the gauge symmetry. -/
def MajoranaGaugeInvariant (q : Fin 6 → ℚ) : Prop :=
  majoranaBilinearCharge q = 0

/-- Under the mixed gauge candidate $q = a \cdot Y + b \cdot (B - L)$,
the Majorana bilinear charge is exactly $2b$. -/
theorem majorana_charge_eq_two_b (a b : ℚ) :
    majoranaBilinearCharge (combo a b) = 2 * b := by
  unfold majoranaBilinearCharge
  rw [nu_charge_eq_b]

/-- Honest conditional charge algebra:
In the absence of a charged scalar compensator (q_phi = 0),
Majorana gauge invariance forces b = 0. -/
theorem majorana_without_charged_compensator_forces_b_zero (a b : ℚ)
    (h : MajoranaGaugeInvariant (combo a b)) : b = 0 := by
  unfold MajoranaGaugeInvariant at h
  rw [majorana_charge_eq_two_b] at h
  linarith

theorem majorana_invariance_forces_b_zero (a b : ℚ)
    (h : MajoranaGaugeInvariant (combo a b)) : b = 0 :=
  majorana_without_charged_compensator_forces_b_zero a b h

/-- **D0-MAJORANA-BL-SCALAR-COMPENSATION-NOGO-001**:
Exact NO-GO showing that Majorana invariance does NOT unconditionally eliminate B - L.
A Majorana Yukawa interaction with a charged scalar phi satisfies:
  2 * b + q_phi = 0
For ANY non-zero B - L component b != 0, there exists a scalar charge q_phi = -2b
restoring complete gauge invariance. -/
def MajoranaWithScalarInvariant (b qφ : ℚ) : Prop :=
  2 * b + qφ = 0

theorem compensator_exists (b : ℚ) :
    ∃ qφ : ℚ, MajoranaWithScalarInvariant b qφ :=
  ⟨-2 * b, by unfold MajoranaWithScalarInvariant; ring⟩

theorem majorana_with_scalar_does_not_force_b_zero :
    ∃ b qφ : ℚ, b ≠ 0 ∧ MajoranaWithScalarInvariant b qφ :=
  ⟨1, -2, by decide, by unfold MajoranaWithScalarInvariant; ring⟩

/-- The unique unbroken gaugeable ray is SM hypercharge:
Majorana condensation dynamically collapses the 2D anomaly variety to $\operatorname{span}\{Y\}$
assuming no charged singlet scalar is present. -/
theorem majorana_singlet_forces_sm_hypercharge (a b : ℚ)
    (h : MajoranaGaugeInvariant (combo a b)) :
    combo a b = fun i => a * Yhc i := by
  have hb : b = 0 := majorana_invariance_forces_b_zero a b h
  subst hb
  funext i
  simp [combo]

/-- D0-ALBERT-JORDAN-BL-ELIMINATION-001 on the specified Y, B−L branch.
The condition also admits the zero charge. -/
theorem albert_jordan_bl_elimination :
    MajoranaGaugeInvariant Yhc ∧
    ¬ MajoranaGaugeInvariant bMinusL ∧
    (∀ a b : ℚ, MajoranaGaugeInvariant (combo a b) → combo a b = fun i => a * Yhc i) := by
  refine ⟨?_, ?_, ?_⟩
  · unfold MajoranaGaugeInvariant majoranaBilinearCharge Yhc
    show 2 * (![1/6, -2/3, 1/3, -1/2, 1, 0] : Fin 6 → ℚ) 5 = 0
    simp
  · unfold MajoranaGaugeInvariant majoranaBilinearCharge bMinusL
    show ¬ (2 * (![1/3, -1/3, -1/3, -1, 1, 1] : Fin 6 → ℚ) 5 = 0)
    simp
  · intro a b h
    exact majorana_singlet_forces_sm_hypercharge a b h

/-- **D0-MAJORANA-BL-SCALAR-COMPENSATION-NOGO-001 (Owner)**:
Master owner of the scalar compensation no-go. -/
theorem majorana_bl_scalar_compensation_nogo_owner :
    (∃ b qφ : ℚ, b ≠ 0 ∧ MajoranaWithScalarInvariant b qφ) ∧
    (∀ b : ℚ, ∃ qφ : ℚ, MajoranaWithScalarInvariant b qφ) :=
  ⟨majorana_with_scalar_does_not_force_b_zero, compensator_exists⟩

open D0.Matter.HyperchargeAnomalyVariety

/-- Solve on the entire six-field locus. Positron normalization removes
the zero-doublet branch once the neutral bilinear has fixed the last
coordinate. Only the singlet order remains to be specified. -/
theorem normalized_neutral_iff (X : Fin 6 → ℚ) :
    AnomalyFree X ∧ MajoranaGaugeInvariant X ∧ X 4 = 1 ∧ X 1 < X 2 ↔ X = Yhc := by
  constructor
  · rintro ⟨h, hn, he, hu⟩
    obtain ⟨a,t,s,rfl,hc⟩ := (six_field_classification X).mp h
    norm_num [MajoranaGaugeInvariant, majoranaBilinearCharge, sixCharges] at hn he hu
    have ha : a = 1/6 := by linarith
    have hs : s = 1/2 := by linarith
    have ht : t = -(1/2) := by rcases hc with h0|h0|h0 <;> linarith
    subst a s t
    funext i
    fin_cases i <;> norm_num [sixCharges, Yhc, Y]
  · rintro rfl
    refine ⟨Y_anomaly_free, ?_, ?_, ?_⟩ <;>
      norm_num [MajoranaGaugeInvariant, majoranaBilinearCharge, Yhc, Y]

end D0.Algebra.AlbertJordan
