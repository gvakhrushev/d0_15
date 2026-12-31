import PathFrequency
import PathOrder

/-!
The complete old table, on the actual cuts, with no zero-probability
exception. The same thresholds work after discarding any finite prefix.
-/
noncomputable section
namespace D0.Origin.Path
open D0.ScenePrice D0.Stationary D0.Far D0.Bias D0.JointTest D0.Origin.Competition
open D0.Foundation.VerifiabilityNecessity D0.Foundation.EndogenousActionQuantum
open Filter
open scoped Classical Topology

variable {Ω : Type} {D : ProspectiveDynamics} {x : Run D Ω} {v : Ω}
  {p r k : ℝ} {N w d i j n K L M c b : ℕ} {P : VerificationProtocol}
  {t u : Dictionary d d} {z z' : Zone}

open Serial
variable {R : Type} {emit : R → List Bool} {A : Stream d ℕ} {work : Expenses ℕ}

variable {F : ∀ d : ℕ, D0.Bias.Stream d ℕ} {s : Zone} {g q : ℕ}

variable (h : Scale p r k) (V : VerificationContract P) (ready : supplies emit)
  (old : SingleBill.retest x) (rec : Record F) (live : tests x v P emit work F c)
include h V ready old rec live

variable (read : Reading x v F)

theorem seen (a : Whole d z K n) (M : ℕ) : ∃ i ≥ M, prior read a i := by
  unfold prior readout
  simp only [read.issued]
  exact again h V ready old rec live _ M

theorem full_table (u : Orders d z) (K n M w : ℕ) :
    full read u K n M w ↔ D0.Far.old z (arriving d z u) (d+K) n ≤ w := by
  have card : (Finset.univ : Finset (Whole d z K n)).card = entries (3*n+(d+K)) z := by
    rw [Finset.card_univ,Fintype.card_congr (orderEquiv (3*n+K) d z),
      Fintype.card_congr (number _ _),Fintype.card_fin]
    congr 1
    omega
  unfold full
  rw [coverage _ Finset.univ _ M w (fun a _ => seen h V ready old rec live read a M)
    (fun _ _ _ _ => Finset.mem_univ _),frontier,card]
  rfl

theorem cut_table (u : Orders d z) (K n M w : ℕ) :
    cut read u K n M w ↔ D0.Far.old (arriving d z u) (arriving d z u) K n ≤ w := by
  let f := fun b : Orders (3*n+K) (arriving d z u) => (⟨u,b⟩ : Whole d z K n)
  have inj : Function.Injective f := by
    intro a b eq
    exact eq_of_heq (Sigma.mk.inj eq).2
  let S := Finset.univ.image f
  have mem (a : Whole d z K n) : a ∈ S ↔ a.1 = u := by
    constructor
    · intro yes
      obtain ⟨b,_,rfl⟩ := Finset.mem_image.mp yes
      rfl
    · rcases a with ⟨a,b⟩
      intro eq
      change a = u at eq
      subst a
      exact Finset.mem_image.mpr ⟨b,Finset.mem_univ _,rfl⟩
  have card : S.card = entries (3*n+K) (arriving d z u) := by
    unfold S
    rw [Finset.card_image_of_injective _ inj,Finset.card_univ,
      Fintype.card_congr (number _ _),Fintype.card_fin]
  have avail (a : Whole d z K n) (ok : a ∈ S) : ∃ i ≥ M, together read u a i := by
    obtain ⟨i,late,yes⟩ := seen h V ready old rec live read a M
    exact ⟨i,late,(agree read rec u a i).mpr ⟨yes,(mem a).mp ok⟩⟩
  unfold cut
  rw [coverage _ S _ M w avail (fun i _ a got =>
    (mem a).mpr ((agree read rec u a i).mp got).2),frontier,card]
  rfl

def returns (u : Orders d z) (T : ℕ) (i : ℕ → ℕ) :=
  ∀ n M, SameRun.Exact (full read u (T-d) n M) (cut read u (T-d) n M) (i n)

theorem refund (u : Orders d z) {T : ℕ} (long : d ≤ T) :
    ∃ i, returns read u T i ∧ (∀ j, returns read u T j ↔ j=i) ∧
      (∀ n M a, SameRun.Safe (full read u (T-d) n M) (cut read u (T-d) n M) a ↔ a ≤ i n) ∧
      (fun n => (i n:ℝ)) = saved z (arriving d z u) T d := by
  let t := arriving d z u
  let B := D0.Far.old z t T
  let A := D0.Far.old t t (T-d)
  have lo (n M w) : full read u (T-d) n M w ↔ B n ≤ w := by
    rw [full_table h V ready old rec live read,Nat.add_sub_of_le long]
  have hi (n M w) : cut read u (T-d) n M w ↔ A n ≤ w :=
    cut_table h V ready old rec live read u _ _ _ _
  have enough (n) : A n ≤ B n :=
    (hi n 0 _).mp (restricted read u _ _ _ _ ((lo n 0 _).mpr le_rfl))
  let i := fun n => B n-A n
  have hit : returns read u T i := by
    intro n M
    rw [SameRun.both (lo n M) (hi n M)]
    exact Nat.sub_add_cancel (enough n)
  refine ⟨i,hit,?_,?_,?_⟩
  · intro j
    constructor
    · intro ok
      funext n
      have eq := (SameRun.both (lo n 0) (hi n 0) _).mp (ok n 0)
      unfold i
      omega
    · rintro rfl
      exact hit
  · intro n M a
    rw [SameRun.release (lo n M) (hi n M)]
    unfold i
    have := enough n
    omega
  · funext n
    unfold i
    rw [Nat.cast_sub (enough n)]
    rfl

#print axioms D0.Origin.Path.seen
#print axioms D0.Origin.Path.full_table
#print axioms D0.Origin.Path.cut_table
#print axioms D0.Origin.Path.refund
end D0.Origin.Path
