import D0IssuedComparison
import GRFinish

/-! What one compulsory, exact use of a binary record implies at a specified
    handover. Neither the handover nor this use is asserted by M1 alone. -/
namespace D0.TwoQuestions

/-- The yes effect acts as 1 or 0 on certain answers (Book 0 §00.3a).
    The same effect must answer at the old and delivered inputs. -/
theorem opposite {V : Type*} [NormedAddCommGroup V] [InnerProductSpace ℝ V]
    (E : V → V) (symm : ∀ u v, inner ℝ (E u) v = inner ℝ u (E v))
    (ask : Bool → Bool) (live : ask false ≠ ask true) (u v : V)
    (yes : E u = if ask true then u else 0)
    (no : E v = if ask false then v else 0) : inner ℝ u v = 0 := by
  have h := symm u v
  rw [yes, no] at h
  cases h₁ : ask true <;> cases h₀ : ask false <;>
    simp_all

/-- The two overlap formulae are the expansion of (Ск86я.1) on the same
    paid paths. The first receipt is counted before further work on e.
    No fixed gain or separately calibrated detector is an input. -/
theorem second_use {T X V : Type*} [Fintype T] [Fintype X]
    [NormedAddCommGroup V] [InnerProductSpace ℝ V]
    (μ f : X → ℝ) (r s u : T → X → ℝ)
    (mass : ∀ x, 0 < μ x) (total : ∑ x, μ x = 1)
    (gross : ∀ t x, 0 < r t x) (code : ∀ t, ∑ x, r t x ≤ 1)
    (start : ∀ t x, μ x ≤ s t x) (finish : ∀ t x, μ x ≤ u t x)
    (paths : ∀ x, f x ^ 2 = ∏ t, r t x ^ 2 / (s t x * u t x))
    (p γ k : ℝ) (hp : 0 < p) (small : p < 1) (mix : k ≠ 0)
    (stop : p / (p + (1-p) * (∑ x, μ x * f x ^ 2)) ≤ p)
    (x₁ v₁ v₀ : V)
    (old : inner ℝ x₁ v₀ = k * ((∑ x, μ x * f x) - γ))
    (new : inner ℝ v₁ v₀ = k * ((∑ x, μ x * f x ^ 2) - γ ^ 2))
    (E : V → V) (symm : ∀ a b, inner ℝ (E a) b = inner ℝ a (E b))
    (ask : Bool → Bool) (live : ask false ≠ ask true)
    (original : E x₁ = if ask true then x₁ else 0)
    (one : E v₁ = if ask true then v₁ else 0)
    (zero : E v₀ = if ask false then v₀ else 0) :
    ∀ t x, r t x = μ x ∧ s t x = μ x ∧ u t x = μ x := by
  have q := sub_eq_zero.mp ((mul_eq_zero.mp (old.symm.trans
    (opposite E symm ask live x₁ v₀ original zero))).resolve_left mix)
  have Z := sub_eq_zero.mp ((mul_eq_zero.mp (new.symm.trans
    (opposite E symm ask live v₁ v₀ one zero))).resolve_left mix)
  refine D0GRExecution.paid_whole μ r s u (fun t x => r t x ^ 2 / (s t x * u t x))
    mass total gross code start finish (fun _ _ => rfl) f paths ?_ (Or.inl ?_)
  · rw [Z] at stop ⊢
    have d := sub_pos.mpr small
    have bound := (div_le_iff₀ (show 0 < p + (1-p) * γ^2 by positivity)).mp stop
    have h := (le_mul_iff_one_le_right hp).mp bound
    exact le_of_mul_le_mul_left (by linarith : (1-p)*1 ≤ (1-p)*γ^2) d
  · rw [q, Z]

/-- A signed comparison of two Boolean outcomes has only one nonzero
    scale. The sign follows the offered versions, not the chosen pairing
    of their names. H is the common part of the price, s the loss per
    missing match from (Ск33б, Ск86я.5), L the scale in (Ск43в). -/
theorem same_response {I : Type*} [Fintype I]
    (a b : I → Bool) (pair : I ≃ I) (read : Bool → Bool → ℝ)
    (reverse : ∀ x y, read x y = -read y x) (sensitive : read true false ≠ 0)
    (H s L : ℝ) (paid : 0 < s) (scale : 0 < L) :
    (∑ i, read (a i) (b (pair i))) / (read true false * L) =
    ((H - s * (∑ i, if b i then (1:ℝ) else 0)) -
     (H - s * (∑ i, if a i then (1:ℝ) else 0))) / (s * L) := by
  let bit (x : Bool) : ℝ := if x then 1 else 0
  have single (x y : Bool) : read x y = read true false * (bit x - bit y) := by
    cases x <;> cases y <;> simp [bit] <;>
      linarith [reverse false false, reverse true true, reverse false true]
  have eq : (∑ i, read (a i) (b (pair i))) =
      read true false * ((∑ i, bit (a i)) - ∑ i, bit (b i)) := by
    have reindex : (∑ i, bit (b (pair i))) = ∑ i, bit (b i) :=
      Equiv.sum_comp pair (fun i => bit (b i))
    rw [← reindex, ← Finset.sum_sub_distrib, Finset.mul_sum]
    exact Finset.sum_congr rfl fun i _ => single _ _
  rw [eq]
  unfold bit
  field_simp
  ring

/-- The two moments reproduce the entire price including births. No
    assertion about the spectrum of other devices is used. -/
theorem same_action {I : Type*} [Fintype I] (p H : ℝ) (eigen : I → ℝ) (j : ℝ → ℝ)
    (hp : 0 < p) (small : p < 1) (free : j 0 = 0)
    (spectrum : ∀ i, eigen i = 0 ∨ eigen i = p ∨ eigen i = 1) :
    H + ∑ i, j (eigen i) = H +
      ((j p - p^2 * j 1) / (p-p^2) * (∑ i, eigen i) +
       (p * j 1 - j p) / (p-p^2) * (∑ i, eigen i ^ 2)) := by
  have d : p - p^2 ≠ 0 := ne_of_gt (by nlinarith [mul_pos hp (sub_pos.mpr small)])
  rw [Finset.mul_sum, Finset.mul_sum, ← Finset.sum_add_distrib]
  congr 1
  refine Finset.sum_congr rfl fun i _ => ?_
  rcases spectrum i with h | h | h
  · simp [h, free]
  · rw [h, div_mul_eq_mul_div, div_mul_eq_mul_div, ← add_div, eq_div_iff d]
    ring
  · rw [h, div_mul_eq_mul_div, div_mul_eq_mul_div, ← add_div, eq_div_iff d]
    ring

section Custody
open D0GRExecution

/-- Substitute this independent test on the opposite wire directly into
    the old bound. No stopping action or new decoding circuit is used. -/
theorem other_end_bound {X Y : Type*} [Fintype X] (Z : Finset X)
    (written : X → Bool → Bool) (late : Bool → X → Bool → Bool)
    (V : Equiv.Perm ((Bool × Y) × Bool))
    (pair : ∀ v, ((V v).1.1 = v.1.1 ∧ (V v).2 = v.2) ∨
                 ((V v).1.1 = v.2 ∧ (V v).2 = v.1.1))
    (independent : ∀ y c, (V ((false,y),c)).2 = (V ((true,y),c)).2)
    (access : ∀ x ∉ Z, ∀ s m, ∃ v : (Bool × Y) × Bool, ∃ h : Bool → Bool,
      v.1.1 ≠ v.2 ∧ (V v).1.1 = (pass_pair (true && marked h (late s x m) true m)
        (pass_pair (true && h m) (v.1.1,v.2))).1) :
    let kept := fun s => (Finset.univ : Finset (X × Bool)).filter
        (fun t => late s t.1 t.2 = written t.1 t.2)
    (kept false).card ≤ (kept true).card + 2*Z.card ∧
      (kept true).card ≤ (kept false).card + 2*Z.card := by
  have early := (other_end_iff V pair).mp independent
  exact loss_to_full_unit Z written late V (fun v _ => early v) access Prod.fst early

end Custody

section SecondLine
open D0.Foundation.VerifiabilityNecessity D0GRExecution D0.GRFinish

/-- On the interior witness, both marks initially AB, the first W
    leaves the address fixed. Use just one prior m and writing w common
    to the two late submissions. Only c is varied at the second input. -/
def output (a m b c : Bool) : Bool × Bool :=
  let h := fun _ : Bool => false
  pass_pair (true && marked h b true m)
    (pass_pair (true && h m) (a,c))

def second (a m b c : Bool) : Bool := (output a m b c).2

theorem second_usable (a m b : Bool) : usable (second a m b) ↔ b = m := by
  have pair (c) : output a m b c = (a,c) ∨ output a m b c = (c,a) := by
    simp only [output, pass_pair]
    split <;> simp
  rw [show second a m b = fun c => (output a m b c).2 from rfl,
    ← unequal_iff a _ pair]
  simp only [output, paired_switch]
  cases b <;> cases m <;> simp [pass_pair]

/-- Finite possibility on the original reading. The previous address
    fixes a. Its value is immaterial by second_usable. -/
def localTest (q : Reading) : Prop :=
  ∃ p r : Equiv.Perm (Fin q.size), ∀ x ∉ q.last, ∃ a m w : Bool,
    usable (second a m (delivered (q.left.image p) x w)) ∧
    usable (second a m (delivered (q.right.image r) x w))

theorem localTest_iff (q : Reading) : localTest q ↔ q.possible := by
  unfold Reading.possible
  constructor
  · rintro ⟨p,r,live⟩
    apply (first_reading_iff ..).mpr
    have agree : ∀ x ∉ q.last, x ∈ q.left.image p ↔ x ∈ q.right.image r := by
      intro x hx
      obtain ⟨a,m,w,l,h⟩ := live x hx
      have eq := ((second_usable ..).mp l).trans ((second_usable ..).mp h).symm
      by_cases u : x ∈ q.left.image p <;> by_cases v : x ∈ q.right.image r <;>
        simp [delivered,u,v] at eq ⊢
    have bound := kept_count_bound _ _ _ agree
    rwa [Finset.card_image_of_injective _ p.injective,
      Finset.card_image_of_injective _ r.injective] at bound
  · intro works
    obtain ⟨p,r,w,good⟩ := (early_iff_old ..).mp works
    refine ⟨p,r,fun x hx => ⟨false,false,w x false,?_⟩⟩
    simpa only [returnsLetter_iff,second_usable] using good x hx false

/-- The off-shell obstruction does not use Admission. With the work and
    limit hypotheses some probe must defeat every allocation. -/
theorem probe_loses_test (F : Family) (limits : F.Limits) (work : F.Work) :
    ∃ t x, F.tends t x ∧ ¬ F.solves x ∧ ¬ F.stationary t ∧
      ∃ n c i sign, ¬ localTest (F.question t n c i sign) := by
  obtain ⟨t,x,tends,miss⟩ := limits.offShell
  have fail : ¬ F.stationary t := fun h =>
    miss (limits.forward t x tends (F.recoverSource work t h))
  refine ⟨t,x,tends,miss,fail,?_⟩
  by_contra! all
  apply fail
  apply (F.transfer work t).mpr
  exact limits.count t ((F.capacity t).mp
    (fun n c i sign => (localTest_iff _).mp (all n c i sign)))

/-- Apply the local test only to admission and recovery. Full work,
    both signs, every copy and the two limits are unchanged. -/
theorem via_local_test (F : Family) (limits : F.Limits) (work : F.Work)
    (required : ∀ t, F.issued t → F.tests t localTest)
    (allowed : ∀ t, F.liftCandidate t → F.tests t localTest → F.issued t) :
    F.Conclusion := by
  have eq : localTest = Reading.possible := funext fun q => propext (localTest_iff q)
  rw [eq] at required allowed
  exact F.sameFamily limits ⟨required,allowed⟩ work
end SecondLine

/-- Before recombination, any event with no interference term has
    nonnegative branch weights u and v. It is impossible on one start
    only if it is impossible on the other, including a refusal. -/
theorem separate_arms {a b u v : ℝ} (ha : 0 < a) (hb : 0 < b)
    (hu : 0 ≤ u) (hv : 0 ≤ v) :
    a * u + b * v = 0 ↔ b * u + a * v = 0 := by
  have vanish (x y : ℝ) (hx : 0 < x) (hy : 0 < y) :
      x*u + y*v = 0 ↔ u = 0 ∧ v = 0 := by
    constructor
    · intro h
      have z := (add_eq_zero_iff_of_nonneg (mul_nonneg hx.le hu) (mul_nonneg hy.le hv)).mp h
      exact ⟨(mul_eq_zero.mp z.1).resolve_left hx.ne',
        (mul_eq_zero.mp z.2).resolve_left hy.ne'⟩
    · rintro ⟨rfl, rfl⟩
      simp
  exact (vanish a b ha hb).trans (vanish b a hb ha).symm

/-- The stopped fraction of e is positive. At the stop its prefix has
    power U. The unselected portion follows the original late path of
    power Z, equal to the other arm by the coherent test. On each of
    two different, nonzero old e weights x and y, the physical effect
    has the same coefficient d. The equations below are cross-multiplied
    after cancelling each nonzero input weight. -/
theorem receipt_cut {x y η U Z d : ℝ} (different : x ≠ y) (someStop : 0 < η)
    (live : 0 < U)
    (first : d * (Z + x * η * (U - Z)) = η * U)
    (second : d * (Z + y * η * (U - Z)) = η * U) : U = Z := by
  have nz : d ≠ 0 := by
    intro h
    rw [h, zero_mul] at first
    exact (mul_pos someStop live).ne first
  have eq := mul_left_cancel₀ nz (first.trans second.symm)
  have h : (x-y) * η * (U-Z) = 0 := by
    rw [sub_mul, sub_mul]
    exact sub_eq_zero.mpr (add_left_cancel eq)
  exact sub_eq_zero.mp ((mul_eq_zero.mp h).resolve_left
    (mul_ne_zero (sub_ne_zero.mpr different) someStop.ne'))

/-- With issuance before the first possibly charged step, this is exactly
    the stopping hypothesis used by second_use. -/
theorem first_receipt {x y η Z d : ℝ} (different : x ≠ y) (someStop : 0 < η)
    (first : d * (Z + x * η * (1 - Z)) = η * 1)
    (second : d * (Z + y * η * (1 - Z)) = η * 1) :
    x / (x + (1-x) * Z) ≤ x := by
  rw [← receipt_cut different someStop zero_lt_one first second]
  simp

#print axioms other_end_bound
#print axioms second_usable
#print axioms localTest_iff
#print axioms probe_loses_test
#print axioms via_local_test
#print axioms separate_arms
#print axioms receipt_cut
#print axioms first_receipt
#print axioms second_use
#print axioms same_response
#print axioms same_action
end D0.TwoQuestions
