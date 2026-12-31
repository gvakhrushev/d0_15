import PathGreedy

/-!
A fixed enumeration of finite contexts and their possible next
letters. It uses only natural pairing and the existing numbering of
orders. Repeating tests has no effect on the conclusion.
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

open D0.Origin.Sequence
variable {s : Zone} {q : ℕ} {plans : ℕ → Plan s} {a : ∀ n : ℕ, Orders n s}

def zoneAt : ℕ → Zone
  | 0 => .a
  | 1 => .b
  | _+2 => .c

def zoneNo : Zone → ℕ
  | .a => 0
  | .b => 1
  | .c => 2

def atIndex (z : Zone) (n j : ℕ) :=
  (number n z).symm ⟨j % entries n z,Nat.mod_lt _ (D0.ScenePrice.nonempty n z)⟩

theorem numbered (z : Zone) (n : ℕ) (a : Orders n z) :
    atIndex z n (number n z a).val = a := by
  have eq : (⟨(number n z a).val % entries n z,Nat.mod_lt _ (D0.ScenePrice.nonempty n z)⟩ :
      Fin (entries n z)) = number n z a :=
    Fin.ext (Nat.mod_eq_of_lt (number n z a).isLt)
  rw [atIndex,eq,Equiv.symm_apply_apply]

def inspectNumber (s z : Zone) (q i : ℕ) : Plan s :=
  let b := stripLast q z (atIndex z (q+1) i)
  inspect s z b.1 b.2

def roster (s : Zone) (j : ℕ) : Plan s :=
  inspectNumber s (zoneAt j.unpair.1) j.unpair.2.unpair.1 j.unpair.2.unpair.2

theorem listed (s : Zone) (b : Orders q z) (e : Orders 1 (arriving q z b)) :
    ∃ i, roster s i = inspect s z b e := by
  refine ⟨Nat.pair (zoneNo z) (Nat.pair q (number (q+1) z (D0.Bias.attach q z b e)).val),?_⟩
  have eq : zoneAt (zoneNo z) = z := by cases z <;> rfl
  rw [roster,Nat.unpair_pair]
  dsimp only
  rw [Nat.unpair_pair]
  dsimp only
  rw [eq,inspectNumber,numbered,Sequence.peel]

theorem controlled (plans : ℕ → Plan s) (h : Scale p r k) (i : ℕ) {ε : ℝ} (pε : 0 < ε) :
    ∀ᶠ n : ℕ in atTop, |(plans i).difference r n (build plans h n)| ≤ ε*n := by
  have cost : 0 < stake i := by unfold stake; positivity
  obtain ⟨m,hm⟩ := exists_nat_gt (3/(stake i*ε^2))
  filter_upwards [eventually_gt_atTop i,eventually_ge_atTop m] with n inN big
  let b := (plans i).difference r n (build plans h n)
  have le : stake i * b^2 ≤ 3*n := by
    apply le_trans _ (finite_prefix plans h n)
    exact Finset.single_le_sum (f:=fun j => stake j *
      ((plans j).difference r n (build plans h n))^2)
      (fun j _ => mul_nonneg (by unfold stake; positivity) (sq_nonneg _)) (Finset.mem_range.mpr inN)
  have lower := (div_lt_iff₀ (by positivity : 0 < stake i*ε^2)).mp
    (hm.trans_le (show (m:ℝ) ≤ n by exact_mod_cast big))
  have sq : b^2 ≤ (ε*n)^2 := by
    apply le_of_mul_le_mul_left _ cost
    linarith only [le,mul_le_mul_of_nonneg_right lower.le (Nat.cast_nonneg n)]
  exact (sq_le_sq.mp sq).trans (by rw [abs_of_nonneg (by positivity)])

theorem suffix_counts (s : Zone) (h : Scale p r k) (b : Orders q z)
    (e : Orders 1 (arriving q z b)) {ε : ℝ} (pε : 0 < ε) :
    ∀ᶠ n : ℕ in atTop, seen s z (D0.Bias.attach q z b e) n (build (roster s) h n) ≤
      D0.Bias.weight r 1 (arriving q z b) e * seen s z b n (build (roster s) h n) + ε*n := by
  obtain ⟨j,eq⟩ := listed s b e
  filter_upwards [controlled (roster s) h j pε] with n bound
  rw [eq,Plan.difference,factorization,adjacent_counts] at bound
  have le := (abs_le.mp bound).2
  split at le <;> linarith

#print axioms D0.Origin.Path.numbered
#print axioms D0.Origin.Path.listed
#print axioms D0.Origin.Path.controlled
#print axioms D0.Origin.Path.suffix_counts
end D0.Origin.Path
