import Flag

/-! A single persistent nonconstant flag. The agreement experiment does
not specify its meaning, an individual decoding guarantee, or a priori
bounds on the correct-delivery probability. -/
namespace D0.Independent.Flag
open Filter Topology
noncomputable section

variable (v : ℕ → Flag)

def live := ∃ β : ℝ, 0 < β ∧ ∃ᶠ n in atTop, |(v n).b| ≤ 1 - β
def pair (n l : ℕ) := (v n).again (v l)
def miss (n l : ℕ) := (v n).error (v l)

variable {X : Type} [NormedAddCommGroup X] (s : Sample X)

theorem decoded : live v ∧ s.good (pair v) ↔ s.good (miss v) := by
  constructor
  · rintro ⟨⟨β,b,f⟩,h⟩ δ hd
    let C := 1+2/β
    have cp : 0 < C := by unfold C; positivity
    have one : 1 ≤ C := le_add_of_nonneg_right (by positivity)
    have pos : 0 < min β (δ/C) := by positivity
    apply (h _ pos).mono
    intro n a
    obtain ⟨m,k,w⟩ := (f.and_eventually a).exists
    have low : β/2 ≤ 1-|(v n).b| := by
      have t := (abs_sub_abs_le_abs_sub (v n).b (v m).b).trans ((v n).drift (v m))
      change 4 * (v n).again (v m) + _ < _ at w
      linarith only [t,k,w.trans_le (min_le_left _ _),s.nonneg n m]
    filter_upwards [a] with l q
    have h₁ := mul_le_mul_of_nonneg_right low (sub_nonneg.mpr (v l).power)
    have h₂ : |(v l).b| ≤ 4*(v n).again (v l) / β := by
      rw [le_div_iff₀ b]
      linarith only [(v n).cost (v l),h₁,
        mul_le_mul_of_nonneg_right (v l).bounded b.le]
    have h₃ := (le_abs_self ((v n).b * (v l).b)).trans ((abs_mul _ _).trans_le
      (mul_le_of_le_one_left (abs_nonneg _) (v n).bias))
    have h₄ : (v n).error (v l) ≤ (v n).again (v l) * C := by
      unfold C
      have eq : (v n).error (v l) = (v n).again (v l) + (v n).b*(v l).b/2 := by
        unfold error again
        ring
      rw [eq]
      simp only [div_eq_mul_inv] at h₂ ⊢
      linarith only [h₃,h₂]
    apply lt_of_le_of_lt _ ((lt_div_iff₀ cp).mp (q.trans_le (min_le_right _ _)))
    unfold pair miss
    linarith only [h₄,le_mul_of_one_le_right (s.nonneg n l) one]
  intro h
  have facts (n l) : |(v l).b| ≤ 2 * miss v n l :=
    le_trans (by linarith [(v l).bounded]) ((v n).between (v l))
  constructor
  · obtain ⟨n,w⟩ := (h 1 zero_lt_one).exists
    refine ⟨1/2,by norm_num,Eventually.frequently ?_⟩
    filter_upwards [w] with l k
    linarith only [facts n l,k,s.nonneg n l]
  intro δ hp
  apply (h _ (half_pos hp)).mono
  intro n w
  filter_upwards [w] with l k
  have sub := (neg_le_abs ((v n).b * (v l).b)).trans ((abs_mul _ _).trans_le
    (mul_le_of_le_one_left (abs_nonneg _) (v n).bias))
  have eq : pair v n l = miss v n l - (v n).b * (v l).b / 2 := by
    unfold pair miss error again
    ring
  linarith only [eq,sub,facts n l,k,s.nonneg n l]

theorem maximal (h : s.good (miss v)) :
    Tendsto (fun l => |(v l).c|) atTop (𝓝 1) := by
  refine Metric.tendsto_nhds.mpr fun δ hp => ?_
  obtain ⟨n,w⟩ := (h δ hp).exists
  filter_upwards [w] with l k
  rw [Real.dist_eq,abs_of_nonpos (sub_nonpos.mpr (v l).power)]
  unfold miss at k
  linarith only [k,(v n).between (v l),s.nonneg n l,hp]

/-- One global choice of the two names, not a sequence of new choices. -/
theorem meaning (h : live v) (w : s.good (pair v)) :
    Tendsto (fun l => (v l).c) atTop (𝓝 1) ∨ Tendsto (fun l => (v l).c) atTop (𝓝 (-1)) := by
  have g := (decoded v s).mp ⟨h,w⟩
  have t := maximal v s g
  obtain ⟨n,b⟩ := (g 1 zero_lt_one).exists
  have pos : ∀ᶠ l in atTop, 0 < (v n).c * (v l).c := by
    filter_upwards [b] with l k
    unfold miss error at k
    linarith only [k,s.nonneg n l]
  rcases le_total 0 (v n).c with j|j
  · exact Or.inl (t.congr' (pos.mono fun l p =>
      abs_of_pos (pos_of_mul_pos_right p j)))
  refine Or.inr (t.neg.congr' ?_)
  filter_upwards [pos] with l p
  have u : (v l).c < 0 := lt_of_not_ge fun k => (not_le.mpr p)
    (mul_nonpos_of_nonpos_of_nonneg j k)
  simp [abs_of_neg u]

end
end D0.Independent.Flag
