import Borrow

/-! It is enough to retain m certificates and ONE extra old distinction,
even in a single chosen fibre while m grows. We do not postselect on
successful delivery. -/
namespace D0.Independent.Guess
noncomputable section

variable {I Y Z : Type} [Fintype Y] {m : ℕ} {s : List ℝ}

def Law.chosen (A : Law I Y) (f : Z → I) : Law Z Y where
  p i := A.p (f i)
  pos i := A.pos (f i)
  unit i := A.unit (f i)

theorem Via.choose {A : Law I Y} (h : Via m I s A) (f : Z → I) :
    Via m Z s (A.chosen f) := by
  induction h with
  | start A => exact .start _
  | step _ l u B E b ih => exact .step ih l u B E b

variable (A : Law (Word m) (Word m))

def splitAt (i : Fin m) : Option (Fin m) → Word m
  | some j => (j,false)
  | none => (i,true)

def old (j : Fin m) := A.p (j,false) (j,false) + A.p (j,false) (j,true)

def extra (i : Fin m) := A.p (i,true) (i,true) - A.p (i,false) (i,true) -
  ∑ j, (1-old A j)

theorem restricted (h : Via m (Word m) s A) (i : Fin m) :
    extra A i ≤ s.prod := by
  obtain ⟨v,g,b⟩ := (h.choose (splitAt i)).size
  have base (j : Fin m) : old A j ≤ v (j,false)+v (j,true) :=
    add_le_add (g (some j) (j,false)) (g (some j) (j,true))
  have sum : (∑ j, old A j) + (A.p (i,true) (i,true) - A.p (i,false) (i,true))
      ≤ ∑ z, v z := by
    rw [Fintype.sum_prod_type]
    calc
      _ = ∑ j, (old A j + if j = i then
          A.p (i,true) (i,true) - A.p (i,false) (i,true) else 0) := by
            simp [Finset.sum_add_distrib]
      _ ≤ _ := by
        refine Finset.sum_le_sum fun j _ => ?_
        rw [Fintype.sum_bool,add_comm (v _)]
        split
        · subst j
          have a : A.p (i,true) (i,true) ≤ v (i,true) := g none _
          have c : A.p (i,false) (i,false) ≤ v (i,false) := g (some i) _
          unfold old
          linarith only [a,c]
        rw [add_zero]
        exact base j
  have top := sum.trans b
  simp only [Fintype.card_option,Fintype.card_fin,Nat.cast_add,Nat.cast_one] at top
  unfold extra
  rw [Finset.sum_sub_distrib,Finset.sum_const, Finset.card_univ, Fintype.card_fin,
    nsmul_eq_mul]
  linarith

theorem intact {d : ℝ} (p : preserves A d) (j : Fin m) : old A j = 1 := by
  have a := A.unit (j,false)
  rw [Fintype.sum_prod_type,Finset.sum_eq_single j] at a
  · simpa only [old,Fintype.sum_bool,add_comm] using a
  · intro b _ e
    exact Finset.sum_eq_zero fun i _ => p.1 _ _ (Ne.symm e)
  simp

theorem sharp {d : ℝ} (p : preserves A d) (i : Fin m) : extra A i = d := by
  simp only [extra,intact A p,sub_self,Finset.sum_const_zero,sub_zero]
  have a := intact A p i
  rw [old,p.2] at a
  rw [p.2]
  linarith

def one (m : ℕ) (s : List ℝ) (d : ℝ) :=
  ∃ (i : Fin m) (W : Law (Word m) (Word m)), Via m (Word m) s W ∧ d ≤ extra W i

theorem one_iff (p : 0 < m) (q : ∀ v ∈ s, 0 ≤ v ∧ v ≤ 1) (d : ℝ) :
    one m s d ↔ d ≤ s.prod := by
  constructor
  · rintro ⟨i,W,h,b⟩
    exact b.trans (restricted W h i)
  intro h
  obtain ⟨W,a,b⟩ := possible m q
  exact ⟨⟨0,p⟩,W,a,(sharp W b _).symm ▸ h⟩

def continued (m : ℕ → ℕ) (a : ℕ → ℝ) (g : Meter) :=
  ∃ k : ℕ, ∃ d : ℝ, 0 < d ∧ ∀ n : ℕ,
    one (m (n+k)) (|g.mark (n+k)| :: rates a k n) d

theorem replacement {m : ℕ → ℕ} (pos : ∀ k, 0 < m k) {a : ℕ → ℝ}
    (norm : ∀ i, 0 ≤ a i ∧ a i ≤ 1) (g : Meter) :
    continued m a g ↔ joint m a g := by
  have eq (k n : ℕ) (d : ℝ) :
      one (m (n+k)) (|g.mark (n+k)| :: rates a k n) d ↔
      reads (m (n+k)) (|g.mark (n+k)| :: rates a k n) d := by
    have l : ∀ v ∈ |g.mark (n+k)| :: rates a k n, 0 ≤ v ∧ v ≤ 1 := by
      simp only [List.forall_mem_cons]
      exact ⟨⟨abs_nonneg _,g.bounded _⟩,legal norm k n⟩
    exact (one_iff (pos _) l d).trans (exact_score (pos _) l d).symm
  simp only [continued,joint,eq]

end
end D0.Independent.Guess
