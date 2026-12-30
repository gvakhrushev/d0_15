import Steering
import Mathlib.Topology.Algebra.Group.SubmonoidClosure
import Mathlib.Topology.Instances.AddCircle.Real
import Mathlib.Analysis.SpecialFunctions.Trigonometric.Angle

/-! A second realization of pair steering. Only doubled real turns and
their conjugates are required as operations supported on a single pair.
A single-address quarter-turn is not assumed. -/
set_option autoImplicit false
noncomputable section
open Real Set
namespace D0Audit.Splitter

def twice (t p : ℝ) (v : ℂ × ℂ) := mix t p (mix t p v)

def crossTurn (g : ℂ × ℂ → ℂ × ℂ) (v : ℂ × ℂ) := J₂ (g (J₂ (J₂ (J₂ v))))

theorem J_four (v : ℂ × ℂ) : J₂ (J₂ (J₂ (J₂ v))) = v := by
  simp [J₂, ← mul_assoc, Complex.I_mul_I]

namespace Rotor
variable {K : Set (ℂ × ℂ)} {θ t p : ℝ}

theorem twice_rot (co : cos θ = t) (si : sin θ = p) :
    twice t p = rot (2*θ) ∧ twice t (-p) = rot (-(2*θ)) := by
  constructor <;> funext v
  · rw [two_mul,rot_add]
    simp only [twice,rot,co,si]
  rw [two_mul,neg_add,rot_add]
  simp only [twice,rot,cos_neg,sin_neg,co,si]

theorem double_dense (dense : Dense (AddSubgroup.closure {θ, 2*π} : Set ℝ)) :
    Dense (AddSubgroup.closure {2*θ, 2*π} : Set ℝ) := by
  have h := dense_addSubgroupClosure_pair_iff.mp dense
  apply dense_addSubgroupClosure_pair_iff.mpr
  rw [mul_div_assoc]
  simpa using h.natCast_mul (by decide : (2:ℕ) ≠ 0)

/-- Natural repetitions suffice even for a negative turn. In the
compact group of angles, natural and integer multiples have the same
closure. No command for reversing either the clock or the operation. -/
theorem backwards (closed : IsClosed K) (fwd : MapsTo (rot θ) K K) :
    MapsTo (rot (-θ)) K K := by
  intro z hz
  let go (a : Real.Angle) := mix a.cos a.sin z
  have cont : Continuous go := by
    have hc := Real.Angle.continuous_cos
    have hs := Real.Angle.continuous_sin
    unfold go mix
    fun_prop
  letI : Fact (0 < 2 * π) := ⟨by positivity⟩
  letI : CompactSpace Real.Angle := inferInstanceAs (CompactSpace (AddCircle (2 * π)))
  have incl : range (fun n : ℕ => n • (θ : Real.Angle)) ⊆ go ⁻¹' K := by
    rintro _ ⟨n,rfl⟩
    change go (n • (θ : Real.Angle)) ∈ K
    rw [← Real.Angle.coe_nsmul]
    change rot (n • θ) z ∈ K
    induction n with
    | zero => simpa using hz
    | succ n ih =>
      rw [add_smul,one_smul,add_comm,rot_add]
      exact fwd ih
  have l := (closed.preimage cont).closure_subset_iff.mpr incl
  rw [← closure_range_zsmul_eq_nsmul] at l
  have neg : ((-θ : ℝ) : Real.Angle) ∈ range (fun n : ℤ => n • (θ : Real.Angle)) :=
    ⟨-1, by simp⟩
  exact l (subset_closure neg)

theorem directed_both (closed : IsClosed K) (d : Bool)
    (one : MapsTo (rot (if d then -θ else θ)) K K) :
    MapsTo (rot θ) K K ∧ MapsTo (rot (-θ)) K K := by
  cases d
  · exact ⟨one,backwards closed one⟩
  change MapsTo (rot (-θ)) K K at one
  exact ⟨by simpa using backwards closed one,one⟩

theorem double_sphere (closed : IsClosed K) (ht : 0 < t) (hp : 0 < p)
    (root : p+p^2 = 1) (sqT : t^2 = p)
    (d : Bool) (one : MapsTo (twice t (if d then -p else p)) K K)
    (iMinus : MapsTo (crossTurn (twice t (-p))) K K)
    (x y u v : ℂ) (eq : sq x + sq y = sq u + sq v) :
    (x,y) ∈ K ↔ (u,v) ∈ K := by
  obtain ⟨θ, co, si, dense⟩ := golden_dense ht hp root sqT
  obtain ⟨fp,fm⟩ := twice_rot co si
  have oneRot : MapsTo (rot (if d then -(2*θ) else 2*θ)) K K := by
    cases d
    · rw [if_neg (by decide : false ≠ true), ← fp]; exact one
    rw [if_pos rfl,← fm]; exact one
  obtain ⟨plus,minus⟩ := directed_both closed d oneRot
  rw [fm] at iMinus
  have d := double_dense dense
  have turn := dense_turns closed d plus minus
  let L := J₂ ⁻¹' K
  have lift {g} (e : MapsTo (crossTurn g) K K) : MapsTo g L L := by
    intro w hw
    change J₂ w ∈ K at hw
    have m := e hw
    rw [crossTurn,J_four] at m
    exact m
  have cont : Continuous J₂ := by unfold J₂; fun_prop
  have rev := lift iMinus
  have fwd : MapsTo (rot (2*θ)) L L := by simpa using backwards (closed.preimage cont) rev
  have other := dense_turns (closed.preimage cont) d fwd rev
  have twist (a : ℝ) (w : ℂ × ℂ) : crossTurn (rot a) w ∈ K ↔ w ∈ K := by
    have he := other a (J₂ (J₂ (J₂ w)))
    simp only [mem_preimage,J_four] at he
    exact he
  have phases (a : ℝ) (w : ℂ × ℂ) : diag a w ∈ K ↔ w ∈ K := by
    rw [← diag_words,turn]
    exact (twist a _).trans (turn _ _)
  rw [reduce_of_turns phases turn x y, eq, ← reduce_of_turns phases turn u v]

end Rotor
end D0Audit.Splitter
