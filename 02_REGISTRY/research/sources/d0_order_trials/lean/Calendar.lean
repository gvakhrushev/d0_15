import RoundMean

/-!
For a whole finite window there are arbitrarily late cuts at
which the integer fee increases by the UPPER mechanical amounts.
A second shift then gives the LOWER mechanical amounts for the
requested order. The cuts are picked from counts, before the order.
-/
noncomputable section
namespace D0.Calendar
open D0.Far Filter

def high (v : ℝ) (n : ℕ) := ⌈v*n⌉₊
def low (v : ℝ) (n : ℕ) := ⌊v*n⌋₊

/-- A cut on any given tail, with no drop exceeding a chosen tolerance. -/
theorem near (a : ℕ → ℝ) {B ε : ℝ} {N : ℕ} (e : 0 < ε)
    (h : ∀ n ≥ N, B ≤ a n) :
    ∃ m ≥ N, ∀ j : ℕ, a m < a (m+j) + ε := by
  let s := a '' Set.Ici N
  have lower : BddBelow s := ⟨B,by rintro _ ⟨n,hn,rfl⟩; exact h n hn⟩
  have yes : s.Nonempty := ⟨_,N,Set.mem_Ici.mpr le_rfl,rfl⟩
  obtain ⟨_,⟨m,hm,rfl⟩,b⟩ := exists_lt_of_csInf_lt yes
    (show sInf s < sInf s + ε by linarith)
  refine ⟨m,hm,fun j => b.trans_le (add_le_add_left ?_ _)⟩
  exact csInf_le lower ⟨m+j,Nat.le_trans hm (Nat.le_add_right _ _),rfl⟩

theorem uniform (g : ℕ → ℝ) (p : ∀ n, 0 < n → 0 < g n) (T : ℕ) :
    ∃ ε : ℝ, 0 < ε ∧ ∀ n, 0 < n → n ≤ T → ε ≤ g n := by
  let s := Finset.Icc 1 (T+1)
  have ok : s.Nonempty := ⟨1,Finset.mem_Icc.mpr ⟨le_rfl,by omega⟩⟩
  obtain ⟨n,a,b⟩ := s.exists_min_image g ok
  exact ⟨g n,p n (Finset.mem_Icc.mp a).1,fun j hj lt =>
    b j (Finset.mem_Icc.mpr ⟨hj,by omega⟩)⟩

variable {v u : ℝ} {f : ℕ → ℕ}

theorem calendar (pos : 0 < v) (irr : Irrational v) (bill : Rounded v u f)
    (T N : ℕ) :
    ∃ h ≥ N, ∀ j ≤ T, f (h+j) = f h + high v j := by
  let c := fun j : ℕ => (high v j:ℝ) - v*j
  have a : ∀ j : ℕ, 0 < j → 0 < min (c j) (1-c j) := by
    intro j hj
    have inc : v*j < (high v j:ℝ) :=
      lt_of_le_of_ne (Nat.le_ceil _) ((irr.mul_natCast hj.ne').ne_nat _)
    have dec : (high v j:ℝ) < v*j + 1 := Nat.ceil_lt_add_one (by positivity)
    unfold c
    exact lt_min (by linarith) (by linarith)
  obtain ⟨ε,ep,all⟩ := uniform _ a T
  obtain ⟨n,H⟩ := eventually_atTop.1 (bill (ε/3) (by linarith))
  obtain ⟨m,hm,b⟩ := near (fun j => (f j:ℝ)-v*j) (B:=u-ε/3) (N:=max n N) ep
    (by intro j hj; linarith [(H j (by omega)).1])
  refine ⟨m,by omega,?_⟩
  intro j small
  by_cases tiny : j=0
  · subst j; simp [high]
  obtain ⟨cl,cu⟩ := le_min_iff.mp (all j (Nat.pos_of_ne_zero tiny) small)
  unfold c at cl cu
  have aa := (H m (by omega)).1
  have bb := (H (m+j) (by omega)).2
  have cc := b j
  push_cast at bb cc
  have left : f m + high v j < f (m+j) + 1 := by
    exact_mod_cast (show (f m:ℝ) + high v j < f (m+j) + 1 by linarith)
  have right : f (m+j) < f m + high v j + 1 := by
    exact_mod_cast (show (f (m+j):ℝ) < f m + (high v j:ℝ) + 1 by linarith)
  omega

theorem reset (pos : 0 < v) (T N : ℕ) :
    ∃ k ≥ N, ∀ j ≤ T, high v (k+j) = high v k + low v j := by
  have a : ∀ j : ℕ, 0 < j → 0 < (low v j:ℝ)+1-v*j :=
    fun j _ => sub_pos.mpr (Nat.lt_floor_add_one _)
  obtain ⟨ε,ep,all⟩ := uniform _ a T
  obtain ⟨k,hk,b⟩ := near (fun j => v*j-(high v j:ℝ)) (B:=-1) (N:=N) ep
    (by intro j _; linarith [show (high v j:ℝ) < v*j + 1 from
      Nat.ceil_lt_add_one (by positivity)])
  refine ⟨k,hk,?_⟩
  intro j small
  by_cases tiny : j=0
  · subst j; simp [low]
  have d := all j (Nat.pos_of_ne_zero tiny) small
  have e := b j
  have left : (high v k:ℝ) < v*k + 1 := Nat.ceil_lt_add_one (by positivity)
  have right : v*(k+j:ℕ) ≤ (high v (k+j):ℝ) := Nat.le_ceil _
  have floor : (low v j:ℝ) ≤ v*j := Nat.floor_le (by positivity)
  push_cast at e right
  have l : high v k + low v j < high v (k+j) + 1 := by
    exact_mod_cast (show (high v k:ℝ) + low v j < high v (k+j) + 1 by linarith)
  have r : high v (k+j) < high v k + low v j + 1 := by
    exact_mod_cast (show (high v (k+j):ℝ) < high v k + (low v j:ℝ) + 1 by linarith)
  omega

#print axioms near
#print axioms uniform
#print axioms calendar
#print axioms reset
end D0.Calendar
