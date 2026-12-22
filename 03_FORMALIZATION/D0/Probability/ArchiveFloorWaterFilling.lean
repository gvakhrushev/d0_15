import Mathlib.Data.Real.Basic
import Mathlib.Data.Fintype.Basic
import Mathlib.Algebra.BigOperators.Fin
import Mathlib.Topology.Order.IntermediateValue
import Mathlib.Tactic

/-! Finite Euclidean projection onto a fixed mass with a uniform lower bound.
The initial vector and the choice of squared distance are supplied. -/

namespace D0.Probability

noncomputable def waterFill {N : Type} (ρ : N → ℝ) (ν : ℝ) (floor : ℝ) (i : N) : ℝ :=
  max (ρ i - ν) floor

def IsWaterFillingRoot {N : Type} [Fintype N] (ρ : N → ℝ) (M : ℝ) (floor : ℝ) (ν : ℝ) : Prop :=
  ∑ i, waterFill ρ ν floor i = M

theorem waterFill_preserves_floor {N : Type} (ρ : N → ℝ) (ν : ℝ) (floor : ℝ) (i : N) :
    waterFill ρ ν floor i ≥ floor := by
  unfold waterFill
  exact le_max_right (ρ i - ν) floor

theorem waterFill_mass_if_root {N : Type} [Fintype N] (ρ : N → ℝ) (M : ℝ) (floor : ℝ) (ν : ℝ)
    (h_root : IsWaterFillingRoot ρ M floor ν) :
    ∑ i, waterFill ρ ν floor i = M :=
  h_root

/-- An actual shift solving the mass equation exists exactly for feasible mass. -/
theorem waterFill_exists_iff {N : Type} [Fintype N] [Nonempty N]
    (ρ : N → ℝ) (M b : ℝ) :
    (∃ ν, IsWaterFillingRoot ρ M b ν) ↔ (Fintype.card N : ℝ) * b ≤ M := by
  constructor
  · rintro ⟨ν, rfl⟩
    simpa using Finset.sum_le_sum (s := Finset.univ) fun i _ => waterFill_preserves_floor ρ ν b i
  intro h
  obtain ⟨i, _, lo⟩ := Finset.exists_min_image Finset.univ ρ Finset.univ_nonempty
  obtain ⟨j, _, hi⟩ := Finset.exists_max_image Finset.univ ρ Finset.univ_nonempty
  let a := M / (Fintype.card N : ℝ)
  have hn : 0 < (Fintype.card N : ℝ) := Nat.cast_pos.mpr Fintype.card_pos
  have hba : b ≤ a := (le_div_iff₀ hn).mpr (by rwa [mul_comm])
  let S := fun ν => ∑ k, waterFill ρ ν b k
  have hc : Continuous S :=
    continuous_finsetSum _ fun k _ => (continuous_const.sub continuous_id).max continuous_const
  have left : M ≤ S (ρ i - a) := by
    calc
      M = ∑ _k : N, a := by simp [a, mul_div_cancel₀ _ hn.ne']
      _ ≤ _ := Finset.sum_le_sum fun k hk =>
        le_max_of_le_left (by linarith [lo k hk])
  have right : S (ρ j - b) ≤ M := by
    calc
      _ ≤ ∑ _k : N, b := Finset.sum_le_sum fun k hk =>
        max_le (by linarith [hi k hk]) le_rfl
      _ ≤ M := by simpa using h
  obtain ⟨ν, _, he⟩ := intermediate_value_Icc'
    (sub_le_sub (lo j (Finset.mem_univ _)) hba) hc.continuousOn ⟨right, left⟩
  exact ⟨ν, he⟩

/-- Any root yields the unique closest admissible vector, even when the
shift is not unique at saturation. -/
theorem waterFill_projection {N : Type} [Fintype N] {ρ : N → ℝ} {M b ν : ℝ}
    (h : IsWaterFillingRoot ρ M b ν) (y : N → ℝ) (hy : ∀ i, b ≤ y i)
    (hm : ∑ i, y i = M) (hne : y ≠ waterFill ρ ν b) :
    ∑ i, (waterFill ρ ν b i - ρ i)^2 < ∑ i, (y i - ρ i)^2 := by
  let p := waterFill ρ ν b
  have hp : ∑ i, p i = M := h
  have normal (i : N) : 0 ≤ (p i - ρ i + ν) * (y i - p i) := by
    unfold p waterFill
    rcases le_total (ρ i - ν) b with hi|hi
    · rw [max_eq_right hi]
      exact mul_nonneg (by linarith) (sub_nonneg.mpr (hy i))
    · rw [max_eq_left hi]
      exact le_of_eq (by ring)
  have sep : 0 < ∑ i, (y i - p i)^2 := by
    obtain ⟨i, hi⟩ := Function.ne_iff.mp hne
    exact Finset.sum_pos' (fun k _ => sq_nonneg _)
      ⟨i, Finset.mem_univ _, sq_pos_of_ne_zero (sub_ne_zero.mpr hi)⟩
  have bound : (∑ i, (y i - p i)^2) ≤
      ∑ i, ((y i - ρ i)^2 - (p i - ρ i)^2 + 2*ν*(y i - p i)) :=
    Finset.sum_le_sum fun i _ => by nlinarith [normal i]
  rw [Finset.sum_add_distrib, Finset.sum_sub_distrib, ← Finset.mul_sum,
    Finset.sum_sub_distrib, hm, hp, sub_self, mul_zero, add_zero] at bound
  exact sub_pos.mp (sep.trans_le bound)

theorem feasibility {N : Type} [Fintype N] [Nonempty N] (M floor : ℝ)
    (h_feas : M ≥ (Fintype.card N : ℝ) * floor) :
    ∃ ρ_new : N → ℝ, (∀ i, ρ_new i ≥ floor) ∧ (∑ i, ρ_new i = M) := by
  obtain ⟨ν, h⟩ := (waterFill_exists_iff (fun _ : N => floor) M floor).mpr h_feas
  exact ⟨_, waterFill_preserves_floor _ ν floor, h⟩

end D0.Probability
