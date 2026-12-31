import PathEnergy

/-!
Suffixes of a finite written order can be read uniquely, including
their starting zone. Taking away the first letter preserves a match
at the end of the same history.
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

theorem fit_length (b : Orders q z) (w : Orders n s) (yes : matchesEnd s z q b n w) :
    q ≤ n := by
  induction q generalizing n with
  | zero => omega
  | succ q ih =>
    cases n with
    | zero => exact False.elim yes
    | succ n =>
      rw [matchesEnd] at yes
      exact Nat.succ_le_succ (ih _ _ yes.1)

theorem last_unique {b : Orders q z} {c : Orders q z'} {w : Orders n s}
    (yes : matchesEnd s z q b n w) (also : matchesEnd s z' q c n w) :
    (⟨z,b⟩ : Item q) = ⟨z',c⟩ := by
  induction q generalizing n with
  | zero =>
    have eq : z = z' := Eq.trans (Eq.symm yes) also
    exact congrArg (fun t => (⟨t,()⟩ : Item 0)) eq
  | succ q ih =>
    cases n with
    | zero => exact False.elim yes
    | succ n =>
      obtain ⟨x,e,rfl⟩ := SameRun.detach _ _ b
      obtain ⟨y,f,rfl⟩ := SameRun.detach _ _ c
      rw [matchesEnd,Sequence.peel] at yes also
      have eq := ih yes.1 also.1
      obtain ⟨rfl,he⟩ := Sigma.mk.inj eq
      obtain rfl := eq_of_heq he
      have edges := yes.2.symm.trans also.2
      obtain rfl := eq_of_heq (Sigma.mk.inj edges).2
      rfl

theorem drop_begin {b : Orders (q+1) z} {w : Orders n s}
    (yes : matchesEnd s z (q+1) b n w) :
    matchesEnd s (strip q ⟨z,b⟩).1 q (strip q ⟨z,b⟩).2 n w := by
  induction q generalizing n z with
  | zero =>
    have eq := Sequence.location b w yes
    cases z <;> cases b <;> exact eq
  | succ q ih =>
    cases n with
    | zero => exact False.elim yes
    | succ n =>
      obtain ⟨x,e,rfl⟩ := SameRun.detach _ _ b
      rw [matchesEnd,Sequence.peel] at yes
      have tail := ih yes.1
      have edge := yes.2
      cases z <;> cases x <;>
        simp only [strip,D0.Origin.separate,D0.Bias.attach,arriving] at tail edge ⊢ <;>
        rw [matchesEnd,Sequence.peel] <;>
        exact ⟨tail,edge⟩

theorem has_suffix (q i : ℕ) (w : Orders (i+q) s) :
    ∃ v : Item q, matchesEnd s v.1 q v.2 (i+q) w := by
  induction q with
  | zero => exact ⟨⟨arriving i s w,()⟩,rfl⟩
  | succ q ih =>
    obtain ⟨x,e,rfl⟩ := SameRun.detach (i+q) s w
    obtain ⟨⟨z,b⟩,hit⟩ := ih x
    have eq : arriving (i+q) s x = arriving q z b := Sequence.location b x hit
    refine ⟨⟨z,D0.Bias.attach q z b (eq ▸ e)⟩,?_⟩
    change matchesEnd s z (q+1) (D0.Bias.attach q z b (eq ▸ e)) (i+q+1) _
    rw [matchesEnd,Sequence.peel,Sequence.peel]
    exact ⟨hit,(recastEdge eq e).symm⟩
where
  recastEdge {x y : Zone} (eq : x=y) (e : Orders 1 x) : mark y (eq ▸ e) = mark x e := by
    subst y; rfl

#print axioms D0.Origin.Path.fit_length
#print axioms D0.Origin.Path.last_unique
#print axioms D0.Origin.Path.drop_begin
#print axioms D0.Origin.Path.has_suffix
end D0.Origin.Path
