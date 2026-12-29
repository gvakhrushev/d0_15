import D0.Foundation.ProspectiveExecution
import Readiness
import Continuation
import SensorBridge

/-!
A finite control problem for the same delayed comparison, not a universal
selector. ALL open-loop schedules are admitted, including irrecoverable
idles and unnecessarily expensive scans. The success predicate tests the
physical noise margin, not a price or an assumed preferred schedule.
See READINESS_RU.md, §5м for the worst-case interpretation and its limits.
-/

noncomputable section
namespace D0.ProspectiveReadiness

open D0.PrecisionReadiness D0.Foundation.EndogenousActionQuantum
open D0.Continuation (seats can_add_bit reserve)

structure Meter where
  p : ℝ
  ξ : ℝ
  δ : ℝ
  g : ℝ
  k : ℕ
  hp : 0 < p
  lt : p < 1
  hx : 0 ≤ ξ
  hd : 0 ≤ δ
  edge : p*g ≤ 2*δ*p^k

inductive Stage
  | pending (left skipped : ℕ)
  | presented (skipped gains : ℕ)

inductive Act
  | hold
  | idle
  | issue (gains : ℕ)

open Stage Act
variable (m : Meter)

def works (d a : ℕ) := Enough m.p m.ξ m.δ m.g m.k d a
def live (d : ℕ) := 2 * radius m.p m.ξ d < m.p^d*m.g

theorem readable (d : ℕ) : (∃ a, works m d a) ↔ live m d :=
  eventually_readable m.p m.ξ m.δ m.g m.hp m.lt m.hd m.k d

open scoped Classical in
def levels (d : ℕ) : ℕ :=
  if h : ∃ a, works m d a then Nat.find h else 0

theorem precise (d : ℕ) (h : live m d) :
    works m d (levels m d) ∧ ∀ a, works m d a → levels m d ≤ a := by
  classical
  have ex := (readable m d).mpr h
  rw [levels, dif_pos ex]
  exact ⟨Nat.find_spec ex, fun _ ha => Nat.find_min' ex ha⟩

def next : Stage → Act → Stage
  | pending t d, hold => pending (t-1) d
  | pending t d, idle => pending (t-1) (d+1)
  | pending _ d, issue a => presented d a
  | presented d a, _ => presented d a

def admit : Stage → Act → Prop
  | pending t _, hold | pending t _, idle => 0 < t
  | pending t _, issue _ => t = 0
  | presented _ _, _ => False

def delivered : Stage → Prop
  | presented d a => works m d a
  | pending _ _ => False

def ready : Stage → Prop
  | pending t d => t = 0 ∧ live m d
  | presented _ _ => False

/-- Constant on all terminal states. Its value on an unrecoverable
pending state is immaterial for the price of any successful schedule. -/
def bill : Stage → ℕ
  | pending t d => t + (m.k+2) + levels m d
  | presented _ _ => 0

def fee (rate : ℕ) : Act → ℕ
  | hold => 1
  | idle => rate
  | issue a => m.k+2+a

def gross (rate : ℕ) : List Act → ℕ
  | [] => 0
  | a :: as => fee m rate a + gross rate as

abbrev model (rate : ℕ) : ProspectiveDynamics where
  State := Stage
  Action := Act
  step := next
  allowed := admit
  price s a := (fee m rate a : ℝ) + bill m (next s a) - bill m s

variable (rate : ℕ)

theorem total (s : Stage) (w : List Act) :
    (model m rate).totalPrice s w = (gross m rate w : ℝ) + bill m ((model m rate).run s w) - bill m s := by
  induction w generalizing s with
  | nil => simp [ProspectiveDynamics.totalPrice, ProspectiveDynamics.run, gross]
  | cons a w ih =>
    rw [ProspectiveDynamics.totalPrice, ProspectiveDynamics.run, ih, gross, Nat.cast_add]
    rw [show (model m rate).price s a = (fee m rate a : ℝ) +
      bill m ((model m rate).step s a) - bill m s from rfl]
    ring

theorem shape (t d : ℕ) (w : List Act) (he : (model m rate).executable (pending t d) w)
    (hg : delivered m ((model m rate).run (pending t d) w)) :
    ∃ i b, i ≤ t ∧ works m (d+i) b ∧
      gross m rate w = t-i + rate*i + (m.k+2) + b := by
  induction w generalizing t d with
  | nil => exact False.elim hg
  | cons a w ih =>
    rw [ProspectiveDynamics.executable] at he
    rw [ProspectiveDynamics.run] at hg
    cases a with
    | hold =>
      have h : 0 < t := he.1
      obtain ⟨i,b,hi,ok,cost⟩ := ih (t-1) d he.2 hg
      refine ⟨i,b,by omega,ok,?_⟩
      rw [gross, fee, cost]
      omega
    | idle =>
      have h : 0 < t := he.1
      obtain ⟨i,b,hi,ok,cost⟩ := ih (t-1) (d+1) he.2 hg
      refine ⟨i+1,b,by omega,?_,?_⟩
      · rwa [show d+(i+1)=d+1+i by omega]
      · rw [gross, fee, cost, Nat.mul_succ]
        omega
    | issue a =>
      have h : t = 0 := he.1
      cases w with
      | nil =>
        refine ⟨0,a,by omega,hg,?_⟩
        simp [gross, fee, h]
      | cons b w =>
        have later := he.2
        rw [ProspectiveDynamics.executable] at later
        exact False.elim later.1

theorem floor (t d : ℕ) (h : live m d) (w : List Act)
    (he : (model m rate).executable (pending t d) w) (hg : delivered m ((model m rate).run (pending t d) w)) :
    bill m (pending t d) ≤ gross m rate w := by
  obtain ⟨i,b,hi,ok,cost⟩ := shape m rate t d w he hg
  have low := holding_bill m.p m.ξ m.δ m.g m.hp m.lt m.hx m.hd m.k d
    (levels m d) m.edge (precise m d h).2 t i b hi ok
  rw [bill, cost]
  omega

theorem terminal (s : Stage) (hg : delivered m s) : bill m s = 0 := by
  cases s with
  | presented => rfl
  | pending => exact False.elim hg

def plan (t d : ℕ) := List.replicate t hold ++ [issue (levels m d)]

theorem reaches (t d : ℕ) (h : live m d) :
    (model m rate).executable (pending t d) (plan m t d) ∧
    delivered m ((model m rate).run (pending t d) (plan m t d)) ∧
    gross m rate (plan m t d) = bill m (pending t d) := by
  induction t with
  | zero =>
    exact ⟨⟨rfl, trivial⟩, (precise m d h).1, by simp [plan, gross, bill, fee]⟩
  | succ t ih =>
    rw [show plan m (t+1) d = hold :: plan m t d by simp [plan, List.replicate_succ]]
    refine ⟨⟨Nat.succ_pos _, ih.1⟩, ih.2.1, ?_⟩
    rw [gross, fee, ih.2.2, bill, bill]
    omega

/-- One schedule actually attaining the lower bound makes this field a
theorem of the meter problem. No optimality field is taken as input. -/
def exactExecution (t d : ℕ) (h : live m d) (w : List Act)
    (he : (model m rate).executable (pending t d) w)
    (hg : delivered m ((model m rate).run (pending t d) w))
    (hit : gross m rate w = bill m (pending t d)) : ProspectiveExecution (model m rate) where
  initial := pending t d
  goal := delivered m
  chosen := w
  chosen_executable := he
  chosen_goal := hg
  optimal z ok goal := by
    change List Act at z
    rw [total, total, terminal m _ hg, terminal m _ goal, hit]
    have low := Nat.cast_le (α := ℝ) |>.mpr (floor m rate t d h z ok goal)
    linarith

def control (t d : ℕ) (h : live m d) : ProspectiveExecution (model m rate) :=
  exactExecution m rate t d h (plan m t d) (reaches m rate t d h).1
    (reaches m rate t d h).2.1 (reaches m rate t d h).2.2

/-- An arbitrary successful schedule and one failed delayed control.
The limit is not assumed to equal the minimum bill. -/
def observed (t d : ℕ) (h : live m d) (w : List Act)
    (he : (model m rate).executable (pending t d) w)
    (hg : delivered m ((model m rate).run (pending t d) w))
    (K : ℤ) (verdict : 2 ≤ seats K (gross m rate w))
    (late : ¬ 2 ≤ seats K ((gross m rate (plan m t d) : ℤ)+1)) :
    ProspectiveExecution (model m rate) :=
  exactExecution m rate t d h w he hg (by
    rw [can_add_bit] at verdict late
    rw [(reaches m rate t d h).2.2] at late
    have low := floor m rate t d h w he hg
    have eq := reserve K (bill m (pending t d)) (gross m rate w) 2
      (by exact_mod_cast low) verdict (by omega)
    omega)


/-- Once a single unprotected tick can merge the two states, no
positive number of idles leaves a readable state. -/
theorem no_idle (hard : m.p*m.g ≤ 2*m.ξ) (d : ℕ) (h : live m d) : d = 0 := by
  have all : ∀ j : ℕ, m.p^(j+1)*m.g ≤ 2*radius m.p m.ξ (j+1) := by
    intro j
    induction j with
    | zero => simpa [radius] using hard
    | succ j ih =>
      rw [radius, pow_succ m.p (j+1)]
      linarith only [mul_le_mul_of_nonneg_left ih m.hp.le, m.hx]
  cases d with
  | zero => rfl
  | succ d => exact False.elim (not_lt.mpr (all d) h)

/-- No timing or cost comparison about a later read is assumed. -/
theorem only_holds (hard : m.p*m.g ≤ 2*m.ξ) (t d : ℕ) (w : List Act)
    (he : (model m rate).executable (pending t d) w) (hg : ready m ((model m rate).run (pending t d) w)) :
    d = 0 ∧ w = List.replicate t hold := by
  induction w generalizing t d with
  | nil =>
    change t = 0 ∧ live m d at hg
    exact ⟨no_idle m hard d hg.2, by simp [hg.1]⟩
  | cons a w ih =>
    rw [ProspectiveDynamics.executable] at he
    rw [ProspectiveDynamics.run] at hg
    cases a with
    | hold =>
      have h : 0 < t := he.1
      obtain ⟨eq, path⟩ := ih (t-1) d he.2 hg
      refine ⟨eq, ?_⟩
      cases t with
      | zero => omega
      | succ t => simp [path, List.replicate_succ]
    | idle =>
      have bad := (ih (t-1) (d+1) he.2 hg).1
      omega
    | issue a =>
      cases w with
      | nil => exact False.elim hg
      | cons b w =>
        have later := he.2
        rw [ProspectiveDynamics.executable] at later
        exact False.elim later.1

theorem can_wait (t : ℕ) (h : live m 0) :
    (model m rate).executable (pending t 0) (List.replicate t hold) ∧
    ready m ((model m rate).run (pending t 0) (List.replicate t hold)) := by
  induction t with
  | zero => exact ⟨trivial, rfl, h⟩
  | succ t ih =>
    rw [List.replicate_succ]
    exact ⟨⟨Nat.succ_pos _, ih.1⟩, ih.2⟩

/-- Every successful observed readiness prefix is optimal here.
This makes no selection claim about what the apparatus does after release. -/
def forcedPrefix (hard : m.p*m.g ≤ 2*m.ξ) (t : ℕ) (w : List Act)
    (he : (model m rate).executable (pending t 0) w) (hg : ready m ((model m rate).run (pending t 0) w)) :
    ProspectiveExecution (model m rate) where
  initial := pending t 0
  goal := ready m
  chosen := w
  chosen_executable := he
  chosen_goal := hg
  optimal z ok goal := by
    have eq := (only_holds m rate hard t 0 w he hg).2.trans
      (only_holds m rate hard t 0 z ok goal).2.symm
    rw [eq]

theorem one_hold (t d : ℕ) : (model m rate).price (pending (t+1) d) hold = 0 := by
  simp only [next, bill, fee, Nat.add_sub_cancel, Nat.cast_add, Nat.cast_one]
  ring

section Archive

open D0.Condensed D0.Condensed.Records D0.SensorBridge
open D0.Condensed.SectionOperator hiding cut

/-- No fabricated meter parameters: use the very same two ports of the
linear section operator and the original noise convention divided by 8. -/
def linear {F : Family 1} (hf : D0.SensorBridge.Probe F)
    (ξ : ℝ) (hx : 0 ≤ ξ) (k : ℕ) (hk : 6 ≤ k) : Meter where
  p := r
  ξ := ξ
  δ := 1/6
  g := gap F k / 8
  k := k
  hp := r_pos
  lt := r_lt
  hx := hx
  hd := by norm_num
  edge := by
    have low : 0 ≤ reading F (cold k) (k%2) := by
      apply hasSum_le _ (hasSum_zero (α := ℝ) (β := ℕ)) (measured hf _ _)
      intro n
      rw [value_at]
      have pn := mul_nonneg (amp_pos n).le (pow_nonneg r_pos.le n)
      split
      · split
        · exact pn
        · exact le_rfl
      · exact le_rfl
    have h1 := amp_anti hk
    have bound : amp k ≤ 8/7 := h1.trans (by norm_num [amp])
    have ra := mul_le_of_le_one_left (amp_pos k).le r_lt.le
    have lead := mul_le_mul_of_nonneg_right (ra.trans bound) (pow_nonneg r_pos.le k)
    unfold gap
    rw [hot_exact hf]
    linarith only [lead, mul_nonneg r_pos.le low, pow_nonneg r_pos.le k]

variable {F : Family 1} (hf : D0.SensorBridge.Probe F)
    (ξ : ℝ) (hx : 0 ≤ ξ) (k : ℕ) (hk : 6 ≤ k)

theorem linear_open (d a : ℕ) (y : List Bool) :
    works (linear hf ξ hx k hk) d a ↔
      OldAnswers F y (k+1) (8*(radius r ξ d + 1/6*r^(k+a))/r^d) := by
  have rd := pow_pos r_pos d
  have pos : ∀ n, 0 ≤ radius r ξ n := by
    intro n
    induction n with
    | zero => exact le_rfl
    | succ n ih => rw [radius]; exact add_nonneg (mul_nonneg r_pos.le ih) hx
  have he : 0 ≤ 8*(radius r ξ d + 1/6*r^(k+a))/r^d := by
    have := pos d
    have := r_pos
    positivity
  rw [old_iff, last_position hf _ he, ← mul_div_assoc, div_lt_iff₀ rd]
  change 2 * (radius r ξ d + 1/6*r^(k+a)) < r^d*(gap F k / 8) ↔ _
  constructor <;> intro h <;> linarith only [h]

theorem linear_ready (d : ℕ) (y : List Bool) :
    live (linear hf ξ hx k hk) d ↔
      ∃ a : ℕ, OldAnswers F y (k+1) (8*(radius r ξ d + 1/6*r^(k+a))/r^d) := by
  rw [← readable]
  exact exists_congr fun a => linear_open hf ξ hx k hk d a y

end Archive

#print axioms linear_ready
#print axioms control
#print axioms observed
#print axioms can_wait
#print axioms forcedPrefix
#print axioms one_hold
end D0.ProspectiveReadiness
