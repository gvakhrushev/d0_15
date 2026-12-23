import GRFinish

/-! The same wiring for every old address and for every field version.
The averaging variable is a finite *choice of design*. The actual trace
never averages different executions of a field. A pre-existing tariff can
read all the old signs. It can even select from a list after the design
has been fixed. This is where unconstrained redesign of the tariff fails. -/
namespace D0.Independent.Charge
open D0GRExecution
noncomputable section

abbrev Columns (I X : Type) := X × (I → X)
abbrev Table (I X : Type) := (I → Bool) → X → ℝ
variable {I X J : Type} [Fintype I] [DecidableEq I] [AddCommGroup X] [Fintype X] [Fintype J]

def shift (u : I → X) (t : I → Bool) := old_read t (0,u)
def cost (u : I → X) (f : Table I X) :=
  ∑ x, |∑ t, f t (x + shift u t)|

/-- All candidate base translations give the same total over x.
No constant column and no old control bits have to be installed. -/
theorem translate (v : Columns I X) (f : Table I X) :
    (∑ x, |∑ t, f t (x + old_read t v)|) = cost v.2 f := by
  unfold cost
  apply Fintype.sum_equiv (Equiv.addRight v.1)
  intro x
  simp [shift,old_read,add_assoc]

theorem average (f : Table I X) (zero : ∀ t, ∑ y, f t y = 0)
    (bounded : ∀ t y, |f t y| ≤ 1) :
    (∑ v : Columns I X, cost v.2 f) ≤ ∑ _ : Columns I X,
      (Fintype.card X : ℝ) * Real.sqrt (Fintype.card (I → Bool)) := by
  let F : Unit → Columns I X → Table I X := fun _ _ => f
  have e (x : X) := full_charge_bound (fun v : Columns I X => v) F
    (fun _ _ t => zero t) (fun _ _ v => ⟨Equiv.addRight v,fun _ => ⟨rfl,rfl,rfl⟩⟩)
    1 zero_le_one (fun _ t y => by simpa [F] using bounded t y) x
  simp only [← translate]
  rw [Finset.sum_comm]
  calc
    _ ≤ ∑ _ : X, (Fintype.card (Columns I X) : ℝ) *
        Real.sqrt (Fintype.card (I → Bool)) * 1 :=
      Finset.sum_le_sum fun x _ => by simpa [F] using e x
    _ = _ := by simp only [Finset.sum_const,Finset.card_univ,nsmul_eq_mul]; ring

/-- j can include the entire old address, a possible tariff and a price
class. The chosen coefficients are common to all j, never selected by x. -/
theorem design (f : J → Table I X) (zero : ∀ j t, ∑ y, f j t y = 0)
    (bounded : ∀ j t y, |f j t y| ≤ 1) :
    ∃ u : I → X, (∑ j, cost u (f j)) ≤
      Fintype.card J * (Fintype.card X * Real.sqrt (Fintype.card (I → Bool))) := by
  classical
  let B := Fintype.card X * Real.sqrt (Fintype.card (I → Bool))
  have h : (∑ v : Columns I X, ∑ j, cost v.2 (f j)) ≤
      ∑ _ : Columns I X, Fintype.card J * B := by
    rw [Finset.sum_comm]
    apply (Finset.sum_le_sum (s := Finset.univ)
      (fun j _ => average (f j) (zero j) (bounded j))).trans
    simp only [Finset.sum_const,Finset.card_univ,nsmul_eq_mul,B]
    ring_nf
    exact le_rfl
  obtain ⟨v,_,p⟩ := Finset.exists_le_of_sum_le Finset.univ_nonempty h
  exact ⟨v.2,p⟩

end
end D0.Independent.Charge
