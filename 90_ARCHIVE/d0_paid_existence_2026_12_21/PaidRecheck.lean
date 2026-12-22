import D0.Foundation.ProspectiveExecution
import Mathlib.LinearAlgebra.FiniteDimensional.Basic

/-! Independent comparison, a necessary incoming distinction and delayed
    calibration of a real, finite, reversible return. No inverse is executed. -/
namespace D0.PaidRecheck
open D0.Foundation.VerifiabilityNecessity
open D0.Foundation.EndogenousActionQuantum

/-- Two independent copies of the comparison rule at increasing addresses.
    The old address receives nothing. The next station can read both records. -/
def stations : VerificationProtocol where
  State := ℕ × Bool
  Record := ℕ × Bool
  Line := Bool
  Catalogue := Bool
  stateDecidableEq := inferInstance
  record := id
  compare := fun _ _ x y => decide (x ≠ y)

theorem stations_valid : VerificationContract stations where
  state_nontrivial := ⟨(0,false),(0,true),by
    change ((0,false) : ℕ × Bool) ≠ (0,true)
    decide⟩
  line_nontrivial := ⟨false,true,by change false ≠ true; decide⟩
  catalogue_nonempty := ⟨true⟩
  correct := by intros; rfl

def here (n : ℕ) (b : Bool) : stations.State := (n,b)

theorem forward_comparisons (n : ℕ) (b d : Bool) :
    VerificationContract stations ∧
    (canonicalActionProtocol stations).action (here n b) (here (n+1) b) = 1 ∧
    (∀ l c, stations.compare l c (stations.record (here n b))
          (stations.record (here n d)) = decide (b ≠ d)) ∧
    (∀ k : ℕ, 0 < k → (show ℕ × Bool from here (n+k) b).1 ≠ n) := by
  refine ⟨stations_valid, ?_, ?_, ?_⟩
  · have hn : here n b ≠ here (n+1) b := by
      change (n,b) ≠ (n+1,b)
      simp
    change (if here n b = here (n+1) b then (0 : ℝ) else 1) = 1
    exact if_neg hn
  · intro l c
    rw [stations_valid.correct]
    simp [here, stations]
  · intro k hk
    change n+k ≠ n
    omega

/-- At a fixed receiving site, all local inputs except the challenge
    are identical. The message includes timing, no arrival and any side path.
    For an exact late comparison it separates all old states. -/
theorem incoming_injective {P : VerificationProtocol} (h : VerificationContract P)
    {Y : Type} (send : P.State → Y) (read : Y → P.Record → Bool)
    (l : P.Line) (c : P.Catalogue)
    (realized : ∀ x y, read (send x) (P.record y) =
        P.compare l c (P.record x) (P.record y)) :
    Function.Injective send := by
  intro x y eq
  have same := congrArg (fun msg => read msg (P.record x)) eq
  dsimp only at same
  rw [realized, realized, h.correct, h.correct] at same
  by_contra ne
  simp [Ne.symm ne] at same

theorem paid_requires_incoming {P : VerificationProtocol} (h : VerificationContract P)
    (A : ActionProtocol P) {x y : P.State} (paid : 0 < A.action x y)
    {Y : Type} (send : P.State → Y) (read : Y → P.Record → Bool)
    (l : P.Line) (c : P.Catalogue)
    (realized : ∀ u v, read (send u) (P.record v) =
        P.compare l c (P.record u) (P.record v)) :
    send x ≠ send y := by
  intro eq
  rw [incoming_injective h send read l c realized eq, A.action_refl] at paid
  exact (lt_irrefl _) paid

/-- Failure to receive the only signal cannot be hidden in a worst-case
    binary error bound. Use the same challenge for both possible senders. -/
theorem missing_mass (yes no e missing : ℝ)
    (correct_yes : 1-e ≤ yes) (correct_no : no ≤ e)
    (common : yes-no ≤ 1-missing) : missing ≤ 2*e := by linarith

section Return
variable {V : Type} [AddCommGroup V] [Module ℝ V]

/-- Pulling a question back i steps is a linear functional, even when the
    apparatus does not allow a physical backward step. -/
def back (T : V →ₗ[ℝ] V) (f : V →ₗ[ℝ] ℝ) : ℕ → V →ₗ[ℝ] ℝ
  | 0 => f
  | n+1 => (back T f n).comp T

theorem back_value (T : V →ₗ[ℝ] V) (f : V →ₗ[ℝ] ℝ) (X : ℕ → V)
    (step : ∀ n, T (X (n+1)) = X n) (i j : ℕ) (le : i ≤ j) :
    back T f i (X j) = f (X (j-i)) := by
  induction i generalizing j with
  | zero => simp [back]
  | succ i ih =>
    cases j with
    | zero => omega
    | succ j =>
      rw [back, LinearMap.comp_apply, step, ih j (by omega),
        show j+1-(i+1) = j-i by omega]

/-- If a linear test is zero throughout r+1 successive states inside a
    subspace of dimension at most r, it is zero at the previous point.
    The subspace itself need not be invariant under the step. -/
theorem previous_test (T : V →ₗ[ℝ] V) (f : V →ₗ[ℝ] ℝ) (X : ℕ → V)
    (step : ∀ n, T (X (n+1)) = X n)
    (S : Submodule ℝ V) [Module.Finite ℝ S] (r : ℕ)
    (dim : Module.finrank ℝ S ≤ r)
    (inside : ∀ i ≤ r, X (i+1) ∈ S)
    (equal : ∀ i ≤ r, f (X (i+1)) = 0) :
    f (X 0) = 0 := by
  classical
  let v : Fin (r+1) → S := fun i => ⟨X (i.val+1), inside i (by omega)⟩
  have dep : ¬ LinearIndependent ℝ v := by
    intro ind
    have cap := ind.fintype_card_le_finrank
    rw [Fintype.card_fin] at cap
    omega
  obtain ⟨g,hg,k,hk⟩ := Fintype.not_linearIndependent_iff.mp dep
  let A := Finset.univ.filter (fun i => g i ≠ 0)
  have ha : A.Nonempty := ⟨k, Finset.mem_filter.mpr ⟨Finset.mem_univ _,hk⟩⟩
  let i := A.min' ha
  have gi : g i ≠ 0 := (Finset.mem_filter.mp (A.min'_mem ha)).2
  let L := (back T f (i.val+1)).comp S.subtype
  have van : ∀ j : Fin (r+1), j ≠ i → L (g j • v j) = 0 := by
    intro j ne
    by_cases h : g j = 0
    · simp [h]
    have hij : i < j := lt_of_le_of_ne
      (A.min'_le j (Finset.mem_filter.mpr ⟨Finset.mem_univ _,h⟩)) (Ne.symm ne)
    rw [map_smul]
    change g j • back T f (i.val+1) (X (j.val+1)) = 0
    rw [back_value T f X step _ _ (by omega),
      show j.val+1-(i.val+1) = (j.val-i.val-1)+1 by omega,
      equal _ (by omega), smul_zero]
  have sum := congrArg L hg
  rw [map_sum, map_zero, Finset.sum_eq_single i
    (fun j _ h => van j h) (by simp), map_smul] at sum
  change g i * back T f (i.val+1) (X (i.val+1)) = 0 at sum
  rw [back_value T f X step _ _ le_rfl, Nat.sub_self] at sum
  exact (mul_eq_zero.mp sum).resolve_left gi

/-- An actual entrance with a nonzero old overlap on its inverse image
    cannot stay in an r-dimensional archive for r further steps.
    X 1 is the rejected vector, not an arbitrary vector of the archive. -/
theorem finite_reentry (T : V →ₗ[ℝ] V) (f : V →ₗ[ℝ] ℝ) (X : ℕ → V)
    (step : ∀ n, T (X (n+1)) = X n)
    (S : Submodule ℝ V) [Module.Finite ℝ S] (r : ℕ)
    (dim : Module.finrank ℝ S ≤ r)
    (invisible : ∀ x ∈ S, f x = 0)
    (archive : X 1 ∈ S) (entered : f (X 0) ≠ 0) :
    ∃ n : ℕ, 0 < n ∧ n ≤ r ∧ X (n+1) ∉ S := by
  by_contra! none
  have all : ∀ i ≤ r, X (i+1) ∈ S := by
    intro i hi
    rcases i with _ | i
    · exact archive
    · exact none _ (by omega) hi
  exact entered (previous_test T f X step S r dim all (fun i hi => invisible _ (all i hi)))

/-- The derivative of the neutral execution may include physical controls.
    If its value on a field test can also be realized by an independent
    internal variation with zero field change, that equation removes it.
    The existence of these lifts is a physical assumption. -/
theorem stationary_reduction (full idle dq : V →ₗ[ℝ] ℝ) (gain weight : ℝ)
    (split : ∀ v, full v = gain * dq v + weight * idle v)
    (K : Submodule ℝ V) (internal : ∀ u ∈ K, dq u = 0)
    (equations : ∀ u ∈ K, full u = 0) (v : V)
    (lift : ∃ u ∈ K, idle u = idle v) :
    full v = gain * dq v := by
  obtain ⟨u, hu, same⟩ := lift
  have eq := equations u hu
  rw [split u, internal u hu, same, mul_zero, zero_add] at eq
  rw [split v, eq, add_zero]

end Return

/-- On a real two-plane the old effects P, E and Z_P E Z_P separate the
    compressed density, including its off-diagonal entry. -/
theorem three_questions (c s x y z : ℝ)
    (hc : c ≠ 0) (hs : s ≠ 0) (old : x = 0)
    (second : c^2*x + 2*c*s*y + s^2*z = 0)
    (conjugate : c^2*x - 2*c*s*y + s^2*z = 0) :
    x = 0 ∧ y = 0 ∧ z = 0 := by
  have h : c*s*y = 0 := by linarith
  have hy := (mul_eq_zero.mp h).resolve_left (mul_ne_zero hc hs)
  rw [old, hy] at second
  have hz : s^2*z = 0 := by simpa using second
  exact ⟨old, hy, (mul_eq_zero.mp hz).resolve_left (pow_ne_zero _ hs)⟩

/-- Opposite signs on two nonorthogonal returning rays are impossible. -/
theorem same_sign (s t overlap : ℝ) (nonzero : overlap ≠ 0)
    (unit : s*s = 1) (iso : s*t*overlap = overlap) : s = t := by
  have prod : s*t = 1 := mul_right_cancel₀ nonzero (by simpa using iso)
  calc
    s = s*(s*t) := by rw [prod,mul_one]
    _ = t := by rw [← mul_assoc,unit,one_mul]

/-- At the second paid turn the two unequal tape readings distinguish
    the sum and difference directions, even if their masses agree. -/
theorem two_directions (x s : ℝ) (circle : x^2+s^2 = 1) (nonzero : s ≠ 0) :
    (1-x)*(1+x)+(-s)*s = 0 ∧ (1-x)*(-s) ≠ 0 ∧ (1+x)*s ≠ 0 := by
  have pos : 0 < s^2 := sq_pos_of_ne_zero nonzero
  have lo : 0 < 1-x := by nlinarith
  have hi : 0 < 1+x := by nlinarith
  exact ⟨by nlinarith, mul_ne_zero lo.ne' (neg_ne_zero.mpr nonzero),
          mul_ne_zero hi.ne' nonzero⟩

#print axioms stations_valid
#print axioms forward_comparisons
#print axioms incoming_injective
#print axioms paid_requires_incoming
#print axioms missing_mass
#print axioms back_value
#print axioms previous_test
#print axioms finite_reentry
#print axioms stationary_reduction
#print axioms three_questions
#print axioms same_sign
#print axioms two_directions
end D0.PaidRecheck
