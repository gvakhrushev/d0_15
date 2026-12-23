import D0PhiLimit

/-! Count the usable last positions from the actual signed table. A start
label is the origin of a plaquette, in a fixed order centered on the probe.
The order is specified before either submission. Only the first 33 starts
can be touched. All other positions and their costs are still present. -/
namespace D0.PhiTest
open D0.GRFinish D0.Physical D0.Resolution Filter Topology
noncomputable section

structure Layout (r : Reading) (N : ℕ) where
  origin : Fin r.size → ℕ
  range : ∀ i, origin i < N
  outside : ∀ i, 33 ≤ origin i → (i ∈ r.left ↔ i ∈ r.right)
  perStart : ℕ
  live : 0 < perStart
  uniform : ∀ b < N, (r.last.filter (fun i => origin i = b)).card = perStart

variable {r : Reading} {N : ℕ}

def region (d : Layout r N) (b : ℕ) : Zone r :=
  Finset.univ.filter fun i => d.origin i < b

theorem unchanged_outside (d : Layout r N) {b : ℕ} (h : 33 ≤ b) :
    localized r (region d b) := by
  unfold localized
  ext i
  by_cases z : i ∈ region d b
  · simp [z]
  · have s : b ≤ d.origin i := by simpa [region] using z
    simp only [Finset.mem_sdiff,d.outside i (h.trans s)]

theorem usable (d : Layout r N) {b : ℕ} (small : b ≤ N) :
    (r.last ∩ region d b).card = b*d.perStart := by
  have hit : ((r.last ∩ region d b : Zone r) : Set (Fin r.size)).MapsTo
      d.origin (Finset.range b : Finset ℕ) := by
    intro i hi
    simpa [region] using (Finset.mem_inter.mp hi).2
  rw [Finset.card_eq_sum_card_fiberwise hit]
  calc
    _ = ∑ _j ∈ Finset.range b, d.perStart := by
      apply Finset.sum_congr rfl
      intro j hj
      have lt := Finset.mem_range.mp hj
      have eq : (r.last ∩ region d b).filter (fun i => d.origin i = j) =
          r.last.filter (fun i => d.origin i = j) := by
        ext i
        by_cases u : d.origin i = j <;> simp [region,u,lt]
      exact eq ▸ d.uniform j (lt.trans_le small)
    _ = _ := by simp

theorem counted_share (d : Layout r N) {b : ℕ} (small : b ≤ N) :
    share r (region d b) = fraction N b := by
  have eq : r.last ∩ region d N = r.last := by
    ext i
    simp [region,d.range]
  have tot := usable d (le_refl N)
  rw [eq] at tot
  have pos : (0:ℝ) < d.perStart := by exact_mod_cast d.live
  rw [share,fraction,fraction,usable d small,tot,Nat.cast_mul,Nat.cast_mul]
  exact mul_div_mul_right _ _ pos.ne'

/-- Number of starts on a 1/8 window. -/
def starts (j : ℕ) := (4^j / 8 : ℕ)^4

theorem enough_starts {j : ℕ} (h : 3 ≤ j) : 64 * 4^j ≤ starts j := by
  obtain ⟨d,rfl⟩ := Nat.exists_eq_add_of_le h
  have eq : 4^(3+d)/8 = 8*4^d := by
    rw [pow_add]; omega
  have u := Nat.one_le_pow d 4 (by decide)
  have v : 4^d ≤ (4^d)^4 := by
    simpa using Nat.pow_le_pow_right (by omega : 0 < (4:ℕ)^d) (by decide : 1 ≤ 4)
  rw [starts,eq,mul_pow,pow_add]
  omega

theorem room {J : ℕ} (h : 3 ≤ J) (k : ℕ) :
    33 ≤ (starts (J+k) : ℝ) * floorRate J k := by
  have n : (64:ℝ) * 4^(J+k) ≤ starts (J+k) := by
    exact_mod_cast enough_starts (show 3 ≤ J+k by omega)
  have e : (1/4 : ℝ) ≤ p^2 := by nlinarith [p_bounds.1]
  calc
    _ ≤ (64:ℝ) * 4^(J+k) * (1/4 : ℝ)^(J+k) := by
      rw [mul_assoc,← mul_pow]
      norm_num
    _ ≤ _ := mul_le_mul n (pow_le_pow_left₀ (by norm_num) e _) (by positivity) (by positivity)

def selected (a : Log) (x : Path) (j : ℕ) := quota (starts j) (mass x (count a j))

theorem selected_bounds (a : Log) (x : Path) {J : ℕ} (h : 3 ≤ J) (k : ℕ) :
    33 ≤ selected a x (J+k) ∧ selected a x (J+k) ≤ starts (J+k) := by
  have s := room h k
  have e := cylinder a (J+k) x
  have l : (33:ℝ) ≤ (starts (J+k) : ℝ) * mass x (count a (J+k)) :=
    s.trans (mul_le_mul_of_nonneg_left e.1 (by positivity))
  have top := between a J k x _ (le_trans (by norm_num : (1:ℝ) ≤ 33) s)
  exact ⟨by exact_mod_cast l.trans (Nat.le_ceil _),top.1⟩

variable {F : Family}

abbrev Grid (F : Family) (J : ℕ) :=
  ∀ t k i, Layout (ask F t k i) (starts (J+k))

def chosen {J : ℕ} (h : 3 ≤ J) (grid : Grid F J) (a : Log) (x : Path) : Blocks F where
  zone t k i := region (grid t k i) (selected a x (J+k))
  near t k i := unchanged_outside (grid t k i) (selected_bounds a x h k).1

theorem automatic_share {J : ℕ} (h : 3 ≤ J) (grid : Grid F J) (a : Log) (x : Path) :
    usesCylinder (chosen h grid a x) a J :=
  fun t k i => ⟨x,starts (J+k),(show (1:ℝ) ≤ 33 by norm_num).trans (room h k),
    counted_share (grid t k i) (selected_bounds a x h k).2⟩

/-- No cofinality, rate of visibility, growth of T/M², or absence
of a scalar constant is assumed. The changed physical input is the
inspection of the origin bit in the definition of atOrigin. -/
theorem on_actual_grid (A V : ℝ) (v : 0 < V) :
    ∃ j₀ ≥ 3, ∀ J ≥ j₀, ∀ (h : 3 ≤ J) (F : Family)
      (a : Sequence F (fun _ => 0) V) (c : ChartData F)
      (grid : Grid F J) (l : Log) (x : Path), separates l →
      (∀ y, (∀ i u, c.E y i u = 0) → ∃ t, F.liftCandidate t ∧ F.tends t y ∧
        ∀ k i, let r := a.panels t k
               |r.dK i / r.U - r.signed i| + |r.signed i| ≤ A * standardMesh J k) →
      let G := atOrigin (chosen h grid l x)
      G.Limits ∧ G.Admission ∧ G.Work ∧ G.Conclusion := by
  obtain ⟨j,hj,late⟩ := eventual_start A V v 3
  refine ⟨j,hj,?_⟩
  intro J ej h F a c grid l x full samples
  exact phi_execution _ a c l full v (automatic_share h grid l x) (late J ej) samples

end
end D0.PhiTest
