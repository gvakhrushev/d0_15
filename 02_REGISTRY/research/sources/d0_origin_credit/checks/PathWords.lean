import PathLimit

/-!
Observations at all lengths. Dropping the final edge is an ordinary
prefix. Dropping the first edge gives the next actual cut. These two
facts do not specify frequencies or the distribution of a first edge.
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

def item (F : ∀ d : ℕ, D0.Bias.Stream d ℕ) (d i : ℕ) : Item d :=
  ⟨(F d).loc i,(F d).run i⟩

def strip (d : ℕ) (x : Item (d+1)) : Item d :=
  let t := D0.Origin.separate d 1 x.1 x.2
  ⟨arriving 1 x.1 t.1,t.2⟩

structure Record (F : ∀ d : ℕ, D0.Bias.Stream d ℕ) : Prop where
  extend : ∀ i q z (a : Orders q z), item F q i = ⟨z,a⟩ ↔
    ∃ e, item F (q+1) i = ⟨z,D0.Bias.attach q z a e⟩
  next : ∀ i q, strip q (item F (q+1) i) = item F q (i+1)

def occurs (F : ∀ d : ℕ, D0.Bias.Stream d ℕ) (z : Zone) {q : ℕ} (a : Orders q z) (i : ℕ) : ℝ :=
  if item F q i = ⟨z,a⟩ then 1 else 0

theorem possible (F : ∀ d : ℕ, D0.Bias.Stream d ℕ) (a : Orders q z) (i : ℕ) :
    0 ≤ occurs F z a i ∧ occurs F z a i ≤ 1 := by
  unfold occurs; split <;> constructor <;> norm_num

theorem initial (rec : Record F) (i q : ℕ) (z : Zone) (a : Orders q z)
    (m : ℕ) (w : Orders m (arriving q z a))
    (got : item F (m+q) i = ⟨z,appendTail m q z a w⟩) :
    item F q i = ⟨z,a⟩ := by
  refine SameRun.initial (fun j u => item F j i = ⟨z,u⟩) ?_ a w got
  intro j u e pick
  exact (rec.extend i j z u).mpr ⟨e,pick⟩

theorem related (rec : Record F) (i q d : ℕ) (h : q ≤ d) (z : Zone) (a : Orders q z) :
    OneReader.head z q d ((F d).loc i) ((F d).run i) = some a ↔ item F q i = ⟨z,a⟩ := by
  obtain ⟨m,rfl⟩ := Nat.exists_eq_add_of_le' h
  let b := item F (m+q) i
  have parts (y : Item (m+q)) : ∃ s, ∃ w : Parts m q s,
      y = ⟨s,orderEquiv m q s w⟩ := by
    obtain ⟨s,u⟩ := y
    exact ⟨s,(orderEquiv m q s).symm u,by rw [Equiv.apply_symm_apply]⟩
  obtain ⟨s,w,eq⟩ := parts b
  have small := initial rec i q s w.1 m w.2 eq
  change OneReader.head z q (m+q) b.1 b.2 = _ ↔ _
  rw [eq,small]
  by_cases same : s=z
  · subst s
    rw [OneReader.whole,Option.some.injEq]
    exact ⟨fun v => congrArg (Sigma.mk z) v,fun v => eq_of_heq (Sigma.mk.inj v).2⟩
  · refine iff_of_false ?_ (fun h => same (congrArg Sigma.fst h))
    simp [OneReader.head,same]

theorem count (rec : Record F) (jump : ∀ i, (F d).jump i = i+d)
    (hq : q ≤ d) (a : Orders q z) (m i : ℕ) :
    (OneReader.count d z a m ((F d).loc i) ((F d).collect m i):ℝ) =
      ∑ j ∈ Finset.range m, occurs F z a (i+d*j) := by
  have move {s t : Zone} (e : s=t) (n : ℕ) (u : Packet d n s) :
      OneReader.count d z a n t (e ▸ u) = OneReader.count d z a n s u := by subst t; rfl
  induction m generalizing i with
  | zero => simp [OneReader.count]
  | succ m ih =>
    rw [D0.Bias.Stream.collect,OneReader.count,Nat.cast_add,move ((F d).link i)]
    dsimp only
    rw [ih,
      Finset.sum_range_succ']
    simp only [Nat.cast_ite,Nat.cast_one,Nat.cast_zero,mul_zero,add_zero,related rec i q d hq]
    symm
    rw [add_comm]
    apply congrArg (fun b : ℝ => occurs F z a i + b)
    apply Finset.sum_congr rfl
    intro j _
    rw [Nat.mul_succ,jump]
    congr 1
    omega

#print axioms D0.Origin.Path.possible
#print axioms D0.Origin.Path.initial
#print axioms D0.Origin.Path.related
#print axioms D0.Origin.Path.count
end D0.Origin.Path
