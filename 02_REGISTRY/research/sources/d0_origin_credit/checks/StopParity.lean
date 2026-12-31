import WasteInternal

/-!
The cubic clock and a shifted initial or terminal zone never give
an exact tie with an integer number of ticks. All three zone sizes
are odd. Reduction modulo two is enough, including unequal zones.
-/
noncomputable section
namespace D0.Origin.Path
open D0.ScenePrice D0.Stationary D0.Far Filter
open scoped Classical Topology

variable {p r k x y : ℝ} {s t : Zone} {l j n b : ℕ}

private def EvenPart (r x : ℝ) := ∃ a b c : ℤ, x = a*r^2+b*r+2*c

private theorem plus_even (a : EvenPart r x) (b : EvenPart r y) : EvenPart r (x+y) := by
  obtain ⟨i,j,k,u⟩ := a
  obtain ⟨l,m,n,v⟩ := b
  refine ⟨i+l,j+m,k+n,?_⟩
  rw [u,v]
  push_cast
  ring

private theorem int_even (a : EvenPart r x) (z : ℤ) : EvenPart r ((z:ℝ)*x) := by
  obtain ⟨i,j,k,u⟩ := a
  refine ⟨z*i,z*j,z*k,?_⟩
  rw [u]
  push_cast
  ring

private theorem minus_even (a : EvenPart r x) (b : EvenPart r y) : EvenPart r (x-y) := by
  simpa [sub_eq_add_neg] using plus_even a (int_even b (-1))

private theorem odd_size (r : ℝ) (s : Zone) : EvenPart r (r+size s-1) := by
  cases s
  · exact ⟨0,1,4,by simp [size]; ring⟩
  · exact ⟨0,1,5,by simp [size]; ring⟩
  · exact ⟨0,1,6,by simp [size]; ring⟩

variable (h : Scale p r k)
include h

private theorem times_r (a : EvenPart r x) : EvenPart r (r*x) := by
  obtain ⟨i,j,m,u⟩ := a
  refine ⟨j,359*i+2*m,1287*i,?_⟩
  push_cast
  linear_combination r*u + (i:ℝ)*h.root

private theorem mult_even (a : EvenPart r x) (b : EvenPart r y) : EvenPart r (x*y) := by
  obtain ⟨i,j,m,u⟩ := b
  have left := times_r h a
  have both := plus_even (plus_even (int_even (times_r h left) i) (int_even left j))
    (int_even a (2*m))
  rw [u]
  convert both using 1
  push_cast
  ring

private theorem times_odd (a : EvenPart r x) (b : EvenPart r (y-1)) : EvenPart r (x*y) := by
  convert plus_even (mult_even h a b) a using 1
  ring

private theorem sq_odd (a : EvenPart r (x-1)) : EvenPart r (x^2-1) := by
  convert plus_even (times_odd h a a) a using 1
  ring

private theorem unit_impossible {m : ℕ} : ¬ EvenPart r ((-1:ℝ)^m) := by
  have odd : ∃ j : ℤ, (-1:ℝ)^m = 2*j+1 := by
    induction m with
    | zero => exact ⟨0,by norm_num⟩
    | succ m ih =>
      obtain ⟨j,eq⟩ := ih
      refine ⟨-j-1,?_⟩
      rw [pow_succ,eq]
      push_cast
      ring
  obtain ⟨j,eq⟩ := odd
  rintro ⟨a,b,c,hi⟩
  have zero := D0.Far.constant h a b (2*c-2*j-1) (by push_cast; linarith)
  omega

theorem no_equal_ratio (s t : Zone) {l : ℕ} (positive : 0 < l) (j : ℕ) :
    (r^l * (r+size t))^2 ≠ p^j * (r+size s)^2 := by
  let A := (r^l*(r+size t))^2
  let B := (r+size s)^2
  have a : EvenPart r A := by
    obtain ⟨i,rfl⟩ := Nat.exists_eq_succ_of_ne_zero positive.ne'
    have m := times_odd h (D0.Far.power h i) (odd_size r t)
    unfold A
    rw [pow_two]
    exact mult_even h m m
  have b : EvenPart r (B-1) := sq_odd h (odd_size r s)
  intro same
  change A=p^j*B at same
  obtain ⟨m,companion⟩ := companions h j
  have e := minus_even (int_even (times_odd h a b) m) (mult_even h a a)
  have eq : (m:ℝ)*(A*B)-A*A = (-1:ℝ)^j * B^2 := by
    rw [← companion,same,← show p*(1-p) = -1 by linarith [h.golden],mul_pow]
    ring
  rw [eq] at e
  have tail := int_even (sq_odd h b) ((-1:ℤ)^j)
  push_cast at tail
  apply unit_impossible h (m:=j)
  convert minus_even e tail using 1
  ring

#print axioms D0.Origin.Path.no_equal_ratio
end D0.Origin.Path
