import D0PhiSingle

/-! Only one pulse tests transport of the response through the fresh
assignment. On inactive slots nothing is requested. No value, diagonality
or phase on successful slots is imposed. An old unitary or permutation
before the fresh fork has already been applied to the vector y. -/
namespace D0.PhiTest
open D0.GRFinish D0.Physical D0.Resolution Filter Topology
noncomputable section
open scoped Classical

variable {I : Type} [Fintype I] {n : ℕ}

def energy (y : I → ℝ) := ∑ i, y i ^ 2

def activeLift (η : ℝ) (y : I → ℝ) (w : Word n) (i : I) :=
  Real.sqrt (η * weight w) * y i

def lostOnFailure (f : ℕ → Prop) (r : Word n → I → ℝ) :=
  ∀ w, ¬f (walk n w) → ∀ i, r w i = 0

def defect (η : ℝ) (y : I → ℝ) (r : Word n → I → ℝ) :=
  ∑ w, energy (fun i => r w i - activeLift η y w i)

def projected (η : ℝ) (y : I → ℝ) (f : ℕ → Prop) (w : Word n) (i : I) :=
  if f (walk n w) then activeLift η y w i else 0

theorem lift_energy {η : ℝ} (nonneg : 0 ≤ η) (y : I → ℝ) (w : Word n) :
    energy (fun i => 0 - activeLift η y w i) = weight w * (η * energy y) := by
  have pos := positive_weight w
  simp only [energy,activeLift,zero_sub,neg_sq,mul_pow,Real.sq_sqrt (mul_nonneg nonneg pos.le),
    ← Finset.mul_sum]
  ring

theorem missed_energy {η : ℝ} (nonneg : 0 ≤ η) (y : I → ℝ) (f : ℕ → Prop)
    (r : Word n → I → ℝ) (correct : lostOnFailure f r) :
    (1-yes n f) * (η * energy y) ≤ defect η y r := by
  rw [yes,actual_average,← unit_mass n,← Finset.sum_sub_distrib,Finset.sum_mul]
  apply Finset.sum_le_sum
  intro w _
  by_cases h : f (walk n w)
  · simp only [tell,if_pos h,mul_one,sub_self,zero_mul,energy]
    exact Finset.sum_nonneg fun i _ => sq_nonneg _
  · simp only [tell,if_neg h,mul_zero,sub_zero,correct w h]
    exact (lift_energy nonneg y w).symm.le

theorem exact_projected {η : ℝ} (nonneg : 0 ≤ η) (y : I → ℝ) (n : ℕ) (f : ℕ → Prop) :
    lostOnFailure f (projected η y f (n := n)) ∧
    defect η y (projected η y f (n := n)) = (1-yes n f) * (η * energy y) := by
  refine ⟨fun w h i => by simp [projected,h],?_⟩
  rw [yes,actual_average,← unit_mass n,← Finset.sum_sub_distrib,Finset.sum_mul]
  apply Finset.sum_congr rfl
  intro w _
  by_cases h : f (walk n w)
  · simp [tell,projected,h,energy]
  · simp only [tell,projected,if_neg h,mul_zero,sub_zero]
    exact lift_energy nonneg y w

/-- The minimum is over possible outputs on a specified active copy,
not over physical mechanisms or actions. -/
theorem pulse_iff {η : ℝ} (positive : 0 < η) (y : I → ℝ) (live : 0 < energy y)
    (n : ℕ) (f : ℕ → Prop) (ε : ℝ) :
    (∃ r : Word n → I → ℝ, lostOnFailure f r ∧ defect η y r ≤ ε * (η * energy y))
      ↔ 1-yes n f ≤ ε := by
  constructor
  · rintro ⟨r,h,b⟩
    exact (mul_le_mul_iff_left₀ (mul_pos positive live)).mp
      ((missed_energy positive.le y f r h).trans b)
  · intro low
    have e := exact_projected positive.le y n f
    exact ⟨_,e.1,e.2.le.trans (mul_le_mul_of_nonneg_right low (mul_pos positive live).le)⟩

/-- A nonzero old pulse. The same physical vector must be tested before
and after refinement. These are data on actual entries, not an instruction
to take the minimizer of pulse_iff. -/
structure Pulse (n : ℕ) (f : ℕ → Prop) where
  dim : ℕ
  η : ℝ
  old : Fin dim → ℝ
  current : Word n → Fin dim → ℝ
  active : 0 < η
  live : 0 < energy old
  fails : lostOnFailure f current

def signalRatio {f : ℕ → Prop} (u : Pulse n f) :=
  defect u.η u.old u.current / (u.η * energy u.old)

theorem refuse_le {f : ℕ → Prop} (u : Pulse n f) : 1 - yes n f ≤ signalRatio u := by
  rw [signalRatio,le_div_iff₀ (mul_pos u.active u.live)]
  exact missed_energy u.active.le u.old f u.current u.fails

theorem kept_pulse {f : ℕ → Prop} (u : Pulse n f)
    (eq : ∀ w i, u.current w i = activeLift u.η u.old w i) :
    ∀ w : Word n, f (walk n w) := by
  intro w
  by_contra bad
  have e : energy u.old = 0 := by
    refine Finset.sum_eq_zero fun i _ => ?_
    have h := eq w i
    rw [u.fails w bad i,activeLift] at h
    have pos := Real.sqrt_pos.mpr (mul_pos u.active (positive_weight w))
    rw [(mul_eq_zero.mp h.symm).resolve_left pos.ne',zero_pow (by decide : 2 ≠ 0)]
  exact u.live.ne' e

variable {F : Family} {V A : ℝ} {J : ℕ} {l : Log}
  {a : Sequence F (fun _ => 0) V} (s : Assay a A J l)

abbrev Pulses (t : F.Tape) :=
  ∀ k, Pulse (2*pairs l (J+k)) (result s t k)

theorem one_pulse (t : F.Tape) (u : Pulses s t)
    (eq : ∀ k w i, (u k).current w i = activeLift (u k).η (u k).old w i) :
    (compared s).issued t :=
  (compared_issued s t).mpr ((reads_every s t).mpr fun k => kept_pulse (u k) (eq k))

theorem relative_limit (t : F.Tape) (u : Pulses s t)
    (tiny : Tendsto (fun k => signalRatio (u k)) atTop (𝓝 0)) :
    Tendsto (refused s t) atTop (𝓝 0) :=
  squeeze_zero (fun k => (refusal_unit s t k).1) (fun k => refuse_le (u k)) tiny

end
end D0.PhiTest
