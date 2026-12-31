import PathStart

/-!
One arbitrary date at which a single tick can be advanced.
No other cumulative total changes. All suffixes ending at any
other date, including those crossing the change, are optimal.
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

def bumped (z : Zone) (t n : ℕ) := D0.Shared.joint z n + if n=t then 1 else 0

theorem main_account (edge : ∀ i, (y i).1 ≠ (y (i+1)).1) (beginAt : (y 0).1 = z) :
    Funded y (D0.Shared.joint z) := by
  refine ⟨edge,by simp [D0.Shared.joint],?_⟩
  intro j i le
  by_cases hi : i=0
  · simp [hi,pairOf,beginAt,D0.Shared.joint]
  have more := D0.Shared.join (j:=j-i) (Nat.pos_of_ne_zero hi) (z,z) (pairOf y i)
  rwa [Nat.add_sub_of_le le] at more

theorem room_at (edge : ∀ i, (y i).1 ≠ (y (i+1)).1) (beginAt : (y 0).1=z)
    (t : ℕ) (pos : 0 < t) (arriveC : (y t).1 = .c)
    (gap : ∀ n : ℕ, 0 < n → D0.Shared.joint z t + 1 + D0.Shared.joint .c n ≤
      D0.Shared.joint z (t+n)) : Funded y (bumped z t) := by
  refine ⟨edge,by simp [bumped,D0.Shared.joint,pos.ne],?_⟩
  intro j i le
  by_cases eq : i=t
  · subst i
    rcases le.eq_or_lt with same|lt
    · simp [same]
    have yes := gap (j-t) (by omega)
    rw [Nat.add_sub_of_le le] at yes
    simpa only [pairOf,arriveC,bumped,if_pos rfl,if_neg lt.ne',Nat.add_zero,
      D0.Shared.joint] using yes
  have ok := (main_account edge beginAt).old j _ le
  simp only [bumped,if_neg eq,Nat.add_zero]
  exact ok.trans (Nat.le_add_right _ _)

theorem account_speed (h : Scale p r k) (fund : Funded y f)
    (bound : ∀ n, f n ≤ D0.Shared.joint z n + 1) :
    pace (account fund) () k := by
  intro ε pos
  refine ⟨1,fun n => ?_⟩
  rw [amount,Nat.zero_add,fund.zero,Nat.cast_zero,sub_zero]
  rcases Nat.eq_zero_or_pos n with zero|greater
  · simp [zero,fund.zero]
  have small : (f n:ℝ) ≤ D0.Shared.joint z n+(1:ℝ) := by exact_mod_cast bound n
  linarith [D0.Shared.joint_rate h greater z,mul_nonneg pos.le (Nat.cast_nonneg n)]

theorem exact_at (fund : Funded y f) (i n : ℕ)
    (same : f (i+n) = D0.Shared.joint (y 0).1 (i+n)) :
    (account fund).HasRun () i n := by
  rw [← Nat.zero_add i]
  apply D0.Bias.LateCuts.suffix (i:=0) (d:=i) (n:=n)
  apply (policy fund _ _).mpr
  rw [root_rule fund,zero_add,same]

theorem lagged (h : Scale p r k) (t : ℕ) (pos : 0 < t) :
    ∃ F : ∀ d : ℕ, D0.Bias.Stream d ℕ, Record F ∧ alignedAt F ∧ diffuse F r ∧
      Funded (routeOf F) (bumped (routeOf F 0).1 t) := by
  obtain ⟨z,start,gap⟩ := transferable h t pos
  have path : ∃ a : Orders t z, arriving t z a = .c := by
    by_cases early : t=1
    · subst t
      exact D0.Bias.adjacent _ _ (by rw [start rfl]; intro impossible; cases impossible)
    obtain ⟨m,rfl⟩ := Nat.exists_eq_add_of_le' (show 2 ≤ t by omega)
    exact D0.Bias.available m _ _
  obtain ⟨a,finish⟩ := path
  obtain ⟨F,rec,al,light,first,last⟩ := begins_with h a
  refine ⟨F,rec,al,light,?_⟩
  rw [first]
  exact room_at (legal rec) first t pos (last.trans finish) gap

#print axioms D0.Origin.Path.main_account
#print axioms D0.Origin.Path.room_at
#print axioms D0.Origin.Path.account_speed
#print axioms D0.Origin.Path.exact_at
#print axioms D0.Origin.Path.lagged
end D0.Origin.Path
