import PathBank

/-!
A late decision can process the stored observation without limit.
It does not acquire another fresh pair. An affordable stale prefix
then gives a collision for every processor, even with arbitrary memory.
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

variable {a : Shipping d d Ω} {e : Expenses Ω}

def collision (e : Expenses Ω) (a : Shipping d d Ω) (x : Run D Ω) (emit : R → List Bool)
    (N w : ℕ) (t u : Dictionary d d) (v : Ω) (m : ℕ) :=
  ∃ seed tail, ∀ q : Observer a,
    run e q x N w t u v (emit seed) m = some (fresh q v m,tail)

def frozen (e : Expenses Ω) (a : Shipping d d Ω) (x : Run D Ω) (emit : R → List Bool)
    (N w : ℕ) (t u : Dictionary d d) (P : VerificationProtocol) (v : Ω) (m : ℕ) :=
  ∃ q : Observer a, ∃ decideLater : q.State → Bool, ∀ l r : P.State, l ≠ r →
    ∀ line cat,
    decideLater (fresh q v m) = P.compare line cat (P.record l) (P.record l) ∧
    ∀ seed s tail, run e q x N w t u v (emit seed) m = some (s,tail) →
      decideLater s = P.compare line cat (P.record l) (P.record r)

theorem no_overlap (V : VerificationContract P) (yes : frozen e a x emit N w t u P v n) :
    ¬ collision e a x emit N w t u v n := by
  rintro ⟨seed,tail,all⟩
  obtain ⟨q,f,good⟩ := yes
  obtain ⟨l,r,diff⟩ := V.state_nontrivial.exists_pair_ne
  obtain ⟨line,other,_⟩ := V.line_nontrivial.exists_pair_ne
  obtain ⟨cat⟩ := V.catalogue_nonempty
  have same := (good l r diff line cat).1
  have bad := (good l r diff other cat).2 seed _ _ (all q)
  rw [V.correct,decide_eq_false (by simp)] at same
  rw [V.correct,decide_eq_true diff] at bad
  exact Bool.noConfusion (same.symm.trans bad)

theorem stored (V : VerificationContract P) (pos : 0 < N)
    (miss : shortage e a x N w t u v n) : frozen e a x emit N w t u P v n := by
  let q := meter e a x N w t u
  have failed : ¬ (fresh q v n).2 := by
    obtain ⟨j,le,late⟩ := miss
    induction n with
    | zero => omega
    | succ n ih =>
      intro now
      rcases le_or_gt n j with last|more
      · have eq : j=n := by omega
        subst j
        rw [← fresh_sum (work:=e) (x:=x) (N:=N) (w:=w)] at late
        exact late.not_ge now.2
      exact ih more now.1
  refine ⟨q,fun s => if s.2 then true else false,fun l r ne line cat => ?_⟩
  dsimp only
  rw [if_neg failed,V.correct,decide_eq_false (by simp)]
  refine ⟨rfl,fun seed s tail paid => ?_⟩
  rw [if_pos (valid pos _ _ _ paid).2.2,V.correct,decide_eq_true ne]

theorem overlap (ready : supplies emit) (pos : 0 < N)
    (left : ∀ s, Knows (t s)) (right : ∀ s, Knows (u s))
    (enough : ¬ shortage e a x N w t u v n) : collision e a x emit N w t u v n := by
  have fits (j) (le : j < n) : (sumAt a t u v (j+1):ℝ) ≤ Serial.available e x N w d v j :=
    le_of_not_gt (fun miss => enough ⟨j,le,miss⟩)
  obtain ⟨bits,ok,reads⟩ := universal_copy pos left right v n fits
  obtain ⟨seed,tail,eq⟩ := ready bits ok
  exact ⟨seed,tail,fun q => by rw [eq]; exact reads q tail⟩

theorem saved_iff (V : VerificationContract P) (ready : supplies emit) (pos : 0 < N)
    (left : ∀ s, Knows (t s)) (right : ∀ s, Knows (u s)) :
    frozen e a x emit N w t u P v n ↔ shortage e a x N w t u v n :=
  ⟨fun yes => Classical.byContradiction fun no => no_overlap V yes (overlap ready pos left right no),stored V pos⟩

#print axioms D0.Origin.Path.no_overlap
#print axioms D0.Origin.Path.stored
#print axioms D0.Origin.Path.overlap
#print axioms D0.Origin.Path.saved_iff
end D0.Origin.Path
