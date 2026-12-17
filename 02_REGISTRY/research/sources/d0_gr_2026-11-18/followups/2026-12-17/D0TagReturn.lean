import Mathlib.Analysis.Matrix.PosDef
import Mathlib.Data.Real.StarOrdered
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Ring

/-!
Two measured legs with a common old input.  The address of the
incoming column and the address recovered after the central response
may differ.  Probabilities are joint, before any division by success.
-/

open Matrix

namespace D0TagReturn

variable {d r α β : Type*} [Fintype d] [Fintype r]
  [Fintype α] [Fintype β] [DecidableEq α] [DecidableEq β]

def secondary (A : α → Matrix d r ℝ) (a : α) : ℝ :=
  ∑ i, if i = a then 0 else trace ((A i)ᴴ * A i)

def returned (A : α → Matrix d r ℝ) (B : β → Matrix d r ℝ) (k i : r) : ℝ :=
  ∑ u, ∑ v, (((B v)ᴴ * A u) k i)^2

def wrong [DecidableEq r] (T : r → r → ℝ) : ℝ :=
  ∑ i, ∑ k, if k = i then 0 else T k i

def energy [DecidableEq r] (S : Matrix r r ℝ) : ℝ :=
  trace ((S - diagonal S.diag)ᴴ * (S - diagonal S.diag))

theorem secondary_nn (A : α → Matrix d r ℝ) (a : α) : 0 ≤ secondary A a := by
  apply Finset.sum_nonneg
  intro i _
  split
  · exact le_rfl
  · exact (posSemidef_conjTranspose_mul_self _).trace_nonneg

theorem collapse (A : α → Matrix d r ℝ) (a : α) (h : secondary A a = 0) :
    (∀ i, i ≠ a → A i = 0) ∧ (∑ i, A i) = A a ∧
    (∑ i, (A i)ᴴ * A i) = (A a)ᴴ * A a := by
  have nn (i : α) (_ : i ∈ Finset.univ) :
      0 ≤ if i = a then 0 else trace ((A i)ᴴ * A i) := by
    split
    · exact le_rfl
    · exact (posSemidef_conjTranspose_mul_self _).trace_nonneg
  have nul (i : α) (hi : i ≠ a) : A i = 0 := by
    have stop := (Finset.sum_eq_zero_iff_of_nonneg nn).mp h i (Finset.mem_univ _)
    rw [if_neg hi] at stop
    exact trace_conjTranspose_mul_self_eq_zero_iff.mp stop
  refine ⟨nul, ?_, ?_⟩
  · exact Finset.sum_eq_single a (fun i _ ne => nul i ne) (by simp)
  · exact Finset.sum_eq_single a (fun i _ ne => by simp [nul i ne]) (by simp)

theorem entries [DecidableEq r] (S : Matrix r r ℝ) :
    wrong (fun k i => (S k i)^2) = energy S := by
  unfold wrong energy
  rw [Matrix.trace]
  apply Finset.sum_congr rfl
  intro i _
  rw [Matrix.diag_apply, Matrix.mul_apply]
  apply Finset.sum_congr rfl
  intro k _
  by_cases h : k = i
  · subst k
    simp
  · simp [h, pow_two]

theorem no_mix [DecidableEq r] (S : Matrix r r ℝ) :
    energy S = 0 ↔ S = diagonal S.diag :=
  trace_conjTranspose_mul_self_eq_zero_iff.trans sub_eq_zero

theorem return_select [DecidableEq r] (A : α → Matrix d r ℝ)
    (B : β → Matrix d r ℝ) (a : α) (b : β) (U : Matrix d r ℝ)
    (front : ∑ i, A i = U) (back : ∑ j, B j = U)
    (count : secondary A a + secondary B b ≤ 0) :
    (∑ i, (A i)ᴴ * A i) = Uᴴ * U ∧ (∑ j, (B j)ᴴ * B j) = Uᴴ * U ∧
    (∀ k i, returned A B k i = ((Uᴴ * U) k i)^2) ∧
    (∀ i, Real.sqrt (returned A B i i) = (Uᴴ * U) i i) ∧
    wrong (returned A B) = energy (Uᴴ * U) ∧
    (wrong (returned A B) = 0 ↔ Uᴴ * U = diagonal (Uᴴ * U).diag) := by
  have n₁ := secondary_nn A a
  have n₂ := secondary_nn B b
  obtain ⟨ha, ha', ea⟩ := collapse A a (by linarith)
  obtain ⟨hb, hb', eb⟩ := collapse B b (by linarith)
  have xa := ha'.symm.trans front
  have xb := hb'.symm.trans back
  have entry (k i : r) : returned A B k i = ((Uᴴ*U) k i)^2 := by
    unfold returned
    rw [Finset.sum_eq_single a]
    · rw [Finset.sum_eq_single b]
      · rw [xa, xb]
      · intro v _ ne
        simp [hb v ne]
      · simp
    · intro u _ ne
      simp [ha u ne]
    · simp
  have whole : returned A B = fun k i => ((Uᴴ*U) k i)^2 := funext fun k => funext (entry k)
  have price := congrArg wrong whole
  rw [entries] at price
  refine ⟨by rw [ea, xa], by rw [eb, xb], entry, ?_, price, ?_⟩
  · intro i
    rw [entry]
    apply Real.sqrt_sq
    rw [Matrix.mul_apply]
    exact Finset.sum_nonneg fun j _ => by simpa using mul_self_nonneg (U j i)
  · rw [price, no_mix]

/-- The decoder has the two admission bits and no copy of the
requested time. It must answer whether a change was ever registered. -/
def flips (x : ℕ → Bool) (n : ℕ) : ℕ :=
  ∑ i ∈ Finset.range n, if x i = x (i+1) then 0 else 1

def fall (a b : Bool) : ℕ := if a = true ∧ b = false then 1 else 0

def downs (x : ℕ → Bool) (n : ℕ) : ℕ :=
  ∑ i ∈ Finset.range n, fall (x i) (x (i+1))

theorem switches (x : ℕ → Bool) (n : ℕ) :
    downs x n = flips x n / 2 + fall (x 0) (x n) ∧
    flips x n % 2 = if x 0 = x n then 0 else 1 := by
  induction n with
  | zero => cases x 0 <;> simp [downs, flips, fall]
  | succ n ih =>
    rw [downs, flips, Finset.sum_range_succ, Finset.sum_range_succ]
    unfold flips downs at ih
    cases h0 : x 0 <;> cases h1 : x n <;> cases h2 : x (n+1) <;>
      simp only [h0, h1, h2, fall, Bool.false_eq_true, Bool.true_eq_false,
        if_true, if_false, and_self, false_and, and_false] at * <;> omega

theorem two_changes (x : ℕ → Bool) (n : ℕ) (h : 2 ≤ flips x n) :
    ∃ j ≤ n, flips x j = 2 := by
  induction n with
  | zero => simp [flips] at h
  | succ n ih =>
    by_cases prev : 2 ≤ flips x n
    · obtain ⟨j, hj, eq⟩ := ih prev
      exact ⟨j, by omega, eq⟩
    · refine ⟨n+1, le_rfl, ?_⟩
      unfold flips at *
      rw [Finset.sum_range_succ] at h ⊢
      by_cases eq : x n = x (n+1)
      · rw [if_pos eq] at h ⊢
        omega
      · rw [if_neg eq] at h ⊢
        omega

theorem blind_bit (x : ℕ → Bool) (n : ℕ) :
    (∃ read : Bool → Bool → Bool, ∀ i ≤ n,
      read (x 0) (x i) = decide (0 < flips x i)) ↔
      downs x n = fall (x 0) (x n) := by
  have q := (switches x n).1
  constructor
  · rintro ⟨read, law⟩
    by_contra fail
    obtain ⟨j, hj, two⟩ := two_changes x n (by omega)
    have t := (switches x j).2
    have same : x 0 = x j := by
      by_contra ne
      rw [two, if_neg ne] at t
      omega
    have a := law 0 (Nat.zero_le _)
    have b := law j hj
    rw [← same, two] at b
    simp [flips] at a
    simp [a] at b
  · intro h
    refine ⟨fun u v => decide (u ≠ v), ?_⟩
    intro i hi
    have le : flips x i ≤ flips x n := by
      exact Finset.sum_le_sum_of_subset (Finset.range_mono hi)
    have t := (switches x i).2
    by_cases eq : x 0 = x i
    · rw [if_pos eq] at t
      have a : flips x i = 0 := by omega
      simp [eq, a]
    · rw [if_neg eq] at t
      have a : flips x i = 1 := by omega
      simp [eq, a]

omit [Fintype r] in
theorem blind_name [DecidableEq r] (U : Matrix d r ℝ) :
    (∃ read : r → r, ∀ k i, ((Uᴴ*U) k i)^2 ≠ 0 → read k = i) ↔
      Uᴴ * U = diagonal (Uᴴ * U).diag := by
  constructor
  · rintro ⟨read, law⟩
    ext k i
    by_cases e : k = i
    · subst k
      simp
    rw [diagonal_apply_ne _ e]
    by_contra bad
    have h := law k i (pow_ne_zero 2 bad)
    have diag : (Uᴴ*U) k k ≠ 0 := by
      intro z
      rw [Matrix.mul_apply] at z
      have nn (j : d) (_ : j ∈ Finset.univ) : 0 ≤ Uᴴ k j * U j k := by
        simpa using mul_self_nonneg (U j k)
      apply bad
      rw [Matrix.mul_apply]
      apply Finset.sum_eq_zero
      intro j hj
      have null := (Finset.sum_eq_zero_iff_of_nonneg nn).mp z j hj
      have hjk : U j k = 0 := by simpa using null
      simp [hjk]
    exact e ((law k k (pow_ne_zero 2 diag)).symm.trans h)
  · intro h
    refine ⟨id, fun k i nz => ?_⟩
    change k = i
    by_contra ne
    apply nz
    rw [h, diagonal_apply_ne _ ne]
    simp

theorem sign_record [DecidableEq r] (S : Matrix r r ℝ) :
    energy (1 - S) = energy S := by
  have eq : 1 - S - diagonal (1 - S).diag = -(S - diagonal S.diag) := by
    ext i j
    by_cases e : i = j
    · subst j
      simp
    · simp [e]
  unfold energy
  rw [eq, conjTranspose_neg, neg_mul_neg]

/-- The index set contains each actual history once per leg.
A secondary path is bounded by the corresponding excess count.
The two readings need only be valid on the support of the law. -/
theorem blind_select [DecidableEq r] {ω : Type*} [Fintype ω]
    (A : α → Matrix d r ℝ) (B : β → Matrix d r ℝ) (a : α) (b : β)
    (U : Matrix d r ℝ) (front : ∑ i, A i = U) (back : ∑ j, B j = U)
    (x : ω → ℕ → Bool) (n : ω → ℕ) (p : ω → ℝ) (nonneg : ∀ h, 0 ≤ p h)
    (cap : secondary A a + secondary B b ≤ ∑ h, p h *
        ((downs (x h) (n h) : ℝ) - (fall (x h 0) (x h (n h)) : ℝ)))
    (answer : Bool → Bool → Bool)
    (bit : ∀ h, 0 < p h → ∀ j ≤ n h,
      answer (x h 0) (x h j) = decide (0 < flips (x h) j))
    (decode : r → r) (name : ∀ k i, returned A B k i ≠ 0 → decode k = i) :
    let T := diagonal (fun i => Real.sqrt (returned A B i i))
    (∑ i, (A i)ᴴ * A i) = T ∧ (∑ j, (B j)ᴴ * B j) = T ∧
      wrong (returned A B) = 0 ∧ energy (1-Uᴴ*U) = 0 := by
  have zero (h : ω) (_ : h ∈ Finset.univ) :
        p h * ((downs (x h) (n h) : ℝ) - (fall (x h 0) (x h (n h)) : ℝ)) = 0 := by
    rcases (nonneg h).eq_or_lt with eq | gt
    · rw [← eq, zero_mul]
    · have cnt := (blind_bit (x h) (n h)).mp ⟨answer, bit h gt⟩
      rw [cnt, sub_self, mul_zero]
  rw [Finset.sum_eq_zero zero] at cap
  obtain ⟨ha, hb, entries', same, off, iff'⟩ := return_select A B a b U front back cap
  have diag := (blind_name U).mp
    ⟨decode, fun k i w => name k i (by rwa [entries'])⟩
  have se : (fun i => Real.sqrt (returned A B i i)) = (Uᴴ*U).diag := funext same
  have left := iff'.mpr diag
  have tagged : energy (1-Uᴴ*U) = 0 := by rw [sign_record, ← off, left]
  dsimp only
  rw [se]
  exact ⟨ha.trans diag, hb.trans diag, left, tagged⟩

theorem arithmetic (a b w : ℝ) (ha : 0 ≤ a) (hb : 0 ≤ b)
    (h : w^2 ≤ a*b) :
    0 ≤ a+b-2*w ∧ (a-b)^2 ≤ 2*(a+b)*(a+b-2*w) := by
  have hab : 2*w ≤ a+b := by nlinarith [sq_nonneg (a-b)]
  refine ⟨by linarith, ?_⟩
  nlinarith [sq_nonneg (a+b-2*w)]

/-- The error from discarding every history except the all-positive
one is bounded without dividing by a probability of return. -/
theorem history_error (a b t v u : ℝ) (ha : 0 ≤ a) (hb : 0 ≤ b)
    (hv : 0 ≤ v) (hu : 0 ≤ u)
    (test : t^2 ≤ a*b) (miss : t^2 - v^2 ≤ (a+b)*u) :
    a+b-2*v ≤ 2*(a+b-2*t) + 4*u := by
  obtain ⟨hn, _⟩ := arithmetic a b t ha hb test
  by_cases h : a+b = 0
  · linarith
  have pos : 0 < a+b := lt_of_le_of_ne (by linarith) (Ne.symm h)
  by_cases small : 2*v ≤ a+b
  · apply le_of_mul_le_mul_left _ pos
    nlinarith [sq_nonneg (a+b-2*t), mul_nonneg hv (sub_nonneg.mpr small)]
  · linarith

theorem full_counter (d r b first last down up rear : ℝ)
    (dual : rear-up = b-r) :
    (d-r+down+rear+r) - (d-r+b) - (r-first) - (r-last) =
      (down-(r-first)) + (up-(r-last)) := by linarith

/-- At the selected centre arbitrary infinitesimal changes of either
leg contribute once to the derivative of the returned probability. -/
theorem return_jet (w da db : d → ℝ)
    (t : ℝ) (ht : t = 2*(∑ i, w i * w i) *
      (∑ i, (da i*w i + w i*db i))) :
    t = (∑ i, w i * w i) *
      ((∑ i, (da i*w i+w i*da i)) + (∑ i, (db i*w i+w i*db i))) := by
  rw [ht, ← Finset.sum_add_distrib]
  have sum : (∑ i, (da i*w i+w i*da i+(db i*w i+w i*db i))) =
       2 * ∑ i, (da i*w i + w i*db i) := by
    rw [Finset.mul_sum]
    exact Finset.sum_congr rfl (fun i _ => by ring)
  rw [sum]
  ring

section Held

variable [DecidableEq d]

theorem carry (U P Q : Matrix d d ℝ) (hU : U*Uᴴ = 1) :
    Q * U = U * P ↔ Q = U*P*Uᴴ := by
  constructor
  · intro h
    rw [← h, Matrix.mul_assoc, hU, Matrix.mul_one]
  · intro h
    rw [h, Matrix.mul_assoc]
    have comm := mul_eq_one_comm.mp hU
    rw [comm, Matrix.mul_one]

theorem hold_from_flags (U P Q : Matrix d d ℝ) (hU : U*Uᴴ = 1)
    (down : (1-Q)*U*P = 0) (up : Q*U*(1-P) = 0) :
    Q = U*P*Uᴴ := by
  apply (carry U P Q hU).mp
  rw [Matrix.sub_mul, Matrix.one_mul, Matrix.sub_mul] at down
  rw [Matrix.mul_sub, Matrix.mul_one] at up
  exact (sub_eq_zero.mp up).trans (sub_eq_zero.mp down).symm

theorem held_loss (U P Q : Matrix d d ℝ)
    (hp : P*P = P) (h : Q*U = U*P) :
    (1-Q)*U*P = 0 ∧ Q*U*(1-P) = 0 := by
  constructor
  · rw [Matrix.sub_mul, Matrix.one_mul, h, Matrix.sub_mul, Matrix.mul_assoc U P P,
        hp, sub_self]
  · rw [h, Matrix.mul_sub, Matrix.mul_one, Matrix.mul_assoc U P P, hp, sub_self]

end Held

end D0TagReturn
