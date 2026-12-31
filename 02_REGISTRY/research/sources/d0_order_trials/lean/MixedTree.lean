import TwoPrices

/-!
One fixed binary decoder for two different deadlines. No uncharged
mode flag. All early and late outputs can be specified in advance.
-/
noncomputable section
namespace D0.TwoPrices
open D0.JointTest D0.OneReader D0.Addressed
open scoped Classical

variable {Q A : Type}

theorem full (b : ℕ) (f : ℕ → Q → Prop) :
    ∃ t : Ticket Q, t.work ≤ b ∧ ∀ i < cap b, Fits (f i) t b := by
  obtain ⟨t,h,all⟩ := D0.ScenePrice.full_tree b f
  exact ⟨t,h,fun i hi => sufficient_slots t h (all i hi)⟩

/-- Split all short items first, then distribute the remaining items
among the residual capacities. No assumption on their probabilities. -/
theorem mixed (b d n m : ℕ) (f g : ℕ → Q → Prop)
    (gap : 0 < d)
    (short : n ≤ cap b) (room : m + n*cap d ≤ cap (b+d)) :
    ∃ t : Ticket Q, t.work ≤ b+d ∧ (∀ i < n, Fits (f i) t b) ∧
      (∀ i < m, Fits (g i) t (b+d)) := by
  induction b using Nat.twoStepInduction generalizing n m f g with
  | zero =>
    rw [Nat.zero_add] at room ⊢
    rw [show cap 0 = 1 by rfl] at short
    by_cases h : n=0
    · obtain ⟨t,w,s⟩ := full d g
      exact ⟨t,w,by simp [h],fun i hi => s i (by omega)⟩
    · have one : n=1 := by omega
      rw [one,one_mul] at room
      refine ⟨.stop (f 0),Nat.zero_le _,?_,by intro i hi; omega⟩
      intro i hi
      rw [show i=0 by omega]
      exact fun _ => Iff.rfl
  | one =>
    rw [show cap 1=1 by rfl] at short
    by_cases h : n=0
    · obtain ⟨t,w,s⟩ := full (1+d) g
      exact ⟨t,w,by simp [h],fun i hi => s i (by omega)⟩
    · have one : n=1 := by omega
      rw [one,one_mul,show 1+d=d-1+2 by omega,plus,show d-1+1=d by omega] at room
      obtain ⟨t,w,s⟩ := full (d-1) g
      refine ⟨.fork (.stop (f 0)) t,?_,?_,?_⟩
      · simp only [Ticket.work,max_le_iff]
        omega
      · intro i hi
        rw [show i=0 by omega]
        exact .inl ⟨le_rfl,fun _ => Iff.rfl⟩
      · intro i hi
        refine .inr ⟨by omega,?_⟩
        rw [show 1+d-2=d-1 by omega]
        exact s i (by omega)
  | more b ih ir =>
    let nL := min n (cap (b+1))
    let nR := n-nL
    let mL := min m (cap (b+1+d)-nL*cap d)
    let mR := m-mL
    rw [plus] at short
    have nl : nL ≤ cap (b+1) := min_le_right _ _
    have nr : nR ≤ cap b := by unfold nR nL; omega
    have ln : nL * cap d ≤ cap (b+1+d) :=
      (Nat.mul_le_mul_right _ nl).trans (prod _ _)
    have rn : nR * cap d ≤ cap (b+d) :=
      (Nat.mul_le_mul_right _ nr).trans (prod _ _)
    have ml : mL + nL * cap d ≤ cap (b+1+d) := by unfold mL; omega
    have mr : mR + nR * cap d ≤ cap (b+d) := by
      rw [show b+2+d=b+d+2 by omega,plus, show b+d+1=b+1+d by omega,
        show n=nL+nR by unfold nR nL; omega, add_mul] at room
      unfold mR mL
      omega
    obtain ⟨l,lw,lf,lg⟩ := ir nL mL f g nl ml
    obtain ⟨r,rw',rf,rg⟩ := ih nR mR (fun i => f (nL+i)) (fun i => g (mL+i)) nr mr
    refine ⟨.fork l r,?_,?_,?_⟩
    · rw [Ticket.work,max_le_iff]
      omega
    · intro i hi
      by_cases left : i < nL
      · exact .inl ⟨by omega,lf i left⟩
      · refine .inr ⟨by omega,?_⟩
        have z := rf (i-nL) (by unfold nR; omega)
        rw [Nat.add_sub_of_le (by omega : nL ≤ i)] at z
        exact z
    · intro i hi
      by_cases left : i < mL
      · refine .inl ⟨by omega,?_⟩
        rw [show b+2+d-1=b+1+d by omega]
        exact lg i left
      · refine .inr ⟨by omega,?_⟩
        have z := rg (i-mL) (by unfold mR; omega)
        rw [Nat.add_sub_of_le (by omega : mL ≤ i)] at z
        rw [show b+2+d-2=b+d by omega]
        exact z

theorem afford_more {f : Q → Prop} {t : Ticket Q} {x y : ℕ}
    (h : Fits f t x) (c : x ≤ y) : Fits f t y := by
  induction t generalizing x y with
  | stop g => exact h
  | fork t u ht hu =>
    rcases h with h|h
    · exact .inl ⟨by omega,ht h.2 (by omega)⟩
    · exact .inr ⟨by omega,hu h.2 (by omega)⟩

/-- Sharp iff, including one common reader and different per-job costs. -/
theorem criterion [Fintype A] {ask : A → Q → Prop}
    (sep : Separates ask) (S : Finset A) (b d : ℕ) (gap : 0 < d) :
    (∃ t : Ticket Q, t.work ≤ b+d ∧ (∀ x, Fits (ask x) t (b+d)) ∧
         (∀ x ∈ S, Fits (ask x) t b)) ↔
    S.card ≤ cap b ∧ Fintype.card A + S.card*(cap d-1) ≤ cap (b+d) := by
  constructor
  · rintro ⟨t,_,h,e⟩
    exact necessary sep t b d h S e
  · rintro ⟨sm,rm⟩
    have space : (Sᶜ : Finset A).card + S.card * cap d ≤ cap (b+d) := by
      have pos := positive d
      rw [Finset.card_compl]
      rw [Nat.mul_sub,mul_one] at rm
      have low : S.card ≤ S.card*cap d := by simpa using Nat.mul_le_mul_left S.card pos
      have num := Finset.card_le_univ S
      omega
    let f := fun (s : Finset A) (i : ℕ) =>
      if h : i < s.card then ask ((Fintype.equivFinOfCardEq (Fintype.card_coe s)).symm ⟨i,h⟩)
      else fun _ => False
    have label : ∀ (s : Finset A) (x : A), x ∈ s → ∃ i < s.card, f s i = ask x := by
      intro s x hx
      let v := Fintype.equivFinOfCardEq (Fintype.card_coe s)
      refine ⟨(v ⟨x,hx⟩).val,(v ⟨x,hx⟩).isLt,?_⟩
      change (if h : (v ⟨x,hx⟩).val < s.card then
        ask (v.symm ⟨(v ⟨x,hx⟩).val,h⟩) else fun _ => False) = ask x
      rw [dif_pos (v ⟨x,hx⟩).isLt, Fin.eta, v.symm_apply_apply]
    obtain ⟨t,w,i,j⟩ := mixed b d _ _ (f S) (f Sᶜ) gap sm space
    have short : ∀ x ∈ S, Fits (ask x) t b := by
      intro x hx
      obtain ⟨k,hk,e⟩ := label S x hx
      exact e ▸ i k hk
    refine ⟨t,w,?_,short⟩
    intro x
    by_cases h : x ∈ S
    · exact afford_more (short x h) (by omega)
    · obtain ⟨k,hk,e⟩ := label Sᶜ x (Finset.mem_compl.mpr h)
      exact e ▸ j k hk

#print axioms mixed
#print axioms criterion
end D0.TwoPrices
