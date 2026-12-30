import Mathlib.Data.Fintype.Card
import Mathlib.Data.Fintype.Pigeonhole
import Mathlib.Data.Fin.Tuple.Basic
import D0.Condensed.TwoVerifierContradictionSeams

/-!
# Track 35A: Resource-Closed Single-Channel Bound ($K_N < 3^N$) & Boundary Kink Closure

Formalizes the sharp capacity laws and remaining counterexample boundaries from
`M1_LEDGER_RU.md` §§20–31, completing the proof-by-contradiction analysis of Seam #513
begun in Track 34 (`TwoVerifierContradictionSeams.lean`):

1. **Single-Channel Resource Closure ($K_N = 2^N < 3^N$)**:
   - `binary_overflow_channel_strictly_below_ternary`: $2^N < 3^N$ for all $N \ge 1$.
   - `fixed_header_channel_below_ternary_eventually`: Even with any fixed finite header
     or correlated global refinement family of size $C \ge 1$, $C \cdot 2^N < 3^N$ for all
     $N \ge 2C$.
   - `correlated_refinement_capacity_threshold`: Formalizes `M1_LEDGER_RU.md` §26 `(57)`
     ($K_N^{\min} = 2^N |\mathcal{D}|$): when $|\mathcal{D}| = 1$ (no free side choice),
     $K_N < 3^N$; when $|\mathcal{D}| = 2^N$ (one free side bit per site), $K_N = 4^N \ge 3^N$.
   - `resource_closed_single_channel_kills_hidden1`: In a resource-closed world (only the
     unique 1-bit overflow detector `Fin N → Bool` per cell, no free side channel), no
     encoding `Fin (3 ^ N) → (Fin N → Bool)` can be injective for $N \ge 1$.
   - `resource_closed_with_bounded_header_kills_hidden1`: Even with a bounded shared header
     `Fin C × (Fin N → Bool)`, no encoding from `Fin (3 ^ N)` is injective for $N \ge 2C$.
2. **Boundary Slope Closure (`M1_LEDGER_RU.md` §29 `(70)`, Killing §§30–31 Kink Bits)**:
   - `monotone_kink_sum_eq_boundary_diff`: Exact telescoping identity for integer slope jumps
     along a chain of $m$ intervals.
   - `kink_count_zero_iff_boundary_slopes_equal`: For any monotone slope sequence
     $s : \mathrm{Fin}(m+1) \to \mathbb{Z}$ (in particular slope jumps $\in \{0, 2\}$),
     all interior kinks vanish ($\forall k, s_{k+1} = s_k$) **if and only if** the boundary
     slopes agree ($s_{\mathrm{last}} = s_0$).
3. **Sharp Negative Control (SR vs GR Phase Boundary)**:
   - `free_side_bit_per_site_restores_sr`: With 1 free side bit per site
     (`Fin N → Bool × Bool`, capacity $4^N \ge 3^N$), an injective encoding of `Fin (3 ^ N)`
     exists, confirming that $G_N = 0$ (SR) vs $G_N > 0$ (GR) sits precisely at the
     resource-closure threshold $K_N < 3^N$.

Zero `sorry`, zero custom axioms, zero `native_decide`.
-/

namespace D0.Condensed

/-! ## Part 1: Capacity Laws & Resource-Closed Single-Channel Bounds -/

/-- **Binary Overflow Capacity Strictly Below Ternary ($2^N < 3^N$)**:
For every $N \ge 1$, the single-bit-per-site overflow channel (`2 ^ N`) is strictly smaller
than the `3 ^ N` independent matter states required by `hidden1` (`M1_LEDGER_RU.md` §20 `(46)`). -/
theorem binary_overflow_channel_strictly_below_ternary (N : ℕ) (hN : 1 ≤ N) :
    2 ^ N < 3 ^ N :=
  Nat.pow_lt_pow_left (by norm_num) (by omega)

/-- **Bounded-Header / Correlated-Family Asymptotic Bound ($C \cdot 2^N < 3^N$)**:
For any fixed overhead / global correlated refinement family size `C : ℕ`, whenever
`2 * C ≤ N` we have `C * 2 ^ N < 3 ^ N`. Thus any fixed finite side-header still leaves
the world strictly below the `3 ^ N` threshold at large `N`. -/
theorem fixed_header_channel_below_ternary_eventually (C N : ℕ) (hN : 2 * C ≤ N) :
    C * 2 ^ N < 3 ^ N := by
  have hlt_pow : C < 2 ^ C := Nat.lt_two_pow_self
  have h8le9 : 8 ^ C ≤ 9 ^ C := Nat.pow_le_pow_left (by norm_num) C
  have hbase : C * 2 ^ (2 * C) < 3 ^ (2 * C) := by
    calc C * 2 ^ (2 * C)
        < 2 ^ C * 2 ^ (2 * C) := Nat.mul_lt_mul_of_pos_right hlt_pow (by positivity)
      _ = 2 ^ (3 * C) := by rw [← pow_add]; congr 1; omega
      _ = (2 ^ 3) ^ C := by rw [← pow_mul]
      _ = 8 ^ C := by norm_num
      _ ≤ 9 ^ C := h8le9
      _ = (3 ^ 2) ^ C := by norm_num
      _ = 3 ^ (2 * C) := by rw [← pow_mul]
  obtain ⟨r, rfl⟩ := Nat.exists_eq_add_of_le hN
  have h2le3 : 2 ^ r ≤ 3 ^ r := Nat.pow_le_pow_left (by norm_num) r
  calc C * 2 ^ (2 * C + r)
      = (C * 2 ^ (2 * C)) * 2 ^ r := by rw [pow_add, mul_assoc]
    _ < 3 ^ (2 * C) * 2 ^ r := Nat.mul_lt_mul_of_pos_right hbase (by positivity)
    _ ≤ 3 ^ (2 * C) * 3 ^ r := Nat.mul_le_mul_left _ h2le3
    _ = 3 ^ (2 * C + r) := by rw [← pow_add]

/-- **Correlated Refinement Capacity Threshold (`M1_LEDGER_RU.md` §26 `(57)`)**:
With `K_N = 2 ^ N * D` where `D = |𝒟|` is the number of allowed refinement choices:
1. `D = 1` (single-channel resource closure) forces `2 ^ N * 1 < 3 ^ N` for all `N ≥ 1`;
2. `D = 2 ^ N` (one free side bit per site) yields `3 ^ N ≤ 2 ^ N * 2 ^ N = 4 ^ N`. -/
theorem correlated_refinement_capacity_threshold (N : ℕ) (hN : 1 ≤ N) :
    2 ^ N * 1 < 3 ^ N ∧ 3 ^ N ≤ 2 ^ N * 2 ^ N := by
  refine ⟨?_, ?_⟩
  · simpa using binary_overflow_channel_strictly_below_ternary N hN
  · calc 3 ^ N ≤ 4 ^ N := Nat.pow_le_pow_left (by norm_num) N
      _ = (2 * 2) ^ N := by norm_num
      _ = 2 ^ N * 2 ^ N := Nat.mul_pow 2 2 N

/-- **Resource-Closed Single-Channel Pigeonhole Theorem (Kills `hidden1`)**:
When two independent finite verifiers communicate exclusively through the unique 1-bit
overflow detector per cell (`Fin N → Bool`, Track 34 `overflow_binary_detector_unique`)
with no free side channel, for every `N ≥ 1` NO encoding `Fin (3 ^ N) → (Fin N → Bool)`
can be injective: distinct matter configurations MUST collide. -/
theorem resource_closed_single_channel_kills_hidden1 (N : ℕ) (hN : 1 ≤ N)
    (enc : Fin (3 ^ N) → (Fin N → Bool)) :
    ∃ x₁ x₂ : Fin (3 ^ N), x₁ ≠ x₂ ∧ enc x₁ = enc x₂ := by
  have hcard : Fintype.card (Fin N → Bool) < Fintype.card (Fin (3 ^ N)) := by
    simp only [Fintype.card_fun, Fintype.card_bool, Fintype.card_fin]
    exact binary_overflow_channel_strictly_below_ternary N hN
  exact Fintype.exists_ne_map_eq_of_card_lt enc hcard

/-- **Resource-Closed Bounded-Header Pigeonhole Theorem**:
Even if the two verifiers also share a bounded protocol header of size `C : ℕ`
(`Fin C × (Fin N → Bool)`), for all `N ≥ 2 * C` NO encoding of `Fin (3 ^ N)` can be
injective. -/
theorem resource_closed_with_bounded_header_kills_hidden1 (C N : ℕ) (hN : 2 * C ≤ N)
    (enc : Fin (3 ^ N) → Fin C × (Fin N → Bool)) :
    ∃ x₁ x₂ : Fin (3 ^ N), x₁ ≠ x₂ ∧ enc x₁ = enc x₂ := by
  have hcard : Fintype.card (Fin C × (Fin N → Bool)) < Fintype.card (Fin (3 ^ N)) := by
    simp only [Fintype.card_prod, Fintype.card_fun, Fintype.card_bool, Fintype.card_fin]
    exact fixed_header_channel_below_ternary_eventually C N hN
  exact Fintype.exists_ne_map_eq_of_card_lt enc hcard

/-! ## Part 2: Boundary Slope Closure (`M1_LEDGER_RU.md` §29 `(70)`, Killing §§30–31 Kinks) -/

/-- **Exact Telescoping Sum of Slope Jumps**:
For any `m : ℕ` and integer slope sequence `s : Fin (m + 1) → ℤ`, the sum of step jumps
equals the boundary slope difference `s (Fin.last m) - s 0`. -/
theorem monotone_kink_sum_eq_boundary_diff :
    ∀ (m : ℕ) (s : Fin (m + 1) → ℤ),
      (∑ k : Fin m, (s k.succ - s k.castSucc)) = s (Fin.last m) - s 0
  | 0, s => by simp
  | m + 1, s => by
    rw [Fin.sum_univ_castSucc]
    have ih := monotone_kink_sum_eq_boundary_diff m (fun j => s j.castSucc)
    have hcast : ∀ k : Fin m, s k.castSucc.succ = s k.succ.castSucc := fun _ => rfl
    simp only [hcast] at ih ⊢
    rw [ih]
    have hlast : (Fin.last m).castSucc = (Fin.last m).castSucc := rfl
    have hsucc : (Fin.last m).succ = Fin.last (m + 1) := rfl
    simp only [Fin.castSucc_zero, hsucc]
    ring

/-- **Boundary Slope Closure (`M1_LEDGER_RU.md` §29 `(70)`)**:
For any monotone integer slope sequence `s : Fin (m + 1) → ℤ` (in particular, piecewise-linear
kink profiles with jumps `s k.succ - s k.castSucc ∈ {0, 2}` from `M1_LEDGER_RU.md` §§30–31),
ALL interior kinks vanish (`∀ k, s k.succ = s k.castSucc`) **if and only if** the two
boundary slopes match (`s (Fin.last m) = s 0`). -/
theorem kink_count_zero_iff_boundary_slopes_equal (m : ℕ) (s : Fin (m + 1) → ℤ)
    (hmono : ∀ k : Fin m, s k.castSucc ≤ s k.succ) :
    (∀ k : Fin m, s k.succ = s k.castSucc) ↔ s (Fin.last m) = s 0 := by
  constructor
  · intro hzero
    have hsum : (∑ k : Fin m, (s k.succ - s k.castSucc)) = 0 := by
      refine Finset.sum_eq_zero fun k _ => ?_
      rw [hzero k, sub_self]
    rw [monotone_kink_sum_eq_boundary_diff] at hsum
    omega
  · intro hbdry k
    have hsum : (∑ j : Fin m, (s j.succ - s j.castSucc)) = 0 := by
      rw [monotone_kink_sum_eq_boundary_diff, hbdry, sub_self]
    have hnn : ∀ j ∈ (Finset.univ : Finset (Fin m)), (0 : ℤ) ≤ s j.succ - s j.castSucc :=
      fun j _ => sub_nonneg.mpr (hmono j)
    have hzero_k : s k.succ - s k.castSucc = 0 :=
      (Finset.sum_eq_zero_iff_of_nonneg hnn).mp hsum k (Finset.mem_univ k)
    omega

/-! ## Part 3: Sharp Negative Control — Free Side Bit Per Site Restores SR ($G_N = 0$) -/

/-- **Negative Control (Free Side Bit Per Site Restores `hidden1` / SR)**:
If each of the `N` sites has 1 extra free side bit (`Fin N → Bool × Bool`, capacity `4 ^ N`),
there exists an injective encoding `Fin (3 ^ N) → (Fin N → Bool × Bool)`. This confirms that
the SR ($G_N = 0$) vs GR ($G_N > 0$) boundary is sharp at single-channel resource closure. -/
theorem free_side_bit_per_site_restores_sr (N : ℕ) :
    ∃ enc : Fin (3 ^ N) → (Fin N → Bool × Bool), Function.Injective enc := by
  have hle : Fintype.card (Fin (3 ^ N)) ≤ Fintype.card (Fin N → Bool × Bool) := by
    simp only [Fintype.card_fin, Fintype.card_fun, Fintype.card_prod, Fintype.card_bool]
    have h22 : (2 * 2 : ℕ) = 4 := by norm_num
    rw [h22]
    exact Nat.pow_le_pow_left (by norm_num) N
  obtain ⟨e⟩ := Function.Embedding.nonempty_of_card_le hle
  exact ⟨e, e.injective⟩

end D0.Condensed
