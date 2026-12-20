import Mathlib.Analysis.Matrix.Order
import Mathlib.Analysis.Matrix.PosDef
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.LinearCombination
import Mathlib.Tactic.Ring

/-! Ordinary unread measurements. The columns of x contain the amplitudes
of all histories at the indicated time, including all failure branches.
Zero columns can be added to give them the same type on a finite interval. -/

namespace D0BinaryContinuation

open Matrix
open scoped ComplexOrder

section
variable {n k : Type*} [Fintype n] [Fintype k] [DecidableEq n]

/-- If no events are dropped, the outgoing columns span the unsplit wave. -/
theorem all_outcomes {a : Type*} [Fintype a]
    (C : a → Matrix n n ℂ) (x y : Matrix n k ℂ) (B : a → Matrix k k ℂ)
    (complete : ∑ j, C j = 1) (listed : ∀ j, C j*x = y*B j) :
    x = y*(∑ j, B j) := by
  rw [Matrix.mul_sum, ← Matrix.one_mul x, ← complete, Matrix.sum_mul]
  exact Finset.sum_congr rfl (fun j _ => listed j)

/-- Lossless total mass for a list of histories forces isometry
on their whole span. -/
theorem no_loss (T : Matrix n n ℂ) (x : Matrix n k ℂ)
    (cap : PosSemidef (1-Tᴴ*T))
    (mass : trace ((T*x)ᴴ*(T*x)) = trace (xᴴ*x)) :
    Tᴴ*(T*x) = x := by
  have pos := cap.conjTranspose_mul_mul_same x
  have gram : xᴴ*(1-Tᴴ*T)*x = 0 := by
    apply pos.trace_eq_zero_iff.mp
    rw [Matrix.mul_assoc, Matrix.sub_mul, Matrix.one_mul, Matrix.mul_sub,
        Matrix.mul_assoc Tᴴ T, ← Matrix.mul_assoc xᴴ Tᴴ, ← conjTranspose_mul,
        trace_sub, mass, sub_self]
  have hit : (1-Tᴴ*T)*x = 0 := by
    rw [Matrix.mul_assoc] at gram
    ext i j
    have h := congrFun (congrFun gram j) j
    exact congrFun ((cap.dotProduct_mulVec_zero_iff (x.col j)).mp h) i
  rw [Matrix.sub_mul, Matrix.one_mul, Matrix.mul_assoc, sub_eq_zero] at hit
  exact hit.symm

/-- Two positive endpoint weights enter symmetrically. One step
with no loss on an eigenvector cannot tilt its outgoing unitary image. -/
theorem entry (s a : ℝ) (u t : ℂ) (hs : 0 < s) (ha : 0 < a)
    (raw : t = (s : ℂ)*(u*a)) (back : ((s : ℂ)*t)*a = u) :
    t = u := by
  have h : (1 : ℂ) + (s : ℂ)*(a : ℂ) ≠ 0 := by
    exact_mod_cast (show (1 : ℝ)+s*a ≠ 0 by positivity)
  apply sub_eq_zero.mp
  exact (mul_eq_zero.mp (show ((1 : ℂ)+(s : ℂ)*(a : ℂ))*(t-u) = 0 from
    by linear_combination raw + back)).resolve_left h

theorem one_step [DecidableEq k] (T U S : Matrix n n ℂ) (s : n → ℝ)
    (x : Matrix n k ℂ) (a : k → ℝ) (A R : Matrix k k ℂ)
    (sd : S = diagonal (fun i => (s i : ℂ))) (hs : ∀ i, 0 < s i)
    (ad : A = diagonal (fun j => (a j : ℂ))) (ha : ∀ j, 0 < a j)
    (inv : A*R = 1) (sym : Sᴴ = S)
    (raw : T = S*U*S) (unit : U*Uᴴ = 1)
    (iso : Tᴴ*(T*x) = x) (initial : S*x = x*A) :
    T*x = U*x ∧ S*(U*x) = (U*x)*R := by
  have forward : T*x = S*(U*x*A) := by
    rw [raw, Matrix.mul_assoc, initial, Matrix.mul_assoc S U, Matrix.mul_assoc U x]
  have tr : Tᴴ = S*(Uᴴ*S) := by rw [raw, conjTranspose_mul, conjTranspose_mul, sym]
  have step : S*(T*x)*A = U*x := by
    have e : S*(Uᴴ*(S*(T*x))) = x := by
      rwa [tr, Matrix.mul_assoc, Matrix.mul_assoc Uᴴ S] at iso
    have cancel : Function.Injective (fun w : Matrix n k ℂ => S*w) := by
      intro v w h
      dsimp only at h
      ext i j
      have h1 := congrFun (congrFun h i) j
      rw [sd, diagonal_mul, diagonal_mul] at h1
      exact mul_left_cancel₀ (show (s i : ℂ) ≠ 0 by exact_mod_cast (hs i).ne') h1
    have result : Uᴴ*(S*(T*x))*A = x := by
      apply cancel
      dsimp only
      rw [← Matrix.mul_assoc, e, initial]
    have both := congrArg (fun w => U*w) result
    dsimp only at both
    rwa [← Matrix.mul_assoc U, ← Matrix.mul_assoc U Uᴴ, unit, Matrix.one_mul] at both
  have out : T*x = U*x := by
    ext i j
    have f := congrFun (congrFun forward i) j
    have b := congrFun (congrFun step i) j
    rw [sd, ad, diagonal_mul, mul_diagonal] at f
    rw [sd, ad, mul_diagonal, diagonal_mul] at b
    exact entry _ _ _ _ (hs i) (ha j) f b
  refine ⟨out, ?_⟩
  calc
    _ = S*(T*x) := by rw [out]
    _ = _ := by rw [← step, Matrix.mul_assoc _ A R, inv, Matrix.mul_one]

/-- The observed columns may change and the readings may split them.
On a finite cyclic window this cannot conceal a nonunitary scaling. -/
theorem orbit_step [DecidableEq k] (T U S : Matrix n n ℂ) (s : n → ℝ)
    (x v : ℕ → Matrix n k ℂ) (a : ℕ → k → ℝ) (A : ℕ → Matrix k k ℂ)
    (sd : S = diagonal (fun i => (s i : ℂ))) (hs : ∀ i, 0 < s i)
    (ad : ∀ j, A j = diagonal (fun i => (a j i : ℂ))) (ha : ∀ j i, 0 < a j i)
    (inv : ∀ j, A j*A (j+1) = 1) (sym : Sᴴ = S)
    (raw : T = S*U*S) (unit : U*Uᴴ = 1) (cap : PosSemidef (1-Tᴴ*T))
    (N : ℕ) (init : S*v 0 = v 0*A 0) (start : ∃ w, v 0 = x 0*w)
    (path : ∀ j, v (j+1) = U*v j)
    (record : ∀ j < N, ∃ w, T*x j = x (j+1)*w)
    (mass : ∀ j < N, trace ((T*x j)ᴴ*(T*x j)) = trace ((x j)ᴴ*x j))
    (B : ℕ → Matrix k n ℂ) (cover : (∑ j ∈ Finset.range N, v j*B j) = 1) :
    T = U := by
  have propagate (j : ℕ) (hj : j < N) (e : S*v j = v j*A j)
      (hit : ∃ w, v j = x j*w) :
      T*v j = U*v j ∧ S*v (j+1) = v (j+1)*A (j+1) := by
    have iso : Tᴴ*(T*v j) = v j := by
      obtain ⟨w, eq⟩ := hit
      rw [eq, ← Matrix.mul_assoc T (x j), ← Matrix.mul_assoc Tᴴ (T*x j),
          no_loss T (x j) cap (mass j hj)]
    rw [path]
    exact one_step T U S s (v j) _ _ _ sd hs (ad j) (ha j) (inv j) sym raw unit iso e
  have seen (j : ℕ) (hj : j ≤ N) :
      S*v j = v j*A j ∧ ∃ w, v j = x j*w := by
    induction j with
    | zero => exact ⟨init, start⟩
    | succ j ih =>
      obtain ⟨e, hit⟩ := ih (Nat.le_of_succ_le hj)
      obtain ⟨step, nextEq⟩ := propagate j hj e hit
      obtain ⟨w, h⟩ := hit
      obtain ⟨z, g⟩ := record j hj
      refine ⟨nextEq, z*w, ?_⟩
      rw [path, ← step, h, ← Matrix.mul_assoc, g, Matrix.mul_assoc]
  have all : T*(∑ j ∈ Finset.range N, v j*B j) =
      U*(∑ j ∈ Finset.range N, v j*B j) := by
    rw [Matrix.mul_sum, Matrix.mul_sum]
    apply Finset.sum_congr rfl
    intro j hj
    have h := Finset.mem_range.mp hj
    obtain ⟨e, hit⟩ := seen j (Nat.le_of_lt h)
    rw [← Matrix.mul_assoc, ← Matrix.mul_assoc, (propagate j h e hit).1]
  rwa [cover, Matrix.mul_one, Matrix.mul_one] at all

omit [DecidableEq n] in
/-- A binary marginal suffices if the incoming columns still agree. -/
theorem same_yes (P E : Matrix n n ℂ) (x : Matrix n k ℂ)
    (pe : P*E = E) (ep : E*P = E) (se : E*E = E)
    (ps : Pᴴ = P) (es : Eᴴ = E)
    (mass : trace ((P*x)ᴴ*(P*x)) = trace ((E*x)ᴴ*(E*x))) : P*x = E*x := by
  have h : (P*x)ᴴ*(E*x) = (E*x)ᴴ*(E*x) := by
    rw [conjTranspose_mul, conjTranspose_mul, ps, es, Matrix.mul_assoc,
        Matrix.mul_assoc xᴴ E, ← Matrix.mul_assoc P E, pe, ← Matrix.mul_assoc E E, se]
  have g : (E*x)ᴴ*(P*x) = (E*x)ᴴ*(E*x) := by
    rw [conjTranspose_mul, es, Matrix.mul_assoc, ← Matrix.mul_assoc E P, ep,
        Matrix.mul_assoc xᴴ E, ← Matrix.mul_assoc E E, se]
  apply sub_eq_zero.mp
  apply trace_conjTranspose_mul_self_eq_zero_iff.mp
  rw [conjTranspose_sub, Matrix.sub_mul, Matrix.mul_sub, Matrix.mul_sub, h, g,
      sub_self, sub_zero, trace_sub, mass, sub_self]

/-- The receiver needs only one probability per step. All earlier
readings are retained physically, and summed for the statistic. -/
theorem marginal_cut (P E : Matrix n n ℂ) (x y : ℕ → Matrix n k ℂ)
    (next : ℕ → Matrix n k ℂ → Matrix n k ℂ → Matrix n k ℂ)
    (pe : P*E = E) (ep : E*P = E) (se : E*E = E)
    (ps : Pᴴ = P) (es : Eᴴ = E) (N : ℕ) (init : x 0 = y 0)
    (stepP : ∀ j, x (j+1) = next j (P*x j) (x j-P*x j))
    (stepE : ∀ j, y (j+1) = next j (E*y j) (y j-E*y j))
    (mass : ∀ j < N, trace ((P*x j)ᴴ*(P*x j)) = trace ((E*y j)ᴴ*(E*y j)))
    (B : ℕ → Matrix k n ℂ) (A : Matrix n n ℂ)
    (cover : E*A+(∑ j ∈ Finset.range N, y j*B j) = 1) : P = E := by
  have agree (j : ℕ) (h : j ≤ N) : x j = y j := by
    induction j with
    | zero => exact init
    | succ j ih =>
      have u := ih (Nat.le_of_succ_le h)
      have t := mass j h
      rw [u] at t
      rw [stepP, stepE, u, same_yes P E _ pe ep se ps es t]
  have all : (P-E)*(E*A+∑ j ∈ Finset.range N, y j*B j) = 0 := by
    rw [Matrix.mul_add, ← Matrix.mul_assoc, Matrix.sub_mul, pe, se, sub_self,
        Matrix.zero_mul, zero_add, Matrix.mul_sum]
    apply Finset.sum_eq_zero
    intro j hj
    have h := Finset.mem_range.mp hj
    have t := mass j h
    rw [agree j (Nat.le_of_lt h)] at t
    rw [← Matrix.mul_assoc, Matrix.sub_mul, same_yes P E _ pe ep se ps es t,
        sub_self, Matrix.zero_mul]
  rw [cover, Matrix.mul_one] at all
  exact sub_eq_zero.mp all

end

section
variable {n k : Type*} [Fintype n] [DecidableEq k] [DecidableEq n]

/-- Compression on the reached columns from the sign of the physical
next admission. The premises are column equalities, not a tomography
hypothesis on superpositions. -/
theorem sign_compression (P R : Matrix n n ℂ) (x : Matrix n k ℂ)
    (d : k → ℂ) (ps : Pᴴ = P) (px : P*x = x)
    (iso : ∀ i j, (xᴴ*x) i j = if i = j then 1 else 0)
    (tag : ∀ i j, (P*((R+R-(1 : Matrix n n ℂ))*x)) i j = x i j * (d j + d j - 1)) :
    ∀ i j, (xᴴ*(R*x)) i j = if i = j then d j else 0 := by
  have back : xᴴ*P = xᴴ := by
    have h := congrArg conjTranspose px
    rwa [conjTranspose_mul, ps] at h
  intro i j
  have h : (xᴴ*(P*((R+R-(1 : Matrix n n ℂ))*x))) i j = (xᴴ*x) i j*(d j+d j-1) := by
    rw [Matrix.mul_apply, Matrix.mul_apply, Finset.sum_mul]
    apply Finset.sum_congr rfl
    intro l _
    rw [tag l j, mul_assoc]
  rw [← Matrix.mul_assoc, back, Matrix.sub_mul, Matrix.one_mul, Matrix.add_mul,
      Matrix.mul_sub, Matrix.mul_add, Matrix.sub_apply, Matrix.add_apply, iso] at h
  split_ifs at h ⊢ <;> linear_combination h/2

end

/-- The error in the scalar recurrence is charged to the loss
of the squared norm in the adjoint evolution. -/
theorem weighted_pair (a b r t s v : ℝ) (ha : 0 < a) (hb : 0 < b)
    (x : r^2 ≤ a*s) (y : t^2 ≤ b*v) : (r+t)^2 ≤ (a+b)*(s+v) := by
  have f : a*b*(r+t)^2 ≤ a*b*((a+b)*(s+v)) := by
    have one := mul_le_mul_of_nonneg_left x (show 0 ≤ b*(a+b) by positivity)
    have two := mul_le_mul_of_nonneg_left y (show 0 ≤ a*(a+b) by positivity)
    nlinarith only [one, two, sq_nonneg (b*r-a*t)]
  exact le_of_mul_le_mul_left f (mul_pos ha hb)

theorem mean_bound (y b u : ℕ → ℝ) (L C : ℝ) (hl : 0 < L)
    (terminal : ∀ j, b j^2 ≤ C*u j)
    (step : ∀ j, (y j-b j+b (j+1))^2 ≤ L*C*(u j-u (j+1))) (N : ℕ) :
    ((∑ j ∈ Finset.range N, y j)-b 0)^2 ≤ (1+N*L)*C*u 0 := by
  have go (n : ℕ) (i : ℕ) :
      ((∑ j ∈ Finset.range n, y (i+j))-b i)^2 ≤ (1+n*L)*C*u i := by
    induction n generalizing i with
    | zero => simpa using terminal i
    | succ n ih =>
      have h := weighted_pair L (1+n*L) (y i-b i+b (i+1))
        ((∑ j ∈ Finset.range n, y (i+1+j))-b (i+1)) (C*(u i-u (i+1))) (C*u (i+1))
        hl (by positivity) (by rw [← mul_assoc]; exact step i)
        (by rw [← mul_assoc]; exact ih (i+1))
      rw [Finset.sum_range_succ', Nat.add_zero, Nat.cast_succ]
      have shift : (fun j => y (i+(j+1))) = (fun j => y (i+1+j)) := by
        funext j
        congr 1
        omega
      rw [shift]
      convert h using 1 <;> ring
  simpa using go N 0

/-- Separate integer ranks by a half-unit gap without knowing the
rank of the candidate in advance. -/
theorem rank_threshold (rank old : ℕ) (f c : ℝ) (floor : old ≤ rank)
    (bound : (f-rank)^2 ≤ c*rank)
    (small : 4*c*(old+1) < 1) (nonneg : 0 ≤ c)
    (seen : f < old + 1/2) : rank = old := by
  by_contra h
  have t : (old : ℝ)+1 ≤ rank := by exact_mod_cast Nat.lt_of_le_of_ne floor (Ne.symm h)
  have width : 4*c < 1 := by
    nlinarith [mul_nonneg nonneg (Nat.cast_nonneg (α := ℝ) old)]
  have z : 4*c*rank < 1+((rank : ℝ)-(old+1)) := by
    nlinarith [mul_nonneg (sub_nonneg.mpr width.le) (sub_nonneg.mpr t)]
  have diff : (rank : ℝ)-f > rank-(old+1)+1/2 := by linarith
  have pow := pow_le_pow_left₀ (by linarith : (0 : ℝ) ≤ rank-(old+1)+1/2) diff.le 2
  nlinarith [sq_nonneg ((rank : ℝ)-(old+1))]

section
variable {n : Type*} [Fintype n] [DecidableEq n]

/-- The two possible directions of change have equal trace weight.
No commutation of the extra readings with the next cut is used. -/
theorem balance (L : Matrix n n ℂ →ₗ[ℂ] Matrix n n ℂ) (P : Matrix n n ℂ)
    (one : L 1 = 1) (tp : trace (L P) = trace P) :
    trace ((1-P)*L P) = trace (P*L (1-P)) := by
  rw [map_sub, one, Matrix.sub_mul, Matrix.one_mul, Matrix.mul_sub, Matrix.mul_one,
      trace_sub, trace_sub, tp]

theorem invisible_extra (P y : Matrix n n ℂ) (proj : P*P = P) :
    let q := 1-P
    let a := P*y*P+q*y*q
    P*a*P = P*y*P ∧ q*a*q = q*y*q := by
  dsimp only
  have l : P*(1-P) = 0 := by rw [Matrix.mul_sub, Matrix.mul_one, proj, sub_self]
  have r : (1-P)*P = 0 := by rw [Matrix.sub_mul, Matrix.one_mul, proj, sub_self]
  have z : (1-P)*(1-P) = 1-P := by rw [Matrix.mul_sub, Matrix.mul_one, r, sub_zero]
  constructor
  · rw [Matrix.mul_add, ← Matrix.mul_assoc P (P*y), ← Matrix.mul_assoc P P, proj,
        ← Matrix.mul_assoc P ((1-P)*y), ← Matrix.mul_assoc P (1-P), l, Matrix.zero_mul,
        Matrix.zero_mul, add_zero, Matrix.mul_assoc (P*y) P, proj]
  · rw [Matrix.mul_add, ← Matrix.mul_assoc (1-P) (P*y), ← Matrix.mul_assoc (1-P) P, r,
        Matrix.zero_mul, Matrix.zero_mul, zero_add, ← Matrix.mul_assoc (1-P) ((1-P)*y),
        ← Matrix.mul_assoc (1-P) (1-P), z, Matrix.mul_assoc ((1-P)*y) (1-P), z]

/-- The paid leakage is tested even if a further projective reading
has split the intervening transfer. Matching change mass controls all
hidden amplitudes before they are summed in the original step. -/
theorem switch_price {a : Type*} [Fintype a]
    (T E P : Matrix n n ℂ) (A : a → Matrix n n ℂ)
    (complete : ∑ i, A i = T)
    (mass : (∑ i, trace (((1-P)*A i*(P-E))ᴴ*((1-P)*A i*(P-E)))) = 0)
    (work : (1-P)*T*E = (1-E)*T*E) :
    ((1-P)*T*P)ᴴ*((1-P)*T*P) = ((1-E)*T*E)ᴴ*((1-E)*T*E) := by
  have z : ∀ i, (1-P)*A i*(P-E) = 0 := by
    have h := (Finset.sum_eq_zero_iff_of_nonneg (s := Finset.univ)
      (fun i _ => (posSemidef_conjTranspose_mul_self
        ((1-P)*A i*(P-E))).trace_nonneg)).mp mass
    exact fun i => trace_conjTranspose_mul_self_eq_zero_iff.mp (h i (Finset.mem_univ _))
  have quiet : (1-P)*T*(P-E) = 0 := by
    rw [← complete, Matrix.mul_sum, Matrix.sum_mul]
    simp only [z, Finset.sum_const_zero]
  rw [Matrix.mul_sub, sub_eq_zero] at quiet
  rw [quiet, work]

end

/-- No direction of change needs to be distinguished by the reader.
Positive excess is allowed for the intervening extra measurement. -/
theorem switch_gap (used observed hidden channels : ℝ)
    (estimate : hidden ≤ channels*(observed/2-used))
    (gap : hidden = 0 ∨ 1 ≤ hidden)
    (test : channels*(observed-2*used) < 2) : hidden = 0 := by
  rcases gap with h | h
  · exact h
  · exfalso
    linarith

section
variable {n : Type*} [Fintype n] [DecidableEq n]

/-- The two readings of the same physical tag. The coefficients
of the raw off-diagonal block and of the commutator are equal. -/
theorem reuse (Z A : Matrix n n ℂ) (zz : Z*Z = 1) (p q r : ℂ) :
    Z*(q • A + p • (Z*A*Z))*Z = p • A + q • (Z*A*Z) ∧
    (r • (Z*A*Z-A))*Z = r • (Z*A-A*Z) ∧
    Z*(r • (Z*A*Z-A)) = -(r • (Z*A-A*Z)) := by
  constructor
  · simp only [Matrix.mul_add, Matrix.add_mul, Matrix.mul_smul, Matrix.smul_mul]
    rw [← Matrix.mul_assoc Z (Z*A), ← Matrix.mul_assoc Z Z, zz, Matrix.one_mul,
        Matrix.mul_assoc A Z Z, zz, Matrix.mul_one, add_comm]
  constructor
  · rw [Matrix.smul_mul, Matrix.sub_mul, Matrix.mul_assoc _ Z Z, zz, Matrix.mul_one]
  · rw [Matrix.mul_smul, Matrix.mul_sub, ← Matrix.mul_assoc Z (Z*A), ← Matrix.mul_assoc,
        zz, Matrix.one_mul, ← smul_neg, neg_sub]

theorem two_directions (P A : Matrix n n ℂ) (sq : P*P = P) (sym : Pᴴ = P) :
    let u := P*A*(1-P)
    let v := (1-P)*A*P
    (u-v)ᴴ*(u-v) = uᴴ*u+vᴴ*v := by
  dsimp only
  have zero : (P*A*(1-P))ᴴ*((1-P)*A*P) = 0 := by
    have z : P*(1-P) = 0 := by rw [Matrix.mul_sub, Matrix.mul_one, sq, sub_self]
    rw [conjTranspose_mul, conjTranspose_mul P A, sym, Matrix.mul_assoc,
        Matrix.mul_assoc Aᴴ, ← Matrix.mul_assoc P ((1-P)*A), ← Matrix.mul_assoc P (1-P),
        z, Matrix.zero_mul, Matrix.zero_mul, Matrix.mul_zero, Matrix.mul_zero]
  have alt := congrArg conjTranspose zero
  rw [conjTranspose_mul, conjTranspose_conjTranspose, conjTranspose_zero] at alt
  rw [conjTranspose_sub, Matrix.sub_mul, Matrix.mul_sub (P*A*(1-P))ᴴ,
      Matrix.mul_sub ((1-P)*A*P)ᴴ, zero, alt,
      sub_zero, zero_sub, sub_neg_eq_add]

theorem commutator (P A : Matrix n n ℂ) :
    (P+P-1)*A-A*(P+P-1) =
       (P*A*(1-P)-(1-P)*A*P)+(P*A*(1-P)-(1-P)*A*P) := by
  simp only [Matrix.sub_mul, Matrix.mul_sub, Matrix.mul_one, Matrix.one_mul,
      Matrix.add_mul, Matrix.mul_add, Matrix.mul_assoc]
  abel

omit [DecidableEq n] in
/-- In the transformed data frame, forgetting a tag comparison
amounts to the average of two conjugations at opposite phases. -/
theorem two_phases (K L y : Matrix n n ℂ) :
    (K+Complex.I • L)*y*(K+Complex.I • L)ᴴ+
    (K-Complex.I • L)*y*(K-Complex.I • L)ᴴ =
      (K*y*Kᴴ+L*y*Lᴴ)+(K*y*Kᴴ+L*y*Lᴴ) := by
  have pair (B : Matrix n n ℂ) :
      (K+B)*y*(K+B)ᴴ+(K-B)*y*(K-B)ᴴ =
        (K*y*Kᴴ+B*y*Bᴴ)+(K*y*Kᴴ+B*y*Bᴴ) := by
    simp only [conjTranspose_add, conjTranspose_sub, Matrix.add_mul, Matrix.sub_mul,
      Matrix.mul_add, Matrix.mul_sub]
    abel
  have phase : (Complex.I • L)*y*(Complex.I • L)ᴴ = L*y*Lᴴ := by
    rw [conjTranspose_smul, Complex.star_def, Complex.conj_I, Matrix.smul_mul,
        Matrix.smul_mul, Matrix.mul_smul, smul_smul, mul_neg, Complex.I_mul_I,
        neg_neg, one_smul]
  rw [pair, phase]

end

end D0BinaryContinuation
