import BatchExample
import NetLaw

/-!
Select a single reader depth from posted integer charges alone.
An arbitrary finite extra charge for the chosen dictionary can be
billed again at each physical deadline. No search in the sample.
-/
noncomputable section
namespace D0.Origin.Calendar
open D0.ScenePrice D0.Stationary D0.Far D0.Bias D0.Origin.Competition
open D0.Foundation.VerifiabilityNecessity D0.Foundation.EndogenousActionQuantum
open MeasureTheory Filter

def width (d : ℕ) := d * steps d

def fitsAt (N w d : ℕ) := (3+w)*width d < N

def level (N w : ℕ) (F : ℕ → ℕ) :=
  Nat.findGreatest (fun d => (3+(w+F d))*width d < N) N

def scales (C : ℕ → Prop) (W : ℕ → ℕ) :=
  ∀ m : ℕ, ∃ N, 2 ≤ N ∧ C N ∧ m*(1+W N) < N

variable {C : ℕ → Prop} {W : ℕ → ℕ} {K N w d : ℕ} {F : ℕ → ℕ}

theorem width_pos (hd : 0 < d) : 0 < width d := hd.trans_le (blocks hd hd)

theorem chosen (N w : ℕ) (F : ℕ → ℕ) (pos : 0 < level N w F) :
    fitsAt N (w+F (level N w F)) (level N w F) := by
  have big : 0 < N := pos.trans_le (Nat.findGreatest_le _)
  unfold level fitsAt
  exact Nat.findGreatest_spec (P:=fun d => (3+(w+F d))*width d < N)
    (Nat.zero_le N) (by simpa [width] using big)

theorem afford (yes : fitsAt N w d) (hd : 0 < d) :
    width d ≤ N ∧ w ≤ N ∧ 2 ≤ N := by
  have pos := width_pos hd
  unfold fitsAt at yes
  have large := Nat.le_mul_of_pos_right (3+w) pos
  have small := Nat.le_mul_of_pos_left (width d) (show 0 < 3+w by omega)
  omega

theorem expands (small : scales C W) (F : ℕ → ℕ) (m : ℕ) :
    ∃ N, 2 ≤ N ∧ C N ∧ m < level N (W N) F := by
  let d := m+1
  obtain ⟨N,pos,ok,room⟩ := small ((3+F d)*width d)
  have cap : (3+(W N+F d))*width d < N := by
    refine lt_of_le_of_lt ?_ room
    calc
      _ ≤ ((3+F d)*(1+W N))*width d := Nat.mul_le_mul_right _ (by nlinarith)
      _ = _ := by ring
  have le : d ≤ N := (blocks (d:=d) (L:=d) (by omega) (by omega)).trans
    (afford (w:=W N+F d) (d:=d) cap (by omega)).1
  exact ⟨N,pos,ok,Nat.le_findGreatest le cap⟩

/-- Zero-based physical deadline of the ith zero-based inner answer. -/
def frame (N K i : ℕ) := (K*(i+1)-1)/N

theorem dates (m : ℕ) (start : 0 < K) (enough : K ≤ N) :
    let j := frame N K m+1
    K*(m+1) ≤ N*j ∧ N*j ≤ K*(m+1)+N ∧ j ≤ m+1 := by
  intro j
  have lo : 0 < K*(m+1) := by positivity
  have pos : 0 < N := start.trans_le enough
  have large : K*(m+1)-1 < N*j := Nat.lt_mul_div_succ _ pos
  have small : N*(j-1) ≤ K*(m+1)-1 := by
    simpa [j,frame] using Nat.mul_div_le (K*(m+1)-1) N
  have bound : K*(m+1)-1 < (m+1)*N := by
    rw [mul_comm (m+1) N]
    have := Nat.mul_le_mul_right (m+1) enough
    omega
  have next : j ≤ m+1 := Nat.succ_le_of_lt ((Nat.div_lt_iff_lt_mul pos).mpr bound)
  have e : N*j = N*(j-1)+N := by simp [j,Nat.mul_succ]
  omega

/-- The first old response due at each new physical deadline carries the tag. -/
def keep (N K : ℕ) : ℕ → Bool
  | 0 => true
  | i+1 => decide (frame N K i < frame N K (i+1))

theorem signs (start : 0 < K) (fit : K ≤ N) (i : ℕ) :
    Batch.saved (keep N K) (i+1) + 2*(frame N K i+1) = 2*(i+1) := by
  induction i with
  | zero =>
    have b := (dates 0 start fit).2.2
    have e : Batch.saved (keep N K) 1 = 0 := by simp [Batch.saved,Batch.missing,keep]
    rw [e]; omega
  | succ i ih =>
    have up : frame N K i ≤ frame N K (i+1) :=
      Nat.div_le_div_right (Nat.sub_le_sub_right (Nat.mul_le_mul_left K (by omega)) _)
    have down : frame N K (i+1) ≤ frame N K i + 1 := by
      apply Nat.le_of_lt_succ
      rw [frame, Nat.div_lt_iff_lt_mul (start.trans_le fit)]
      have prev := (dates i start fit).1
      rw [show K*(i+1+1) = K*(i+1)+K by ring,
        show (frame N K i+1+1)*N = N*(frame N K i+1)+N by ring]
      omega
    have e : Batch.saved (keep N K) (i+1+1) = Batch.saved (keep N K) (i+1) +
        Batch.missing (keep N K (i+1)) := Finset.sum_range_succ _ _
    rw [e]
    by_cases hit : frame N K i < frame N K (i+1)
    · simp [Batch.missing,keep,hit]; omega
    · simp [Batch.missing,keep,hit]; omega

theorem cash (yes : (3+w)*K < N) (start : 0 < K) (i : ℕ) :
    let j := frame N K i+1
    w*j + (i+1) + 2 ≤ (N*j - K*(i+1)) + Batch.saved (keep N K) (i+1) := by
  intro j
  have le := le_trans (Nat.le_mul_of_pos_left K (show 0 < 3+w by omega)) yes.le
  have room : K*(i+1) ≤ N*j := (dates i start le).1
  let gap := N*j - K*(i+1)
  have step : (3+w)*j < (i+1)+gap := by
    apply lt_of_mul_lt_mul_left _ (Nat.zero_le K)
    rw [show K*((3+w)*j)=(3+w)*K*j by ring,mul_add K (i+1) gap]
    have lift : gap ≤ K*gap := Nat.le_mul_of_pos_left gap start
    have le' : (3+w)*K*j < N*j := Nat.mul_lt_mul_of_pos_right yes (Nat.succ_pos _)
    unfold gap at *
    omega
  have tags : Batch.saved (keep N K) (i+1) + 2*j = 2*(i+1) := signs start le i
  have first : 1 ≤ j := Nat.succ_pos _
  rw [add_mul] at step
  unfold gap at step
  omega

#print axioms D0.Origin.Calendar.width_pos
#print axioms D0.Origin.Calendar.chosen
#print axioms D0.Origin.Calendar.afford
#print axioms D0.Origin.Calendar.expands
#print axioms D0.Origin.Calendar.dates
#print axioms D0.Origin.Calendar.signs
#print axioms D0.Origin.Calendar.cash
end D0.Origin.Calendar
