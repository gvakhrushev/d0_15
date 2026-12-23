import Guess

/-! Count ALL old labels at once. Across a failed cut the receiver
may still have an arbitrary m-state register. The alphabet at a later
cut need not be the same one. Rates are listed last link first. -/
namespace D0.Independent.Guess
noncomputable section

inductive Via (m : ℕ) (I : Type) :
    {Y : Type} → [Fintype Y] → List ℝ → Law I Y → Prop where
  | start {Y : Type} [Fintype Y] (A : Law I Y) : Via m I [] A
  | step {Y Z : Type} [Fintype Y] [Fintype Z] {s : List ℝ} {A : Law I Y}
      (h : Via m I s A) {q : ℝ} (l : 0 ≤ q) (u : q ≤ 1)
      (B E : Law Y Z) (b : E.bound m) :
      Via m I (q :: s) (A.chain (Law.blend q l u B E))

variable {I Y : Type} [Fintype I] [Fintype Y] {m : ℕ}
  {s : List ℝ} {A : Law I Y}

theorem Via.size (h : Via m I s A) :
    A.bound (m + (Fintype.card I - (m:ℝ))*s.prod) := by
  induction h with
  | start A =>
    apply A.input.mono
    rw [List.prod_nil]
    linarith
  | step _ l u B E b ih =>
    apply (Law.lottery _ _ l u B E ih b).mono
    rw [List.prod_cons]
    exact le_of_eq (by ring)

theorem Via.limit (h : Via m I s A) (size : Fintype.card I = 2*m) :
    A.bound (m*(1+s.prod)) := by
  apply h.size.mono
  rw [size]
  push_cast
  exact le_of_eq (by ring)

/-- The receiver guesses an entire uniformly chosen old record. -/
abbrev Word (m : ℕ) := Fin m × Bool

def reads (m : ℕ) (s : List ℝ) (d : ℝ) :=
  ∃ A : Law (Word m) (Word m), Via m (Word m) s A ∧
    (m:ℝ)*(1+d) ≤ ∑ i, A.p i i

theorem count (m : ℕ) : Fintype.card (Word m) = 2*m := by simp [Word,mul_comm]

theorem upper (p : 0 < m) {d : ℝ} (h : reads m s d) : d ≤ s.prod := by
  obtain ⟨A,a,w⟩ := h
  have top := w.trans (A.score (a.limit (count m)))
  exact le_of_add_le_add_left (le_of_mul_le_mul_left top (Nat.cast_pos.mpr p))

/-- In the erased part of the sharp code the old register is carried
and the remaining decision is made by an independent fair coin. -/
def idle (m : ℕ) : Law (Word m) (Word m) where
  p x y := if x.1 = y.1 then 1/2 else 0
  pos x y := by split <;> norm_num
  unit x := by
    rw [Fintype.sum_prod_type]
    simp
    try norm_num

def keep (m : ℕ) : Law (Word m) (Word m) where
  p x y := if x = y then 1 else 0
  pos x y := by split <;> norm_num
  unit x := by simp

theorem idle_size (m : ℕ) : (idle m).bound m := by
  refine ⟨fun _ => 1/2,fun x y => ?_,?_⟩
  · simp only [idle]
    split <;> norm_num
  rw [Finset.sum_const, Finset.card_univ, count, nsmul_eq_mul]
  push_cast
  linarith

def preserves (A : Law (Word m) (Word m)) (d : ℝ) :=
  (∀ i j, i.1 ≠ j.1 → A.p i j = 0) ∧ ∀ i, A.p i i = (1+d)/2

theorem update {A : Law (Word m) (Word m)} {d q : ℝ}
    (h : preserves A d) (l : 0 ≤ q) (u : q ≤ 1) :
    preserves (A.chain (Law.blend q l u (keep m) (idle m))) (q*d) := by
  constructor
  · intro i j a
    apply Finset.sum_eq_zero
    intro w _
    by_cases r : i.1 = w.1
    · have f : w.1 ≠ j.1 := r ▸ a
      have g : w ≠ j := fun e => f (congrArg Prod.fst e)
      simp [Law.blend,keep,idle,f,g]
    rw [h.1 i w r,zero_mul]
  intro i
  have eq (w : Word m) : A.p i w * (Law.blend q l u (keep m) (idle m)).p w i =
      (if w = i then q * A.p i i else 0) + A.p i w*((1-q)/2) := by
    by_cases e : w = i
    · subst w
      simp [Law.blend,keep,idle]
      ring
    by_cases f : i.1 = w.1
    · simp only [Law.blend,keep,idle, if_neg e, if_pos f.symm]
      ring
    simp [h.1 i w f,e]
  simp only [Law.chain,eq,Finset.sum_add_distrib,← Finset.sum_mul,A.unit,h.2]
  simp
  ring

theorem possible (m : ℕ) (q : ∀ v ∈ s, 0 ≤ v ∧ v ≤ 1) :
    ∃ A : Law (Word m) (Word m), Via m (Word m) s A ∧ preserves A s.prod := by
  induction s with
  | nil =>
    refine ⟨keep m,.start _,fun i j h => ?_,fun i => ?_⟩
    · simp [keep,show i ≠ j from fun e => h (congrArg Prod.fst e)]
    simp [keep]
    try norm_num
  | cons v s ih =>
    obtain ⟨A,h,b⟩ := ih (fun u a => q u (by simp [a]))
    obtain ⟨l,u⟩ := q v (by simp)
    exact ⟨_,.step h l u (keep m) (idle m) (idle_size m),update b l u⟩

theorem exact_score (p : 0 < m) (q : ∀ v ∈ s, 0 ≤ v ∧ v ≤ 1) (d : ℝ) :
    reads m s d ↔ d ≤ s.prod := by
  refine ⟨upper p,fun l => ?_⟩
  obtain ⟨A,a,b⟩ := possible m q
  refine ⟨A,a,?_⟩
  simp_rw [b.2,Finset.sum_const,Finset.card_univ,count,nsmul_eq_mul]
  push_cast
  linarith only [mul_le_mul_of_nonneg_left l (Nat.cast_nonneg (α := ℝ) m)]

end
end D0.Independent.Guess
