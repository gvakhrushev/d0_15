import Mathlib.Data.Fintype.BigOperators
import Mathlib.Data.Fintype.Card
import Mathlib.Data.Fintype.Pigeonhole
import Mathlib.Data.Fin.Tuple.Basic
import D0.Condensed.TwoVerifierContradictionSeams

/-!
# Track 35A. Finite message sizes and scalar slope jumps

The capacity comparisons below take the input labels and the available message
type as given. The profile count in M1_LEDGER_RU.md §20 depends on the two
late questions, the readers' prior data and independent choices at the sites.
Equation (57) of §26 concerns a particular family of correlated refinements.
A count of binary strings does not show that one bit per site exhausts the
record accessible at the deadline. Track 34 classifies detectors only after
their dependence on two threshold classes has been stipulated.

The scalar identities address the final arithmetic of §29 (70). Equality
of the outer slopes is an additional test. The examples in §§30–31 retain
old distinctions, and having the right to test equality does not force it.
No general reduction of matrix data to these slopes is given here. The legacy
names mentioning hidden1 or SR denote finite encoding statements.
-/

namespace D0.Condensed

/-! ## Binary words with an optional header -/

/-- The two cardinalities agree for N = 0 and differ strictly at every positive N. -/
theorem binary_overflow_channel_strictly_below_ternary (N : ℕ) (hN : 1 ≤ N) :
    2 ^ N < 3 ^ N :=
  Nat.pow_lt_pow_left (by norm_num) (by omega)

/-- C ≤ N already suffices. Larger values can also work, for instance
6 · 2^5 is still below 3^5. -/
theorem header_channel_below_ternary_of_le (C N : ℕ) (hN : C ≤ N) :
    C * 2 ^ N < 3 ^ N := by
  have h (n : ℕ) : n * 2 ^ n < 3 ^ n := by
    induction n with
    | zero => norm_num
    | succ n ih =>
      by_cases hn : n < 2
      · interval_cases n <;> norm_num
      · calc
          (n + 1) * 2 ^ (n + 1) = ((n + 1) * 2) * 2 ^ n := by rw [pow_succ]; ring
          _ ≤ (n * 3) * 2 ^ n := Nat.mul_le_mul_right _ (by omega)
          _ = (n * 2 ^ n) * 3 := by ring
          _ < 3 ^ n * 3 := Nat.mul_lt_mul_of_pos_right ih (by norm_num)
          _ = 3 ^ (n + 1) := (pow_succ _ _).symm
  exact lt_of_le_of_lt (Nat.mul_le_mul_right _ hN) (h N)

/-- Original sufficient condition. C counts the possible header values,
so C = 1 gives no additional choice and C = 0 gives an empty output type. -/
theorem fixed_header_channel_below_ternary_eventually (C N : ℕ) (hN : 2 * C ≤ N) :
    C * 2 ^ N < 3 ^ N := by
  exact header_channel_below_ternary_of_le C N (by omega)

/-- Two endpoint comparisons for the expression 2^N D in §26 (57), at
D = 1 and D = 2^N. The expression for the minimum is not assumed universally. -/
theorem correlated_refinement_capacity_threshold (N : ℕ) (hN : 1 ≤ N) :
    2 ^ N * 1 < 3 ^ N ∧ 3 ^ N ≤ 2 ^ N * 2 ^ N := by
  refine ⟨?_, ?_⟩
  · simpa using binary_overflow_channel_strictly_below_ternary N hN
  · calc 3 ^ N ≤ 4 ^ N := Nat.pow_le_pow_left (by norm_num) N
      _ = (2 * 2) ^ N := by norm_num
      _ = 2 ^ N * 2 ^ N := Nat.mul_pow 2 2 N

/-- If the entire output is an N-bit word, two of the given 3^N labels
must coincide in the output. The labels need no interpretation as matter states. -/
theorem resource_closed_single_channel_kills_hidden1 (N : ℕ) (hN : 1 ≤ N)
    (enc : Fin (3 ^ N) → (Fin N → Bool)) :
    ∃ x₁ x₂ : Fin (3 ^ N), x₁ ≠ x₂ ∧ enc x₁ = enc x₂ := by
  have hcard : Fintype.card (Fin N → Bool) < Fintype.card (Fin (3 ^ N)) := by
    simp only [Fintype.card_fun, Fintype.card_bool, Fintype.card_fin]
    exact binary_overflow_channel_strictly_below_ternary N hN
  exact Fintype.exists_ne_map_eq_of_card_lt enc hcard

/-- Even a header with up to N possible values leaves fewer outputs
than input labels. -/
theorem header_channel_collision_of_le (C N : ℕ) (hN : C ≤ N)
    (enc : Fin (3 ^ N) → Fin C × (Fin N → Bool)) :
    ∃ x₁ x₂ : Fin (3 ^ N), x₁ ≠ x₂ ∧ enc x₁ = enc x₂ := by
  have hcard : Fintype.card (Fin C × (Fin N → Bool)) < Fintype.card (Fin (3 ^ N)) := by
    simpa only [Fintype.card_prod, Fintype.card_fun, Fintype.card_bool, Fintype.card_fin]
      using header_channel_below_ternary_of_le C N hN
  exact Fintype.exists_ne_map_eq_of_card_lt enc hcard

/-- The same collision for a word accompanied by a header of C possible values.
When C = 0 no encoding exists and this implication is vacuous. -/
theorem resource_closed_with_bounded_header_kills_hidden1 (C N : ℕ) (hN : 2 * C ≤ N)
    (enc : Fin (3 ^ N) → Fin C × (Fin N → Bool)) :
    ∃ x₁ x₂ : Fin (3 ^ N), x₁ ≠ x₂ ∧ enc x₁ = enc x₂ := by
  exact header_channel_collision_of_le C N (by omega) enc

/-! ## Boundary values and jumps on a finite chain -/

/-- The two decompositions of a finite sum share all the inner terms. -/
private theorem sum_slope_jumps {R : Type*} [AddCommGroup R]
    (m : ℕ) (s : Fin (m + 1) → R) :
    (∑ k : Fin m, (s k.succ - s k.castSucc)) = s (Fin.last m) - s 0 := by
  have h := (Fin.sum_univ_succ s).symm.trans (Fin.sum_univ_castSucc s)
  rw [Finset.sum_sub_distrib, sub_eq_sub_iff_add_eq_add]
  exact (add_comm _ _).trans (h.trans (add_comm _ _))

/-- Telescoping of integer slope differences without a monotonicity assumption. -/
theorem monotone_kink_sum_eq_boundary_diff :
    ∀ (m : ℕ) (s : Fin (m + 1) → ℤ),
      (∑ k : Fin m, (s k.succ - s k.castSucc)) = s (Fin.last m) - s 0 :=
  fun m s => sum_slope_jumps m s

/-- The counting identity of §29 (70), written without division. The size
of each nonzero jump must be two. The slopes themselves can be real. -/
theorem twice_kink_count_eq_boundary_diff {R : Type*} [CommRing R] [DecidableEq R]
    (m : ℕ) (s : Fin (m + 1) → R)
    (hjump : ∀ k : Fin m, s k.succ - s k.castSucc = 0 ∨ s k.succ - s k.castSucc = 2) :
    2 * ((Finset.univ.filter (fun k : Fin m => s k.succ ≠ s k.castSucc)).card : R) =
      s (Fin.last m) - s 0 := by
  rw [← sum_slope_jumps]
  calc
    _ = ∑ _k ∈ Finset.univ.filter (fun k : Fin m => s k.succ ≠ s k.castSucc), (2 : R) := by
      simp [nsmul_eq_mul, mul_comm]
    _ = _ := by
      rw [Finset.sum_filter]
      refine Finset.sum_congr rfl fun k _ => ?_
      by_cases h : s k.succ = s k.castSucc
      · simp [h]
      · rw [if_pos h]
        exact ((hjump k).resolve_left (sub_ne_zero.mpr h)).symm

/-- With nonnegative jumps, equal boundary slopes are equivalent to no jumps.
The jump magnitudes need not be 0 or 2. At m = 0 both statements are automatic. -/
theorem kink_count_zero_iff_boundary_slopes_equal (m : ℕ) (s : Fin (m + 1) → ℤ)
    (hmono : ∀ k : Fin m, s k.castSucc ≤ s k.succ) :
    (∀ k : Fin m, s k.succ = s k.castSucc) ↔ s (Fin.last m) = s 0 := by
  have hnn : ∀ j ∈ (Finset.univ : Finset (Fin m)), (0 : ℤ) ≤ s j.succ - s j.castSucc :=
    fun j _ => sub_nonneg.mpr (hmono j)
  rw [← sub_eq_zero (a := s (Fin.last m)), ← monotone_kink_sum_eq_boundary_diff,
    Finset.sum_eq_zero_iff_of_nonneg hnn]
  simp [sub_eq_zero]

/-- Equal endpoints alone allow the two jumps +2 and −2 to cancel. -/
theorem opposite_jumps_same_boundary :
    ∃ s : Fin 3 → ℤ, s (Fin.last 2) = s 0 ∧
      ∃ k : Fin 2, s k.succ ≠ s k.castSucc :=
  ⟨fun i => if i = 1 then 2 else 0, by decide, 0, by decide⟩

/-! ## A larger output alphabet -/

/-- Two bits per site suffice for the 3^N labels, including N = 0.
The injection says nothing about access to the extra bit, its cost or dynamics. -/
theorem free_side_bit_per_site_restores_sr (N : ℕ) :
    ∃ enc : Fin (3 ^ N) → (Fin N → Bool × Bool), Function.Injective enc := by
  have hcard : Fintype.card (Fin N → Bool × Bool) = 4 ^ N := by
    simp only [Fintype.card_fun, Fintype.card_prod, Fintype.card_fin, Fintype.card_bool]
  obtain ⟨enc, henc⟩ :=
    (finite_record_injective_iff N (Fintype.card (Fin N → Bool × Bool))).mpr
      (by rw [hcard]; exact Nat.pow_le_pow_left (by norm_num) N)
  exact ⟨(Fintype.equivFin (Fin N → Bool × Bool)).symm ∘ enc,
    (Fintype.equivFin (Fin N → Bool × Bool)).symm.injective.comp henc⟩

/-! ## Local access in (72) and (77)

A history e fixes the old bits, the sender's old view and each sign reader's
old view. All first signs s and price words y are reachable for every e.
The code may depend jointly on the sender's view, s and y. Nothing requires
it to contain separate fields, nor to distinguish all histories.
True encodes the positive sign. The price reader has no old view.
-/

section
variable {I E G A M C : Type}
variable (bit : E → I → Bool) (seen : E → G) (side : I → E → A)

/-- A single message must serve either late query at any address. -/
def LateCorrect (send : G → (I → Bool) → (I → Bool) → M)
    (price : M → I → Bool) (sign : I → A → Bool → M → Bool) : Prop :=
  ∀ e s y, price (send (seen e) s y) = y ∧ ∀ i,
    sign i (side i e) (s i) (send (seen e) s y) = ((s i || bit e i) ^^ y i)

/-- Distinguish only old views that would give contradictory answers to
the same local reader. A conflict inside one sender view rules out any colour. -/
def LocalSeparation (paint : G → C) : Prop :=
  ∀ e f i, paint (seen e) = paint (seen f) → side i e = side i f → bit e i = bit f i

/-- Freeze the price word and choose all minus signs. Any alleged collision
with opposite required signs would force the same reader to give both answers. -/
theorem late_slice_separates {send : G → (I → Bool) → (I → Bool) → M}
    {price : M → I → Bool} {sign : I → A → Bool → M → Bool}
    (ok : LateCorrect bit seen side send price sign) (y : I → Bool) :
    LocalSeparation bit seen side (fun g => send g (fun _ => false) y) := by
  intro e f i hmsg ha
  have he := (ok e (fun _ => false) y).2 i
  have hf := (ok f (fun _ => false) y).2 i
  change send (seen e) _ y = send (seen f) _ y at hmsg
  rw [ha, hmsg] at he
  simpa only [Bool.false_or, Bool.xor_left_inj] using he.symm.trans hf

/-- The upper bound needs access to a separating colour at the sender.
Each reader reconstructs its own bit by testing existence in its fibre. -/
theorem late_pair_attains {paint : G → C} (h : LocalSeparation bit seen side paint) :
    ∃ sign, LateCorrect bit seen side (fun g _ y => (y, paint g)) Prod.fst sign := by
  classical
  let recover (i : I) (a : A) (c : C) :=
    decide (∃ f, paint (seen f) = c ∧ side i f = a ∧ bit f i = true)
  have inv (e : E) (i : I) : recover i (side i e) (paint (seen e)) = bit e i := by
    apply Bool.eq_iff_iff.mpr
    simp only [recover, decide_eq_true_eq]
    constructor
    · rintro ⟨f, hc, ha, hf⟩
      exact (h f e i hc ha).symm.trans hf
    · exact fun he => ⟨e, rfl, rfl, he⟩
  refine ⟨fun i a s m => (s || recover i a m.2) ^^ m.1 i, ?_⟩
  intro e s y
  exact ⟨rfl, fun i => by simp only [inv]⟩

/-- Unlimited message space cannot recover a missing input. Conversely
the sender can relay its old view if that view suffices jointly with each
reader's own evidence. -/
theorem late_feasible_iff :
    (∃ T : Type, ∃ send price sign, @LateCorrect I E G A T bit seen side send price sign) ↔
    ∀ e f i, seen e = seen f → side i e = side i f → bit e i = bit f i := by
  constructor
  · rintro ⟨T, send, price, sign, ok⟩ e f i hg ha
    apply late_slice_separates bit seen side ok (fun _ => false) e f i _ ha
    rw [hg]
  · intro h
    obtain ⟨sign, ok⟩ := late_pair_attains bit seen side (paint := id) h
    exact ⟨_, _, _, sign, ok⟩

/-- Count the separate inverse images of the price decoder, allowing
a different, jointly designed code in each. -/
theorem late_message_lower [Nonempty E] [Fintype I] [Fintype M] {k : ℕ}
    (bound : ∀ n (paint : G → Fin n), LocalSeparation bit seen side paint → k ≤ n)
    {send : G → (I → Bool) → (I → Bool) → M}
    {price : M → I → Bool} {sign : I → A → Bool → M → Bool}
    (ok : LateCorrect bit seen side send price sign) :
    2 ^ Fintype.card I * k ≤ Fintype.card M := by
  classical
  have hk (y : I → Bool) : k ≤ Fintype.card {m // price m = y} := by
    let minus : I → Bool := fun _ => false
    let fallback := Classical.choice (inferInstance : Nonempty E)
    let fibre (g : G) : {m // price m = y} :=
      if hg : price (send g minus y) = y then ⟨_, hg⟩
      else ⟨_, (ok fallback minus y).1⟩
    have val (e : E) : (fibre (seen e)).val = send (seen e) minus y := by
      simp only [fibre, dif_pos (ok e minus y).1]
    apply bound _ (fun g => Fintype.equivFin _ (fibre g))
    intro e f i hc ha
    have hm : (fibre (seen e)).val = (fibre (seen f)).val :=
      congrArg Subtype.val ((Fintype.equivFin _).injective hc)
    rw [val, val] at hm
    exact late_slice_separates bit seen side ok y e f i hm ha
  rw [← Fintype.card_congr (Equiv.sigmaFiberEquiv price), Fintype.card_sigma]
  simpa only [Finset.sum_const, Finset.card_univ, Fintype.card_fun,
    Fintype.card_bool, smul_eq_mul] using
    Finset.sum_le_sum (s := Finset.univ) (fun y _ => hk y)

/-- Exact minimum with restricted sender access. The graph is on the
reachable old sender views. Its least palette is derived from compatibility
of old data, without assuming any lower bound on the message. -/
theorem late_exact_size [Nonempty E] [Fintype I] [Fintype G]
    (joint : ∀ e f i, seen e = seen f → side i e = side i f → bit e i = bit f i) :
    ∃ k : ℕ, (∃ paint : G → Fin k, LocalSeparation bit seen side paint) ∧
      (∀ n (paint : G → Fin n), LocalSeparation bit seen side paint → k ≤ n) ∧
      (∀ (T : Type) [Fintype T] (send : G → (I → Bool) → (I → Bool) → T) price sign,
        LateCorrect bit seen side send price sign → 2 ^ Fintype.card I * k ≤ Fintype.card T) ∧
      (∃ send price sign, @LateCorrect I E G A (Fin (2 ^ Fintype.card I * k))
        bit seen side send price sign) := by
  classical
  have ex : ∃ n, ∃ paint : G → Fin n, LocalSeparation bit seen side paint :=
    ⟨_, Fintype.equivFin G, fun e f i h => joint e f i ((Fintype.equivFin G).injective h)⟩
  let k := Nat.find ex
  obtain ⟨paint, hp⟩ := Nat.find_spec ex
  have lower : ∀ n (p : G → Fin n), LocalSeparation bit seen side p → k ≤ n :=
    fun _ p h => Nat.find_min' ex ⟨p, h⟩
  refine ⟨k, ⟨paint, hp⟩, lower, fun _ _ _ _ _ => late_message_lower bit seen side lower, ?_⟩
  obtain ⟨readSign, h⟩ := late_pair_attains bit seen side hp
  let eqv := Fintype.equivFinOfCardEq
    (α := (I → Bool) × Fin k) (n := 2 ^ Fintype.card I * k) (by simp)
  refine ⟨fun g _ y => eqv (y, paint g), fun m => (eqv.symm m).1,
    fun i a s m => readSign i a s (eqv.symm m), ?_⟩
  intro e s y
  simpa only [Equiv.symm_apply_apply] using h e s y

/-- At the binary budget, the price decoder is a bijection. A second
interpretation of a message cannot supply a missing old bit. -/
theorem late_binary_rigidity [Nonempty E] [Fintype I] [Fintype M]
    (budget : Fintype.card M ≤ 2 ^ Fintype.card I)
    {send : G → (I → Bool) → (I → Bool) → M}
    {price : M → I → Bool} {sign : I → A → Bool → M → Bool}
    (ok : LateCorrect bit seen side send price sign) :
    Function.Bijective price ∧ ∀ e f i, side i e = side i f → bit e i = bit f i := by
  classical
  obtain ⟨e₀⟩ := ‹Nonempty E›
  have onto : Function.Surjective price :=
    fun y => ⟨_, (ok e₀ (fun _ => false) y).1⟩
  have bij : Function.Bijective price :=
    (Fintype.bijective_iff_surjective_and_card price).mpr
      ⟨onto, le_antisymm (by simpa using budget) (Fintype.card_le_of_surjective price onto)⟩
  refine ⟨bij, fun e f i ha => late_slice_separates bit seen side ok
    (fun _ => false) e f i (bij.1 ?_) ha⟩
  exact (ok e _ _).1.trans (ok f _ _).1.symm

/-- Conversely, no extra message states are needed if every local old view
already determines its bit. This implementation ignores the sender's old view. -/
theorem late_price_only_iff :
    (∃ sign, LateCorrect bit seen side (fun _ _ y => y) id sign) ↔
      ∀ e f i, side i e = side i f → bit e i = bit f i := by
  constructor
  · rintro ⟨sign, ok⟩ e f i ha
    exact late_slice_separates bit seen side ok (fun _ => false) e f i rfl ha
  · intro h
    obtain ⟨readSign, ok⟩ := late_pair_attains bit seen side (paint := fun _ => ())
      (fun e f i _ => h e f i)
    exact ⟨fun i a s y => readSign i a s (y, ()), ok⟩

end
end D0.Condensed
