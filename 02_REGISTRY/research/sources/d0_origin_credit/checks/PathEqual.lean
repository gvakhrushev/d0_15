import PathSlide

/-!
The same two price tests compare ALL finite words with matching end
zones. The sliding-window estimate holds before passing to any limit.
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

def empirical (F : ∀ d : ℕ, D0.Bias.Stream d ℕ) (z : Zone) {q : ℕ}
    (a : Orders q z) (n : ℕ) := (∑ i ∈ Finset.range n, occurs F z a i)/(n:ℝ)

theorem local_test (h : Scale p r k) (rec : Record F) (jump : ∀ i, (F d).jump i = i+d)
    (start : z = .a ∨ z = .b) (inside : j < d)
    {l u : Orders (OneReader.width d j) z}
    (endAt : arriving _ z l = arriving _ z u) (i : ℕ) :
    d*|∑ v ∈ Finset.range (steps d), (occurs F z l (i+d*v) - occurs F z u (i+d*v))| ≤
      (steps d:ℝ)*(2*((j:ℝ)+1)+d*flags (F d) i) := by
  let pkt := (F d).collect (steps d) i
  have bound := OneReader.pointwise (L:=d) h inside endAt pkt
  rw [OneReader.diff_count h endAt (OneReader.short inside)] at bound
  unfold pkt at bound
  rw [count rec jump (OneReader.short inside),count rec jump (OneReader.short inside)] at bound
  rw [Finset.sum_sub_distrib]
  apply bound.trans
  have less : flag (F d) z i ≤ flags (F d) i := by
    unfold flags
    rcases start with rfl | rfl
    · exact le_add_of_nonneg_right (bounds _ _ _).1
    · exact le_add_of_nonneg_left (bounds _ _ _).1
  apply mul_le_mul_of_nonneg_left _ (Nat.cast_nonneg _)
  apply add_le_add le_rfl
  apply mul_le_mul_of_nonneg_left _ (Nat.cast_nonneg _)
  simpa only [flag,Set.indicator,OneReader.reduced,Set.mem_setOf_eq,Pi.one_apply] using less

theorem finite_words (h : Scale p r k) (V : VerificationContract P) (ready : supplies emit)
    (old : SingleBill.retest x) (rec : Record F) (pass : Probe x v P emit work (F d) N w c b)
    (start : z = .a ∨ z = .b) (pos : 0 < q) (inside : q < d)
    {l u : Orders q z} (endAt : arriving _ z l = arriving _ z u) (n : ℕ) :
    d*|(∑ i ∈ Finset.range n, occurs F z l i)-(∑ i ∈ Finset.range n, occurs F z u i)| ≤
      (cost work c + 2*(q+1:ℝ))*n+(edge work c b d+2*d*(d*steps d:ℝ)) := by
  have mp : 0 < steps d := by have := pass.depth; unfold steps; positivity
  let f (i) := occurs F z l i - occurs F z u i
  have small (i) : |f i| ≤ 1 := by
    unfold f
    rw [abs_le]
    constructor <;> linarith [(possible F l i).1,(possible F l i).2,
      (possible F u i).1,(possible F u i).2]
  have localAll := fun {a b : Orders (OneReader.width d q) z}
    (e : arriving _ z a = arriving _ z b) => local_test h rec pass.jump start inside e
  have eq : OneReader.width d q = q := by simp [OneReader.width,pos.ne']
  rw [eq] at localAll
  have all := smooth small mp n d (fun i => 2*((q:ℝ)+1)+d*flags (F d) i) (localAll endAt)
  unfold f at all
  rw [Finset.sum_sub_distrib,Finset.sum_add_distrib,Finset.sum_const,
    Finset.card_range,nsmul_eq_mul,← Finset.mul_sum] at all
  linarith [discounted h V ready old pass n]

theorem equal_ends (h : Scale p r k) (V : VerificationContract P) (ready : supplies emit)
    (old : SingleBill.retest x) (rec : Record F) (live : tests x v P emit work F c)
    (start : z = .a ∨ z = .b) (pos : 0 < q)
    {l u : Orders q z} (endAt : arriving _ z l = arriving _ z u) :
    Tendsto (fun n => empirical F z l n - empirical F z u n) atTop (𝓝 0) := by
  simp only [empirical,← sub_div]
  apply dilute (C:=cost work c + 2*(q+1:ℝ))
  intro m
  obtain ⟨d,high,N,w,b,pass⟩ := live (m+q)
  exact ⟨d,by omega,_,finite_words h V ready old rec pass start pos (by omega) endAt⟩

#print axioms D0.Origin.Path.local_test
#print axioms D0.Origin.Path.finite_words
#print axioms D0.Origin.Path.equal_ends
end D0.Origin.Path
