import Mathlib.Data.Real.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

/-! Interval certificate for the delayed binary pointer. Real constants in decision units. -/
namespace D0LatePointer
variable {p d : ℝ}

def step (p d : ℝ) := 4*p-2-(6*p-3)*d

theorem pin (hp : 0 < p) (eq : p+p^2=1) :
    61803/100000 < p ∧ p < 6181/10000 := by
  constructor <;> nlinarith

theorem suffix_start (hp : 0 < p) (eq : p+p^2=1) :
    137/1000 ≤ step p (step p 0) ∧ step p (step p 0) ≤ 376/1000 := by
  obtain ⟨a,b⟩ := pin hp eq
  unfold step
  constructor <;> nlinarith

theorem suffix_step (hp : 0 < p) (eq : p+p^2=1)
    (lo : 137/1000 ≤ d) (hi : d ≤ 376/1000) :
    137/1000 ≤ step p d ∧ step p d ≤ 376/1000 := by
  obtain ⟨a,b⟩ := pin hp eq
  unfold step
  constructor <;> nlinarith [mul_nonneg (show 0 ≤ 6*p-3 by linarith) (sub_nonneg.mpr lo),
    mul_nonneg (show 0 ≤ 6*p-3 by linarith) (sub_nonneg.mpr hi)]

def sl (p d : ℝ) := 2+(2-3*p)*d
def sh (p d : ℝ) := 8*p-3+(4-5*p)*d
def ll (p d : ℝ) := 4-4*p+(3*p-1)*d
def lh (p d : ℝ) := 2+(1-p)*d

theorem birth (hp : 0 < p) (eq : p+p^2=1)
    (lo : 137/1000 ≤ d) (hi : d ≤ 376/1000) :
    sl p d ≤ sh p d ∧ ll p d ≤ lh p d ∧
    0 ≤ sl p d - ll p d ∧ sl p d - ll p d ≤ 4*p-2 ∧
    0 ≤ sh p d - lh p d ∧ sh p d - lh p d ≤ 4*p-2 ∧
    (sh p d + lh p d - sl p d - ll p d)/2 ≤ 264/1000 ∧
    174/1000 ≤ (sh p d + sl p d - lh p d - ll p d)/2 ∧
    (sh p d + sl p d - lh p d - ll p d)/2 ≤ 350/1000 := by
  obtain ⟨a,b⟩ := pin hp eq
  have x := mul_nonneg (sub_nonneg.mpr a.le) (sub_nonneg.mpr lo)
  have y := mul_nonneg (sub_nonneg.mpr b.le) (sub_nonneg.mpr lo)
  have z := mul_nonneg (sub_nonneg.mpr a.le) (sub_nonneg.mpr hi)
  have w := mul_nonneg (sub_nonneg.mpr b.le) (sub_nonneg.mpr hi)
  unfold sl sh ll lh
  repeat' constructor
  all_goals linarith

theorem mean_step (hp : 0 < p) (eq : p+p^2=1)
    (lo : 174/1000 ≤ d) (hi : d ≤ 350/1000) :
    174/1000 ≤ step p d ∧ step p d ≤ 350/1000 := by
  obtain ⟨a,b⟩ := pin hp eq
  unfold step
  constructor <;> nlinarith [mul_nonneg (show 0 ≤ 6*p-3 by linarith) (sub_nonneg.mpr lo),
    mul_nonneg (show 0 ≤ 6*p-3 by linarith) (sub_nonneg.mpr hi)]

theorem spread {s S l L u v : ℝ} (hp : 0 < p) (eq : p+p^2=1)
    (width : (S+L-s-l)/2 ≤ 264/1000)
    (lo : 174/1000 ≤ (S+s-L-l)/2) (hi : (S+s-L-l)/2 ≤ 350/1000)
    (su : s ≤ u) (us : u ≤ S) (lv : l ≤ v) (vl : v ≤ L) :
    -(614/1000) ≤ u-v ∧ u-v ≤ 614/1000 ∧ 614/1000 < p := by
  obtain ⟨a,b⟩ := pin hp eq
  constructor
  · linarith
  constructor <;> linarith

def goldS (p t : ℝ) := 3*p + min ((5*p-3)*t) ((3*p-1)*t)
def goldL (p t : ℝ) := min (2-p+(3*p-1)*t) (1+p+(1-p)*t)

theorem endpoints (hp : 0 < p) (eq : p+p^2=1)
    (lo : 137/1000 ≤ d) (hi : d ≤ 376/1000) :
    d+1+goldS p (-1-d) = sl p d ∧
    d+goldS p (1-d) = sh p d ∧
    1+goldL p (d-1) = ll p d ∧
    goldL p (d+1) = lh p d := by
  obtain ⟨a,b⟩ := pin hp eq
  have x := mul_nonneg (sub_nonneg.mpr a.le) (sub_nonneg.mpr lo)
  have y := mul_nonneg (sub_nonneg.mpr b.le) (sub_nonneg.mpr lo)
  have z := mul_nonneg (sub_nonneg.mpr a.le) (sub_nonneg.mpr hi)
  have w := mul_nonneg (sub_nonneg.mpr b.le) (sub_nonneg.mpr hi)
  unfold goldS goldL sl sh ll lh
  repeat' constructor
  · rw [min_eq_right (by linarith)]; ring
  · rw [min_eq_left (by linarith)]; ring
  · rw [min_eq_left (by linarith)]; ring
  · rw [min_eq_right (by linarith)]; ring

theorem regret (hp : 0 < p) (eq : p+p^2=1)
    {t R : ℝ} (lo : -(614/1000) ≤ t) (hi : t ≤ 614/1000)
    (r0 : 0 ≤ R) (r1 : R ≤ 1) :
    goldS p t + 1/2000 ≤ 3*p+p^5 + R*t ∧
    (p ≤ R → goldL p t + 1/2000 ≤ 2-p+p^4 + R*t) ∧
    goldL p t + 1/2000 ≤ 3*p + R*t := by
  obtain ⟨a,b⟩ := pin hp eq
  have c : p^4 = 2-3*p := by
    have h : p^3 = 2*p-1 := by nlinarith [congrArg (fun w : ℝ => w*p) eq]
    nlinarith [congrArg (fun w : ℝ => w*p) h]
  have f : p^5 = 5*p-3 := by nlinarith [congrArg (fun w : ℝ => w*p) c]
  unfold goldS goldL
  have x := mul_nonneg (sub_nonneg.mpr a.le) (sub_nonneg.mpr lo)
  have y := mul_nonneg (sub_nonneg.mpr b.le) (sub_nonneg.mpr lo)
  have z := mul_nonneg (sub_nonneg.mpr a.le) (sub_nonneg.mpr hi)
  have w := mul_nonneg (sub_nonneg.mpr b.le) (sub_nonneg.mpr hi)
  by_cases u : 0 ≤ t
  · have rt := mul_nonneg r0 u
    refine ⟨?_,?_,?_⟩
    · linarith [min_le_left ((5*p-3)*t) ((3*p-1)*t)]
    · intro pr
      have h := mul_le_mul_of_nonneg_right pr u
      by_cases v : t ≤ 1/2
      · linarith [min_le_left (2-p+(3*p-1)*t) (1+p+(1-p)*t),
          mul_nonneg (show 0 ≤ 2*p-1 by linarith) (sub_nonneg.mpr v)]
      · linarith [min_le_right (2-p+(3*p-1)*t) (1+p+(1-p)*t),
          mul_nonneg (show 0 ≤ 2*p-1 by linarith) (sub_nonneg.mpr (not_le.mp v).le)]
    · linarith [min_le_right (2-p+(3*p-1)*t) (1+p+(1-p)*t)]
  · have rt := mul_nonneg (sub_nonneg.mpr r1) (neg_nonneg.mpr (not_le.mp u).le)
    have h := min_le_right ((5*p-3)*t) ((3*p-1)*t)
    have m := min_le_left (2-p+(3*p-1)*t) (1+p+(1-p)*t)
    exact ⟨by linarith, fun _ => by linarith, by linarith⟩

end D0LatePointer
