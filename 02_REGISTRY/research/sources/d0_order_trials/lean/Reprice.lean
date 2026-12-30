import Resume

/-!
Pay an arbitrary extra amount only on the last move. The result is a
legal execution of the same named order. Recalculate its exact response
to *all* future orders without assuming the prepayment was necessary.
-/
noncomputable section
namespace D0.Meter
open D0.ScenePrice D0.Foundation.EndogenousActionQuantum

abbrev later (q : Tape) := bill q.balance q.zone q.depth

theorem settle (q : Tape) (j : ℕ) : q.now + later q j = target q j :=
  account q.balance q.zone q.depth j

def raise (m : Move) (k : ℕ) : Move := (m.1,m.2+k)

theorem allowed_raise {r : Tape} {m : Move} (ok : permitted r m) (k : ℕ) :
    permitted r (raise m k) := by
  obtain ⟨edge,cover⟩ := (equivalence _ _).mp ok
  refine (equivalence _ _).mpr ⟨edge,?_⟩
  intro t ht
  change _ ≤ r.now+(m.2+k)
  have := cover t ht
  omega

theorem old_cells (r : Tape) (m : Move) (k t : ℕ) :
    (post r (raise m k)).point t = (post r m).point t ∧
    (t ≤ r.depth → (post r (raise m k)).balance t = (post r m).balance t) ∧
    (post r m).balance t ≤ (post r (raise m k)).balance t := by
  simp only [post,raise]
  by_cases h : t ≤ r.depth <;> simp [h]

theorem adjusted (r : Tape) (m : Move) (k j : ℕ) :
    target (post r (raise m k)) j =
      max (target (post r m) j) ((post r (raise m k)).now + price m.1.1 j) := by
  let u := post r (raise m k)
  let w := post r m
  have det (t : ℕ) : u.zone t = w.zone t := by
    unfold Tape.zone
    rw [show u.point t = w.point t from (old_cells r m k t).1]
  have equal : u.depth = w.depth := rfl
  have here : u.zone u.depth = m.1.1 := by simp [u,post,raise,Tape.zone]
  change target u j = max (target w j) (u.now + price m.1.1 j)
  apply le_antisymm
  · obtain ⟨t,ht,e⟩ := witness u.balance u.zone u.depth j
    change target u j = _ at e
    rw [e]
    rcases eq_or_lt_of_le ht with same|prior
    · apply le_max_of_le_right
      simp [same,here,Tape.now]
    · apply le_max_of_le_left
      have low : t ≤ r.depth := Nat.le_of_lt_succ prior
      have keep : u.balance t = w.balance t := (old_cells r m k t).2.1 low
      rw [keep,det,equal]
      exact from_cut _ _ _ ht j
  · apply max_le
    · obtain ⟨t,ht,e⟩ := witness w.balance w.zone w.depth j
      change target w j = _ at e
      rw [e, ← det,← equal]
      exact (Nat.add_le_add_right (old_cells r m k t).2.2 _).trans (from_cut _ _ _ ht j)
    · simpa only [Nat.sub_self,Nat.zero_add,here,Tape.now] using
        (from_cut u.balance u.zone u.depth (le_refl _) j)

variable {q : Tape} {v : ℕ → Vertex} {i : ℕ}

def reserved (q : Tape) (v : ℕ → Vertex) (i k : ℕ) :=
  plan q v i ++ [raise (offer q v i) k]

theorem reserve (paid : solventAt q) (root : q.point q.depth = v 0)
    (path : request v (i+1)) (k : ℕ) :
    let a := reserved q v i k
    let u := finish q a
    device.executable q a ∧ u.depth = q.depth+(i+1) ∧
      (∀ t ≤ i+1, u.point (q.depth+t) = v t) ∧
      device.totalPrice q a = ((later q (i+1)+k : ℕ) : ℝ) ∧
      ∀ j, later q (i+1)+k + later u j =
        max (later q (i+1+j)) (later q (i+1)+k+price (v (i+1)).1 j) := by
  let r := finish q (plan q v i)
  let m := offer q v i
  let u := post r (raise m k)
  obtain ⟨ready,hr⟩ := live paid root (i := i) (v := v) (fun t ht => path t (by omega))
  have same : Track q v (i+1) (post r m) := hr.keep
  have legal : permitted r m := hr.cover (path i (by omega))
  have back : finish q (reserved q v i k) = u :=
    device.run_append q (plan q v i) [raise m k]
  have cost : u.now = q.now+(later q (i+1)+k) := by
    have eq := same.finish_bill.trans (settle q (i+1)).symm
    rw [post_now] at eq
    unfold u
    rw [post_now]
    change r.now+(m.2+k)=_
    omega
  dsimp only
  rw [back]
  refine ⟨(device.executable_append _ _ _).mpr ⟨ready,allowed_raise legal k,trivial⟩,
          same.count,?_,?_,?_⟩
  · intro t ht
    exact (old_cells r m k _).1.trans (same.added t ht).2
  · have h := ledger q (reserved q v i k)
    rw [back,cost,Nat.cast_add] at h
    exact add_left_cancel h.symm
  · intro j
    have h := (settle u j).trans (adjusted r m k j)
    rw [same.resume, ← settle, cost] at h
    change q.now+(later q (i+1)+k)+later u j =
      max (q.now+later q (i+1+j)) (q.now+(later q (i+1)+k)+price (v (i+1)).1 j) at h
    omega

#print axioms adjusted
#print axioms reserve
end D0.Meter
