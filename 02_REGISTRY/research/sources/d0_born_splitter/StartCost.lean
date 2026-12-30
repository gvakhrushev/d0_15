import Sharp

/-! Closed form at the initial stop. The lower bound is independent
of all probabilities away from the tested stops in the premises. -/
set_option autoImplicit false
noncomputable section
open Finset MeasureTheory
namespace D0Audit.Splitter
variable {I H Ω : Type} [Fintype I] [DecidableEq I] {z : I → ℂ} {a : I}

theorem basis_digit (n : ℕ) : digit n 1 = (3:ℤ)^n ∧ digit n 0 = 0 := by
  have v := cell_int (n := n) (u := 1) 1 (by simpa using halfCell_pos n)
  have w := cell_int (n := n) (u := 0) 0 (by simpa using halfCell_pos n)
  exact ⟨by simpa using v,by simpa using w⟩

omit [Fintype I] in
theorem start_allot (basis : ∀ j, z j = if j = a then 1 else 0) (n : ℕ) :
    allot I n (record n z) a = (2 * 3^n - 1)^2 := by
  obtain ⟨one,zero⟩ := basis_digit n
  simp [allot,record,basis,one,zero,inner,abs_of_pos (by positivity : (0:ℤ) < 3^n)]
  norm_cast

theorem start_cap (basis : ∀ j, z j = if j = a then 1 else 0) (n : ℕ) :
    ∑ j ∈ univ.erase a, cap I n (record n z) j = 2 * (Fintype.card I - 1) := by
  have eq (j : I) (hj : j ∈ univ.erase a) : cap I n (record n z) j = 2 := by
    simp [cap,record,basis,(mem_erase.mp hj).1,(basis_digit n).2,outer]
  rw [sum_congr rfl eq, sum_const, smul_eq_mul, card_erase_of_mem (mem_univ a),card_univ,mul_comm]

theorem capacity_diff (k : ℕ) (pos : 0 < k) : k^2 - (k-1)^2 = 2*k-1 := by
  obtain ⟨v,hv⟩ := Nat.exists_eq_succ_of_ne_zero pos.ne'
  rw [hv,Nat.succ_sub_one,Nat.succ_eq_add_one,add_sq]
  omega

def waiting (m n : ℕ) := min (4 * 3^n - 1) (2*(m-1))

theorem start_waiting (basis : ∀ j, z j = if j = a then 1 else 0) (n : ℕ) :
    budget n - optimal I n (record n z) a = waiting (Fintype.card I) n := by
  unfold optimal waiting
  rw [start_allot basis,start_cap basis]
  have d := capacity_diff (2*3^n) (by positivity)
  have e : (2 * 3^n - 1)^2 ≤ budget n :=
    Nat.pow_le_pow_left (Nat.sub_le _ _) 2
  unfold budget at *
  omega

theorem three_waiting (n : ℕ) : waiting 3 n = if n = 0 then 3 else 4 := by
  rcases n with _|n
  · rfl
  have pos : 0 < 3^n := by positivity
  unfold waiting
  rw [pow_succ, if_neg (Nat.succ_ne_zero n)]
  omega

namespace Device.Protocol
variable [MeasurableSpace Ω] {μ : Measure Ω} [IsProbabilityMeasure μ] {D : Device I H}
  {t p : ℝ} (P : D.Protocol μ) (r : D.Routing t p)

theorem start_lower_bound (G : D.Golden t p) (start : P.Finishes r.start)
    (mid : P.Finishes r.tie) (yes : D.out r.start r.a = 1)
    (order : D.out r.tie r.a ≤ D.out r.tie r.b) (n : ℕ) :
    (waiting (Fintype.card I) n : ℝ) / (budget n : ℝ) ≤ 1 - μ.real (P.stopped r.start n) := by
  have null : μ.real {ω | P.result r.start ω = r.a}ᶜ = 0 := by
    rw [measureReal_compl (P.event _ _),probReal_univ,← P.law,yes,sub_self]
  have full := measureReal_inter_add_diff (P.event r.start r.a)
    (measure_ne_top μ (P.stopped r.start n))
  have zero := measureReal_mono_null (Set.diff_subset_compl (P.stopped r.start n) _) null
  rw [zero,add_zero] at full
  have bound := P.optimal_bound r G start mid yes order
    (integral_cell (r.made_start.integral G.root G.square) n) r.a
  rw [full,paid] at bound
  have enough := (single_le_sum (s := univ) (f := optimal I n (record n (D.amp r.start)))
    (fun _ _ => Nat.zero_le _) (mem_univ r.a)).trans (optimal_capacity (D.unit r.start) n)
  have pos : 0 < (budget n : ℝ) := by exact_mod_cast budget_pos n
  rw [← start_waiting r.initial n,Nat.cast_sub enough,sub_div,div_self pos.ne']
  linarith

end Device.Protocol
end D0Audit.Splitter
