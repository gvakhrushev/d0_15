import Five
import Kept

/-! Supply the bound of Recheck.Run from a monitored return on the
same four trailing letters. The earlier block is allowed its entire
response. The other exits can retain anything. -/
namespace D0.Independent.Recheck.Birth
open D0.GRFinish
noncomputable section

def rows (p : ℝ) (a m s : Bool) (w i : List Bool) :=
  if i.length < 5+w.length then column p 4 i (suffix m s ++ a::w) else 0

theorem independent {p : ℝ} (hp : 0 ≤ p) (a m s u t : Bool) (w : List Bool) :
    rows p a m s w = rows p a u t w := by
  funext i
  unfold rows
  split
  next h =>
    rw [firstPart hp _ _ _ _ (by simp [suffix]; omega),
        firstPart hp _ _ _ _ (by simp [suffix]; omega)]
  rfl

theorem old {p : ℝ} (hp : 0 ≤ p) (m s u t : Bool) (w : List Bool) :
    amplitude p (suffix m s ++ w) = amplitude p (suffix u t ++ w) := by
  rw [append,append,mass hp,mass hp]

variable {q : Reading} {ord : Order q} {M : Type} {p : ℝ}

/-- Each pair of trials starts with the same prefix. Include the
turnaround B and all returned rows. The earlier block is a fixed
column on the given prefix, multiplied by the fresh-word amplitude.
Processing either block with a different operation on unrecorded
information would not have this form. -/
structure Recovery (ord : Order q) (p : ℝ) (M : Type) where
  input : M → Fin q.size → Bool × List Bool
  give : M → Fin q.size → Bool → Bool → Output M
  receive : M → Fin q.size → Bool → ℝ → (List Bool → ℝ) → ℝ × M
  incident : ∀ h i s m,
    let u := give h i s m
    let (a,w) := input h i
    (u.prob,u.late) = receive h i (ord.send i s m)
      (amplitude p (suffix m s ++ a::w)) (rows p a m s w)
  retains : ∀ h i s m,
    let (a,w) := input h i
    (rows p a m s w (List.replicate 4 true ++ w))^2 ≤ (give h i s m).prob

def channel (c : Recovery ord p M) (hp : 0 ≤ p) (hi : p ≤ 1) :
    Channel ord (p^17) M where
  give := c.give
  same h i s eq := by
    obtain ⟨a,w,e⟩ : ∃ a w, c.input h i = (a,w) := by
      exact ⟨_,_,rfl⟩
    have x := c.incident h i s false
    have y := c.incident h i (!s) true
    have r := c.retains h i s false
    simp only [e] at x y r
    rw [old hp false s true (!s),independent hp a false s true (!s),eq,← y] at x
    rw [rows,if_pos (by simp; omega)] at r
    exact ⟨(power hp hi false s a w).trans r,congr_arg Prod.fst x,congr_arg Prod.snd x⟩

variable {x : ℕ → ℝ} {a : ∀ n, Pool (x n)} {prog : ∀ n, Order (a n).q}

def run (c : ∀ n, Recovery (prog n) p M) (hp : 0 < p) (hi : p ≤ 1) :
    Run prog (p^17) M :=
  ⟨pow_le_one₀ hp.le hi, by positivity,fun n => channel (c n) hp.le hi⟩

theorem force (c : ∀ n, Recovery (prog n) p M) (hp : 0 < p) (hi : p ≤ 1)
    (seen : (run c hp hi).audible) :
    Relay.possible a :=
  (Relay.criterion a).mpr ((run c hp hi).necessary seen)

end
end D0.Independent.Recheck.Birth
