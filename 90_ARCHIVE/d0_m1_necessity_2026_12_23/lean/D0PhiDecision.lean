import D0PhiExtension

/-! When can the recorded information support a veto? This is
expressibility on finite records. It supplies no algorithm for membership
in the image of a closed set and no right to require any particular veto. -/
namespace D0.PhiTest
open D0.GRFinish D0.Physical D0.Resolution Filter Topology
open D0.M1Test
noncomputable section
open scoped Classical

def finiteChecks (l : Log) (S : Set Path) :=
  ∃ accept : ∀ k, Fin (l.size k+1) → Bool,
    ∀ x, x ∈ S ↔ ∀ k, accept k (seen l k x) = true

theorem veto_iff (l : Log) (S : Set Path) :
    finiteChecks l S ↔ IsClosed S ∧
      ∀ x y, (∀ k, seen l k x = seen l k y) → x ∈ S → y ∈ S := by
  constructor
  · rintro ⟨accept,h⟩
    constructor
    · have eq : S = ⋂ k, {x | accept k (seen l k x) = true} := by
        ext x
        simp only [Set.mem_iInter, Set.mem_setOf_eq, h x]
      rw [eq]
      exact isClosed_iInter fun k => isClosed_eq
        ((continuous_of_discreteTopology (f := accept k)).comp (stage_continuous l k))
        continuous_const
    · intro x y e u
      apply (h y).mpr
      intro k
      rw [← e k]
      exact (h x).mp u k
  · rintro ⟨closed,same⟩
    refine ⟨fun k r => decide (∃ y ∈ S, seen l k y = r),fun x => ?_⟩
    simp only [decide_eq_true_eq]
    refine ⟨fun h k => ⟨x,h,rfl⟩,fun ok => ?_⟩
    by_contra bad
    let good (k : ℕ) := {y | seen l k y ≠ seen l k x}
    have op (k : ℕ) : IsOpen (good k) :=
      (isClosed_eq (stage_continuous l k) continuous_const).isOpen_compl
    have cover : S ⊆ ⋃ k, good k := by
      intro y hy
      refine Set.mem_iUnion.mpr ?_
      by_contra all
      exact bad (same y x (fun k => by
        by_contra z
        exact all ⟨k,z⟩) hy)
    have mono : Monotone good := fun _ _ ij y h e => h (old l ij y x e)
    obtain ⟨k,disjoint⟩ := closed.isCompact.elim_directed_cover good op cover mono.directed_le
    obtain ⟨y,hy,e⟩ := ok k
    exact disjoint hy e

theorem any_closed_band {Y : Type} [MetricSpace Y] {l : Log} {q : Path → Y}
    (good : resolved l q) {B : Set Y} (closed : IsClosed B) :
    finiteChecks l (q ⁻¹' B) := by
  obtain ⟨c,h⟩ := (resolution_iff l q).mp good
  apply (veto_iff _ _).mpr
  refine ⟨closed.preimage c,fun x y e hx => ?_⟩
  simpa only [Set.mem_preimage,← h x y e] using hx

/-- A quantitative counterpart when the device has actual error bars.
Either a zero or a nonzero band can be tested on the same numbers. -/
theorem calibrated_band (r e : ℕ → ℝ) (q b : ℝ)
    (error : ∀ k, |r k - q| ≤ e k) (tiny : Tendsto e atTop (𝓝 0)) :
    (∀ k, |r k| ≤ b + e k) ↔ |q| ≤ b := by
  have h (k : ℕ) : abs (|r k| - |q|) ≤ e k := (abs_abs_sub_abs_le _ _).trans (error k)
  constructor
  · intro good
    have t : Tendsto (fun k => b + 2 * e k) atTop (𝓝 b) := by
      simpa using (tiny.const_mul 2).const_add b
    exact ge_of_tendsto t (Eventually.of_forall fun k => by
      linarith [(abs_le.mp (h k)).1,good k])
  · intro ok k
    linarith [(abs_le.mp (h k)).2]

/-- The tag and the two actual receipts can be read in a single
registered experiment, on every profile, with the same working rank. -/
def sampleEvent (x : Path) (k : ℕ) (sign : Bool) : Event :=
  ⟨⟨⟨wide,profile x,k,0,0,sign⟩,rfl⟩,(oldEvent k (front (bits k) x)).2⟩

theorem recorded_price (x : Path) (k : ℕ) :
    (∀ sign, (trace (sampleEvent x k sign)).2.2.1 = (seen readAll k x).val) ∧
    (((trace (sampleEvent x k true)).2.2.2.2 : ℝ) -
      (trace (sampleEvent x k false)).2.2.2.2) / (copies k : ℝ) = paidAnswer x ∧
    (expanded (profile x) k).normalized =
      (component (paidAnswer x)).comp (D0.M1Test.project k) := by
  refine ⟨fun _ => (moving_name k (front (bits k) x)).2,?_,(old_cost_exact k x).2⟩
  have h (sign : Bool) :
      ((trace (sampleEvent x k sign)).2.2.2.2 : ℝ) = detection (profile x) k (0,0,sign) :=
    (congrArg Nat.cast (readings (sampleEvent x k sign)).2.2.1.symm).trans
      (all_pulses _ _ _ _ _).symm
  rw [h,h]
  exact (old_cost_exact _ _).1

/-- On an addressed family of regular preparations, consider the old
positive side of scalar row 64. No continuity of the limit across
preparations is smuggled into the convergence of each individual row. -/
theorem constant_resolution {F : Family} {j : ℕ → ℕ} {V : ℝ} (l : Log)
    (t : Path → F.Tape) (a : ∀ x k, Panel F (t x) k (j k) V)
    {X : Type} (r : Path → Component X) (loc : X)
    (D L : Path → ℝ) (volume : ∀ x, 0 < D x) (ruler : ∀ x, 0 < L x)
    (law : ∀ x, Tendsto (scaleBill (a x)) atTop (𝓝 (3*D x*(r x).b₀ loc/L x)))
    (u : ∀ k, Fin (l.size k+1) → ℝ)
    (paid : ∀ k x, u k (seen l k x) =
      (-L x / (2*D x*(r x).scale loc)) * scaleBill (a x) k) :
    resolved l (fun x => (r x).c) ↔ Continuous (fun x => (r x).c) := by
  refine ⟨fun g => ((resolution_iff _ _).mp g).1, fun c => observed_limit _ _ c u ?_⟩
  intro x
  exact (estimate_constant (r x) loc (a x) (volume x) (ruler x) (law x)).congr
    (fun k => (paid k x).symm)

end
end D0.PhiTest
