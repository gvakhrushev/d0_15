import PairAverage

/-! One fan of occupied flips followed by one parity on a chosen
pivot. No extra blank letter, comparison of all words, or choice
depending on the value of the hidden input. -/
namespace D0.Independent.Sweep
open scoped Classical BigOperators
noncomputable section

abbrev Bit := ZMod 2
abbrev Tail (I : Type) := I → Bit

theorem binary (x : Bit) : x = 0 ∨ x = 1 := by
  have p : x.val < 2 := ZMod.val_lt x
  have h := ZMod.natCast_zmod_val x
  rcases (show x.val = 0 ∨ x.val = 1 by omega) with v|v
  · exact Or.inl (by simpa [v] using h.symm)
  exact Or.inr (by simpa [v] using h.symm)

theorem twice (x : Bit) : x+x = 0 := by
  rcases binary x with h|h <;> subst x <;> decide

variable {I : Type} [Fintype I]
def parity (a y : Tail I) : Bit := ∑ i, a i * y i

theorem parity_left (a b y : Tail I) :
    parity (a+b) y = parity a y + parity b y := by
  simp [parity,add_mul,Finset.sum_add_distrib]

theorem parity_right (a y z : Tail I) :
    parity a (y+z) = parity a y + parity a z := by
  simp [parity,mul_add,Finset.sum_add_distrib]

def spread (v : Tail I) (x : Bit × Tail I) : Bit × Tail I :=
  (x.1,x.2+x.1 • v)

def fold (a : Tail I) (x : Bit × Tail I) : Bit × Tail I :=
  (x.1+parity a x.2,x.2)

theorem reversible (a v : Tail I) (x : Bit × Tail I) :
    spread v (fold a (fold a (spread v x))) = x := by
  ext
  · simp [spread,fold,add_assoc,twice]
  simp [spread,fold,add_assoc,twice]

def pivot (r : Bit) (d a : Tail I) := r+parity a d

theorem delivered (a v : Tail I) (r : Bit) (d : Tail I) (x : Bit × Tail I) :
    spread v (fold a (fold a (spread v x) + (r,d))) =
    x + (pivot r d a,d + pivot r d a • v) := by
  have linear (z w : Bit × Tail I) : fold a (z+w) = fold a z + fold a w := by
    simp [fold,parity_right]
    abel
  have linear' (z w : Bit × Tail I) : spread v (z+w) = spread v z + spread v w := by
    simp only [spread,Prod.fst_add,Prod.snd_add,add_smul,Prod.mk_add_mk]
    congr 1
    abel
  rw [linear,linear',reversible]
  rfl

theorem fair (r : Bit) {d : Tail I} (h : d ≠ 0) (f : Bit → ℝ) :
    (𝔼 a, f (pivot r d a)) = (f 0 + f 1)/2 := by
  obtain ⟨i,p⟩ := Function.ne_iff.mp h
  change d i ≠ 0 at p
  have m := (binary _).resolve_left p
  let e : Tail I := fun j => if j = i then 1 else 0
  have dot : parity e d = 1 := by simp [e,parity,m,ite_mul]
  have s (a) : pivot r d (a+e) = pivot r d a + 1 := by
    rw [pivot,pivot,parity_left,dot,add_assoc]
  have point (b : Bit) : f b + f (b+1) = f 0 + f 1 := by
    rcases binary b with h|h <;> rw [h] <;> simp [twice,add_comm]
  have eq : (𝔼 a, f (pivot r d (a+e))) = 𝔼 a, f (pivot r d a) :=
    Fintype.expect_equiv (Equiv.addRight e) _ (fun a => f (pivot r d a)) (fun _ => rfl)
  have both (a) : f (pivot r d a) + f (pivot r d (a+e)) = f 0 + f 1 := by rw [s,point]
  have t : (𝔼 a, (f (pivot r d a) + f (pivot r d (a+e)))) = f 0 + f 1 := by
    simp_rw [both,Fintype.expect_const]
  rw [Finset.expect_add_distrib,eq] at t
  linarith only [t]

variable (f g : Tail I → ℝ)

def after (d : Tail I) (c : Bit) :=
  if c = 0 then (pair f f d + pair g g d)/2 else (𝔼 v, pair f g (d+v))

def exposed (r : Bit) (d : Tail I) := 𝔼 a, after f g d (pivot r d a)

theorem hit (z : (𝔼 i, f i) + (𝔼 i, g i) = 0) (r : Bit) (d : Tail I)
    (bad : (r,d) ≠ 0) : exposed f g r d ≤ 3/4 * energy f g := by
  have a : after f g d 1 ≤ energy f g/2 := by
    rw [after,if_neg one_ne_zero,across f g d z]
    linarith [sq_nonneg (𝔼 i, f i)]
  have e := nonneg f g
  unfold exposed
  by_cases p : d = 0
  · subst d
    have k := (binary r).resolve_left (fun h => bad (by rw [h]; rfl))
    have w (v : Tail I) : pivot r 0 v = 1 := by simp [pivot,parity,k]
    simp_rw [w,Fintype.expect_const]
    linarith
  rw [fair r p]
  have b : after f g d 0 ≤ energy f g := by
    rw [after,if_pos rfl]
    have h := aligned f f d
    have j := aligned g g d
    unfold energy at *
    linarith
  linarith only [a,b]

end
end D0.Independent.Sweep
