import Mathlib

/-! Algebra used in the paid unitary boundary construction.
The physical admissibility of the signed carrier is not a formal hypothesis
about all D0 executions. -/

namespace D0CyclicPayment

/-- Two-place integer meter for an arbitrary nonnegative elementary length. -/
theorem meter (k d : ℕ) (hd : d ≤ 1) :
    let b := (d+k)%2
    let c := (k+d+b)/2
    2*c = k+d+b ∧ d ≤ c ∧ (3 ≤ k → d+b < c) := by
  dsimp
  omega

/-- Each paid path is counted with one common information term on a join. -/
theorem glue {a b d k l x y : ℤ}
    (h : 2*x = k-a-b) (g : 2*y = l-b-d) :
    2*(x+y+b) = (k+l)-a-d := by omega

/-- Equality of complete weighted maps, not a match of their norms. -/
theorem normalize {A : Type*} [Monoid A]
    {s t a b u v : A} (h : s * a * s = u) (g : s * b * s = v)
    (ht : t = s*s) : s * (b*t*a) * s = v*u := by
  rw [← h, ← g, ht]
  simp only [mul_assoc]

/-- Every realization has the same one-period operator. -/
theorem roundtrip {A : Type*} [Monoid A] {f r s : A} (hr : r*f = 1) :
    s*r*f = s := by rw [mul_assoc, hr, mul_one]

/-- The basis change for adjacent clock slices. -/
theorem slice {A : Type*} [Group A] (x y f g : A) :
    (g*y)*(f*x)⁻¹*f = g*(y*x⁻¹) := by group

/-- The return to the root must see an eigenmode of the round trip. -/
theorem root_observes {V W : Type*} [AddCommGroup V] [Module ℂ V]
    [AddCommGroup W] [Module ℂ W]
    (T : V →ₗ[ℂ] V) (b : V →ₗ[ℂ] W) (v : V) (a : ℂ)
    (he : T v = a • v) (hd : b v = 0)
    (hc : ∀ x : V, (∀ n : ℕ, b ((T ^ n) x) = 0) → x = 0) :
    v = 0 := by
  apply hc
  intro n
  have aux : ∀ j : ℕ, (T ^ j) v = a^j • v := by
    intro j
    induction j with
    | zero => simp
    | succ j ih =>
      rw [pow_succ', Module.End.mul_apply, ih, map_smul, he, smul_smul, pow_succ]
  rw [aux, map_smul, hd, smul_zero]

/-- An eigenvector of a lossless compression on the unit circle is an
eigenvector of the full step, with no projected component. -/
theorem compression {V : Type*} [NormedAddCommGroup V] [NormedSpace ℂ V]
    (x active archive : V) (z : ℂ) (hz : ‖z‖ = 1) (he : archive = z • x)
    (loss : ‖x‖^2 = ‖active‖^2 + ‖archive‖^2) :
    active = 0 ∧ active + archive = z • x := by
  have hn : ‖archive‖ = ‖x‖ := by rw [he, norm_smul, hz, one_mul]
  have ha : active = 0 := by
    apply norm_eq_zero.mp
    rw [hn] at loss
    nlinarith
  exact ⟨ha, by rw [ha, zero_add, he]⟩

/-- No unknown rotation on an archive output contributes to leakage. -/
theorem effect {A : Type*} [Ring A] [StarRing A] {q j b l v : A}
    (hq : q*v = j*b) (hj : star j*j = 1) (hl : star b*b = l) :
    star (q*v)*(q*v) = l := by
  rw [hq, star_mul, mul_assoc, ← mul_assoc (star j), hj, one_mul, hl]

/-- Frequencies in the synchronized return are all distinct. -/
theorem digits (n i j : ℕ)
    (h : (2*(2*(i:ℤ)-(2^n-1))) = (2*(2*(j:ℤ)-(2^n-1)))) :
    i = j := by omega

/-- An elementary transport leaves a zero input untouched, and moves an
arbitrary other input through two XOR gates without branching on that input. -/
theorem transport (x : Bool) :
    let a := xor false x
    let t := xor x a
    (t, a) = (false, x) := by cases x <;> decide

end D0CyclicPayment
