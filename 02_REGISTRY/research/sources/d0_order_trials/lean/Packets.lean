import Fibres

/-!
Testing just one feature of a complete order. The centred total is
compared over all legal packets. The reference weights below are for
counting possible messages, not probabilities of the observed records.
-/
noncomputable section
namespace D0.Bias
open D0.Stationary D0.ScenePrice D0.Far Zone

structure Feature (d : ℕ) where
  count : (s : Zone) → Orders d s → ℝ
  small : ∀ s u, 0 ≤ count s u ∧ count s u ≤ 1

variable {d : ℕ}

def forecast (r : ℝ) (f : Feature d) (s : Zone) :=
  ∑ u, weight r d s u * f.count s u

def score (r : ℝ) (f : Feature d) (s : Zone) (u : Orders d s) :=
  f.count s u - forecast r f s

def Packet (d : ℕ) : ℕ → Zone → Type
  | 0, _ => Unit
  | m+1, s => (u : Orders d s) × Packet d m (arriving d s u)

@[implicit_reducible] def packetFinite (d : ℕ) : (m : ℕ) → (s : Zone) → Fintype (Packet d m s)
  | 0, _ => (inferInstance : Fintype Unit)
  | m+1, s => by
    letI := fun u : Orders d s => packetFinite d m (arriving d s u)
    exact (inferInstance : Fintype ((u : Orders d s) × Packet d m (arriving d s u)))

scoped instance (d m : ℕ) (s : Zone) : Fintype (Packet d m s) := packetFinite d m s

theorem peel (d m : ℕ) (s : Zone) (v : Packet d (m+1) s → ℝ) :
    (∑ a, v a) = ∑ u : Orders d s, ∑ t : Packet d m (arriving d s u), v ⟨u,t⟩ := by
  let e : ((u : Orders d s) × Packet d m (arriving d s u)) ≃ Packet d (m+1) s :=
    Equiv.refl _
  rw [← Equiv.sum_comp e v,Fintype.sum_sigma]
  rfl

def tally (r : ℝ) (f : Feature d) : (m : ℕ) → (s : Zone) → Packet d m s → ℝ
  | 0, _, _ => 0
  | m+1, s, t => score r f s t.1 + tally r f m (arriving d s t.1) t.2

def law (r : ℝ) (d : ℕ) : (m : ℕ) → (s : Zone) → Packet d m s → ℝ
  | 0, _, _ => 1
  | m+1, s, t => weight r d s t.1 * law r d m (arriving d s t.1) t.2

def otherEnd (d : ℕ) : (m : ℕ) → (s : Zone) → Packet d m s → Zone
  | 0, s, _ => s
  | m+1, s, t => otherEnd d m (arriving d s t.1) t.2

variable {p r k : ℝ} (h : Scale p r k)
include h

theorem center (f : Feature d) (s : Zone) :
    (∑ u, weight r d s u * score r f s u) = 0 := by
  simp only [score,mul_sub,Finset.sum_sub_distrib,← Finset.sum_mul, weight_sum h,
    one_mul,forecast,sub_self]

theorem unit (f : Feature d) (s : Zone) (u : Orders d s) :
    |score r f s u| ≤ 1 := by
  have a : 0 ≤ forecast r f s := Finset.sum_nonneg fun x _ =>
    mul_nonneg (weight_pos h d s x).le (f.small s x).1
  have b : forecast r f s ≤ 1 := by
    rw [← weight_sum h d s]
    exact Finset.sum_le_sum fun x _ =>
      mul_le_of_le_one_right (weight_pos h d s x).le (f.small s x).2
  unfold score
  exact abs_le.mpr ⟨by linarith [(f.small s u).1], by linarith [(f.small s u).2]⟩

theorem tally_max (f : Feature d) (m : ℕ) (s : Zone) (t : Packet d m s) :
    |tally r f m s t| ≤ m := by
  induction m generalizing s with
  | zero => simp [tally]
  | succ m ih =>
    rw [tally,Nat.cast_succ,add_comm (m:ℝ)]
    exact le_trans (abs_add_le _ _) (add_le_add (unit h _ _ _) (ih _ _))

theorem law_price (d m : ℕ) (s : Zone) (t : Packet d m s) :
    law r d m s t * (r^(d*m)*amp r s) = amp r (otherEnd d m s t) := by
  induction m generalizing s with
  | zero => simp [law,otherEnd]
  | succ m ih =>
    rw [law,weight,otherEnd,Nat.mul_succ,pow_add,← ih]
    have hr : 0 < r := by linarith [h.left]
    have as := amp_pos h s
    field_simp

theorem enough (d m : ℕ) (s : Zone) (t : Packet d m s) :
    1 ≤ law r d m s t * (2*r^(d*m)) := by
  apply le_of_mul_le_mul_right _ (amp_pos h s)
  rw [one_mul, show law r d m s t * (2*r^(d*m))*amp r s =
    2*(law r d m s t * (r^(d*m)*amp r s)) by ring, law_price h]
  exact amp_close h _ _

theorem probability (d m : ℕ) (s : Zone) : (∑ u, law r d m s u) = 1 := by
  induction m generalizing s with
  | zero =>
    have n : Fintype.card (Packet d 0 s) = 1 :=
      (Fintype.card_congr (Equiv.refl (Packet d 0 s) : Packet d 0 s ≃ Unit)).trans
        Fintype.card_unit
    simp [law,n]
  | succ m ih =>
    rw [peel]
    simp only [law,← Finset.mul_sum,ih,mul_one,weight_sum h]

#print axioms center
#print axioms unit
#print axioms tally_max
#print axioms law_price
#print axioms enough
#print axioms probability

end D0.Bias
