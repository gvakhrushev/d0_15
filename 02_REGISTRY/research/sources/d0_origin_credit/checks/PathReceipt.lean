import SerialLaw

/-!
A bound on the first false-answer conflict. Every stale preparation is
chosen independently. No probability on the successive cuts is needed.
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
variable {a : Shipping d d Ω} {q : Observer a} {work : Expenses Ω}
  {R : Type} {emit : R → List Bool}

/-- An independent old input must never receive a wrong verdict.
Each fresh comparison has a specified bound, measured in answered pairs. -/
def byTime (q : Observer a) (work : Expenses Ω) (x : Run D Ω)
    (emit : R → List Bool) (N w : ℕ) (t u : Dictionary d d)
    (P : VerificationProtocol) (v : Ω) (limit : ℕ) :=
  ∃ l r : P.State, l ≠ r ∧
    (∃ i < limit, ∀ line cat, q.check i (fresh q v (i+1)) =
      some (P.compare line cat (P.record l) (P.record l))) ∧
    ∀ seed i s rest b,
      run work q x N w t u v (emit seed) (i+1) = some (s,rest) →
      q.check i s = some b → ∀ line cat, P.compare line cat (P.record l) (P.record r) = b

def shortage (work : Expenses Ω) (a : Shipping d d Ω) (x : Run D Ω)
    (N w : ℕ) (t u : Dictionary d d) (v : Ω) (limit : ℕ) :=
  ∃ i < limit, Serial.available work x N w d v i < sumAt a t u v (i+1)

theorem before (V : VerificationContract P) (ready : supplies emit)
    (pos : 0 < N) (left : ∀ s, Knows (t s)) (right : ∀ s, Knows (u s))
    (yes : byTime q work x emit N w t u P v L) :
    shortage work a x N w t u v L := by
  obtain ⟨l,r,diff,⟨i,bound,accept⟩,deny⟩ := yes
  obtain ⟨line,other,_⟩ := V.line_nontrivial.exists_pair_ne
  obtain ⟨cat⟩ := V.catalogue_nonempty
  by_contra no
  have onTime (j) (hj : j < i+1) :
      (sumAt a t u v (j+1):ℝ) ≤ Serial.available work x N w d v j :=
    le_of_not_gt (fun late => no ⟨j,by omega,late⟩)
  obtain ⟨bits,written,reads⟩ := imitates_until pos left right q v (i+1) onTime
  obtain ⟨seed,tail,eq⟩ := ready bits written
  have bad := deny seed i (fresh q v (i+1)) tail _ (by rw [eq]; exact reads tail) (accept line cat) other cat
  rw [V.correct,V.correct,decide_eq_true diff,decide_eq_false (by simp)] at bad
  cases bad

theorem at_shortage (V : VerificationContract P) (pos : 0 < N)
    (yes : shortage work a x N w t u v L) :
    byTime (meter work a x N w t u) work x emit N w t u P v L := by
  obtain ⟨l,r,diff⟩ := V.state_nontrivial.exists_pair_ne
  obtain ⟨i,small,miss⟩ := yes
  refine ⟨l,r,diff,⟨i,small,fun _ _ => ?_⟩,?_⟩
  · rw [V.correct,decide_eq_false (by simp)]
    have no : ¬ (fresh (meter work a x N w t u) v (i+1)).2 := by
      intro earlier
      rw [← fresh_sum (work:=work) (x:=x) (N:=N) (w:=w)] at miss
      exact miss.not_ge earlier.2
    exact if_neg no
  · intro seed j s rest b paid seen
    rw [silent pos paid] at seen
    contradiction

theorem criterion (V : VerificationContract P) (ready : supplies emit)
    (pos : 0 < N) (left : ∀ s, Knows (t s)) (right : ∀ s, Knows (u s))
    (limit : Ω → ℕ) :
    (∃ q : Observer a, ∀ v, byTime q work x emit N w t u P v (limit v)) ↔
      ∀ v, shortage work a x N w t u v (limit v) :=
  ⟨fun ⟨_,yes⟩ v => before V ready pos left right (yes v),
    fun ok => ⟨meter work a x N w t u,fun v => at_shortage V pos (ok v)⟩⟩

#print axioms D0.Origin.Path.before
#print axioms D0.Origin.Path.at_shortage
#print axioms D0.Origin.Path.criterion
end D0.Origin.Path
