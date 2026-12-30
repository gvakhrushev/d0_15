import TwoCounters

/-!
The converse test accepts arbitrary old strings. The tariff used by the
old reader is now its true shortest successful representation. Verify
Kraft for those costs, including unused leaves and repeated outputs.
-/
noncomputable section
namespace D0.Bias
open D0.OneReader D0.JointTest
open scoped Classical

variable {A : Type} {g : A → Prop} {t : Ticket A} {w : List Bool}

theorem parsed (e : parse t w = some (g,[])) :
    Fits g t w.length := by
  induction t generalizing w with
  | stop r =>
    simp only [parse,Option.some.injEq,Prod.mk.injEq] at e
    rw [e.1]
    exact fun _ => Iff.rfl
  | fork u v l r =>
    match w with
    | [] => cases e
    | false::z => exact .inl ⟨by simp,by simp only [List.length_cons,Nat.add_sub_cancel]; exact l e⟩
    | [true] => cases e
    | true::true::z => cases e
    | true::false::z => exact .inr ⟨by simp,by rw [show (true::false::z).length-2=z.length by simp]; exact r e⟩

def Knows (t : Ticket A) := ∀ a : A, ∃ n, Fits (fun x => a=x) t n

def least (t : Ticket A) (k : Knows t) (a : A) := Nat.find (k a)+2

theorem least_paid (k : Knows t) {a : A}
    (sent : ∀ tail, tagged t (w ++ tail) = some ((fun q => a=q),tail)) :
    least t k a ≤ w.length := by
  specialize sent []
  rw [List.append_nil] at sent
  match w with
  | [] => cases sent
  | false::_ => cases sent
  | [true] => cases sent
  | true::true::_ => cases sent
  | true::false::v =>
    have ok := parsed (t:=t) (w:=v) (g:=fun q => a=q) sent
    exact Nat.add_le_add_right (Nat.find_min' (k a) ok) 2

theorem least_word (k : Knows t) (a : A) :
    ∃ w : List Bool, w.length = least t k a ∧
    ∀ tail, tagged t (w ++ tail) = some ((fun q => a=q),tail) := by
  obtain ⟨w,len,read⟩ := path (Nat.find_spec (k a))
  have h : ∀ tail, tagged t ((true::false::w) ++ tail) = some ((fun q => a=q),tail) :=
    by simp [tagged,read]
  exact ⟨true::false::w,le_antisymm (Nat.add_le_add_right len 2) (least_paid k h), h⟩

theorem kraft {q : ℝ} (pos : 0 < q) (gold : q+q^2=1)
    (t : Ticket A) (c : A → ℕ) (S : Finset A)
    (fits : ∀ a ∈ S, Fits (fun x => a=x) t (c a)) :
    ∑ a ∈ S, q^(c a) ≤ 1 := by
  induction t generalizing S c with
  | stop g =>
    have ub : q ≤ 1 := by linarith [sq_nonneg q]
    have two : S.card ≤ 1 := Finset.card_le_one.mpr (by
      intro a ha b hb
      exact ((fits a ha) b).mp (((fits b hb) b).mpr rfl))
    apply le_trans (Finset.sum_le_sum (fun a _ => pow_le_one₀ pos.le ub (n:=c a)))
    simpa using (show (S.card : ℝ) ≤ 1 by exact_mod_cast two)
  | fork u v l r =>
    let pred := fun a => 1 ≤ c a ∧ Fits (fun x => a=x) u (c a-1)
    have L : ∑ a ∈ S.filter pred, q^(c a) ≤ q := by
      have a := l (fun a => c a-1) (S.filter pred)
        (fun a h => (Finset.mem_filter.mp h).2.2)
      apply le_trans _ (mul_le_of_le_one_right pos.le a)
      rw [Finset.mul_sum]
      apply le_of_eq
      refine Finset.sum_congr rfl (fun a h => ?_)
      rw [← pow_succ',Nat.sub_add_cancel (Finset.mem_filter.mp h).2.1]
    have R : ∑ a ∈ S.filter (fun a => ¬pred a), q^(c a) ≤ q^2 := by
      have yes (a : A) (e : a ∈ S.filter (fun x => ¬pred x)) :
          2 ≤ c a ∧ Fits (fun x => a=x) v (c a-2) := by
        obtain ⟨ha,no⟩ := Finset.mem_filter.mp e
        exact (fits a ha).resolve_left no
      have b := r (fun a => c a-2) _ (fun a h => (yes a h).2)
      apply le_trans _ (mul_le_of_le_one_right (sq_nonneg q) b)
      rw [Finset.mul_sum]
      apply le_of_eq
      refine Finset.sum_congr rfl (fun a h => ?_)
      rw [mul_comm,← pow_add,Nat.sub_add_cancel (yes a h).1]
    rw [← Finset.sum_filter_add_sum_filter_not S pred]
    exact (add_le_add L R).trans gold.le

theorem tagged_kraft [Fintype A] {q : ℝ} (pos : 0 < q) (gold : q+q^2=1)
    (t : Ticket A) (k : Knows t) :
    ∑ a, q^(least t k a) ≤ q^2 := by
  simp only [least,pow_add,← Finset.sum_mul]
  exact mul_le_of_le_one_left (sq_nonneg q)
    (kraft pos gold t _ _ (fun a _ => Nat.find_spec (k a)))

#print axioms parsed
#print axioms least_paid
#print axioms least_word
#print axioms kraft
#print axioms tagged_kraft

end D0.Bias
