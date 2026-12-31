import Ledger

/-!
Rebracket the actual named order, not a new Cartesian product of
unrelated inputs. No prefix marker is added to the original alphabet.
-/
noncomputable section
namespace D0.Origin
open D0.ScenePrice D0.ScenePrice.Zone D0.Bias
open scoped Classical

abbrev Parts (m d : ℕ) (s : Zone) := (v : Orders d s) × Orders m (arriving d s v)

def appendTail (m : ℕ) : (d : ℕ) → (s : Zone) → (u : Orders d s) →
    Orders m (arriving d s u) → Orders (m+d) s
  | 0, _, _, t => t
  | d+1, a, .inl i, t => .inl (i.1,appendTail m d b i.2 t)
  | d+1, a, .inr i, t => .inr (i.1,appendTail m d c i.2 t)
  | d+1, b, .inl i, t => .inl (i.1,appendTail m d a i.2 t)
  | d+1, b, .inr i, t => .inr (i.1,appendTail m d c i.2 t)
  | d+1, c, .inl i, t => .inl (i.1,appendTail m d a i.2 t)
  | d+1, c, .inr i, t => .inr (i.1,appendTail m d b i.2 t)

def separate (m : ℕ) : (d : ℕ) → (s : Zone) → Orders (m+d) s → Parts m d s
  | 0, _, y => ⟨(),y⟩
  | d+1, a, .inl i => let q := separate m d b i.2; ⟨.inl (i.1,q.1),q.2⟩
  | d+1, a, .inr i => let q := separate m d c i.2; ⟨.inr (i.1,q.1),q.2⟩
  | d+1, b, .inl i => let q := separate m d a i.2; ⟨.inl (i.1,q.1),q.2⟩
  | d+1, b, .inr i => let q := separate m d c i.2; ⟨.inr (i.1,q.1),q.2⟩
  | d+1, c, .inl i => let q := separate m d a i.2; ⟨.inl (i.1,q.1),q.2⟩
  | d+1, c, .inr i => let q := separate m d b i.2; ⟨.inr (i.1,q.1),q.2⟩

theorem left (m d : ℕ) (s : Zone) (u : Orders d s) (t : Orders m (arriving d s u)) :
    separate m d s (appendTail m d s u t) = ⟨u,t⟩ := by
  induction d generalizing s with
  | zero => rfl
  | succ d ih =>
    cases s <;> cases u <;> simp only [appendTail,separate] <;> rw [ih]

theorem right (m d : ℕ) (s : Zone) (y : Orders (m+d) s) :
    appendTail m d s (separate m d s y).1 (separate m d s y).2 = y := by
  induction d generalizing s with
  | zero => rfl
  | succ d ih =>
    cases s <;> cases y <;> simp only [separate,appendTail,ih]

theorem last (m d : ℕ) (s : Zone) (u : Orders d s) (t : Orders m (arriving d s u)) :
    arriving (m+d) s (appendTail m d s u t) = arriving m (arriving d s u) t := by
  induction d generalizing s with
  | zero => rfl
  | succ d ih =>
    cases s <;> cases u <;> exact ih _ _ t

def orderEquiv (m d : ℕ) (s : Zone) : Parts m d s ≃ Orders (m+d) s where
  toFun q := appendTail m d s q.1 q.2
  invFun := separate m d s
  left_inv q := left m d s q.1 q.2
  right_inv := right m d s

end D0.Origin

#print axioms D0.Origin.left
#print axioms D0.Origin.right
#print axioms D0.Origin.last
