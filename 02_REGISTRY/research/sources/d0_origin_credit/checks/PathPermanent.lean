import PathWindowsLaw

/-!
Waiting for the panel to fill leaves no loophole for permanent
savings. Whatever the date of the first improvement, it would be
visible inside the one window beginning immediately before it.
-/
noncomputable section
namespace D0.Origin.Path
open D0.ScenePrice D0.Stationary D0.Far D0.Bias D0.JointTest D0.Origin.Competition
open D0.Foundation.VerifiabilityNecessity D0.Foundation.EndogenousActionQuantum
open Filter
open scoped Classical Topology

variable {Ω : Type} {D : ProspectiveDynamics} {x : Run D Ω} {v : Ω}
  {p r k : ℝ} {N w d i j n K L M c b : ℕ} {P : VerificationProtocol}
  {t u : Dictionary d d} {z z' : Zone}

open Serial
variable {R : Type} {emit : R → List Bool} {A : Stream d ℕ} {work : Expenses ℕ}

variable {F : ∀ d : ℕ, D0.Bias.Stream d ℕ} {s : Zone} {g q : ℕ}

open D0.Meter
variable {y : ℕ → Vertex} {f g : ℕ → ℕ}
open D0.Foundation.M1ClassAdmissibility
variable {b₀ a₀ : Run device Unit} {H U : ℕ → ℕ}
variable {B : Stream 1 ℕ} {j₀ : Fin 502} {l₀ : Fin 457}

variable (h : Scale p r k) (board : Board N w work) (V : VerificationContract P)
  (ready : supplies emit) (rec : Record F) (fund : Funded (routeOf F) f)
  (live : tests (account fund) () P emit work F c)
include h board V ready rec fund live

theorem no_saved_tick (kept : ∀ i, ¬ loses (account fund) F P emit work N w i) (i : ℕ) :
    ¬ cheaper (account fund) () i (N*2) := by
  have light : diffuse F r := fun a => spread h V ready (retained fund) rec live a
  have goal := not_not.mp (mt (failure_iff board V ready h rec light fund i).mpr (kept i))
  rintro ⟨b,ok,lt⟩
  exact lt.not_ge ((correct_price goal).le.trans (least ok))

theorem permanent_loss (spending : Monotone U) (gain : U i < U (i+1))
    (effect : ∀ n, ∃ a, makes (account fund) () i n a ∧
      (account fund).priceAt () i n = a+(U (i+n)-U i:ℕ)) :
    loses (account fund) F P emit work N w i := by
  have light : diffuse F r := fun a => spread h V ready (retained fund) rec live a
  apply (failure_iff board V ready h rec light fund i).mpr
  intro opt
  obtain ⟨a,ok,eq⟩ := effect (N*2)
  have big := board.least
  have more := gain.trans_le (spending (show i+1 ≤ i+N*2 by omega))
  have pos : 0 < ((U (i+N*2)-U i:ℕ):ℝ) := Nat.cast_pos.mpr (by omega)
  rw [correct_price opt] at eq
  linarith [least ok]

theorem no_dearer_moves (kept : ∀ i, ¬ loses (account fund) F P emit work N w i)
    (other : Funded (routeOf F) g)
    (same : ∀ t ≤ i, f t = g t)
    (less : ∀ j ≥ i, (account other).priceAt () j 1 ≤ (account fund).priceAt () j 1) :
    ∀ j, f j = g j := by
  have mono (j l : ℕ) (le : i ≤ j) (high : j ≤ l) : g l + f j ≤ f l + g j := by
    induction l, high using Nat.le_induction with
    | base => omega
    | succ a ge ih =>
      have low := less a (by omega)
      rw [amount,amount] at low
      have step : g (a+1)+f a ≤ f (a+1)+g a := by
        exact_mod_cast (show (g (a+1):ℝ)+f a ≤ f (a+1)+(g a:ℝ) by linarith)
      omega
  intro j
  induction j using Nat.strong_induction_on with
  | h j ih =>
    by_cases early : j ≤ i
    · exact same j early
    obtain ⟨m,rfl⟩ := Nat.exists_eq_succ_of_ne_zero (show j ≠ 0 by omega)
    have prev (t) (le : t ≤ m) := ih t (by omega)
    have r := mono m (m+1) (by omega) (Nat.le_succ m)
    have now := prev m le_rfl
    change f (m+1) = g (m+1)
    by_contra gap
    have endAt := mono (m+1) (m+N*2) (by omega) (by have := board.least; omega)
    have cut : g (m+N*2) < f (m+N*2) := by omega
    apply no_saved_tick h board V ready rec fund live kept m
    refine ⟨_,switch fund other prev (N*2),?_⟩
    rw [amount,now]
    exact sub_lt_sub_right (Nat.cast_lt.mpr cut) _

#print axioms D0.Origin.Path.no_saved_tick
#print axioms D0.Origin.Path.permanent_loss
#print axioms D0.Origin.Path.no_dearer_moves
end D0.Origin.Path
