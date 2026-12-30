import D0.Condensed.TorusDecoderDescent

/-!
# A fixed alphabet cannot stop the loss of precision

Choose a true zero past for each block. Partition the p interval into n
closed bins, assigning shared endpoints to one bin. If K*n < F_(h+2)
then two distinct blocks receive the same tag and bin. This does not
require selecting a closest pair or a shortest lift on the quotient.
-/

namespace D0.Condensed.TorusDecoder

open Records TwoSidedGoldenSFT
open scoped goldenRatio

noncomputable section

variable {h K n : ℕ}

def canonical (u : V h) : Word := zeroPast (extend u)

@[simp] theorem canonical_block (u : V h) : block h (canonical u) = u := by
  rw [block, canonical, zeroPast_future, take_extend]

@[simp] theorem canonical_q (u : V h) : negCoord (canonical u) = 0 := zeroPast_q _

theorem bins {p d : ℝ} (hn : 0 < n) (hp : 0 ≤ p) (le : p ≤ n*d) :
    ∃ i : Fin n, p ∈ Set.Icc (i.val*d) (i.val*d+d) := by
  induction n with
  | zero => omega
  | succ n ih =>
    rw [Nat.cast_succ, add_mul, one_mul] at le
    by_cases e : 0 < n ∧ p ≤ n*d
    · obtain ⟨i,hi⟩ := ih e.1 e.2
      exact ⟨i.castSucc,hi⟩
    · refine ⟨Fin.last n, ?_, le⟩
      change (n : ℝ)*d ≤ p
      by_cases h0 : 0 < n
      · exact (lt_of_not_ge (fun hle => e ⟨h0,hle⟩)).le
      · rw [show n = 0 by omega, Nat.cast_zero, zero_mul]
        exact hp

theorem pigeonhole (b : V h → Fin K) (hn : 0 < n) (hc : K*n < count h) :
    ∃ u v : V h, u ≠ v ∧ b u = b v ∧
      |posCoord (canonical u) - posCoord (canonical v)| ≤ φ/n := by
  have hn' : (0 : ℝ) < n := by exact_mod_cast hn
  have cover (u : V h) : ∃ i : Fin n,
      posCoord (canonical u) ∈ Set.Icc (i.val*(φ/n)) (i.val*(φ/n)+φ/n) := by
    apply bins hn (p_bounds _).1
    rw [mul_div_cancel₀ _ hn'.ne']
    exact (p_bounds _).2
  choose bin mem using cover
  let f : V h → Fin K × Fin n := fun v => (b v, bin v)
  have bad : ¬ Function.Injective f := by
    intro inj
    have le := Fintype.card_le_of_injective (f ∘ (blocks h).symm)
      (inj.comp (blocks h).symm.injective)
    simp only [Fintype.card_fin, Fintype.card_prod] at le
    exact hc.not_ge le
  unfold Function.Injective at bad
  push Not at bad
  obtain ⟨u,v,e,ne⟩ := bad
  obtain ⟨hb,hi⟩ := Prod.mk.inj (show (b u, bin u) = (b v, bin v) from e)
  have hu := mem u
  rw [hi] at hu
  exact ⟨u,v,ne,hb,delta_bound hu (mem v) (by linarith)⟩

def separationCap (n : ℕ) : ℝ := φ^2 / (Real.sqrt 5 * n)

theorem canonical_distance (u v : V h) (hn : 0 < n)
    (e : |posCoord (canonical u) - posCoord (canonical v)| ≤ φ/n) :
    Near (separationCap n) (torusCode (canonical u)) (torusCode (canonical v)) := by
  have hn' : 0 < (n : ℝ) := by exact_mod_cast hn
  have hd : 0 < Real.sqrt 5 := by positivity
  have hs : separationCap n = (φ*(φ/n))/Real.sqrt 5 := by
    unfold separationCap
    field_simp
  have hφ := Real.one_lt_goldenRatio
  have he := mul_le_mul_of_nonneg_left e Real.goldenRatio_pos.le
  apply (near_mk _ (codePoint (canonical u)) (codePoint (canonical v))).mpr
  refine ⟨0,0,?_,?_⟩ <;> simp only [codePoint, canonical_q, mul_zero, sub_zero,
    add_zero, Int.cast_zero, ← sub_div, abs_div, abs_of_pos hd, hs]
  · exact div_le_div_of_nonneg_right
      (e.trans (le_mul_of_one_le_left (by positivity) hφ.le)) hd.le
  · rw [← mul_sub, abs_mul, abs_of_pos Real.goldenRatio_pos]
    exact div_le_div_of_nonneg_right he hd.le

theorem packing (b : V h → Fin K) (hn : 0 < n) (hc : K*n < count h) :
    ∃ w v, block h w ≠ block h v ∧ b (block h w) = b (block h v) ∧
      negCoord w = 0 ∧ negCoord v = 0 ∧ Near (separationCap n) (torusCode w) (torusCode v) := by
  obtain ⟨u,v,ne,eq,le⟩ := pigeonhole b hn hc
  exact ⟨canonical u,canonical v,by simpa using ne,by simpa using eq,
    canonical_q _,canonical_q _,canonical_distance u v hn le⟩

theorem fixed_alphabet {b : V h → Fin K} {ε : ℝ}
    (ok : ∃ d, Reads b (Error ε) d) (hn : 0 < n) (hc : K*n < count h) :
    2*ε < separationCap n := by
  obtain ⟨w,v,ne,eq,-,-,near⟩ := packing b hn hc
  by_contra! ge
  exact ne ((robust_iff ε).mp ok w v eq (near.mono ge))

/-- For K positive, N = ceil(F_(h+2)/K). -/
def occupancy (h K : ℕ) : ℕ := (count h - 1) / K + 1

theorem occupancy_le (hk : 0 < K) {m : ℕ} :
    occupancy h K ≤ m ↔ count h ≤ K*m := by
  have hp : 0 < count h := (Nat.zero_le _).trans_lt (index_lt h allA)
  rw [occupancy, Nat.succ_le_iff, Nat.div_lt_iff_lt_mul hk, mul_comm m K]
  omega

theorem precision_cap {b : V h → Fin K} {ε : ℝ}
    (ok : ∃ d, Reads b (Error ε) d) (hk : 0 < K) (ho : 1 < occupancy h K) :
    2*ε < φ^2 / (Real.sqrt 5 * ((occupancy h K - 1 : ℕ) : ℝ)) := by
  apply fixed_alphabet (n := occupancy h K - 1) ok (by omega)
  by_contra! e
  have := (occupancy_le hk).mpr e
  omega

end

end D0.Condensed.TorusDecoder
