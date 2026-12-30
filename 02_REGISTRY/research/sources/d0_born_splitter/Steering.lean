import Orbit
/-! Assemble the pair result on the same finite apparatus, with no
extension in width. The closure is only a device for selecting a finite word. -/
set_option autoImplicit false
noncomputable section
namespace D0Audit.Splitter.Device
open Finset
variable {I H : Type} [Fintype I] [DecidableEq I] {D : Device I H}
    {t p : ℝ} {a b : I} {h : H} {A : Finset I}

theorem Golden.gather (G : D.Golden t p) (ha : a ∈ A) (z : I → ℂ)
    (s : Finset I) (sub : s ⊆ A) (notin : a ∉ s) :
    ∃ u : I → ℂ,
      (z ∈ closure (D.delivered h A) ↔ u ∈ closure (D.delivered h A)) ∧
      sq (u a) = sq (z a) + energy s z ∧
      (∀ i ∈ s, u i = 0) ∧ (∀ i ∉ s, i ≠ a → u i = z i) := by
  induction s using Finset.induction_on with
  | empty => exact ⟨z, Iff.rfl, by simp [energy], by simp, fun _ _ _ => rfl⟩
  | @insert j s hj ih =>
    have sub' : s ⊆ A := (subset_insert _ _).trans sub
    have ne : a ≠ j := fun eq => notin (by simp [eq])
    obtain ⟨u, hu, size, dark, away⟩ := ih sub' (fun h => notin (mem_insert_of_mem h))
    have ju := away j hj ne.symm
    let r := sq (u a) + sq (u j)
    have rad : sq (posAmp r) = r := sq_posAmp (add_nonneg (sq_nonnegative _) (sq_nonnegative _))
    have hmove := G.replace (h := h) ha (sub (mem_insert_self j s)) ne u (posAmp r) 0
      (by rw [rad, sq_zero, add_zero])
    refine ⟨_, hu.trans hmove, ?_, ?_, ?_⟩
    · simp [put, rad]
      dsimp only [r]
      rw [size, ju, energy, energy, sum_insert hj]
      ring
    · intro i hi
      have ia : i ≠ a := fun eq => notin (eq ▸ hi)
      rcases mem_insert.mp hi with eq | inside
      · subst i; simp [put, ia]
      · have ij : i ≠ j := fun eq => hj (eq ▸ inside)
        simp [put, ia, ij, dark i inside]
    · intro i hi ia
      simp only [mem_insert, not_or] at hi
      simp [put, ia, hi.1, away i hi.2 ia]

theorem Golden.transfer (G : D.Golden t p) (size : 2 ≤ A.card) (z v : I → ℂ)
    (equal : energy A z = energy A v) (away : ∀ i ∉ A, z i = v i) :
    z ∈ closure (D.delivered h A) ↔ v ∈ closure (D.delivered h A) := by
  obtain ⟨i, hi, j, hj, ne⟩ := one_lt_card.mp size
  let s := A.erase i
  have sub : s ⊆ A := erase_subset _ _
  have out : i ∉ s := notMem_erase _ _
  obtain ⟨u, hu, su, du, au⟩ := G.gather (h := h) hi z s sub out
  obtain ⟨w, hw, sw, dw, aw⟩ := G.gather (h := h) hi v s sub out
  have e (l : I → ℂ) : sq (l i) + energy s l = energy A l := by
    exact add_sum_erase _ (fun k => sq (l k)) hi
  rw [e, equal] at su
  rw [e] at sw
  have nj : j ∈ s := mem_erase.mpr ⟨ne.symm, hj⟩
  have move := G.replace (h := h) hi hj ne u (w i) (w j) (by rw [su, sw, du _ nj, dw _ nj])
  have same : put i j u (w i,w j) = w := by
    funext k
    by_cases ki : k = i
    · simp [put, ki]
    by_cases kj : k = j
    · simp [put, kj, ne.symm]
    by_cases inside : k ∈ A
    · have ks : k ∈ s := mem_erase.mpr ⟨ki,inside⟩
      simp [put, ki, kj, du _ ks, dw _ ks]
    · have ks : k ∉ s := fun h => inside (sub h)
      simp [put, ki, kj, au k ks ki, aw k ks ki, away k inside]
  rw [same] at move
  exact hu.trans (move.trans hw.symm)

omit [Fintype I] [DecidableEq I] in
theorem energy_nonneg (A : Finset I) (v : I → ℂ) : 0 ≤ energy A v :=
  sum_nonneg (fun _ _ => sq_nonnegative _)

omit [Fintype I] [DecidableEq I] in
theorem radius (i : I) (hi : i ∈ A) (v : I → ℂ) :
    ‖v i‖ ≤ Real.sqrt (energy A v) :=
  (Real.le_sqrt (norm_nonneg _) (energy_nonneg _ _)).mpr
    (single_le_sum (f := fun j => sq (v j)) (fun _ _ => sq_nonnegative _) hi)

omit [Fintype I] in
/-- Scale a target geometrically to match the power actually on the
addressed block. The zero target needs no movement at all. -/
theorem scale_target (A : Finset I) (z v : I → ℂ) :
    ∃ y : I → ℂ, energy A z = energy A y ∧ (∀ i ∉ A, z i = y i) ∧
      ∀ i ∈ A, dist (y i) (v i) ≤ |Real.sqrt (energy A z) - Real.sqrt (energy A v)| := by
  by_cases no : energy A v = 0
  · refine ⟨z, rfl, fun _ _ => rfl, ?_⟩
    intro i hi
    have small := radius i hi v
    rw [no, Real.sqrt_zero] at small
    have eq : v i = 0 := norm_le_zero_iff.mp small
    rw [eq, dist_zero_right, no, Real.sqrt_zero, sub_zero, abs_of_nonneg (Real.sqrt_nonneg _)]
    exact radius i hi z
  have positive := lt_of_le_of_ne (energy_nonneg A v) (Ne.symm no)
  have rpos := Real.sqrt_pos.mpr positive
  let k := Real.sqrt (energy A z) / Real.sqrt (energy A v)
  have fit : k * Real.sqrt (energy A v) = Real.sqrt (energy A z) :=
    div_mul_cancel₀ _ rpos.ne'
  have fit2 := congrArg (fun a => a ^ 2) fit
  dsimp at fit2
  rw [mul_pow, Real.sq_sqrt positive.le, Real.sq_sqrt (energy_nonneg A z)] at fit2
  let y := fun i => if i ∈ A then (k : ℂ) * v i else z i
  refine ⟨y, ?_, fun i hi => by simp [y, hi], ?_⟩
  · rw [← fit2, energy, energy, mul_sum]
    apply sum_congr rfl
    intro i hi
    simp [y, hi, sq, mul_pow]
  · intro i hi
    rw [show y i = (k : ℂ)*v i by simp [y, hi], dist_eq_norm, ← sub_one_mul,
      norm_mul, ← Complex.ofReal_one, ← Complex.ofReal_sub, Complex.norm_real, Real.norm_eq_abs]
    calc
      _ ≤ |k-1| * Real.sqrt (energy A v) := mul_le_mul_of_nonneg_left
        (radius i hi v) (abs_nonneg _)
      _ = _ := by
        have aux : |(k-1) * Real.sqrt (energy A v)| = _ :=
          abs_mul (k-1) (Real.sqrt (energy A v))
        rw [abs_of_nonneg (Real.sqrt_nonneg _)] at aux
        rw [← aux, sub_mul, fit, one_mul]

/-- Recover the hypothesis of the fixed-apparatus proof solely from the
two exact commands, their availability and the spectator comparisons. -/
theorem Golden.localControl (G : D.Golden t p) : D.Local := by
  intro input A v ε size pos
  obtain ⟨y, matchEnergy, away, rad⟩ := scale_target A (D.amp input) v
  have reach := (G.transfer (h := input) size _ _ matchEnergy away).mp
    (subset_closure (D.initial input A))
  obtain ⟨_, ⟨w, rfl, outside⟩, near⟩ := Metric.mem_closure_iff.mp reach ε pos
  refine ⟨w, outside, ?_⟩
  intro j hj
  exact (dist_triangle _ (y j) _).trans (add_le_add
    ((dist_le_pi_dist (D.amp w) y j).trans (by rw [dist_comm]; exact near.le))
    (rad j hj))

end D0Audit.Splitter.Device
