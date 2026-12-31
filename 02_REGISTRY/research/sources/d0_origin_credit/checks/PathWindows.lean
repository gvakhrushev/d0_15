import PathEnd
import PathList

/-!
Read all overlapping windows of one growing written history.
The streams use the true shift by the length of a window.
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

open D0.Origin.Sequence
variable {s : Zone} {q : ℕ} {plans : ℕ → Plan s} {a : ∀ n : ℕ, Orders n s}

def followsAt (a : ∀ n : ℕ, Orders n s) :=
  ∀ n, ∃ e, a (n+1) = D0.Bias.attach n s (a n) e

theorem built (plans : ℕ → Plan s) (h : Scale p r k) : followsAt (build plans h) :=
  fun n => ⟨selectEdge plans h n _,rfl⟩

def window (a : ∀ n : ℕ, Orders n s) (i q : ℕ) : Item q :=
  (has_suffix q i (a (i+q))).choose

theorem reads_end (a : ∀ n : ℕ, Orders n s) (i q : ℕ) :
    matchesEnd s (window a i q).1 q (window a i q).2 (i+q) (a (i+q)) :=
  (has_suffix q i (a (i+q))).choose_spec

theorem final_zone (a : ∀ n : ℕ, Orders n s) (i q : ℕ) :
    arriving (i+q) s (a (i+q)) = arriving q (window a i q).1 (window a i q).2 :=
  Sequence.location _ _ (reads_end a i q)

variable (flow : followsAt a)
include flow

theorem last_piece (i q : ℕ) (b : Orders q z) (e : Orders 1 (arriving q z b))
    (hit : window a i (q+1) = ⟨z,D0.Bias.attach q z b e⟩) :
    window a i q = ⟨z,b⟩ := by
  obtain ⟨f,edge⟩ := flow (i+q)
  have yes := reads_end a i (q+1)
  rw [hit,← Nat.add_assoc,edge] at yes
  rw [matchesEnd,Sequence.peel,Sequence.peel] at yes
  exact last_unique (reads_end a i q) yes.1

theorem appends (i q : ℕ) (z : Zone) (b : Orders q z) :
    window a i q = ⟨z,b⟩ ↔ ∃ e, window a i (q+1) = ⟨z,D0.Bias.attach q z b e⟩ := by
  refine ⟨?_,fun ⟨e,hit⟩ => last_piece flow i q b e hit⟩
  intro got
  obtain ⟨t,x,ht⟩ : ∃ t, ∃ x, window a i (q+1) = ⟨t,x⟩ :=
    ⟨(window a i (q+1)).1,(window a i (q+1)).2,rfl⟩
  obtain ⟨u,e,rfl⟩ := SameRun.detach _ _ x
  have eq := got.symm.trans (last_piece flow i q u e ht)
  obtain ⟨rfl,he⟩ := Sigma.mk.inj eq
  obtain rfl := eq_of_heq he
  exact ⟨e,ht⟩

theorem starts (i q : ℕ) : (window a i q).1 = arriving i s (a i) := by
  induction q with
  | zero => exact (reads_end a i 0).symm
  | succ q ih =>
    obtain ⟨e,eq⟩ := (appends flow i q (window a i q).1 (window a i q).2).mp rfl
    rw [eq]
    exact ih

omit flow in
theorem advances (a : ∀ n : ℕ, Orders n s) (i q : ℕ) :
    strip q (window a i (q+1)) = window a (i+1) q := by
  have yes := drop_begin (reads_end a i (q+1))
  have move (i q : ℕ) (x : Item q) (t u : ℕ) (eq : t=u)
      (good : matchesEnd s x.1 q x.2 t (a t)) :
      matchesEnd s x.1 q x.2 u (a u) := by subst u; exact good
  exact last_unique (move i q _ _ _ (show i+(q+1) = i+1+q by omega) yes)
    (reads_end a (i+1) q)

def written (flow : followsAt a) (q : ℕ) : Stream q ℕ where
  loc i := (window a i q).1
  run i := (window a i q).2
  jump i := i+q
  link i := (starts flow (i+q) q).trans (final_zone a i q)

theorem coherent : Record (written flow) := ⟨appends flow,advances a⟩

theorem read_all (q i : ℕ) : (written flow q).jump i = i+q := rfl

#print axioms D0.Origin.Path.built
#print axioms D0.Origin.Path.reads_end
#print axioms D0.Origin.Path.final_zone
#print axioms D0.Origin.Path.last_piece
#print axioms D0.Origin.Path.appends
#print axioms D0.Origin.Path.starts
#print axioms D0.Origin.Path.advances
#print axioms D0.Origin.Path.coherent
#print axioms D0.Origin.Path.read_all
end D0.Origin.Path
