import D0TwoSided
import Mathlib.LinearAlgebra.Matrix.Notation
import Mathlib.LinearAlgebra.Matrix.Trace
import Mathlib.Tactic.FinCases

/-!
Frame test for the inactive scalar sector of the expanding solution.
The geometric estimate for a converging tape is explicit. Once it holds,
no choice of regular local Lorentz frame recovers this solution at 82 M.
-/
namespace D0.FrameTest
open D0.GRFinish D0.Resolution Matrix Filter Topology
noncomputable section

abbrev Mat := Matrix (Fin 4) (Fin 4) ℝ
def boost : Mat := !![0,1,0,0; 1,0,0,0; 0,0,0,0; 0,0,0,0]
def rotation : Mat := !![0,0,0,0; 0,0,0,0; 0,0,0,-1; 0,0,1,0]
def pair : Mat := diagonal ![1,1,0,0]
def η : Mat := diagonal ![1,-1,-1,-1]

theorem boost_pair : boost^2 = pair := by
  ext i j
  fin_cases i <;> fin_cases j <;>
    norm_num [boost,pair,pow_two,Matrix.mul_apply,Fin.sum_univ_succ,diagonal_apply]

theorem complementary : boost^2 - rotation^2 = (1 : Mat) := by
  rw [boost_pair]
  ext i j
  fin_cases i <;> fin_cases j <;>
    norm_num [pair,rotation,pow_two,Matrix.mul_apply,Fin.sum_univ_succ,
      diagonal_apply,Matrix.one_apply]

theorem invariant (f : Mat →ₗ[ℝ] ℝ) (L U : Mat) (inv : U * L = 1) :
    f (U * boost^2 * L) - f (U * rotation^2 * L) = f 1 := by
  rw [← map_sub,← sub_mul,← mul_sub,complementary,mul_one,inv]

/-- Any local Lorentz matrix at the point. No constant-frame assumption. -/
def rev (L : Mat) := η * Lᵀ * η
def lorentz (L : Mat) := rev L * L = 1 ∧ L * rev L = 1
def block (L : Mat) := rev L * pair * L

theorem time_length (L : Mat) (h : lorentz L) :
    L 0 0 ^ 2 - L 1 0 ^ 2 - L 2 0 ^ 2 - L 3 0 ^ 2 = 1 := by
  have e := congrArg (fun m : Mat => m 0 0) h.1
  norm_num [rev,η,Matrix.mul_apply,Fin.sum_univ_succ,diagonal_apply] at e
  change L 0 0 * L 0 0 + (-(L 1 0 * L 1 0) + (-(L 2 0 * L 2 0) + -(L 3 0 * L 3 0))) = 1 at e
  linarith

theorem block_trace (L : Mat) (h : lorentz L) :
    (block L).trace = 2 := by
  rw [block,trace_mul_cycle,h.2,one_mul,pair,trace_diagonal,Fin.sum_univ_succ]
  norm_num [Fin.sum_univ_succ]

theorem time_block (L : Mat) :
    block L 0 0 = L 0 0 ^ 2 - L 1 0 ^ 2 := by
  norm_num [block,rev,pair,η,Matrix.mul_apply,Fin.sum_univ_succ,diagonal_apply]
  ring

/-- At t=1 the three electric components give this contraction.
The factor 1/9 is -a²a''/2 at a(t)=t^(1/3). -/
def temporal (D : Mat) :=
  (D 0 0 + D 1 1 + (D 0 0 + D 2 2) + (D 0 0 + D 3 3))/9

theorem temporal_formula (L : Mat) (h : lorentz L) :
    temporal (block L) = (2/9) * (1 + L 0 0 ^ 2 - L 1 0 ^ 2) := by
  have t := block_trace L h
  simp only [Matrix.trace,Matrix.diag_apply,Fin.sum_univ_succ,Finset.univ_eq_empty,
    Finset.sum_empty,add_zero] at t
  change block L 0 0 + (block L 1 1 + (block L 2 2 + block L 3 3)) = 2 at t
  unfold temporal
  have u := time_block L
  linarith

theorem lower (L : Mat) (h : lorentz L) :
    4/9 ≤ |temporal (block L)| := by
  apply le_trans _ (le_abs_self _)
  rw [temporal_formula L h]
  nlinarith [time_length L h,sq_nonneg (L 2 0),sq_nonneg (L 3 0)]

theorem rate (F : Family) (t : F.Tape) {q : ℕ → ℕ} {p m M d e : ℕ → ℝ}
    (pm : ∀ k, 0 < M k) (tests : F.tests t Reading.bound)
    (contact : two_sided F t q 18 p m)
    (accuracy : ∀ᶠ k in atTop, width (q k) / M k * |d k - M k * (p k + m k)| ≤ e k)
    (err : Tendsto e atTop (𝓝 0)) (L : Mat) (h : lorentz L)
    (diag : Tendsto d atTop (𝓝 (temporal (block L))))
    (B : ℝ) (big : 81 < B) : ∀ᶠ k in atTop, width (q k) / M k < B := by
  have pos : 0 < B := by linarith
  apply necessary_rate F t (by norm_num : (0:ℝ) < 18) pm tests contact accuracy err diag B pos
  nlinarith [mul_le_mul_of_nonneg_left (lower L h) pos.le]

/-- This quantifier allows a different limiting frame on each attempted
lift. The hypothesis must be established for every such lift. -/
theorem no_frame (F : Family) (x : F.Field) (solution : F.solves x)
    {q : ℕ → ℕ} {M : ℕ → ℝ} (pm : ∀ k, 0 < M k)
    (high : ∃ B : ℝ, 81 < B ∧ ∀ K : ℕ, ∃ k ≥ K, B ≤ width (q k) / M k)
    (all : ∀ t, F.liftCandidate t → F.tends t x →
      ∃ (L : Mat) (p m d e : ℕ → ℝ), lorentz L ∧ two_sided F t q 18 p m ∧
        (∀ᶠ k in atTop, width (q k) / M k * |d k - M k * (p k + m k)| ≤ e k) ∧
        Tendsto e atTop (𝓝 0) ∧ Tendsto d atTop (𝓝 (temporal (block L)))) :
    ¬ F.Limits := by
  intro l
  obtain ⟨t,c,tx,tests⟩ := l.backward x solution
  obtain ⟨L,p,m,d,e,h,contact,step,err,diag⟩ := all t c tx
  obtain ⟨B,big,frequent⟩ := high
  obtain ⟨K,hK⟩ := eventually_atTop.mp (rate F t pm tests contact step err L h diag B big)
  obtain ⟨k,ge,up⟩ := frequent K
  exact not_lt_of_ge up (hK k ge)

end
end D0.FrameTest
