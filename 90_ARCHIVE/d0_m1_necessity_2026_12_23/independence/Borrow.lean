import Cascade
import ReceiptLimit

/-! A complete guessing test along a path of changing finite width.
Neither preassigned bit positions nor an independent memory are required. -/
namespace D0.Independent
open scoped BigOperators
noncomputable section
namespace Guess

def rates (a : ℕ → ℝ) (k : ℕ) : ℕ → List ℝ
  | 0 => []
  | n+1 => a (n+k) :: rates a k n

theorem product (a : ℕ → ℝ) (k n : ℕ) :
    (rates a k n).prod = ∏ i ∈ Finset.range n, a (i+k) := by
  induction n with
  | zero => simp [rates]
  | succ n ih => rw [rates,List.prod_cons,ih,Finset.prod_range_succ,mul_comm]

theorem legal {a : ℕ → ℝ} (h : ∀ i, 0 ≤ a i ∧ a i ≤ 1) (k n : ℕ) :
    ∀ v ∈ rates a k n, 0 ≤ v ∧ v ≤ 1 := by
  induction n with
  | zero => simp [rates]
  | succ n ih => simpa [rates] using And.intro (h (n+k)) ih

def joint (m : ℕ → ℕ) (a : ℕ → ℝ) (g : Meter) :=
  ∃ k : ℕ, ∃ d : ℝ, 0 < d ∧ ∀ n : ℕ,
    reads (m (n+k)) (|g.mark (n+k)| :: rates a k n) d

theorem reading {m : ℕ → ℕ} (pos : ∀ k, 0 < m k) {a : ℕ → ℝ}
    (norm : ∀ i, 0 ≤ a i ∧ a i ≤ 1) (g : Meter) :
    joint m a g ↔ g.response a := by
  have e (k n : ℕ) (d : ℝ) :
      reads (m (n+k)) (|g.mark (n+k)| :: rates a k n) d ↔
      d ≤ |(∏ i ∈ Finset.range n, a (i+k)) * g.mark (n+k)| := by
    have l : ∀ v ∈ |g.mark (n+k)| :: rates a k n, 0 ≤ v ∧ v ≤ 1 := by
      simp only [List.forall_mem_cons]
      exact ⟨⟨abs_nonneg _,g.bounded _⟩,legal norm k n⟩
    rw [exact_score (pos _) l,List.prod_cons,product,abs_mul,
      abs_of_nonneg (Finset.prod_nonneg (fun i _ => (norm (i+k)).1)),mul_comm]
  simp only [joint,Meter.response,e]

end Guess

namespace Signal
variable {J : ℕ → Type} [∀ n, Fintype (J n)] {y : ∀ n, J n → ℝ}
  {z : ∀ n, Volume (J n) (y n)} (e : ∀ n, Layout (z n)) (g : Meter)
  (m : ℕ → ℕ)

def occupied :=
  ∃ p : ∀ n, (z n).Plan, Guess.joint m (fun i => (e i).available (p i)) g

theorem borrow (pos : ∀ k, 0 < m k) :
    occupied e g m ↔ retained e g := by
  have r (p : ∀ n, (z n).Plan) :=
    Guess.reading pos (a := fun i => (e i).available (p i))
      (fun i => ⟨((e i).limits _).1,((e i).limits _).2.1⟩) g
  constructor
  · rintro ⟨p,h⟩
    refine ⟨p,fun n => (e n).decoder (p n),?_⟩
    simpa only [Layout.optimal] using (r p).mp h
  rintro ⟨p,f,k,d,hd,b⟩
  refine ⟨p,(r p).mpr ⟨k,d,hd,fun n => ?_⟩⟩
  have v := b n
  rw [abs_mul,Finset.abs_prod] at v ⊢
  exact le_trans v (mul_le_mul_of_nonneg_right
    (Finset.prod_le_prod (fun i _ => abs_nonneg _) (fun i _ =>
      ((e (i+k)).upper _ _).trans (le_abs_self _))) (abs_nonneg _))

theorem characterization (pos : ∀ k, 0 < m k) (unit : g.scale) :
    occupied e g m ↔ Summable (fun n => (z n).load) ∧ g.finite :=
  (borrow e g m pos).trans (equivalent e g unit)

end Signal
end
end D0.Independent
