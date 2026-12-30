import Angle
import Local

/-! The closure of an orbit of one golden splitter and one local
quarter-turn fills the complex sphere on a pair. This is purely geometric. -/
set_option autoImplicit false
noncomputable section
open Real Set
namespace D0Audit.Splitter

def mix (t p : ℝ) (v : ℂ × ℂ) : ℂ × ℂ :=
  (t * v.1 - p * v.2, p * v.1 + t * v.2)
def J₂ (v : ℂ × ℂ) : ℂ × ℂ := (v.1, Complex.I * v.2)
def rot (r : ℝ) := mix (cos r) (sin r)

namespace Rotor
variable {K : Set (ℂ × ℂ)} {t p : ℝ}

theorem rot_add (r s : ℝ) (v : ℂ × ℂ) : rot (r+s) v = rot r (rot s v) := by
  simp only [rot, mix, cos_add, sin_add]
  push_cast
  apply Prod.ext <;> dsimp <;> ring

@[simp] theorem rot_zero (v : ℂ × ℂ) : rot 0 v = v := by simp [rot, mix]

theorem undo (r : ℝ) (v : ℂ × ℂ) :
    J₂ (J₂ (rot r (J₂ (J₂ v)))) = rot (-r) v := by
  simp only [rot, mix, J₂, cos_neg, sin_neg, Complex.ofReal_neg]
  apply Prod.ext <;> dsimp <;> ring_nf <;> simp [Complex.I_sq]

def angles (K : Set (ℂ × ℂ)) : AddSubgroup ℝ where
  carrier := {r | ∀ v, rot r v ∈ K ↔ v ∈ K}
  zero_mem' := fun v => by simp
  add_mem' := by
    intro r s hr hs v
    rw [rot_add, hr, hs]
  neg_mem' := by
    intro r hr v
    have back : rot r (rot (-r) v) = v := by rw [← rot_add, add_neg_cancel, rot_zero]
    exact ((hr (rot (-r) v)).symm.trans (by rw [back]))

structure Stable (K : Set (ℂ × ℂ)) (t p : ℝ) : Prop where
  closed : IsClosed K
  step : MapsTo (mix t p) K K
  phase : MapsTo J₂ K K

theorem dense_turns {θ : ℝ} (closed : IsClosed K)
    (dense : Dense (AddSubgroup.closure {θ, 2*π} : Set ℝ))
    (turn : MapsTo (rot θ) K K) (reverse : MapsTo (rot (-θ)) K K)
    (r : ℝ) (v : ℂ × ℂ) : rot r v ∈ K ↔ v ∈ K := by
  have gen : AddSubgroup.closure {θ, 2*π} ≤ angles K := by
    apply (AddSubgroup.closure_le _).mpr
    refine pair_subset_iff.mpr ⟨?_, ?_⟩
    · intro x
      refine ⟨fun hx => ?_, fun hx => turn hx⟩
      have back := reverse hx
      rw [← rot_add, neg_add_cancel, rot_zero] at back
      exact back
    · intro x
      simp [rot, mix]
  have go (a : ℝ) (u : ℂ × ℂ) (hu : u ∈ K) : rot a u ∈ K := by
    have cont : Continuous (fun y => rot y u) := by unfold rot mix; fun_prop
    have contains : (AddSubgroup.closure {θ, 2*π} : Set ℝ) ⊆
        (fun y => rot y u) ⁻¹' K := fun _ hy => (gen hy u).mpr hu
    exact (closed.preimage cont).closure_subset_iff.mpr contains (dense a)
  refine ⟨fun hv => ?_, go r v⟩
  have back := go (-r) _ hv
  rw [← rot_add, neg_add_cancel, rot_zero] at back
  exact back

theorem Stable.rotate (h : Stable K t p) (ht : 0 < t) (hp : 0 < p)
    (root : p+p^2 = 1) (sqT : t^2=p) (r : ℝ) (v : ℂ × ℂ) :
    rot r v ∈ K ↔ v ∈ K := by
  obtain ⟨θ, co, si, dense⟩ := golden_dense ht hp root sqT
  have turn : MapsTo (rot θ) K K := by simpa only [rot, co, si] using h.step
  have reverse : MapsTo (rot (-θ)) K K := by
    intro x hx
    rw [← undo]
    exact h.phase (h.phase (turn (h.phase (h.phase hx))))
  exact dense_turns h.closed dense turn reverse r v

def e (x : ℝ) : ℂ := Complex.exp (x * Complex.I)
def diag (x : ℝ) (v : ℂ × ℂ) : ℂ × ℂ := (e x * v.1, e (-x) * v.2)

theorem e_add (a b : ℝ) : e (a+b) = e a * e b := by
  simp [e, add_mul, Complex.exp_add]

/-- Conjugate a real rotation by a change of basis involving J₂.
Using a symbolic half-angle avoids any numerical square-root rule. -/
theorem diag_words (r : ℝ) (v : ℂ × ℂ) :
    rot (-(π/4)) (J₂ (rot r (J₂ (J₂ (J₂ (rot (π/4) v)))))) = diag r v := by
  have half : ((cos (π/4) : ℝ) : ℂ)^2 = 1/2 := by
    have h : cos (π/4)^2 = 1/2 := by
      rw [cos_pi_div_four]
      nlinarith [sq_sqrt (by norm_num : (0:ℝ) ≤ 2)]
    rw [← Complex.ofReal_pow, h]
    norm_num
  have eq : sin (π/4) = cos (π/4) := by rw [sin_pi_div_four, cos_pi_div_four]
  simp only [diag, e, Complex.exp_mul_I, ← Complex.ofReal_cos, ← Complex.ofReal_sin,
    rot, mix, J₂, cos_neg, sin_neg, eq, Complex.ofReal_neg]
  generalize ((cos (π/4) : ℝ) : ℂ) = z at half ⊢
  apply Prod.ext <;> dsimp <;> ring_nf <;> simp [half] <;> ring

theorem Stable.phasePair (h : Stable K t p) (ht : 0 < t) (hp : 0 < p)
    (root : p+p^2=1) (sqT : t^2=p) (r : ℝ) (v : ℂ × ℂ) :
    diag r v ∈ K ↔ v ∈ K := by
  have forward (s : ℝ) (u : ℂ × ℂ) (hu : u ∈ K) : diag s u ∈ K := by
    rw [← diag_words, h.rotate ht hp root sqT]
    apply h.phase
    rw [h.rotate ht hp root sqT]
    exact h.phase (h.phase (h.phase ((h.rotate ht hp root sqT _ _).mpr hu)))
  have rev : diag (-r) (diag r v) = v := by
    simp [diag, ← mul_assoc, ← e_add]
    simp [e]
  exact ⟨fun hv => rev ▸ forward (-r) _ hv, forward r v⟩

/-- The zero coordinate is allowed. No division by either amplitude. -/
theorem polar (x : ℂ) : e x.arg * (‖x‖ : ℂ) = x :=
  (mul_comm _ _).trans (Complex.norm_mul_exp_arg_mul_I x)

theorem align (x y : ℂ) :
    ∃ a c : ℝ, diag a (x,y) = (e c * (‖x‖ : ℂ), e c * (‖y‖ : ℂ)) := by
  let a := (y.arg - x.arg) / 2
  let c := (x.arg + y.arg) / 2
  refine ⟨a, c, Prod.ext ?_ ?_⟩
  · change e a * x = e c * (‖x‖ : ℂ)
    rw [show c = a + x.arg by dsimp [a,c]; ring, e_add, mul_assoc, polar]
  · change e (-a) * y = e c * (‖y‖ : ℂ)
    rw [show c = -a + y.arg by dsimp [a,c]; ring, e_add, mul_assoc, polar]

theorem collect (x y : ℂ) (c : ℝ) :
    ∃ r : ℝ, rot r (e c * (‖x‖ : ℂ), e c * (‖y‖ : ℂ)) =
      (e c * posAmp (sq x + sq y), 0) := by
  let z : ℂ := ⟨‖x‖, ‖y‖⟩
  have radius : posAmp (sq x + sq y) = (‖z‖ : ℂ) := by
    have e : sq x + sq y = ‖z‖^2 := by
      simp [sq, Complex.sq_norm z, Complex.normSq_apply z, z, pow_two]
    rw [e, posAmp, sqrt_sq (norm_nonneg _)]
  have hx : (‖x‖ : ℂ) = (‖z‖ : ℂ) * (cos z.arg : ℂ) := by
    rw [← Complex.ofReal_mul, Complex.norm_mul_cos_arg]
  have hy : (‖y‖ : ℂ) = (‖z‖ : ℂ) * (sin z.arg : ℂ) := by
    rw [← Complex.ofReal_mul, Complex.norm_mul_sin_arg]
  have trig : (cos z.arg : ℂ)^2 + (sin z.arg : ℂ)^2 = 1 := by
    rw [← Complex.ofReal_pow, ← Complex.ofReal_pow, ← Complex.ofReal_add,
      cos_sq_add_sin_sq, Complex.ofReal_one]
  refine ⟨-z.arg, ?_⟩
  rw [radius, hx, hy]
  simp only [rot, mix, cos_neg, sin_neg, Complex.ofReal_neg]
  apply Prod.ext <;> dsimp
  · linear_combination e c * (‖z‖ : ℂ) * trig
  · ring

theorem reduce_of_turns
    (phasePair : ∀ r v, diag r v ∈ K ↔ v ∈ K)
    (rotate : ∀ r v, rot r v ∈ K ↔ v ∈ K) (x y : ℂ) :
    (x,y) ∈ K ↔ (posAmp (sq x + sq y), 0) ∈ K := by
  obtain ⟨a,c,ha⟩ := align x y
  obtain ⟨r,hr⟩ := collect x y c
  rw [← phasePair a (x,y), ha, ← rotate r, hr,
    ← phasePair (-c) (_, (0:ℂ))]
  simp [diag, ← mul_assoc, ← e_add]
  simp [e]

theorem Stable.reduce (h : Stable K t p) (ht : 0 < t) (hp : 0 < p)
    (root : p+p^2=1) (sqT : t^2=p) (x y : ℂ) :
    (x,y) ∈ K ↔ (posAmp (sq x + sq y), 0) ∈ K := by
  exact reduce_of_turns (h.phasePair ht hp root sqT) (h.rotate ht hp root sqT) x y

theorem Stable.sphere (h : Stable K t p) (ht : 0 < t) (hp : 0 < p)
    (root : p+p^2=1) (sqT : t^2=p) (x y u v : ℂ)
    (eq : sq x + sq y = sq u + sq v) : (x,y) ∈ K ↔ (u,v) ∈ K := by
  rw [h.reduce ht hp root sqT x y, eq, ← h.reduce ht hp root sqT u v]

end Rotor
end D0Audit.Splitter
