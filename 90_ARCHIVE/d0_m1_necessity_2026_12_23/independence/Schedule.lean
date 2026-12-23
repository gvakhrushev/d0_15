import Work

/-! One interface for (a) a constant charge on the variable fixed
lists, (b) controlled imbalances. Every enormous common term in the
determinant has to be the same at both ends. Heat variation is retained. -/
namespace D0.Independent.Charge
noncomputable section

structure Tariff (A X : Type) [Fintype A] where
  rate : A → ℝ
  amount : A → Finset X → ℝ
  lo : ℝ
  pos : 0 < lo
  positive : ∀ a, lo ≤ rate a
  debt : A → ℝ
  excess : ℝ
  nonneg : 0 ≤ excess
  bound : (∑ a, debt a) ≤ Fintype.card A * excess
  test : ∀ a z w, |amount a w - amount a z -
    ((w.card : ℝ) - z.card) * rate a| ≤ debt a

/-- The first option has exactly zero debt, including at finite width. -/
def exactFee {A X : Type} [Fintype A] (r : A → ℝ)
    (lo : ℝ) (pos : 0 < lo) (h : ∀ a, lo ≤ r a) : Tariff A X where
  rate := r
  amount a z := z.card * r a
  lo := lo
  pos := pos
  positive := h
  debt _ := 0
  excess := 0
  nonneg := le_rfl
  bound := by simp
  test := by intros; simp [sub_mul]

structure Schedule where
  A : Type
  X : Type
  [addresses : Fintype A]
  [occupied : Nonempty A]
  fee : Tariff A X
  κ : ℝ
  count : 0 < κ
  U : ℝ
  unit : 0 < U
  step : ℝ
  resolution : 0 < step
  cell : ℝ
  volume : 0 < cell
  H : ℝ

attribute [instance] Schedule.addresses Schedule.occupied

namespace Schedule
variable (p : Schedule)

def rate (a : p.A) := p.fee.rate a
def total := ∑ a, p.rate a
def weight (a : p.A) := p.cell * p.rate a / p.total
def gain := p.κ * p.total * p.U * p.step / p.cell
def budget (a : p.A) := p.H + p.κ * p.fee.debt a

theorem strict (a : p.A) : 0 < p.rate a := p.fee.pos.trans_le (p.fee.positive a)

theorem effective : (Fintype.card p.A : ℝ) * p.fee.lo ≤ p.total := by
  simpa [total, rate] using (Finset.sum_le_sum (s := Finset.univ) fun a _ => p.fee.positive a)

theorem found : 0 < p.total := Finset.sum_pos (fun a _ => p.strict a) Finset.univ_nonempty

theorem scale : 0 < p.gain :=
  div_pos (mul_pos (mul_pos (mul_pos p.count p.found) p.unit) p.resolution) p.volume

theorem exact_weight : ∑ a, p.weight a = p.cell := by
  simp only [weight,← Finset.sum_div,← Finset.mul_sum]
  exact mul_div_cancel_right₀ _ p.found.ne'

theorem budget_sum : ∑ a, p.budget a ≤
    Fintype.card p.A * (p.H + p.κ * p.fee.excess) := by
  simp only [budget,Finset.sum_add_distrib,Finset.sum_const,Finset.card_univ,
    nsmul_eq_mul,← Finset.mul_sum]
  linarith only [mul_le_mul_of_nonneg_left p.fee.bound p.count.le]

def charged (a : p.A) (z : Finset p.X) := p.κ * p.fee.amount a z

theorem estimate (a : p.A) (s t : Finset p.X) (heat : ℝ) (h : |heat| ≤ p.H) :
    |heat - (p.charged a t - p.charged a s) +
      p.κ * p.rate a * ((t.card:ℝ) - s.card)| ≤ p.budget a := by
  let e := p.fee.amount a t - p.fee.amount a s -
    ((t.card : ℝ) - s.card) * p.rate a
  have loss : |e| ≤ p.fee.debt a := p.fee.test a s t
  have eq : heat - (p.charged a t - p.charged a s) +
      p.κ*p.rate a*((t.card:ℝ) - s.card) = heat - p.κ*e := by
    unfold charged e
    ring
  rw [eq,budget]
  apply (abs_sub _ _).trans
  rw [abs_mul,abs_of_pos p.count]
  exact add_le_add h (mul_le_mul_of_nonneg_left loss p.count.le)

end Schedule
end
end D0.Independent.Charge
