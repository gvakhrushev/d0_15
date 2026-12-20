import Mathlib.Analysis.Matrix.Order
import Mathlib.LinearAlgebra.Matrix.Rank
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.LinearCombination
import Mathlib.Tactic.Ring
import Mathlib.Tactic.FieldSimp

/-! First return to a previous port. No phase data are used in the
rank obstruction. The two columns may have unrelated complex phases. -/

namespace D0ReturnHankel
open Matrix
open scoped ComplexConjugate ComplexOrder

def mass (z : ℂ) := z * conj z

theorem mass_read (z : ℂ) : mass z = (Complex.normSq z : ℂ) :=
  Complex.mul_conj z

theorem mass_ne {z : ℂ} (h : z ≠ 0) : mass z ≠ 0 := by
  rw [mass_read, Complex.ofReal_ne_zero, ne_eq, Complex.normSq_eq_zero]
  exact h

theorem mass_mul (x y : ℂ) : mass (x*y) = mass x * mass y := by
  unfold mass
  rw [map_mul]
  ring

/-- A two-mode amplitude recurrence with any complex coefficients.
The conjugates are expanded only in this scalar identity. -/
theorem energy (c r x d : ℂ) :
    let v := c*x + d
    let w := c*v + r*d
    let z := c*w + r*(r*d)
    let C := mass c
    let R := mass r
    let a := r*conj c + conj r*c
    mass z - (C+a)*mass w + (C*a+R*C)*mass v - R*C^2*mass x =
      R*(R-C)*mass d := by
  dsimp only [mass]
  simp only [map_add, map_mul]
  ring

theorem tail (c r x v w z : ℂ)
    (s : w-c*v = r*(v-c*x)) (t : z-c*w = r*(w-c*v))
    (hw : mass w = mass c * mass v) (hz : mass z = mass c * mass w) :
    mass r * mass c * (mass v - mass c * mass x) =
        mass r * (mass r - mass c) * mass (v-c*x) := by
  have b : c*x+(v-c*x) = v := by abel
  have g : c*v+r*(v-c*x) = w := by rw [← s]; abel
  have h : c*w+r*(r*(v-c*x)) = z := by rw [← s, ← t]; abel
  have eq := energy c r x (v-c*x)
  dsimp only at eq
  rw [b, g, h, hz, hw] at eq
  rw [← eq]
  ring

/-- A and B cannot both have the postulated rows of probabilities. -/
theorem two_trains (c r a b e f x y z w : ℂ)
    (hc : c ≠ 0) (hr : r ≠ 0)
    (a1 : mass b = mass c*mass a) (a2 : mass e = mass c*mass b)
    (a3 : mass f = mass c*mass e)
    (b1 : mass y ≠ mass c*mass x) (b2 : mass z = mass c*mass y)
    (b3 : mass w = mass c*mass z)
    (na : b-c*a ≠ 0)
    (s : e-c*b = r*(b-c*a)) (t : f-c*e = r*(e-c*b))
    (p : z-c*y = r*(y-c*x)) (q : w-c*z = r*(z-c*y)) : False := by
  have h := tail c r a b e f s t a2 a3
  rw [a1, sub_self, mul_zero] at h
  have mr := mass_ne hr
  have sub := (mul_eq_zero.mp ((mul_eq_zero.mp h.symm).resolve_right
    (mass_ne na))).resolve_left mr
  have v := tail c r x y z w p q b2 b3
  rw [sub, mul_zero, zero_mul] at v
  exact mul_ne_zero (mul_ne_zero mr (mass_ne hc)) (sub_ne_zero.mpr b1) v

/-- The two adjacent nonzero positions of each period give one equation. -/
theorem adjacent (u v w a b d e : ℂ) (nv : v ≠ 0)
    (one : a*w+b*v = 0) (two : b*u+d*v = 0) (three : d*w+e*v = 0) :
    d = u*w/v^2*a ∧ e = u*w/v^2*b := by
  constructor
  · field_simp
    linear_combination v*two-u*one
  · field_simp
    linear_combination v*three-w*two

theorem chain_zero (g : ℕ) (a b : ℂ) (v : ℕ → ℂ) (hb : b ≠ 0)
    (chain : ∀ i, i < g → a*v i+b*v (i+1) = 0)
    (start : v 0 = 0) : ∀ i, i ≤ g → v i = 0 := by
  intro i
  induction i with
  | zero => exact fun _ => start
  | succ i ih =>
    intro le
    have z := chain i le
    rw [ih (by omega), mul_zero, zero_add] at z
    exact (mul_eq_zero.mp z).resolve_left hb

/-- At least two positions per period. The notation g+2 is the period
and v is the last half of a putative linear dependency on the rows.
The equations are the sparse columns after eliminating the first half. -/
theorem no_relation (g : ℕ) (v : ℕ → ℂ) (c a b d e x y z w : ℂ)
    (hc : c ≠ 0)
    (a1 : mass b = mass c*mass a) (a2 : mass d = mass c*mass b)
    (a3 : mass e = mass c*mass d)
    (b1 : mass y ≠ mass c*mass x) (b2 : mass z = mass c*mass y)
    (b3 : mass w = mass c*mass z)
    (chain : ∀ i, i < g+1 → (b-c*a)*v i+(y-c*x)*v (i+1) = 0)
    (wrap : (y-c*x)*v 0+(d-c*b)*v (g+1) = 0)
    (next : (d-c*b)*v g+(z-c*y)*v (g+1) = 0)
    (wrap' : (z-c*y)*v 0+(e-c*d)*v (g+1) = 0)
    (last : (e-c*d)*v g+(w-c*z)*v (g+1) = 0) :
    ∀ i, i ≤ g+1 → v i = 0 := by
  have ny : y-c*x ≠ 0 := fun h => b1 ((congrArg mass (sub_eq_zero.mp h)).trans
    (mass_mul c x))
  apply chain_zero (g+1) (b-c*a) (y-c*x) v ny chain
  by_contra nu
  have nv : v (g+1) ≠ 0 := by
    intro h
    rw [h, mul_zero, add_zero] at wrap
    exact mul_ne_zero ny nu wrap
  have nz : (b-c*a)*v g ≠ 0 := by
    have step := chain g (by omega)
    intro hz
    rw [hz, zero_add] at step
    exact mul_ne_zero ny nv step
  have na := left_ne_zero_of_mul nz
  have nw := right_ne_zero_of_mul nz
  have nr := div_ne_zero (mul_ne_zero nu nw) (pow_ne_zero 2 nv)
  obtain ⟨s, p⟩ := adjacent _ _ _ _ _ _ _ nv (chain g (by omega)) wrap next
  obtain ⟨t, q⟩ := adjacent _ _ _ _ _ _ _ nv next wrap' last
  exact two_trains c _ a b d e x y z w hc nr a1 a2 a3 b1 b2 b3 na s t p q

/-- With f left unread, the two-by-two minors do not require a reference
branch or a phase calibration. -/
theorem one_train (a b c u v : ℂ) (nb : b ≠ 0)
    (gap : mass b * mass b ≠ mass a * mass c)
    (h : a*u+b*v = 0) (k : b*u+c*v = 0) :
    u = 0 ∧ v = 0 := by
  have nz : b*b-a*c ≠ 0 := by
    intro eq
    apply gap
    rw [← mass_mul, ← mass_mul, sub_eq_zero.mp eq]
  have du : (b*b-a*c)*u = 0 := by linear_combination b*k-c*h
  have hu := (mul_eq_zero.mp du).resolve_left nz
  rw [hu, mul_zero, zero_add] at h
  exact ⟨hu, (mul_eq_zero.mp h).resolve_left nb⟩

section
variable {ι κ τ : Type*} [Fintype ι] [Fintype κ] [Fintype τ]

/-- The aperture cannot have more hidden directions than the rank
deficit in a table of successive observations on refused states. -/
theorem rank_selection (ob : Matrix ι κ ℂ) (go : Matrix κ τ ℂ)
    (full : (ob*go).rank = Fintype.card ι)
    (d r e : ℕ) (room : Fintype.card κ + r ≤ d)
    (size : d ≤ Fintype.card ι + e) (active : e ≤ r) :
    r = e ∧ d = Fintype.card ι + e ∧ Fintype.card κ = Fintype.card ι := by
  have h := (Matrix.rank_mul_le_left ob go).trans ob.rank_le_card_width
  rw [full] at h
  omega

end

def position (g i : ℕ) : Fin (g+2) := ⟨i%(g+2), Nat.mod_lt _ (by omega)⟩

abbrev Rows (g : ℕ) := Bool × Fin (g+2)

def stripe (g i : ℕ) (a b : ℂ) : Rows g → ℂ :=
  Pi.single (false, position g i) a + Pi.single (true, position g i) b

/-- A physical panel with arbitrary other columns. The period is g+2.
The hypotheses below specify the columns for the two issued answers.
On the first, the second nonzero amplitude is c times the first.
A=(a,b,d,e) and B=(x,y,z,w) give the second answer. -/
theorem panel_rank {κ : Type*} [Fintype κ] (g : ℕ)
    (M : Matrix (Rows g) κ ℂ) (T c a b d e x y z w : ℂ)
    (hT : T ≠ 0) (hc : c ≠ 0)
    (a1 : mass b = mass c*mass a) (a2 : mass d = mass c*mass b)
    (a3 : mass e = mass c*mass d)
    (b1 : mass y ≠ mass c*mass x) (b2 : mass z = mass c*mass y)
    (b3 : mass w = mass c*mass z)
    (first : ∀ i, i ≤ g+1 → ∃ j, M.col j = stripe g i T (c*T))
    (adj : ∀ i, i < g+1 → ∃ j, M.col j = stripe g i a b + stripe g (i+1) x y)
    (wrap : ∃ j, M.col j = stripe g 0 x y + stripe g (g+1) b d)
    (next : ∃ j, M.col j = stripe g g b d + stripe g (g+1) y z)
    (wrap' : ∃ j, M.col j = stripe g 0 y z + stripe g (g+1) d e)
    (last : ∃ j, M.col j = stripe g g d e + stripe g (g+1) z w) :
    M.rank = 2*(g+2) := by
  suffices lin : LinearIndependent ℂ M.row by
    simpa only [Rows, Fintype.card_prod, Fintype.card_bool, Fintype.card_fin] using
      lin.rank_matrix
  apply Matrix.vecMul_injective_iff.mp
  intro p q same
  change p ᵥ* M = q ᵥ* M at same
  let u := p-q
  let f := fun i => u (false, position g i)
  let v := fun i => u (true, position g i)
  have ann : ∀ j, u ⬝ᵥ M.col j = 0 := by
    intro j
    change ((p-q) ᵥ* M) j = 0
    rw [Matrix.sub_vecMul, same, sub_self]
    rfl
  have pair : ∀ i A B, u ⬝ᵥ stripe g i A B = f i*A+v i*B := by
    intro i A B
    rw [stripe, dotProduct_add, dotProduct_single, dotProduct_single]
  have step : ∀ i, i ≤ g+1 → f i = -(c*v i) := by
    intro i hi
    obtain ⟨j, h⟩ := first i hi
    have eq := ann j
    rw [h, pair] at eq
    apply mul_right_cancel₀ hT
    linear_combination eq
  have two : ∀ i k A B X Y, i ≤ g+1 → k ≤ g+1 →
      (∃ j, M.col j = stripe g i A B + stripe g k X Y) →
      (B-c*A)*v i+(Y-c*X)*v k = 0 := by
    rintro i k A B X Y hi hk ⟨j,h⟩
    have eq := ann j
    rw [h, dotProduct_add, pair, pair, step _ hi, step _ hk] at eq
    linear_combination eq
  have van := no_relation g v c a b d e x y z w hc a1 a2 a3 b1 b2 b3
    (fun i hi => two i (i+1) a b x y (by omega) (by omega) (adj i hi))
    (two 0 (g+1) x y b d (by omega) le_rfl wrap)
    (two g (g+1) b d y z (by omega) le_rfl next)
    (two 0 (g+1) y z d e (by omega) le_rfl wrap')
    (two g (g+1) d e z w (by omega) le_rfl last)
  apply sub_eq_zero.mp
  funext s
  rcases s with ⟨h,i⟩
  have hi : i.val ≤ g+1 := by omega
  have pos : position g i.val = i := Fin.ext (Nat.mod_eq_of_lt i.isLt)
  cases h
  · have z0 := step _ hi
    rw [van _ hi, mul_zero, neg_zero] at z0
    dsimp only [f] at z0
    rw [pos] at z0
    exact z0
  · have z1 := van _ hi
    dsimp only [v] at z1
    rw [pos] at z1
    exact z1

/-- On a signed cyclic tape with at least three positions and a
single-step output, coefficients of the unitary and the reciprocal
identity force a genuine data projection. -/
theorem tape_coefficients {ι : Type*} [Fintype ι] [DecidableEq ι]
    (A B : Matrix ι ι ℂ) (base : Aᴴ+B = 1)
    (ortho : Aᴴ*B = 0) (unit : Aᴴ*A+Bᴴ*B = 1) :
    A = 1-B ∧ B*B = B ∧ Bᴴ = B := by
  have left : Aᴴ = 1-B := eq_sub_of_add_eq base
  have yy : B*B = B := by
    rw [left, Matrix.sub_mul, Matrix.one_mul] at ortho
    exact (sub_eq_zero.mp ortho).symm
  have triple : B*Bᴴ*B = B := by
    have h := congrArg (fun X => B*X) unit
    dsimp only at h
    rw [Matrix.mul_add, ← Matrix.mul_assoc, left, Matrix.mul_sub, Matrix.mul_one,
      yy, sub_self, Matrix.zero_mul, zero_add, ← Matrix.mul_assoc] at h
    exact h
  have b : Bᴴ*B = B := by
    apply sub_eq_zero.mp
    apply trace_conjTranspose_mul_self_eq_zero_iff.mp
    have adj := congrArg (fun X => Xᴴ) yy
    simp only [conjTranspose_mul] at adj
    rw [conjTranspose_sub, conjTranspose_mul, conjTranspose_conjTranspose,
      Matrix.sub_mul, Matrix.mul_sub, Matrix.mul_sub, Matrix.mul_assoc Bᴴ B,
      ← Matrix.mul_assoc B Bᴴ, triple, ← Matrix.mul_assoc Bᴴ Bᴴ, adj, Matrix.mul_assoc,
      yy, sub_self, trace_zero]
  have self := congrArg (fun X => Xᴴ) b
  simp only [conjTranspose_mul, conjTranspose_conjTranspose] at self
  have eq : Bᴴ = B := self.symm.trans b
  refine ⟨?_, yy, eq⟩
  have h := congrArg (fun X => Xᴴ) left
  simpa only [conjTranspose_conjTranspose, conjTranspose_sub, conjTranspose_one, eq] using h

/-- The real recurrence for a quaternionic column takes five
coordinates. A reversible linear recurrence cannot vanish over the
full dimension immediately after a nonzero reading. -/
theorem reversible_tail {V : Type*} [AddCommGroup V] [Module ℝ V]
    [FiniteDimensional ℝ V] (d : ℕ) (room : Module.finrank ℝ V ≤ d)
    (T : V ≃ₗ[ℝ] V) (x : V) (f : V →ₗ[ℝ] ℝ)
    (tail_zero : ∀ n : ℕ, 1 ≤ n → n ≤ d → f ((T^n) x) = 0) :
    f x = 0 := by
  by_contra nonzero
  have lin : LinearIndependent ℝ (fun i : Fin (d+1) => (T^i.val) x) := by
    rw [Fintype.linearIndependent_iff]
    intro a rel i
    by_contra ni
    let s := Finset.univ.filter (fun k => a k ≠ 0)
    have hi : i ∈ s := Finset.mem_filter.mpr ⟨Finset.mem_univ _, ni⟩
    obtain ⟨k, hk, first⟩ := s.exists_min_image Fin.val ⟨i, hi⟩
    let out := f.comp (T^k.val).symm.toLinearMap
    have test := congrArg out rel
    rw [map_sum, map_zero, Finset.sum_eq_single k] at test
    · rw [map_smul, smul_eq_mul] at test
      change a k * f ((T^k.val).symm ((T^k.val) x)) = 0 at test
      rw [LinearEquiv.symm_apply_apply] at test
      exact mul_ne_zero (Finset.mem_filter.mp hk).2 nonzero test
    · intro j hj h
      by_cases ha : a j = 0
      · rw [ha, zero_smul, map_zero]
      have le := first j (Finset.mem_filter.mpr ⟨hj, ha⟩)
      have neq : j.val ≠ k.val := fun eq => h (Fin.ext eq)
      have pow : T^j.val = (T^k.val)*(T^(j.val-k.val)) := by
        rw [← pow_add, Nat.add_sub_of_le le]
      rw [map_smul, pow]
      change a j • f ((T^k.val).symm ((T^k.val) ((T^(j.val-k.val)) x))) = 0
      rw [LinearEquiv.symm_apply_apply, tail_zero _ (by omega) (by omega), smul_zero]
    · simp
  have size := lin.fintype_card_le_finrank
  rw [Fintype.card_fin] at size
  omega

end D0ReturnHankel
