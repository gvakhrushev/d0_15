import D0PhiRate
import D0PhiCut
import D0Constant

/-! A signed count at a working permutation. The observable below has
no access to a continuum field or a numerical value of its residual. -/
namespace D0.PhiTest
open D0.GRFinish D0.Physical D0.Resolution D0GRExecution Filter Topology

noncomputable section

/-- Net increase of positive signatures outside B, from the two ends
of one labelled assignment. -/
def moved {n : ℕ} (B X : Finset (Fin n)) (π : Equiv.Perm (Fin n)) : ℝ :=
  ((X.image π \ B).card : ℝ) - (X \ B).card

def flux (r : Reading) (B : Zone r) (w : Plan r) : ℝ :=
  moved B r.left w.1 - moved B r.right w.2.1

theorem steady {n : ℕ} (B X : Finset (Fin n)) (π : Equiv.Perm (Fin n))
    (stable : B.image π = B) : moved B X π = 0 := by
  have eq := Finset.image_sdiff X B π.injective
  rw [stable] at eq
  rw [moved,← eq,Finset.card_image_of_injective _ π.injective,sub_self]

theorem holds_zero (r : Reading) (B : Zone r) (w : Plan r)
    (cert : holds r B w) : flux r B w = 0 := by
  rw [flux,steady _ _ _ cert.1,steady _ _ _ cert.2,sub_self]

theorem signed_split (r : Reading) (B : Zone r) (w : Plan r) (near : localized r B) :
    ((r.left.card : ℝ) - r.right.card) - flux r B w =
      ((r.left.image w.1 ∩ B).card : ℝ) - (r.right.image w.2.1 ∩ B).card := by
  have h (A : Zone r) (π : Equiv.Perm (Fin r.size)) :
      ((A.image π ∩ B).card : ℝ) + (A.image π \ B).card = A.card := by
    rw [← Nat.cast_add,Finset.card_inter_add_card_sdiff,Finset.card_image_of_injective _ π.injective]
  rw [flux,moved,moved,show r.left \ B = r.right \ B from near]
  linarith only [h r.left w.1,h r.right w.2.1]

/-- Sharp for every successful program. The budget is precisely the
number of last places in the selected block, not the size of the block. -/
theorem inside_bound (r : Reading) (B : Zone r) (w : Plan r)
    (near : localized r B) (ok : safe r w) :
    |((r.left.card : ℝ) - r.right.card) - flux r B w| ≤ (r.last ∩ B).card := by
  rw [signed_split _ _ _ near]
  let a : Reading := ⟨r.size,r.left.image w.1 ∩ B,r.right.image w.2.1 ∩ B,r.last ∩ B⟩
  apply (gap a).mp
  apply (access a).mpr
  apply kept_count_bound
  intro x hx
  change x ∉ r.last ∩ B at hx
  change x ∈ r.left.image w.1 ∩ B ↔ x ∈ r.right.image w.2.1 ∩ B
  by_cases b : x ∈ B
  · have h : x ∉ r.last := fun e => hx (Finset.mem_inter.mpr ⟨e,b⟩)
    simp only [Finset.mem_inter,same_outside r w ok x h]
  · simp [b]

/-- Even an obligation of zero *net* flow (a property of the two
assignments together) has exactly the same existence cost as a fixed
class on every assignment. This is not equivalence of the transcripts. -/
theorem weak_iff (r : Reading) (B : Zone r) (near : localized r B) :
    (∃ w : Plan r, safe r w ∧ flux r B w = 0) ↔ checked r B := by
  constructor
  · rintro ⟨w,ok,z⟩
    apply (cut_iff r B near).mpr
    apply (gap _).mpr
    simpa only [z,sub_zero] using inside_bound r B w near ok
  · rintro ⟨w,_,h,ok⟩
    exact ⟨w,ok,holds_zero r B w h⟩

variable {F : Family} {t : F.Tape} {k j : ℕ} {V : ℝ}

def share (r : Reading) (B : Zone r) :=
  fraction r.last.card (r.last ∩ B).card

theorem share_nonneg (r : Reading) (B : Zone r) : 0 ≤ share r B := by
  unfold share fraction
  positivity

theorem budget (a : Panel F t k j V) (i : Index F t k) (B : Zone (ask F t k i)) :
    16 * (((ask F t k i).last ∩ B).card : ℝ) / a.U =
      V / width j * share (ask F t k i) B := by
  have z : (0:ℝ) < (ask F t k i).last.card := by exact_mod_cast a.places i
  have u := a.posU
  rw [← a.unitSize i,share,fraction]
  field_simp

theorem narrow_iff (a : Panel F t k j V) (i : Index F t k) (B : Zone (ask F t k i)) :
    (narrow (ask F t k i) B).possible ↔ |a.dK i / a.U| ≤
      V / width j * share (ask F t k i) B := by
  have u := a.posU
  rw [gap,← budget a,abs_div,abs_of_pos u,a.delta,div_le_div_iff_of_pos_right u,
    mul_le_mul_iff_right₀ (by norm_num : (0:ℝ) < 16)]
  rfl

def current (a : Panel F t k j V) (i : Index F t k) (B : Zone (ask F t k i))
    (w : Plan (ask F t k i)) := 16 * flux _ B w / a.U

theorem current_error (a : Panel F t k j V) (i : Index F t k)
    (B : Zone (ask F t k i)) (w : Plan (ask F t k i))
    (near : localized _ B) (ok : safe _ w) :
    abs (|a.dK i / a.U| - |current a i B w|) ≤ V / width j * share _ B := by
  have u := a.posU
  rw [current,← budget a,abs_div,abs_div,abs_of_pos u,a.delta,abs_mul,abs_of_pos
    (by norm_num : (0:ℝ)<16),← sub_div,abs_div,abs_of_pos u,← mul_sub,abs_mul,
    abs_of_pos (by norm_num : (0:ℝ)<16),div_le_div_iff_of_pos_right u,
    mul_le_mul_iff_right₀ (by norm_num : (0:ℝ)<16)]
  exact le_trans (abs_abs_sub_abs_le_abs_sub _ _) (inside_bound _ B w near ok)

variable {q : ℕ → ℕ} {X : Type}

/-- One observable at address 64, on all valid relays. The multiplier
s may be exactly one forever. There is no rate assumption on the relays. -/
theorem current_limit (a : ∀ k, Panel F t k (q k) V) (v : 0 < V)
    (B : ∀ k, Zone (ask F t k (scaleIndex F t k)))
    (w : ∀ k, Plan (ask F t k (scaleIndex F t k)))
    (near : ∀ k, localized _ (B k)) (ok : ∀ k, safe _ (w k))
    (shrink : Tendsto (fun k => share _ (B k)) atTop (𝓝 0))
    {d : ℝ} (law : Tendsto (scaleBill a) atTop (𝓝 d)) :
    Tendsto (fun k => |current (a k) _ (B k) (w k)|) atTop (𝓝 |d|) := by
  have hi : Tendsto (fun k => V * share _ (B k)) atTop (𝓝 0) := by
    simpa using shrink.const_mul V
  have h (k : ℕ) :
      abs (|scaleBill a k| - |current (a k) _ (B k) (w k)|) ≤ V * share _ (B k) := by
    apply le_trans (current_error (a k) _ (B k) (w k) (near k) (ok k))
    exact mul_le_mul_of_nonneg_right (div_le_self v.le (width_ge _)) (share_nonneg _ _)
  have e : Tendsto (fun k => |scaleBill a k| - |current (a k) _ (B k) (w k)|)
      atTop (𝓝 0) := by
    rw [tendsto_iff_norm_sub_tendsto_zero]
    simp only [sub_zero,Real.norm_eq_abs]
    exact tendsto_of_tendsto_of_tendsto_of_le_of_le tendsto_const_nhds hi
      (fun _ => abs_nonneg _) h
  simpa using law.abs.sub e

theorem scalar_iff (r : Component X) (x : X) (a : ∀ k, Panel F t k (q k) V) (v : 0 < V)
    (B : ∀ k, Zone (ask F t k (scaleIndex F t k)))
    (w : ∀ k, Plan (ask F t k (scaleIndex F t k)))
    (near : ∀ k, localized _ (B k)) (ok : ∀ k, safe _ (w k))
    (shrink : Tendsto (fun k => share _ (B k)) atTop (𝓝 0))
    {D L : ℝ} (volume : 0 < D) (ruler : 0 < L)
    (law : Tendsto (scaleBill a) atTop (𝓝 (3*D*r.b₀ x/L))) :
    r.c = 0 ↔ Tendsto (fun k => |current (a k) _ (B k) (w k)|) atTop (𝓝 0) := by
  have h := current_limit a v B w near ok shrink law
  have iff : |3*D*r.b₀ x/L| = 0 ↔ r.c = 0 := by
    rw [abs_eq_zero,div_eq_zero_iff,mul_eq_zero]
    have pos := r.nz x
    simp only [ne_of_gt (by positivity : 0 < 3*D),ne_of_gt ruler, false_or, or_false]
    constructor
    · intro z
      exact (mul_eq_zero.mp (show r.c * r.scale x = 0 by
        linarith [scale_row r x])).resolve_right pos.ne'
    · intro z
      have u := scale_row r x
      rw [z] at u
      linarith
  exact ⟨fun z => (iff.mpr z) ▸ h,fun z => iff.mp (tendsto_nhds_unique h z)⟩

end
end D0.PhiTest
