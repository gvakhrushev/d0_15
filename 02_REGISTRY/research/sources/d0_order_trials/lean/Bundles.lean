import TagCost

/-!
Re-use exactly the legal orders and exactly the same two-price tree.
Group packet series by actual successive starting zones. The suffix
does not inherit another freely chosen initial state.
-/
noncomputable section
namespace D0.Bias
open D0.ScenePrice D0.Stationary

variable {Ω : Type} {d L : ℕ} {p r k : ℝ}

theorem Stream.terminal (b : Stream d Ω) (y : Ω) (n : ℕ) :
    otherEnd d n (b.loc y) (b.collect n y) = b.loc (b.jump^[n] y) := by
  have e {s t : Zone} (m : ℕ) (g : s=t) (u : Packet d m s) :
      otherEnd d m t (g ▸ u) = otherEnd d m s u := by subst t; rfl
  induction n generalizing y with
  | zero => rfl
  | succ n ih =>
    rw [Stream.collect, otherEnd]
    exact (e n (b.link y) _).trans (ih _)

abbrev Group (d L : ℕ) (s : Zone) := Packet d (steps L) s
def last (d L : ℕ) (s : Zone) (u : Group d L s) := otherEnd d (steps L) s u

def Series (d L : ℕ) : ℕ → Zone → Type
  | 0, _ => Unit
  | n+1,s => (u : Group d L s) × Series d L n (last d L s u)

@[implicit_reducible] def seriesFinite (d L : ℕ) :
    (n : ℕ) → (s : Zone) → Fintype (Series d L n s)
  | 0, _ => (inferInstance : Fintype Unit)
  | n+1, s => by
    letI := fun u : Group d L s => seriesFinite d L n (last d L s u)
    exact (inferInstance : Fintype ((u : Group d L s) × Series d L n (last d L s u)))

scoped instance (d L n : ℕ) (s : Zone) : Fintype (Series d L n s) := seriesFinite d L n s

theorem split_series (d L n : ℕ) (s : Zone) (z : Series d L (n+1) s → ℝ) :
    (∑ h, z h) = ∑ u : Group d L s, ∑ t : Series d L n (last d L s u), z ⟨u,t⟩ := by
  let e : ((u : Group d L s) × Series d L n (last d L s u)) ≃ Series d L (n+1) s :=
    Equiv.refl _
  rw [← Equiv.sum_comp e z,Fintype.sum_sigma]
  rfl

variable (t : Dictionary d L) (ok : ∀ s, Knows (t s))

def total : (n : ℕ) → (s : Zone) → Series d L n s → ℕ
  | 0,_,_ => 0
  | n+1,s,w => least (t s) (ok s) w.1 + total n (last d L s w.1) w.2

theorem few {q : ℝ} (pos : 0 < q) (gold : q+q^2=1) (n : ℕ) (s : Zone) :
    ∑ a, q^(total t ok n s a) ≤ (q^2)^n := by
  induction n generalizing s with
  | zero =>
    have one : Fintype.card (Series d L 0 s) = 1 :=
      (Fintype.card_congr (Equiv.refl (Series d L 0 s) : Series d L 0 s ≃ Unit)).trans
        Fintype.card_unit
    simp [total,one]
  | succ n ih =>
    rw [split_series]
    apply le_trans (b:=∑ u, q^(least (t s) (ok s) u) * (q^2)^n)
    · refine Finset.sum_le_sum fun u _ => ?_
      simp only [total,pow_add,← Finset.mul_sum]
      exact mul_le_mul_of_nonneg_left (ih _) (by positivity)
    · rw [← Finset.sum_mul,pow_succ' (q^2) n]
      exact mul_le_mul_of_nonneg_right (tagged_kraft pos gold (t s) (ok s)) (by positivity : 0 ≤ (q^2)^n)

namespace Shipping
variable (a : Shipping d L Ω)
def Linked := ∀ y, a.loc (a.T y) = last d L (a.loc y) (a.issue y)

def trace (e : a.Linked) : (n : ℕ) → (y : Ω) → Series d L n (a.loc y)
  | 0,_ => ()
  | n+1,y => ⟨a.issue y,(e y) ▸ trace e n (a.T y)⟩

theorem sum (e : a.Linked) (n : ℕ) (y : Ω) :
    total t ok n (a.loc y) (a.trace e n y) =
      ∑ i ∈ Finset.range n, least (t (a.loc (a.T^[i] y))) (ok _) (a.issue (a.T^[i] y)) := by
  have cast {s z : Zone} (m : ℕ) (g : s=z) (u : Series d L m s) :
      total t ok m z (g ▸ u) = total t ok m s u := by subst z; rfl
  induction n generalizing y with
  | zero => simp [total]
  | succ n ih =>
    rw [trace,total,Finset.sum_range_succ']
    simp only [Function.iterate_succ_apply,Function.iterate_zero_apply]
    rw [cast n (e y) (a.trace e n (a.T y)),ih,add_comm]

theorem last_cost (e : a.Linked) (n : ℕ) (y : Ω) (slots : ℕ → ℝ)
    (yes : a.Replay t y n slots) :
    (total t ok (n+1) (a.loc (a.T (a.T y))) (a.trace e (n+1) (a.T (a.T y))):ℝ) ≤
      slots n := by
  obtain ⟨w,paid⟩ := yes
  apply le_trans _ (paid n le_rfl).1
  rw [sum,tape_length]
  apply Nat.cast_le.mpr
  exact Finset.sum_le_sum fun i hi =>
    least_paid (ok _) (paid i (Nat.le_of_lt_succ (Finset.mem_range.mp hi))).2

end Shipping

#print axioms Stream.terminal
#print axioms few
#print axioms Shipping.sum
#print axioms Shipping.last_cost

end D0.Bias
