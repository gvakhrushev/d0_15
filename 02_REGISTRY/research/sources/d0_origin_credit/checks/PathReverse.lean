import PathCluster

/-!
Apply the existing backward contraction to empirical accumulation
values, in place of the stationary distribution of preparations.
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

variable {U : Ultrafilter ℕ}

def swaps (F : ∀ d : ℕ, D0.Bias.Stream d ℕ) (U : Ultrafilter ℕ) (z : Zone) :=
  ∀ n (a b : Orders (n+2) z), arriving _ z a = arriving _ z b → value F U z a = value F U z b

theorem tested (h : Scale p r k) (V : VerificationContract P) (ready : supplies emit)
    (old : SingleBill.retest x) (rec : Record F) (live : tests x v P emit work F c)
    (later : (U : Filter ℕ) ≤ atTop) (start : z = .a ∨ z = .b) :
    swaps F U z := by
  intro n a b eq
  have zero := (equal_ends h V ready old rec live start (by omega) eq).mono_left later
  exact sub_eq_zero.mp (tendsto_nhds_unique ((follows F U a).sub (follows F U b)) zero)

def per (F : ∀ d : ℕ, D0.Bias.Stream d ℕ) (U : Ultrafilter ℕ) (s : Zone) (n : ℕ) (t : Zone) :=
  value F U s (HistoryBook.chosen n t)

theorem from_end (fair : swaps F U s) (n : ℕ) (u : Orders (n+2) s) :
    value F U s u = per F U s n (arriving (n+2) s u) :=
  fair n u _ (D0.Bias.available n s _).choose_spec.symm

theorem recurrence (rec : Record F) (fair : swaps F U s) (n : ℕ) (t : Zone) :
    per F U s n t = push (per F U s (n+1)) t := by
  let a := HistoryBook.chosen (s:=s) n t
  have eq : arriving _ s a = t := (D0.Bias.available n s t).choose_spec
  change value F U s a = _
  rw [longer rec]
  calc
    _ = ∑ e, per F U s (n+1) (arriving 1 (arriving _ s a) e) := by
      refine Finset.sum_congr rfl ?_
      intro e _
      exact (from_end fair (n+1) (D0.Bias.attach _ s a e)).trans
        (congrArg (per F U s (n+1)) (D0.Bias.complete _ s a e))
    _ = _ := by rw [D0.Bias.next,eq]

theorem tall (h : Scale p r k) (rec : Record F) (fair : swaps F U s)
    (n : ℕ) (a : Orders (n+2) s) :
    value F U s a = D0.Bias.weight r _ s a * origin F U s := by
  let g := fun m t => per F U s m t * (r^(m+2)*amp r s)/amp r t
  have rev : Reverse g := scaled h s (per F U s) (fun _ _ => nonnegative _ _ _)
    (recurrence rec fair)
  have pos : 0 < r := by linarith [h.left]
  have eq (b : Orders (n+2) s) : value F U s b = D0.Bias.weight r _ s b * g n Zone.a := by
    rw [from_end fair n b,rev.uniform n Zone.a (arriving _ s b)]
    have endpos := amp_pos h (arriving _ s b)
    have base := amp_pos h s
    unfold D0.Bias.weight g
    field_simp
  have close := total rec U s (n+2)
  simp only [eq,← Finset.sum_mul,weight_sum h,one_mul] at close
  rw [eq,close]

theorem down (h : Scale p r k) (rec : Record F)
    (long : ∀ a : Orders (q+1) z, value F U z a = D0.Bias.weight r _ z a * origin F U z)
    (a : Orders q z) : value F U z a = D0.Bias.weight r _ z a * origin F U z := by
  rw [longer rec]
  simp only [long,← Finset.sum_mul,one_more h]

theorem proportional (h : Scale p r k) (rec : Record F) (fair : swaps F U s)
    (a : Orders q s) : value F U s a = D0.Bias.weight r _ s a * origin F U s :=
  down h rec (down h rec (tall h rec fair q)) a

#print axioms D0.Origin.Path.tested
#print axioms D0.Origin.Path.from_end
#print axioms D0.Origin.Path.recurrence
#print axioms D0.Origin.Path.tall
#print axioms D0.Origin.Path.down
#print axioms D0.Origin.Path.proportional
end D0.Origin.Path
