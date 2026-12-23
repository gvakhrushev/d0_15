import D0Resolution

/-!
Separate the even part of the two actual one-sided comparisons before
taking the continuum limit. Cancelling the odd term has no cost in powers
of the charge unit. This gives a necessary condition on the resolution.
-/
namespace D0.Resolution
open D0.GRFinish Filter Topology

theorem second_bound {p m s M C d e : ℝ}
    (ps : 0 < s) (pm : 0 < M) (plus : s * |p| ≤ C) (minus : s * |m| ≤ C)
    (accuracy : s / M * |d - M * (p + m)| ≤ e) :
    s / M * |d| ≤ 2*C + e := by
  have triangle := abs_add_le (M * (p + m)) (d - M * (p + m))
  rw [add_sub_cancel,abs_mul,abs_of_pos pm] at triangle
  have pair : s * |p + m| ≤ 2*C := by
    have a := mul_le_mul_of_nonneg_left (abs_add_le p m) ps.le
    rw [mul_add] at a
    linarith
  calc
    _ ≤ s / M * (M * |p + m| + |d - M * (p + m)|) :=
      mul_le_mul_of_nonneg_left triangle (by positivity)
    _ = s * |p + m| + s / M * |d - M * (p + m)| := by field_simp
    _ ≤ _ := add_le_add pair accuracy

/-- Here d is the unrounded normalized second difference. Only the
rounding error multiplied by the resolution / input precision must vanish.
No upper bound on that quotient has been assumed. -/
theorem upper_resolution {p m s M d e : ℕ → ℝ} {C a : ℝ}
    (ps : ∀ k, 0 < s k) (pm : ∀ k, 0 < M k)
    (tests : ∀ᶠ k in atTop, s k * |p k| ≤ C ∧ s k * |m k| ≤ C)
    (accuracy : ∀ᶠ k in atTop, s k / M k * |d k - M k * (p k + m k)| ≤ e k)
    (err : Tendsto e atTop (𝓝 0)) (diag : Tendsto d atTop (𝓝 a)) :
    ∀ B : ℝ, 0 < B → 2*C < B * |a| → ∀ᶠ k in atTop, s k / M k < B := by
  intro B _hB strict
  have lim : Tendsto (fun k => B * |d k| - e k) atTop (𝓝 (B * |a|)) := by
    simpa using (diag.abs.const_mul B).sub err
  filter_upwards [tests,accuracy,lim.eventually (lt_mem_nhds strict)] with k pass step large
  have h := second_bound (ps k) (pm k) pass.1 pass.2 step
  by_contra! high
  have z := mul_le_mul_of_nonneg_right high (abs_nonneg (d k))
  linarith

/-- Observable plus/minus in a single channel. A putative approximating
tape has to satisfy the same old-contact bound on both sides. -/
def two_sided (F : Family) (t : F.Tape) (q : ℕ → ℕ) (C : ℝ) (p m : ℕ → ℝ) :=
  ∀ᶠ k in atTop, ∃ c i,
    let a := F.question t k c i true
    let b := F.question t k c i false
    0 < a.last.card ∧ 0 < b.last.card ∧
    |p k| = score C (q k) a ∧ |m k| = score C (q k) b

theorem necessary_rate (F : Family) (t : F.Tape) {q : ℕ → ℕ} {C : ℝ}
    (pos : 0 < C) {p m M d e : ℕ → ℝ} (pm : ∀ k, 0 < M k)
    (tape : F.tests t Reading.bound) (pair : two_sided F t q C p m)
    (accuracy : ∀ᶠ k in atTop, width (q k) / M k * |d k - M k * (p k + m k)| ≤ e k)
    (err : Tendsto e atTop (𝓝 0)) {a : ℝ} (diag : Tendsto d atTop (𝓝 a))
    (B : ℝ) (posB : 0 < B) (strict : 2*C < B * |a|) :
    ∀ᶠ k in atTop, width (q k) / M k < B := by
  apply upper_resolution (fun k => width_pos (q k)) pm _ accuracy err diag B posB strict
  have pass := (F.capacity t).mpr tape
  filter_upwards [pair] with k h
  obtain ⟨c,i,z₀,z₁,h₀,h₁⟩ := h
  rw [h₀,h₁]
  exact ⟨(score_iff C pos _ _ z₀).mp (pass k c i true),
    (score_iff C pos _ _ z₁).mp (pass k c i false)⟩

/-- This statement requires the asymptotic estimate for *every* proposed
lift in the fixed chart. Failure of a single rounding cannot be used here. -/
theorem no_recovery (F : Family) (x : F.Field) (solution : F.solves x)
    {q : ℕ → ℕ} {M : ℕ → ℝ} (pm : ∀ k, 0 < M k)
    (high : ∃ B : ℝ, 36 < B ∧ ∀ K : ℕ, ∃ k ≥ K, B ≤ width (q k) / M k)
    (all : ∀ t, F.liftCandidate t → F.tends t x →
      ∃ p m d e : ℕ → ℝ, two_sided F t q 18 p m ∧
        (∀ᶠ k in atTop, width (q k) / M k * |d k - M k * (p k + m k)| ≤ e k) ∧
        Tendsto e atTop (𝓝 0) ∧ Tendsto d atTop (𝓝 1)) :
    ¬ F.Limits := by
  intro l
  obtain ⟨t,c,tx,tests⟩ := l.backward x solution
  obtain ⟨p,m,d,e,pair,step,err,diag⟩ := all t c tx
  obtain ⟨B,big,frequent⟩ := high
  have low := necessary_rate F t (by norm_num : (0:ℝ) < 18) pm tests pair step err diag B
    (by linarith) (by rw [abs_one]; linarith)
  obtain ⟨K,hK⟩ := eventually_atTop.mp low
  obtain ⟨k,ge,up⟩ := frequent K
  exact not_lt_of_ge up (hK k ge)

end D0.Resolution
