import Ticks

/-!
A charge can move from the next step to the present one at a set of
independent dates. All minimal full bills for nonempty residual orders
are unchanged. Solvency of the closed past is checked separately.
-/
noncomputable section
namespace D0.Exchange
open D0.ScenePrice
open Zone

/-- Lifting by one at i is invisible to every nonempty later service. -/
def Free (s : Zone) (i : ℕ) : Prop :=
  ∀ u n, 0 < n → price s i + 1 + price u n ≤ price s (i+n)

def Choice (s : Zone) (A : ℕ → ℕ) : Prop :=
  A 0 = 0 ∧ ∀ i, 0 < i →
    A i = price s i ∨ A i = price s i + 1 ∧ Free s i

def Exact (s : Zone) (A : ℕ → ℕ) : Prop :=
  A 0 = 0 ∧ ∀ z : ℕ → Zone, z 0 = s → ∀ d,
    Solvent A z d ∧ ∀ n, 0 < n → required A z d n = price s (d+n)

variable {s : Zone} {A : ℕ → ℕ} {z : ℕ → Zone}

theorem charges (c : Choice s A) (root : z 0 = s) (i j : ℕ) (hj : 0 < j) :
    A i + price (z i) j ≤ price s (i+j) := by
  by_cases eq : i = 0
  · simp [eq,root,c.1]
  have pos := Nat.pos_of_ne_zero eq
  rcases c.2 i pos with old | ⟨new,ready⟩
  · rw [old]
    exact D0.ScenePrice.join _ _ pos
  · rw [new]
    exact ready _ _ hj

theorem sufficient (c : Choice s A) : Exact s A := by
  refine ⟨c.1,?_⟩
  intro z root d
  constructor
  · intro t ht
    rcases eq_or_lt_of_le ht with e|lt
    · simp [e]
    have bound := charges c root t (d-t) (by omega)
    rw [Nat.add_sub_of_le ht] at bound
    rcases c.2 d (by omega) with h|⟨h,_⟩ <;> omega
  · intro n hn
    apply le_antisymm
    · obtain ⟨t,ht,eq⟩ := witness A z d n
      rw [eq]
      have bound := charges c root t (d-t+n) (by omega)
      rw [← add_assoc, Nat.add_sub_of_le ht] at bound
      exact bound
    · simpa [root,c.1] using from_cut A z d (Nat.zero_le d) n

theorem necessary (e : Exact s A) : Choice s A := by
  refine ⟨e.1,?_⟩
  intro i hi
  have low : price s i ≤ A i := by
    simpa only [e.1,zero_add,Nat.sub_zero] using
      (e.2 (fun _ => s) rfl i).1 0 (Nat.zero_le _)
  have each : ∀ u n, 0 < n → A i + price u n ≤ price s (i+n) := by
    intro u n hn
    let z : ℕ → Zone := fun t => if t = 0 then s else u
    have init : z 0 = s := by simp [z]
    have h := from_cut A z i (Nat.le_refl i) n
    rw [(e.2 z init i).2 n hn] at h
    simpa [z, hi.ne'] using h
  have upper := each a 1 (by decide)
  rw [first.1] at upper
  have step := (ticks hi s).2
  by_cases cheap : A i = price s i
  · exact .inl cheap
  · have raised : A i = price s i + 1 := by omega
    exact .inr ⟨raised,by unfold Free; rw [← raised]; exact each⟩

theorem classification (s : Zone) (A : ℕ → ℕ) : Exact s A ↔ Choice s A :=
  ⟨necessary,sufficient⟩

theorem full (c : Choice s A) (root : z 0 = s) (d n : ℕ) (hn : 0 < n) :
    A d + bill A z d n = price s (d+n) :=
  (account _ _ _ _).trans (((sufficient c).2 z root d).2 n hn)

/-- Nonadjacent decisions when every move is priced in six or seven
ticks. This statement applies without a real-valued phase. -/
theorem next_price {i : ℕ} (hi : 0 < i) (date : Free s i) :
    price s (i+1) = price s i + 7 := by
  have h := date a 1 (by decide)
  rw [first.1] at h
  have u := (ticks hi s).2
  omega

/-- Numerical certificate at i=5. It depends on four bases and
two recurrences, not on an enumeration of future horizons. -/
theorem compare_five (u : Zone) : ∀ j, 2 ≤ j →
    4900000 * entries j u ≤ entries (j+5) a := by
  apply three
  · cases u <;> decide
  · cases u <;> decide
  · cases u <;> decide
  · intro i _ h k
    rw [show i+3+5 = i+5+3 by omega,step_three i u, step_three (i+5) a]
    rw [show i+1+5 = i+5+1 by omega] at k
    omega

theorem fibonacci_five {r : ℕ} (hr : 7 ≤ r) :
    Nat.fib (r+32) ≤ 4900000 * Nat.fib r := by
  obtain ⟨i,rfl⟩ := Nat.exists_eq_add_of_le hr
  clear hr
  induction i using Nat.twoStepInduction with
  | zero => norm_num
  | one => norm_num
  | more i h k =>
    rw [← add_assoc,show 7+i+2+32 = 7+i+32+2 by omega,
        Nat.fib_add_two (n := 7+i+32), Nat.fib_add_two (n := 7+i)]
    rw [← add_assoc,show 7+i+1+32 = 7+i+32+1 by omega] at k
    omega

theorem fifth : price a 5 = 31 := by
  have hi : price a 5 ≤ 31 := minimal (by norm_num [entries,D0.Fourteen.counts])
  have tooFew : Nat.fib 33 < entries 5 a := by norm_num [entries,D0.Fourteen.counts]
  by_contra! ne
  exact tooFew.not_ge ((fits a 5).trans (Nat.fib_mono (by omega)))

theorem step_five : Free a 5 := by
  intro u j hj
  rw [fifth]
  by_cases h1 : j = 1
  · subst j
    have tooFew : Nat.fib 40 < entries (5+1) a := by norm_num [entries,D0.Fourteen.counts]
    have low : price a (5+1) ≥ 38 := by
      by_contra! cheap
      exact tooFew.not_ge ((fits a _).trans (Nat.fib_mono (by omega)))
    have h : price u 1 ≤ 6 := minimal (by cases u <;> decide)
    omega
  have f := fibonacci_five (r := price u j+2) (by have := five u hj; omega)
  have low := edge u hj
  have high := compare_five u j (by omega)
  rw [add_comm j 5] at high
  by_contra! cheap
  have test := (fits a (5+j)).trans (Nat.fib_mono
    (show price a (5+j)+3 ≤ price u j+2+32 by omega))
  omega

theorem pair (z : ℕ → Zone) (root : z 0 = a) (n : ℕ) (hn : 0 < n) :
    let A := fun t => if t = 5 then 32 else price a t
    Solvent A z 5 ∧ A 5 = price a 5 + 1 ∧
      bill A z 5 n + 1 = bill (price a) z 5 n := by
  let A := fun t => if t = 5 then 32 else price a t
  have c : Choice a A := by
    refine ⟨by simp [A], ?_⟩
    intro i _
    by_cases h : i = 5
    · exact .inr ⟨by simp [h,A,fifth],by rw [h]; exact step_five⟩
    · exact .inl (by simp [A,h])
  have now : A 5 = price a 5+1 := by simp [A,fifth]
  have left := full c root 5 n hn
  have right := (account (price a) z 5 n).trans (no_reset z 5 a root n)
  refine ⟨((sufficient c).2 z root 5).1,now,?_⟩
  change bill A z 5 n + 1 = _
  rw [now] at left
  apply Nat.add_left_cancel (n := price a 5)
  rw [add_comm (bill A z 5 n), ← add_assoc, left, right]

#print axioms classification
#print axioms fifth
#print axioms step_five
#print axioms pair

end D0.Exchange
