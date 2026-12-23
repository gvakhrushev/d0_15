import D0PhiLayout
import D0PhiMinimum

/-! A permutation-independent test. Count the origins where the actual
preservation bit can change when the version changes with the old inputs
held fixed. A graph model may supply a physical bound on this number.
No spacetime distance or signal speed is defined by the rank enumeration. -/
namespace D0.PhiTest
open D0.GRFinish D0.Physical D0.Resolution Filter Topology

variable {r : Reading} {N : ℕ}

def reacts (r : Reading) (w : Plan r) : Zone r :=
  (r.left.image w.1 \ r.right.image w.2.1) ∪ (r.right.image w.2.1 \ r.left.image w.1)

def rangeOf (d : Layout r N) (w : Plan r) := (reacts r w).image d.origin

theorem changes (r : Reading) (w : Plan r) (i : Fin r.size) :
    i ∉ reacts r w ↔ (i ∈ r.left.image w.1 ↔ i ∈ r.right.image w.2.1) := by
  simp only [reacts,Finset.mem_union,Finset.mem_sdiff]
  tauto

theorem at_last (r : Reading) (w : Plan r) (ok : safe r w) : reacts r w ⊆ r.last := by
  intro i h
  by_contra early
  exact ((changes r w i).mpr (same_outside r w ok i early)) h

theorem constrained (r : Reading) (B : Zone r) :
    (∃ w : Plan r, exchanges r w ∧ safe r w ∧ reacts r w ⊆ B) ↔
      (narrow r B).possible := by
  constructor
  · rintro ⟨w,_,ok,sub⟩
    have gap := D0GRExecution.kept_count_bound (r.left.image w.1)
      (r.right.image w.2.1) (r.last ∩ B) (by
        intro i h
        apply (changes r w i).mp
        exact fun u => h (Finset.mem_inter.mpr ⟨at_last r w ok u,sub u⟩))
    rw [Finset.card_image_of_injective _ w.1.injective,
        Finset.card_image_of_injective _ w.2.1.injective] at gap
    exact (access _).mpr gap
  · intro ok
    obtain ⟨w,ex,s⟩ := exchange_plan (narrow r B) ok
    refine ⟨w,ex,?_,?_⟩
    · intro i h m
      exact s i (fun u => h (Finset.mem_inter.mp u).1) m
    · intro i h
      exact (Finset.mem_inter.mp (at_last _ w s h)).2

theorem pressure (r : Reading) (w : Plan r) :
    difference r ≤ (reacts r w).card := by
  have gap := D0GRExecution.kept_count_bound (r.left.image w.1) (r.right.image w.2.1)
    (reacts r w) (fun i => (changes r w i).mp)
  rw [Finset.card_image_of_injective _ w.1.injective,
    Finset.card_image_of_injective _ w.2.1.injective] at gap
  unfold difference
  omega

theorem reach_lower (d : Layout r N) (w : Plan r) (ok : safe r w) :
    difference r ≤ (rangeOf d w).card * d.perStart := by
  have z (j) (hj : j ∈ rangeOf d w) :
      ((reacts r w).filter (fun i => d.origin i = j)).card ≤ d.perStart := by
    obtain ⟨a,_,rfl⟩ := Finset.mem_image.mp hj
    rw [← d.uniform _ (d.range a)]
    exact Finset.card_le_card (Finset.filter_subset_filter _ (at_last r w ok))
  refine (pressure r w).trans ?_
  rw [Finset.card_eq_sum_card_image d.origin (reacts r w)]
  exact le_trans (Finset.sum_le_sum z) (by simp [rangeOf])

/-- Necessary and sufficient even when the b affected origins need
not form an interval. The same b labels can be reserved in advance. -/
theorem reach_iff (d : Layout r N) {b : ℕ} (small : b ≤ N) :
    (∃ w : Plan r, exchanges r w ∧ safe r w ∧ (rangeOf d w).card ≤ b) ↔
      difference r ≤ b * d.perStart := by
  constructor
  · rintro ⟨w,_,ok,h⟩
    exact (reach_lower d w ok).trans (Nat.mul_le_mul_right _ h)
  intro e
  have possible : (narrow r (region d b)).possible := by
    apply (diff_ok _).mpr
    change difference r ≤ (r.last ∩ region d b).card
    rwa [usable d small]
  obtain ⟨w,ex,ok,h⟩ := (constrained _ _).mpr possible
  refine ⟨w,ex,ok,le_trans (Finset.card_le_card (t := Finset.range b) ?_)
    (Finset.card_range b).le⟩
  intro j hit
  obtain ⟨i,hi,rfl⟩ := Finset.mem_image.mp hit
  simpa [region] using h hi

theorem reach_size (d : Layout r N) (w : Plan r) : (rangeOf d w).card ≤ N := by
  refine le_trans (Finset.card_le_card (t := Finset.range N) ?_) (Finset.card_range N).le
  intro j hit
  obtain ⟨i,_,rfl⟩ := Finset.mem_image.mp hit
  exact Finset.mem_range.mpr (d.range i)

variable {F : Family} {t : F.Tape} {k j : ℕ} {V : ℝ}

theorem measured_reach (a : Panel F t k j V) (i : Index F t k)
    (d : Layout (ask F t k i) N) {b : ℕ} (small : b ≤ N) :
    (∃ w : Plan (ask F t k i), exchanges _ w ∧ safe _ w ∧ (rangeOf d w).card ≤ b) ↔
      |a.dK i / a.U| ≤ V / width j * fraction N b := by
  rw [reach_iff d small,← counted_share d small,← narrow_iff a,diff_ok]
  change _ ↔ difference (ask F t k i) ≤ ((ask F t k i).last ∩ region d b).card
  rw [usable d small]

theorem any_plan (a : Panel F t k j V) (i : Index F t k)
    (d : Layout (ask F t k i) N) (w : Plan (ask F t k i)) (ok : safe _ w) :
    |a.dK i / a.U| ≤ V / width j * fraction N (rangeOf d w).card := by
  apply (measured_reach a i d (reach_size d w)).mp
  exact (reach_iff d (reach_size d w)).mpr (reach_lower d w ok)

/-- On the physical grid, shrinkage of the actual reach alone suffices
for the one-address scalar consequence. No restrictions on gross moves
and no additional question about origin are used here. -/
theorem reach_scalar {X : Type} (r : Component X) (x : X) {q : ℕ → ℕ}
    (a : ∀ k, Panel F t k (q k) V) (v : 0 < V) (J : ℕ)
    (d : ∀ k, Layout (ask F t k (scaleIndex F t k)) (starts (J+k)))
    (w : ∀ k, Plan (ask F t k (scaleIndex F t k)))
    (ok : ∀ k, safe _ (w k))
    (locality : Tendsto (fun k => fraction (starts (J+k)) (rangeOf (d k) (w k)).card)
      atTop (𝓝 0))
    {D L : ℝ} (volume : 0 < D) (ruler : 0 < L)
    (law : Tendsto (scaleBill a) atTop (𝓝 (3*D*r.b₀ x/L))) :
    r.c = 0 ∧ ∀ y, r.b₀ y = 0 ∧ r.b₁₅ y = 0 ∧ ∀ i j, r.E y i j = 0 := by
  have zero : Tendsto (fun k => |scaleBill a k|) atTop (𝓝 0) := by
    have z := locality.const_mul V
    rw [mul_zero] at z
    refine tendsto_of_tendsto_of_tendsto_of_le_of_le tendsto_const_nhds z
      (fun _ => abs_nonneg _) ?_
    intro k
    refine (any_plan (a k) _ (d k) _ (ok k)).trans ?_
    apply mul_le_mul_of_nonneg_right (div_le_self v.le (width_ge _))
    unfold fraction
    positivity
  have b := abs_eq_zero.mp (tendsto_nhds_unique law.abs zero)
  have e : r.b₀ x = 0 := by
    rw [div_eq_zero_iff,mul_eq_zero] at b
    exact (b.resolve_right ruler.ne').resolve_left (mul_pos (by norm_num) volume).ne'
  have c : r.c = 0 := (mul_eq_zero.mp (show r.c*r.scale x = 0 by
    linarith [scale_row r x])).resolve_right (r.nz x).ne'
  refine ⟨c,fun y => ?_⟩
  have h : r.lam y = 0 := by rw [r.connected,c,zero_mul]
  exact ⟨by linarith [r.localScale y,r.relative y],by linarith [r.localScale y,r.relative y],
    fun i j => by rw [r.mixed,h,zero_mul]⟩

end D0.PhiTest
