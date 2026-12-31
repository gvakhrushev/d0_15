import Continue

noncomputable section
namespace D0.Meter
open D0.ScenePrice
open D0.Foundation.EndogenousActionQuantum

variable {q r : Tape} {v : ℕ → Vertex} {i : ℕ}

/-- Recomputing the policy after any stop loses no work and spends
no second startup allowance. No knowledge of the next order is used. -/
theorem Track.resume (h : Track q v i r) (j : ℕ) :
    target r j = target q (i+j) := by
  have depth := h.count
  apply le_antisymm
  · obtain ⟨t,ht,e⟩ := witness r.balance r.zone r.depth j
    unfold target
    rw [e]
    by_cases early : t ≤ q.depth
    · rw [(h.kept t early).1,(h.kept t early).2,
        show r.depth-t+j = q.depth-t+(i+j) by omega]
      exact from_cut _ _ _ early _
    · let k := t-q.depth
      have positive : 0 < k := Nat.sub_pos_of_lt (by omega)
      have cut : q.depth+k = t := Nat.add_sub_of_le (by omega)
      have invoice := (h.added k (by omega)).1
      rw [cut] at invoice
      rw [invoice]
      have bound := supports_later q.balance q.zone q.depth positive (r.depth-t+j) (r.zone t)
      rw [show k+(r.depth-t+j)=i+j by omega] at bound
      exact bound
  · obtain ⟨t,ht,e⟩ := witness q.balance q.zone q.depth (i+j)
    unfold target
    rw [e]
    have bound := from_cut r.balance r.zone r.depth (show t ≤ r.depth by omega) j
    rw [(h.kept t ht).1,(h.kept t ht).2,
      show r.depth-t+j = q.depth-t+(i+j) by omega] at bound
    exact bound

theorem Track.receipt (h : Track q v i r) (j : ℕ) :
    bill q.balance q.zone q.depth i + bill r.balance r.zone r.depth j =
      bill q.balance q.zone q.depth (i+j) := by
  have eq := h.resume j
  unfold target at eq
  have cut := h.finish_bill
  unfold Tape.now target at cut
  have x := account q.balance q.zone q.depth i
  have y := account r.balance r.zone r.depth j
  have z := account q.balance q.zone q.depth (i+j)
  omega

theorem Track.same_offer (h : Track q v i r) (j : ℕ) (w : ℕ → Vertex) :
    (offer r w j).2 = (offer q v (i+j)).2 := by
  simp only [offer,h.resume,Nat.add_assoc]

theorem price_of_pause (paid : solventAt q) (root : q.point q.depth = v 0)
    (path : request v i) (j : ℕ) (w : ℕ → Vertex)
    (link : w 0 = v i) (next : request w j) :
    device.totalPrice q (plan q v i) +
      device.totalPrice (finish q (plan q v i)) (plan (finish q (plan q v i)) w j) =
    (bill q.balance q.zone q.depth (i+j) : ℝ) := by
  obtain ⟨ok, same⟩ := live paid root path
  have start := solvent _ paid ok
  have restart : (finish q (plan q v i)).point (finish q (plan q v i)).depth = w 0 := by
    rw [same.count,link]
    exact (same.added i le_rfl).2
  rw [attained paid root path, attained start restart next, ← Nat.cast_add, same.receipt]

#print axioms Track.resume
#print axioms Track.receipt
#print axioms Track.same_offer
#print axioms price_of_pause

end D0.Meter
