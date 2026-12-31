import Mixing

/-! Explicit extension by one named edge. The root is kept fixed. -/
noncomputable section
namespace D0.Bias
open D0.ScenePrice Zone

def attach : (d : ℕ) → (s : Zone) → (u : Orders d s) →
    Orders 1 (arriving d s u) → Orders (d+1) s
  | 0, _, _, e => e
  | d+1, a, .inl i, e => .inl (i.1, attach d b i.2 e)
  | d+1, a, .inr i, e => .inr (i.1, attach d c i.2 e)
  | d+1, b, .inl i, e => .inl (i.1, attach d a i.2 e)
  | d+1, b, .inr i, e => .inr (i.1, attach d c i.2 e)
  | d+1, c, .inl i, e => .inl (i.1, attach d a i.2 e)
  | d+1, c, .inr i, e => .inr (i.1, attach d b i.2 e)

theorem complete (d : ℕ) (s : Zone) (u : Orders d s) (e : Orders 1 (arriving d s u)) :
    arriving (d+1) s (attach d s u e) = arriving 1 (arriving d s u) e := by
  induction d generalizing s with
  | zero => rfl
  | succ d ih =>
    cases s <;> cases u <;> simp only [attach,arriving] <;> apply ih

theorem different (d : ℕ) (s : Zone) (u : Orders d s) : Function.Injective (attach d s u) := by
  induction d generalizing s with
  | zero => exact fun _ _ h => h
  | succ d ih =>
    intro x y e
    cases s <;> cases u <;> simp only [attach] at e <;>
      first | exact ih _ _ (congrArg Prod.snd (Sum.inl.inj e)) |
        exact ih _ _ (congrArg Prod.snd (Sum.inr.inj e))

theorem adjacent (s t : Zone) (h : s ≠ t) :
    ∃ u : Orders 1 s, arriving 1 s u = t := by
  cases s <;> cases t <;>
    solve | contradiction | (refine ⟨.inl (0,()),?_⟩; rfl) | (refine ⟨.inr (0,()),?_⟩; rfl)

theorem available (n : ℕ) (s t : Zone) : ∃ u : Orders (n+2) s, arriving (n+2) s u = t := by
  induction n generalizing t with
  | zero =>
    obtain ⟨v,sv,tv⟩ := common s t
    obtain ⟨u,hu⟩ := adjacent s v sv
    obtain ⟨e,he⟩ := adjacent (arriving 1 s u) t (by rw [hu]; exact Ne.symm tv)
    exact ⟨attach 1 s u e,(complete _ _ _ _).trans he⟩
  | succ n ih =>
    obtain ⟨v,_,tv⟩ := common s t
    obtain ⟨u,hu⟩ := ih v
    obtain ⟨e,he⟩ := adjacent (arriving (n+2) s u) t (by rw [hu]; exact Ne.symm tv)
    exact ⟨attach (n+2) s u e,(complete _ _ _ _).trans he⟩

def push (w : Zone → ℝ) : Zone → ℝ
  | a => 11*w b + 13*w c
  | b => 9*w a + 13*w c
  | c => 9*w a + 11*w b

theorem next (s : Zone) (w : Zone → ℝ) :
    (∑ e : Orders 1 s, w (arriving 1 s e)) = push w s := by
  have empty (t : Zone) : Fintype.card (Orders 0 t) = 1 := by
    rw [Fintype.card_congr (number 0 t),Fintype.card_fin]
    cases t <;> rfl
  cases s with
  | a =>
    rw [branches (τ:=Orders 1 a) (m:=11) (n:=13) (Equiv.refl (Orders 1 a))
      (fun e => w (arriving 1 a e)) (fun _ : Unit => w b) (fun _ : Unit => w c)
      (by intros; rfl) (by intros; rfl)]
    norm_num [push,empty]
  | b =>
    rw [branches (τ:=Orders 1 b) (m:=9) (n:=13) (Equiv.refl (Orders 1 b))
      (fun e => w (arriving 1 b e)) (fun _ : Unit => w a) (fun _ : Unit => w c)
      (by intros; rfl) (by intros; rfl)]
    norm_num [push,empty]
  | c =>
    rw [branches (τ:=Orders 1 c) (m:=9) (n:=11) (Equiv.refl (Orders 1 c))
      (fun e => w (arriving 1 c e)) (fun _ : Unit => w a) (fun _ : Unit => w b)
      (by intros; rfl) (by intros; rfl)]
    norm_num [push,empty]

#print axioms complete
#print axioms different
#print axioms adjacent
#print axioms available
#print axioms next

end D0.Bias
