import EarlierPrice

/-! A physical empirical state at an earlier contact, before the common
recipient chooses whether to check the signed word or the old response.
The tests may be arbitrary and use the entire earlier history. The
summary is required on signed names only. -/
namespace D0.Independent.Echo
open Finset D0.Foundation.EmpiricalTheoryFactorization
noncomputable section

structure Earlier (X : Type) [Fintype X] where
  Test : Type
  Catalogue : Type
  [hasTest : Nonempty Test]
  [hasKey : Nonempty Catalogue]
  read : Catalogue → Test → Choice X

namespace Earlier
variable {X : Type} [Fintype X] (r : Earlier X)

def theory : EmpiricalTheory where
  State := X
  Test := r.Test
  Catalogue := r.Catalogue
  Outcome := ℝ
  observe i c t := (r.read c t).rate i

def classOf (i : X) := empiricalClass r.theory i

def keeps (w : X → ℝ) := ∀ c t,
    (r.read c t).totalOK ≤ 1 ∧ (r.read c t).mass false w = 0

theorem indistinguishable (w : X → ℝ) (unit : ∑ i, w i^2 = 1)
    (live : ∀ i, w i ≠ 0) (ok : r.keeps w) (i j : X) :
    r.classOf i = r.classOf j := by
  apply evaluate_injective
  funext c t
  exact (r.read c t).rigid w unit live (ok c t).1 (ok c t).2 i j

/-- If the available event has a determinate outcome on each input,
the weaker strict bound of two suffices. -/
def finiteBit (w : X → ℝ) := ∀ c t, let v := r.read c t
    (∀ i, v.rate i = 0 ∨ v.rate i = 1) ∧ v.totalOK < 2 ∧ v.mass false w = 0

theorem bit (w : X → ℝ) (live : ∀ i, w i ≠ 0)
    (ok : r.finiteBit w) (i j : X) : r.classOf i = r.classOf j := by
  apply evaluate_injective
  funext c t
  let a := r.read c t
  change a.rate i = a.rate j
  obtain ⟨binary,cap,old⟩ := ok c t
  have excl (i j : X) (up : a.rate i = 1) (down : a.rate j = 0) : False := by
    have pay := a.toLate.necessaryPrice w a.rate a.first old
    rw [Prior.whole w a.rate live binary ⟨i,up⟩ ⟨j,down⟩] at pay
    exact (not_le_of_gt cap) pay
  rcases binary i with hi|hi <;> rcases binary j with hj|hj
  · exact hi.trans hj.symm
  · exact (excl j i hj hi).elim
  · exact (excl i j hi hj).elim
  · exact hi.trans hj.symm

theorem exists_quiet (w : X → ℝ) (unit : ∑ i, w i ^ 2 = 1) :
    ∃ r : Earlier X, r.keeps w := by
  classical
  let p : X → ℝ := fun _ => 0
  obtain ⟨t,_,right,pay⟩ := Prior.optimum w p (fun i => le_rfl) (fun i => zero_le_one)
  refine ⟨⟨Unit,Unit,fun _ _ => t⟩,fun _ _ => ⟨?_,right⟩⟩
  change t.totalOK ≤ 1
  rw [pay]
  simp [Prior.price,Prior.share,Prior.mean,Prior.second,Prior.rest,p,unit]

end Earlier

variable {X : Type} [Fintype X]

omit [Fintype X] in
/-- The public origin input has full support on the receipt and the
entire packet of later deliveries. -/
theorem targetLive (s : Gate) (w : X → ℝ) (live : ∀ x, w x ≠ 0) :
    ∀ i, target s w i ≠ 0 := by
  rintro (_|x)
  · have e := lt_of_lt_of_le (sq_pos_of_pos s.pos) s.ordered
    exact fun h => e.ne' (by change s.a = 0 at h; simp [h])
  exact mul_ne_zero s.pos.ne' (live x)

def Earlier.summary (r : Earlier (Option X)) (d : X → Bool) :=
  ∃ f : EmpiricalState r.theory → Bool, ∀ x, f (r.classOf (some x)) = d x

theorem Earlier.frozen (r : Earlier (Option X)) (d : X → Bool)
    (flat : ∀ i j, r.classOf i = r.classOf j)
    (idle : ∃ i, d i ≠ true) (f : r.summary d) : ∀ i, d i ≠ true := by
  obtain ⟨j,off⟩ := idle
  obtain ⟨g,eq⟩ := f
  intro i hit
  exact off ((eq j).symm.trans ((congrArg g (flat _ (some i))).trans ((eq i).trans hit)))

end
end D0.Independent.Echo

/-! The consumer of an earlier empirical comparison on the unchanged
two switches. A second physical copy of an input state, or access to
the origin in the middle of the clock, is never used. -/
namespace D0.Independent.Echo
open D0.GRFinish D0GRExecution
noncomputable section

namespace Issue
variable {I : Type} {q : I → Reading} (b : Issue q) (d : Contact) (s : Gate)

def observable (p : ∀ j, Order (q j)) :=
  let f := b.toRun.flags d p
  (∃ x, f x ≠ true) ∧ ∃ r : Earlier (Option b.X),
    (r.keeps (target s b.w) ∨ r.finiteBit (target s b.w)) ∧ r.summary f

theorem early (p : ∀ j, Order (q j)) :
    b.observable d s p ↔ ∀ j, (p j).good := by
  rw [← b.toRun.changes d p]
  constructor
  · rintro ⟨idle,r,budget,summary⟩
    have flat : ∀ i j, r.classOf i = r.classOf j := by
      rcases budget with a|a
      · exact r.indistinguishable _ (norm s b.w b.unit) (targetLive s b.w b.live) a
      · exact r.bit _ (targetLive s b.w b.live) a
    exact r.frozen _ flat idle summary
  intro off
  obtain ⟨r,quiet⟩ := Earlier.exists_quiet _ (norm s b.w b.unit)
  obtain ⟨i⟩ : Nonempty b.X := by
    by_contra e
    haveI : IsEmpty b.X := not_nonempty_iff.mp e
    have a := b.unit
    simp at a
  exact ⟨⟨i,off i⟩,r,Or.inl quiet,fun _ => false,fun x => (Bool.eq_false_iff.mpr (off x)).symm⟩

def canEarlier := ∃ p, b.observable d s p

theorem same : b.canEarlier d s ↔ b.can d s := by
  simp only [canEarlier,can,b.early d s,b.toRun.together d _ s _ b.unit b.live]

end Issue

namespace Use
variable (F : Family) (d : Contact) (s : Gate) (u : Application F)

theorem earlier (limits : F.Limits) (work : F.Work)
    (take : ∀ t, F.issued t → ∀ n, (u t n).canEarlier d s)
    (issue : ∀ t, F.liftCandidate t → (∀ n, (u t n).canEarlier d s) → F.issued t) :
    F.Conclusion := by
  apply F.sameFamily limits _ work
  constructor
  · intro t ok
    exact (test F d s u t).mp fun n => ((u t n).same d s).mp (take t ok n)
  · intro t lift ready
    exact issue t lift fun n => ((u t n).same d s).mpr ((test F d s u t).mpr ready n)

theorem earlier_image (limits : F.Limits) (work : F.Work) (x : F.Field) :
    F.solves x ↔ ∃ t, F.tends t x ∧ ∀ n, (u t n).canEarlier d s := by
  simp only [Issue.same]
  exact image F d s u limits work x

end Use
end
end D0.Independent.Echo

/-! When each admitted signed name has its own public axis and
the last detector reads one old row, the trace bound follows from
that row. Its complex coefficients and the remaining physical
states are free. Exact alignment makes every prior marginal
independent of the input, even without a second late measurement. -/
namespace D0.Independent.Echo
open Finset Joint D0.GRFinish D0GRExecution
noncomputable section

structure Terminal (X : Type) [Fintype X] where
  E : Type
  [n : NormedAddCommGroup E]
  [i : InnerProductSpace ℂ E]
  rest : X → E
  unit : ∀ x, ‖rest x‖ = 1
  row : X → ℂ
  norm : ∑ x, ‖row x‖^2 ≤ 1

attribute [instance] Terminal.n Terminal.i

namespace Terminal
local instance toReal (E : Type) [NormedAddCommGroup E] [InnerProductSpace ℂ E] :
    InnerProductSpace ℝ E := InnerProductSpace.rclikeToReal ℂ E

variable {X : Type} [Fintype X] (t : Terminal X)

def out (x : X) := t.row x • t.rest x

theorem capacity : total t.out ≤ 1 := by
  simpa only [total,out,norm_smul,t.unit,mul_one] using
    (show (∑ x, ‖t.row x‖^2) ≤ 1 from t.norm)

def accepts (w : X → ℝ) := 1 ≤ ‖coherent w t.out‖^2

theorem equal (w : X → ℝ) (unit : ∑ i, w i^2 = 1) (ok : t.accepts w) (x : X) :
    t.out x = w x • coherent w t.out :=
  aligned w unit t.out (sub_nonpos.mpr (t.capacity.trans ok)) x

theorem prior (w : X → ℝ) (unit : ∑ i, w i^2 = 1) (live : ∀ i, w i ≠ 0)
    (ok : t.accepts w) (p : t.E → ℝ)
    (prop : ∀ (c : ℂ) y, p (c • y) = ‖c‖^2*p y) (x : X) :
    p (t.rest x) = p (coherent w t.out) := by
  have sure : ‖coherent w t.out‖^2 = 1 :=
    le_antisymm ((sub_nonneg.mp (Joint.nonneg w unit t.out)).trans t.capacity) ok
  have scale : ‖t.row x‖^2 = w x^2 := by
    have eq := congrArg (fun z => ‖z‖^2) (t.equal w unit ok x)
    simpa only [out,norm_smul,mul_pow,t.unit,Real.norm_eq_abs,sq_abs,sure,mul_one] using eq
  have obs := congrArg p (t.equal w unit ok x)
  rw [out,prop,scale,← Complex.coe_smul,prop,Complex.norm_real,Real.norm_eq_abs,sq_abs] at obs
  exact mul_left_cancel₀ (pow_ne_zero _ (live x)) obs

end Terminal
end
end D0.Independent.Echo

/-! An empirical record accessible outside the single addressed row.
Every observable of the rest can have its own probability law. -/
namespace D0.Independent.Echo
open D0.Foundation.EmpiricalTheoryFactorization D0.GRFinish D0GRExecution
open Finset Joint
noncomputable section

namespace Terminal
variable {X : Type} [Fintype X] (r : Terminal X)

abbrev Test := {p : r.E → ℝ // ∀ (c : ℂ) y, p (c • y) = ‖c‖^2*p y}

def environment : EmpiricalTheory where
  State := X
  Catalogue := Unit
  Test := r.Test
  Outcome := ℝ
  observe i _ p := p.val (r.rest i)

def obs (i : X) := empiricalClass r.environment i

theorem noLabel (w : X → ℝ) (unit : ∑ i, w i^2 = 1) (live : ∀ i, w i ≠ 0)
    (ok : r.accepts w) (i j : X) : r.obs i = r.obs j := by
  apply evaluate_injective
  funext _ p
  exact (r.prior w unit live ok p.val p.property i).trans
    (r.prior w unit live ok p.val p.property j).symm

def ordinary (w : X → ℝ) (unit : ∑ i, w i^2 = 1) : Terminal X where
  E := ℂ
  rest := fun _ => 1
  unit := fun _ => norm_one
  row := fun i => w i
  norm := by simp [Complex.norm_real,Real.norm_eq_abs,sq_abs,unit]

theorem ordinary_hits (w : X → ℝ) (unit : ∑ i, w i^2 = 1) :
    (ordinary w unit).accepts w := by
  letI := InnerProductSpace.rclikeToReal ℂ ℂ
  have h : ∑ i, w i • ((w i : ℂ) • (1:ℂ)) = (1:ℂ) := by
    simp only [Complex.real_smul,smul_eq_mul,mul_one,← pow_two]
    exact_mod_cast unit
  change 1 ≤ ‖∑ i, w i • ((w i : ℂ) • (1:ℂ))‖^2
  rw [h]
  simp

end Terminal

namespace Issue
variable {I : Type} {q : I → Reading} (b : Issue q) (d : Contact) (s : Gate)

/-- The old answer and the retained causal status refer to one process.
The receipt has no obligation to report anything about the commands. -/
def original (p : ∀ j, Order (q j)) :=
  let f := b.toRun.flags d p
  (∃ x, f x ≠ true) ∧ ∃ r : Terminal (Option b.X), r.accepts (target s b.w) ∧
    ∃ a : EmpiricalState r.environment → Bool, ∀ x, a (r.obs (some x)) = f x

theorem old_iff (p : ∀ j, Order (q j)) : b.original d s p ↔ ∀ j, (p j).good := by
  rw [← b.toRun.changes d p]
  constructor
  · rintro ⟨⟨j,neg⟩,r,yes,a,read⟩ i bad
    have eq := r.noLabel _ (norm s b.w b.unit) (targetLive s b.w b.live) yes (some j) (some i)
    exact neg ((read j).symm.trans ((congrArg a eq).trans ((read i).trans bad)))
  intro no
  obtain ⟨i⟩ : Nonempty b.X := by
    by_contra e
    haveI : IsEmpty b.X := not_nonempty_iff.mp e
    have a := b.unit
    simp at a
  have unit := norm s b.w b.unit
  exact ⟨⟨i,no i⟩,Terminal.ordinary _ unit,Terminal.ordinary_hits _ unit,fun _ => false,
    fun x => (Bool.eq_false_iff.mpr (no x)).symm⟩

def port := ∃ p, b.original d s p

theorem retained : b.port d s ↔ b.canEarlier d s := by
  simp only [port,canEarlier,b.old_iff d s,b.early d s]

end Issue

namespace Use
variable (F : Family) (d : Contact) (s : Gate) (u : Application F)

theorem old (limits : F.Limits) (work : F.Work)
    (take : ∀ t, F.issued t → ∀ n, (u t n).port d s)
    (issue : ∀ t, F.liftCandidate t → (∀ n, (u t n).port d s) → F.issued t) :
    F.Conclusion := by
  refine earlier F d s u limits work ?_ ?_
  · exact fun t real n => ((u t n).retained d s).mp (take t real n)
  · exact fun t lift ok => issue t lift fun n => ((u t n).retained d s).mpr (ok n)

theorem old_image (limits : F.Limits) (work : F.Work) (x : F.Field) :
    F.solves x ↔ ∃ t, F.tends t x ∧ ∀ n, (u t n).port d s := by
  simp only [Issue.retained]
  exact earlier_image F d s u limits work x

end Use
end
end D0.Independent.Echo
