import Packets

/-!
The retained fact can be specified without privileging a local spelling.
Each mark selects one of the two bijections between consecutive pairs of
names. Renaming an internal end changes both incident descriptions. Only
the two ends are pinned. This is not a freedom to relabel a physical gate.
-/
namespace D0.Independent.Orientation
open D0.GRFinish
noncomputable section

def path (x : ℕ → Bool) : ℕ → Bool
  | 0 => false
  | n+1 => path x n != x n

def relabel (n : ℕ) (x y : ℕ → Bool) :=
  ∃ c : ℕ → Bool, c 0 = false ∧ c n = false ∧
    ∀ j < n, y j = ((c j != x j) != c (j+1))

theorem orbit (n : ℕ) (x y : ℕ → Bool) :
    relabel n x y ↔ path x n = path y n := by
  constructor
  · rintro ⟨c,h,t,e⟩
    have v (i) (l : i ≤ n) : path y i = (path x i != c i) := by
      induction i with
      | zero => simp [path,h]
      | succ i ih =>
        rw [path,path,ih (by omega),e i l]
        cases path x i <;> cases c i <;> cases x i <;> cases c (i+1) <;> decide
    have r := v n le_rfl
    simpa [t] using r.symm
  intro eq
  refine ⟨fun i => path x i != path y i,by simp [path],by simp [eq],fun i _ => ?_⟩
  dsimp only
  rw [path,path]
  cases path x i <;> cases path y i <;> cases x i <;> cases y i <;> decide

variable {Y : Type}

/-- Even for arbitrary answers, every nonconstant label-independent
question separates the two possible parities. -/
theorem complete {n} {f : (ℕ → Bool) → Y}
    (respects : ∀ x y, relabel n x y → f x = f y)
    (live : ∃ x y, f x ≠ f y) (u v : ℕ → Bool) :
    f u = f v ↔ path u n = path v n := by
  have same (x y) (h : path x n = path y n) := respects x y ((orbit n x y).mpr h)
  refine ⟨fun e => ?_,same u v⟩
  by_contra ne
  have all (x) : f x = f u := by
    have k : path x n = path u n ∨ path x n = path v n := by
      revert ne
      cases path x n <;> cases path u n <;> cases path v n <;> decide
    rcases k with k|k
    · exact same x u k
    exact (same x v k).trans e.symm
  obtain ⟨x,y,bad⟩ := live
  exact bad ((all x).trans (all y).symm)

theorem unique_flip (x y : ℕ → Bool) (j n : ℕ) (h : j < n)
    (change : x j ≠ y j) (other : ∀ i ≠ j, x i = y i) :
    path x n ≠ path y n := by
  have same (i) (p : i ≤ j) : path x i = path y i := by
    induction i with
    | zero => rfl
    | succ i ih => rw [path,path,ih (by omega),other i (by omega)]
  induction n with
  | zero => omega
  | succ n ih =>
    rw [path,path]
    by_cases e : n = j
    · subst n
      rw [same j le_rfl]
      revert change
      cases path y j <;> cases x j <;> cases y j <;> decide
    have prev := ih (by omega)
    rw [other n e]
    revert prev
    cases path x n <;> cases path y n <;> cases y n <;> decide

variable {q : ℕ → Reading} (p : ∀ n, Order (q n)) (i : ∀ n, Fin (q n).size)

def seen (x s : ℕ → Bool) (j : ℕ) := (p j).send (i j) (s j) (x j)

def decodable (n : ℕ) (f : (ℕ → Bool) → Y) :=
  ∀ x s y t, (∀ j < n, seen p i x s j = seen p i y t j) → f x = f y

/-- Exact at the stated user interface. If any mark is blind, even a joint
decoder supplied with every rank and all the turn outputs is impossible.
The signed log, which includes s, has strictly more information. -/
theorem recover {n} {f : (ℕ → Bool) → Y}
    (respects : ∀ x y, relabel n x y → f x = f y)
    (live : ∃ x y, f x ≠ f y) :
    decodable p i n f ↔ ∀ j < n, i j ∉ (p j).blind := by
  constructor
  · intro d j lt bad
    obtain ⟨s,t,e⟩ := ((p j).erase_iff _).mp bad
    let a := fun (_ : ℕ) => false
    let b := fun l => decide (l = j)
    let r := fun l => if l = j then t else s
    have u := d a (fun _ => s) b r (by
      intro k _
      by_cases z : k = j
      · subst k
        simpa [seen,a,b,r] using e
      simp [seen,a,b,r,z])
    exact unique_flip a b j n lt (by simp [a,b]) (fun l ne => by simp [a,b,ne])
      ((complete respects live _ _).mp u)
  intro h x s y t e
  have point (j) (k : j < n) : x j = y j := by
    have v := e j k
    unfold seen at v
    have m := h j k
    rw [Order.erase_iff] at m
    cases hx : x j <;> cases hy : y j <;> try rfl
    all_goals rw [hx,hy] at v
    · exact False.elim (m ⟨s j,t j,v⟩)
    exact False.elim (m ⟨t j,s j,v.symm⟩)
  apply (complete respects live _ _).mpr
  have loop (j) (l : j ≤ n) : path x j = path y j := by
    induction j with
    | zero => rfl
    | succ j ih => rw [path,path,ih (by omega),point j l]
  exact loop n le_rfl

end
end D0.Independent.Orientation
