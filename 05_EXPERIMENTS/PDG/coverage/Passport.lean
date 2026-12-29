import PDGCover

/- Exact-real semantics of the frozen search in MeV. Tie-breaking is
   arbitrary once the first entry of the key has been minimized. -/
open scoped goldenRatio
namespace D0Audit.PDG.Passport
noncomputable section

abbrev Index := (ℤ × ℤ) × ℕ

def multipliers : Finset ℕ := {1, 2, 3, 5, 8, 13, 21, 34, 55, 89, 144}

def allowed (p : Index) : Prop :=
  (-16 ≤ p.1.1 ∧ p.1.1 ≤ 16) ∧ (-16 ≤ p.1.2 ∧ p.1.2 ≤ 16) ∧ p.2 ∈ multipliers

def value (p : Index) : ℝ := val p.1.1 p.1.2 * (p.2 : ℝ)

def one (n k : ℤ) : Index := ((n,k),1)

theorem includes {n k : ℤ} (h : (n,k) ∈ box) : allowed (one n k) := by
  simp [box] at h
  simp [one, allowed, multipliers]
  omega

theorem positive {p : Index} (hp : allowed p) : 0 < value p := by
  have hk := hp.2.2
  have mult : 0 < p.2 := by
    simp only [multipliers, Finset.mem_insert, Finset.mem_singleton] at hk
    omega
  exact mul_pos (mul_pos (zpow_pos (by norm_num : (0:ℝ) < 2) _)
    (zpow_pos Real.goldenRatio_pos _)) (by exact_mod_cast mult)

theorem full_cover {m : ℝ} (hm : 1/2 ≤ m) (ht : m ≤ 200000) :
    ∃ p, allowed p ∧ value p < c*m ∧ m < c*value p := by
  obtain ⟨n, k, h, hi, lo⟩ := cover hm ht
  exact ⟨one n k, includes (n := n) (k := k) h, by simpa [value, one] using hi, by simpa [value, one] using lo⟩

def decimal (x : ℝ) := Real.log x / Real.log 10

/-- First entry of fit_lattice's lexicographic comparison key. -/
def loss (m : ℝ) (p : Index) : ℝ :=
  |decimal m - ((p.1.1 : ℝ) * decimal 2 + (p.1.2 : ℝ) * decimal φ + decimal (p.2 : ℝ))|

theorem as_log (m : ℝ) {p : Index} (hp : allowed p) :
    loss m p = |Real.log (value p) - Real.log m| / Real.log 10 := by
  have hv := positive (p := p) hp
  have h₁ : 0 < val p.1.1 p.1.2 :=
    mul_pos (zpow_pos (by norm_num : (0:ℝ) < 2) _) (zpow_pos Real.goldenRatio_pos _)
  have h₂ : (p.2 : ℝ) ≠ 0 := fun h => hv.ne' (by rw [value, h, mul_zero])
  have ht : 0 < Real.log 10 := Real.log_pos (by norm_num)
  rw [value, Real.log_mul h₁.ne' h₂, val, Real.log_mul
        (zpow_pos (by norm_num : (0:ℝ) < 2) _).ne'
        (zpow_pos Real.goldenRatio_pos _).ne', Real.log_zpow, Real.log_zpow]
  unfold loss decimal
  conv_rhs =>
    rw [← abs_of_pos ht, ← abs_div]
  rw [abs_sub_comm]
  congr 1
  ring

def Best (m : ℝ) (p : Index) : Prop := allowed p ∧ ∀ q, allowed q → loss m p ≤ loss m q

private theorem argmin (m : ℝ) (s : Finset ℤ) (t : Finset ℕ)
    (hs : ∀ x, x ∈ s ↔ -16 ≤ x ∧ x ≤ 16)
    (ht : ∀ k, k ∈ t ↔ k ∈ multipliers) : ∃ p, Best m p := by
  let search := (s ×ˢ s) ×ˢ t
  have exact_search (p : Index) : p ∈ search ↔ allowed p := by
    simp [search, allowed, hs, ht, and_assoc]
  have h : ((0,3) : ℤ × ℤ) ∈ box := by norm_num [box]
  have mem := (exact_search (one 0 3)).mpr (includes h)
  obtain ⟨p, hp, best⟩ := search.exists_min_image (loss m) ⟨_, mem⟩
  exact ⟨p, (exact_search p).mp hp, fun q hq => best q ((exact_search q).mpr hq)⟩

theorem exists_best (m : ℝ) : ∃ p, Best m p :=
  argmin m (Finset.Icc (-16) 16) multipliers (fun _ => Finset.mem_Icc) (fun _ => Iff.rfl)

/-- Holds before reading the external table and for any resolution of ties. -/
theorem any_best {m : ℝ} {p : Index} (hm : 1/2 ≤ m) (ht : m ≤ 200000)
    (h : Best m p) : |value p - m| / m < 3/100 := by
  apply nearest hm ht (positive (p := p) h.1)
  intro n k hk
  have step := h.2 (one n k) (includes (n := n) (k := k) hk)
  rw [as_log m (p := p) h.1, as_log m (p := one n k) (includes (n := n) (k := k) hk),
      div_le_div_iff_of_pos_right (Real.log_pos (show (1:ℝ) < 10 by norm_num))] at step
  simpa only [value, one, Nat.cast_one, mul_one] using step

theorem median_pair {a b : ℝ} {p q : Index}
    (ha : 1/2 ≤ a) (ha' : a ≤ 200000) (hb : 1/2 ≤ b) (hb' : b ≤ 200000)
    (hp : Best a p) (hq : Best b q) :
    (|value p - a| / a + |value q - b| / b)/2 < 5/100 := by
  linarith [any_best ha ha' hp, any_best hb hb' hq]

#print axioms full_cover
#print axioms as_log
#print axioms exists_best
#print axioms any_best
#print axioms median_pair
end
end D0Audit.PDG.Passport
