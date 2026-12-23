import Fold

/-!
The *same* physical permutation on both input lists. A and B always
coincide after recoding iff they did before. Its generators involve
one pair at a time, with at most one other pair as control.
-/
namespace D0.Independent.CommonCode
open D0.Independent.Fold
noncomputable section

def tag (a : Pair) : Option Bool := if a.1 = a.2 then some a.1 else none

def flip (b : Bool) (a : Pair) : Pair := if b then a.swap else a

theorem twice (b : Bool) (a : Pair) : flip b (flip b a) = a := by
  cases b <;> simp [flip]

theorem retained (b : Bool) (a : Pair) : tag (flip b a) = tag a := by
  rcases a with ⟨x,y⟩
  cases b <;> cases x <;> cases y <;> decide

theorem letter (a x : Pair) (h : tag a = tag x) : flip (decide (a ≠ x)) a = x := by
  rcases a with ⟨i,j⟩
  rcases x with ⟨u,v⟩
  revert h
  cases i <;> cases j <;> cases u <;> cases v <;> decide

theorem last : ∀ a b x y : Pair, tag a = tag x → tag b = tag y → a ≠ b → x ≠ y →
    let r := decide (a ≠ x ∨ b ≠ y)
    flip r a = x ∧ flip r b = y := by
  decide

variable {I : Type} [DecidableEq I]

def shape (a : Word I) := fun i => tag (a i)

def plainAt (k : I) (r : Bool) (a : Word I) : Word I :=
  fun i => if i = k then flip r (a i) else a i

theorem plainTwice (k : I) (r : Bool) : Function.Involutive (plainAt k r) := by
  intro a
  funext i
  by_cases e : i = k <;> simp [plainAt,e,twice]

def plain (k : I) (r : Bool) := (plainTwice k r).toPerm

/-- A row of commuting exchanges controlled by a single preserved place k. -/
def rowAt (k : I) (r : I → Pair → Bool) (a : Word I) : Word I :=
  fun i => if i = k then a i else flip (r i (a k)) (a i)

theorem rowTwice (k : I) (r : I → Pair → Bool) : Function.Involutive (rowAt k r) := by
  intro a
  funext i
  by_cases e : i = k <;> simp [rowAt,e,twice]

def row (k : I) (r : I → Pair → Bool) := (rowTwice k r).toPerm

def wires (I : Type) [DecidableEq I] : Subgroup (Equiv.Perm (Word I)) :=
  Subgroup.closure {p | (∃ k r, p = plain k r) ∨ ∃ k r, p = row k r}

theorem rows (k : I) (r : I → Pair → Bool) : row k r ∈ wires I :=
  Subgroup.subset_closure (Or.inr ⟨k,r,rfl⟩)
theorem singles (k : I) (r : Bool) : plain k r ∈ wires I :=
  Subgroup.subset_closure (Or.inl ⟨k,r,rfl⟩)

theorem route (k : I) (a b x y : Word I) (ne : a k ≠ b k)
    (u : shape a = shape x) (v : shape b = shape y) :
    ∃ p ∈ wires I, (p a) k = a k ∧ (p b) k = b k ∧
      ∀ i, i ≠ k → p a i = x i ∧ p b i = y i := by
  let r : I → Pair → Bool := fun i z =>
    if z = a k then decide (a i ≠ x i) else decide (b i ≠ y i)
  refine ⟨row k r,rows k r,?_,?_,?_⟩
  · change rowAt k r a k = _
    simp [rowAt]
  · change rowAt k r b k = _
    simp [rowAt]
  · intro i h
    change rowAt k r a i = _ ∧ rowAt k r b i = _
    simp only [rowAt,h,if_false,r,ite_true,ne.symm]
    exact ⟨letter _ _ (congrFun u i),letter _ _ (congrFun v i)⟩
theorem transport {a b x y : Word I} (ne : a ≠ b) (nt : x ≠ y)
    (u : shape a = shape x) (v : shape b = shape y) :
    ∃ p ∈ wires I, p a = x ∧ p b = y := by
  obtain ⟨k,hk⟩ := Function.ne_iff.mp ne
  obtain ⟨p,hp,pa,pb,oth⟩ := route k a b x y hk u v
  by_cases e : x k ≠ y k
  · let r := decide (a k ≠ x k ∨ b k ≠ y k)
    have lr : flip r (a k) = x k ∧ flip r (b k) = y k :=
      last _ _ _ _ (congrFun u k) (congrFun v k) hk e
    refine ⟨plain k r * p,(wires I).mul_mem (singles k r) hp,?_,?_⟩
    · change plainAt k r (p a) = x
      funext i
      by_cases f : i = k
      · simpa [plainAt,f,pa] using lr.1
      · simpa [plainAt,f] using (oth i f).1
    · change plainAt k r (p b) = y
      funext i
      by_cases f : i = k
      · simpa [plainAt,f,pb] using lr.2
      · simpa [plainAt,f] using (oth i f).2
  obtain ⟨j,hj⟩ := Function.ne_iff.mp nt
  have diff : j ≠ k := fun f => e (f ▸ hj)
  obtain ⟨aj,bj⟩ := oth j diff
  have s : shape (p a) = shape x := by
    funext i
    by_cases f : i = k
    · subst i
      unfold shape
      rw [pa]
      exact congrFun u k
    · simp [shape,(oth i f).1]
  have t : shape (p b) = shape y := by
    funext i
    by_cases f : i = k
    · subst i
      unfold shape
      rw [pb]
      exact congrFun v k
    · simp [shape,(oth i f).2]
  obtain ⟨q,hq,qa,qb,rest⟩ :=
    route j (p a) (p b) x y (by rw [aj,bj]; exact hj) s t
  refine ⟨q * p,(wires I).mul_mem hq hp,?_,?_⟩
  · funext i
    by_cases f : i = j
    · subst i
      exact qa.trans aj
    exact (rest i f).1
  · funext i
    by_cases f : i = j
    · subst i
      exact qb.trans bj
    exact (rest i f).2

end
end D0.Independent.CommonCode
