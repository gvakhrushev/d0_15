import PathStrings

/-!
A long cheap segment would supply many cheap disjoint blocks. Bound
their starts by all the starts in the encompassing prefix, even when
a different residue is used at each tested cut.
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


theorem chunk_sum (A : Stream d ℕ) (jump : ∀ i, A.jump i = i+d)
    (t u : Dictionary d d) (i q n : ℕ) :
    (sumAt (A.send d) t u i (q*n):ℝ) =
      ∑ j ∈ Finset.range n, (sumAt (A.send d) t u (i+Calendar.width d*q*j) q:ℝ) := by
  have relocate (t : Dictionary d d) (a j : ℕ) :
      notice (A.send d) t i (a+q*j) = notice (A.send d) t (i+Calendar.width d*q*j) a := by
    have same : (A.send d).turn i (a+q*j) = (A.send d).turn (i+Calendar.width d*q*j) a := by
      rw [packet _ jump,packet _ jump]
      ring
    unfold notice
    rw [same]
  simp only [sumAt,Nat.cast_sum]
  rw [group,Finset.sum_comm]
  simp only [relocate]

theorem fewer (E : ℕ → Prop) (pos : 0 < K) (le : i+K*n ≤ L) :
    (∑ j ∈ Finset.range n, if E (i+K*j) then (1:ℝ) else 0) ≤ tallyIf E L := by
  let J (j) := i+K*j
  have mono : StrictMono J := fun a b lt => Nat.add_lt_add_left (Nat.mul_lt_mul_of_pos_left lt pos) _
  have inside : (Finset.range n).image J ⊆ Finset.range L := by
    intro a ha
    obtain ⟨j,less,rfl⟩ := Finset.mem_image.mp ha
    exact Finset.mem_range.mpr ((mono (Finset.mem_range.mp less)).trans_le le)
  let score a := if E a then (1:ℝ) else 0
  have bound := Finset.sum_le_sum_of_subset_of_nonneg (f:=score) inside
    (fun a _ _ => by unfold score; split <;> norm_num)
  rwa [Finset.sum_image mono.injective.injOn] at bound

theorem from_counts (h : Scale p r k) (hd : 0 < d) (jump : ∀ i, A.jump i = i+d)
    (t u : Dictionary d d) (hq : 0 < q) (le : i+Calendar.width d*q*n ≤ L)
    (few : threshold k d*tallyIf (cheap k A t u q) L < (n:ℝ)/2) :
    (2*k*Calendar.width d+5/2)*(q*n:ℕ) < (sumAt (A.send d) t u i (q*n):ℝ) := by
  let K := Calendar.width d
  let T := threshold k d
  let E := cheap k A t u q
  have kp : 0 < K := Calendar.width_pos hd
  have pos : 0 < T := by unfold T threshold; have := D0.Bias.strict h; positivity
  let Y (j) : ℝ := if E (i+K*q*j) then 1 else 0
  have each (j) : T*q - Y j*(T*q) ≤ (sumAt (A.send d) t u (i+K*q*j) q:ℝ) := by
    unfold Y
    split
    · rw [one_mul,sub_self]; positivity
    rename_i no
    rw [zero_mul,sub_zero]
    exact le_of_not_ge no
  have lower := Finset.sum_le_sum (s:=Finset.range n) (fun j _ => each j)
  rw [Finset.sum_sub_distrib,Finset.sum_const,Finset.card_range,nsmul_eq_mul,
    ← Finset.sum_mul] at lower
  have count : T*(∑ j ∈ Finset.range n, Y j) < (n:ℝ)/2 :=
    (mul_le_mul_of_nonneg_left (fewer E (Nat.mul_pos kp hq) le) pos.le).trans_lt few
  rw [chunk_sum A jump,Nat.cast_mul]
  apply lt_of_lt_of_le _ lower
  have exactT : 2*k*Calendar.width d+5/2=T-1/2 := by unfold T threshold;ring
  rw [exactT]
  linarith [mul_lt_mul_of_pos_right count (Nat.cast_pos.mpr hq : 0 < (q:ℝ))]

#print axioms D0.Origin.Path.chunk_sum
#print axioms D0.Origin.Path.fewer
#print axioms D0.Origin.Path.from_counts
end D0.Origin.Path
