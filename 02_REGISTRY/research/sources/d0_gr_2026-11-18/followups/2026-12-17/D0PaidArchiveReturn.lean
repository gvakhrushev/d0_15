import Mathlib.Analysis.InnerProductSpace.Basic

/-! Paid archive return. Realification suffices for complex Hilbert spaces.
    No stationarity or choice of physical clocks is assumed proved. -/
namespace D0PaidArchiveReturn

open scoped RealInnerProductSpace
variable {H : Type*} [NormedAddCommGroup H] [InnerProductSpace ℝ H]

/-- An invisible conserved functional rules out the full resolvent. -/
theorem obstruction (w : H →ₗ[ℝ] ℝ) (V Q : H →ₗ[ℝ] H) (hw : ∃ x, w x ≠ 0)
    (hv : ∀ x, w (V x) = w x) (hq : ∀ x, w (Q x) = w x) :
    ¬ Function.Surjective (fun x => x - Q (V (Q x))) := by
  intro hs
  obtain ⟨x, hx⟩ := hw
  obtain ⟨y, rfl⟩ := hs x
  exact hx (by rw [map_sub, hq, hv, hq, sub_self])

/-- The convergence test weakened to exclusion of a fixed vector. -/
def Returns (P V : H →ₗ[ℝ] H) : Prop :=
  ∀ x, P x = 0 → V x = x → x = 0

theorem returns_of_injective (P V : H →ₗ[ℝ] H)
    (h : Function.Injective (fun x => x - (V (x - P x) - P (V (x - P x))))) :
    Returns P V := by
  intro x hx hv
  apply h
  simp [hx, hv]

/-- Without stage symmetry P still embeds E ⊕ R. -/
theorem rank_test (P V : H →ₗ[ℝ] H) (E R : Submodule ℝ H)
    (hp : ∀ x y, ⟪P x, y⟫ = ⟪x, P y⟫)
    (he : ∀ x ∈ E, P x = x) (hr : ∀ x ∈ R, V x = x)
    (ho : ∀ x ∈ E, ∀ y ∈ R, ⟪x, y⟫ = 0) (hc : Returns P V) :
    Function.Injective (fun x : ↥(E ⊔ R) => P x) := by
  have aux : ∀ z ∈ E ⊔ R, P z = 0 → z = 0 := by
    intro z hz h
    obtain ⟨x, hx, y, hy, rfl⟩ := Submodule.mem_sup.mp hz
    have hh := hp x (x + y)
    rw [he x hx, h, inner_zero_right, inner_add_right, ho x hx y hy, add_zero] at hh
    have hx0 : x = 0 := inner_self_eq_zero.mp hh
    subst x
    rw [zero_add] at h ⊢
    exact hc y h (hr y hy)
  intro x y heq
  apply Subtype.ext
  apply sub_eq_zero.mp
  apply aux _ ((E ⊔ R).sub_mem x.property y.property)
  rw [map_sub, show P x.val = P y.val from heq, sub_self]

/-- A sharp finished-storage flag forces all its modes active. -/
theorem holding (P V : H →ₗ[ℝ] H) (R : Submodule ℝ H)
    (hp : ∀ x, P (P x) = P x) (hr : ∀ x ∈ R, V x = x)
    (hs : ∀ x ∈ R, P x ∈ R) (hc : Returns P V) :
    ∀ x ∈ R, P x = x := by
  intro x hx
  have h := hc (x - P x) (by rw [map_sub, hp, sub_self])
    (hr _ (R.sub_mem hx (hs x hx)))
  exact (sub_eq_zero.mp h).symm

/-- A compulsory active command cannot feed the fixed terminal directly. -/
theorem last_step (V : H →ₗ[ℝ] H) (A R : Submodule ℝ H) (inc : R ≤ A)
    (iso : ∀ x ∈ A, ∀ y ∈ A, ⟪V x, V y⟫ = ⟪x, y⟫)
    (fix : ∀ y ∈ R, V y = y) (x : H) (hx : x ∈ A)
    (ho : ∀ y ∈ R, ⟪x, y⟫ = 0) : ∀ y ∈ R, ⟪V x, y⟫ = 0 := by
  intro y hy
  have h := iso x hx y (inc hy)
  rwa [fix y hy, ho y hy] at h

/-- Exact yes/no test for isometry on the least possible cut.
    The finite_return lemma supplies the independent full resolvent test. -/
theorem least_iff (V : H →ₗ[ℝ] H) (E R : Submodule ℝ H)
    (fix : ∀ r ∈ R, V r = r) (ho : ∀ x ∈ E, ∀ r ∈ R, ⟪x, r⟫ = 0) :
    (∀ x ∈ E ⊔ R, ∀ y ∈ E ⊔ R, ⟪V x, V y⟫ = ⟪x, y⟫) ↔
      (∀ x ∈ E, ∀ y ∈ E, ⟪V x, V y⟫ = ⟪x, y⟫) ∧
      (∀ x ∈ E, ∀ r ∈ R, ⟪V x, r⟫ = 0) := by
  have he : E ≤ E ⊔ R := le_sup_left
  constructor
  · intro h
    exact ⟨fun x hx y hy => h x (he hx) y (he hy),
      fun x hx => last_step V (E ⊔ R) R le_sup_right h fix x (he hx) (ho x hx)⟩
  · rintro ⟨iso, exit⟩ a ha b hb
    obtain ⟨x, hx, r, hr, rfl⟩ := Submodule.mem_sup.mp ha
    obtain ⟨y, hy, s, hs, rfl⟩ := Submodule.mem_sup.mp hb
    have h1 : ⟪r, V y⟫ = 0 := by rw [real_inner_comm, exit y hy r hr]
    have h2 : ⟪r, y⟫ = 0 := by rw [real_inner_comm, ho y hy r hr]
    simp only [map_add, fix r hr, fix s hs, inner_add_left, inner_add_right,
      iso x hx y hy, exit x hx s hs, ho x hx s hs, h1, h2]

/-- Terminal Gram operator with all cross terms. -/
theorem leakage (Q V : H →ₗ[ℝ] H) (x y r s l m b c : H)
    (hx : V x = l + b) (hy : V y = m + c) (hr : V r = r) (hs : V s = s)
    (hl : Q l = 0) (hm : Q m = 0) (hb : Q b = b) (hc : Q c = c)
    (hr' : Q r = 0) (hs' : Q s = 0) :
    ⟪Q (V (x + r)), Q (V (y + s))⟫ = ⟪b, c⟫ := by
  simp [hx, hy, hr, hs, hl, hm, hb, hc, hr', hs']


/-- The extra adjoint term is exactly the stopped output. This obstruction
    uses neither positivity, a rank bound nor a stage-reducing projector. -/
theorem direct_stop (P V : H →ₗ[ℝ] H) (x b : H)
    (hp : ∀ u v, ⟪P u, v⟫ = ⟪u, P v⟫)
    (iso : ∀ z, ⟪V x, V (P z)⟫ = ⟪x, P z⟫)
    (adj : ∀ z, ⟪V x, V z⟫ = ⟪x, z⟫ + ⟪b, z⟫)
    (fix : V b = b) (hc : Returns P V) : b = 0 := by
  apply hc b _ fix
  suffices hh : ⟪P b, P b⟫ = 0 from inner_self_eq_zero.mp hh
  rw [hp]
  exact add_left_cancel ((adj (P (P b))).symm.trans
    ((iso (P b)).trans (add_zero _).symm))

/-- A strictly advancing finite filtration, including all unused columns,
    gives full nilpotence. Level n counts the remaining stages. -/
theorem finite_return (D : H →ₗ[ℝ] H) (S : ℕ → Submodule ℝ H) (n : ℕ)
    (last : ∀ x ∈ S 0, x = 0) (first : ∀ x, x ∈ S n)
    (nextLevel : ∀ k, ∀ x ∈ S (k+1), D x ∈ S k) :
    ∀ x, (D : H → H)^[n] x = 0 := by
  have aux : ∀ k, ∀ x ∈ S k, (D : H → H)^[k] x = 0 := by
    intro k
    induction k with
    | zero => exact last
    | succ k ih =>
      intro x hx
      rw [Function.iterate_succ_apply]
      exact ih _ (nextLevel k x hx)
  exact fun x => aux n x (first x)

end D0PaidArchiveReturn
