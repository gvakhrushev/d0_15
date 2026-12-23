import NewLight

/-! A single null on a launch covering every old address enforces
both exchange of the birth weights and constancy of any persistent
record carried by these signed histories. -/
namespace D0.Independent.Paths.Release
open Finset
noncomputable section
variable {I X E : Type} [NormedAddCommGroup E] [NormedSpace ℝ E]
  (r : Release I X)

def arrival (e : I → X → E) (i : I) (x : X) :=
  r.entry i (r.swap i x) • e i (r.swap i x)

variable (e : I → X → E)

theorem unmarked (i : I) (unit : ∀ x, ‖e i x‖ = 1)
    (full : ∀ x, 0 < r.entry i x) :
    (r.t i).light (r.arrival e i) = 0 ↔
      r.entry i ∘ r.swap i = r.entry i ∧ ∃ u, ∀ x, e i x = u := by
  constructor
  · intro off
    let u := (r.t i).top (r.arrival e i)
    have p := r.listed i _ ((r.t i).zero_light _ (r.born i) off (one_smul ℝ u).symm)
    have size (x) : (r.entry i ∘ r.swap i) x = r.entry i x * ‖u‖ := by
      have b := congrArg norm (p x)
      simpa only [arrival,norm_smul,Real.norm_eq_abs,abs_of_pos (full _),
        unit,mul_one,Function.comp_apply,u] using b
    have a := (r.t i).energy size
    rw [r.full,(r.t i).weight (r.born i),one_pow,one_mul] at a
    have n : ‖u‖ = 1 := by nlinarith [norm_nonneg u]
    have same (x) : r.entry i (r.swap i x) = r.entry i x := by
      simpa only [n,mul_one,Function.comp_apply] using size x
    refine ⟨funext same,u,?_⟩
    intro y
    obtain ⟨x,rfl⟩ := (r.swap i).surjective y
    have eq : r.entry i (r.swap i x) • e i (r.swap i x) = r.entry i x • u := p x
    rw [same] at eq
    exact (smul_right_injective E (full x).ne') eq
  rintro ⟨ok,u,b⟩
  refine ((r.t i).unlit _ u (r.born i) ((r.t i).every _ fun x => ?_)).1
  change r.entry i (r.swap i x) • e i (r.swap i x) = _
  rw [b,show r.entry i (r.swap i x) = r.entry i x from congrFun ok x]

variable [Fintype I]

def active (m : I → ℝ) := ∑ i, m i * (r.t i).light (r.arrival e i)

theorem quiet [DecidableEq I] (m : I → ℝ) (pos : ∀ i, 0 < m i)
    (unit : ∀ i x, ‖e i x‖ = 1) (full : ∀ i x, 0 < r.entry i x) :
    r.active e m = 0 ↔ r.change = 0 ∧ ∀ i, ∃ u, ∀ x, e i x = u := by
  rw [← r.continues m pos,r.one m pos,active,
    sum_eq_zero_iff_of_nonneg (fun i _ => mul_nonneg (pos i).le ((r.t i).positive_light _))]
  constructor
  · intro h
    have b (i) := (r.unmarked e i (unit i) (full i)).mp
      ((mul_eq_zero.mp (h i (mem_univ _))).resolve_left (pos _).ne')
    exact ⟨fun i => (b i).1,fun i => (b i).2⟩
  rintro ⟨ok,b⟩ i _
  rw [(r.unmarked e i (unit i) (full i)).mpr ⟨ok i,b i⟩,mul_zero]

end
end D0.Independent.Paths.Release
