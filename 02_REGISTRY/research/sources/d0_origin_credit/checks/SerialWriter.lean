import SerialBoundary

/-!
An old source is chosen before the fresh data. Give an independent
trial to each of its possible preparations. No common null set for
all the source states, distribution on old tapes or oracle is needed.
-/
noncomputable section
namespace D0.Origin.Serial
open D0.ScenePrice D0.Bias D0.Stationary D0.Far D0.JointTest D0.Origin.Competition
open D0.Foundation.VerifiabilityNecessity D0.Foundation.EndogenousActionQuantum
open MeasureTheory Filter
open scoped Classical

variable {Ω : Type} {D : ProspectiveDynamics} {x : Run D Ω}
  {p r k : ℝ} {N w d j : ℕ} {C : ℕ → Prop} {W F : ℕ → ℕ} {P : VerificationProtocol}
  {z : Zone} {a : Shipping d d Ω} {t u : Dictionary d d}

variable {R : Type} {emit : R → List Bool} {work : Expenses Ω}

def supplies (emit : R → List Bool) :=
  ∀ h, Blind.Written h → ∃ r suffix, emit r = h ++ suffix

/-- It suffices to have one seed and two local operations. Both may
have many possible implementations. The seed need not be empty. -/
def writer (emit : R → List Bool) :=
  Nonempty R ∧
  (∀ r, ∃ s, emit s = false :: emit r) ∧
  (∀ r, ∃ s, emit s = true :: false :: emit r)

theorem extends_all (ops : writer emit) : supplies emit := by
  intro h ok
  induction ok with
  | nil =>
    obtain ⟨r⟩ := ops.1
    exact ⟨r,emit r,rfl⟩
  | short _ ih =>
    obtain ⟨r,suffix,eq⟩ := ih
    obtain ⟨s,low⟩ := ops.2.1 r
    exact ⟨s,suffix,by rw [low,eq]; rfl⟩
  | long _ ih =>
    obtain ⟨r,suffix,eq⟩ := ih
    obtain ⟨s,low⟩ := ops.2.2 r
    exact ⟨s,suffix,by rw [low,eq]; rfl⟩

/-- A finite word, chosen by the preparation alone. -/
def spell : List Bool → List Bool
  | [] => []
  | false :: w => false :: spell w
  | true :: w => true :: false :: spell w

theorem internal : writer spell ∧ ∀ r, Blind.Written (spell r) := by
  refine ⟨⟨⟨[]⟩,fun r => ⟨false::r,rfl⟩,fun r => ⟨true::r,rfl⟩⟩,?_⟩
  intro r
  induction r with
  | nil => exact .nil
  | cons b r ih => cases b; exact .short ih; exact .long ih

variable [MeasurableSpace Ω] {μ : Measure Ω} {H : HistoryBook μ z} {T : Ω → Ω}
  {q : Observer a}

def independent (q : Observer a) (work : Expenses Ω) (x : Run D Ω) (μ : Measure Ω)
    (emit : R → List Bool) (N w : ℕ) (t u : Dictionary d d) (P : VerificationProtocol) :=
  ∃ l r : P.State, l ≠ r ∧
    (∀ᵐ v ∂μ, ∃ n : ℕ, ∀ line cat, q.check n (fresh q v (n+1)) =
      some (P.compare line cat (P.record l) (P.record l))) ∧
    ∀ seed, ∀ᵐ v ∂μ, ∀ n s rest b,
      run work q x N w t u v (emit seed) (n+1) = some (s,rest) →
      q.check n s = some b → ∀ line cat, P.compare line cat (P.record l) (P.record r) = b

theorem conflict (V : VerificationContract P) (ready : supplies emit)
    (pos : 0 < N) (left : ∀ s, Knows (t s)) (right : ∀ s, Knows (u s))
    (live : independent q work x μ emit N w t u P) :
    ∀ᵐ v ∂μ, missed work a x N w t u v := by
  obtain ⟨l,r,diff,accept,deny⟩ := live
  obtain ⟨line,other,_⟩ := V.line_nontrivial.exists_pair_ne
  obtain ⟨cat⟩ := V.catalogue_nonempty
  choose seed tail match_seed using fun h : {b // Blind.Written b} => ready h.val h.property
  filter_upwards [accept,ae_all_iff.mpr (fun h => deny (seed h))] with v yes all
  obtain ⟨i,ok⟩ := yes
  by_contra no
  obtain ⟨bits,written,reads⟩ := imitates pos left right q v (i+1) no
  let code : {b // Blind.Written b} := ⟨bits,written⟩
  have prior := all code
  rw [match_seed] at prior
  have bad := prior _ _ _ _ (reads (tail code)) (ok line cat) other cat
  rw [V.correct,V.correct,decide_eq_true diff,decide_eq_false (by simp)] at bad
  cases bad

theorem accepts (V : VerificationContract P) (pos : 0 < N)
    (late : ∀ᵐ v ∂μ, missed work a x N w t u v) :
    independent (meter work a x N w t u) work x μ emit N w t u P := by
  obtain ⟨l,r,diff⟩ := V.state_nontrivial.exists_pair_ne
  refine ⟨l,r,diff,?_,?_⟩
  · filter_upwards [late] with v miss
    obtain ⟨i,yes⟩ := genuine miss
    refine ⟨i,fun line cat => ?_⟩
    rw [V.correct,decide_eq_false (by simp)]
    exact yes
  · intro seed
    refine ae_of_all _ fun v i s rest b paid seen => ?_
    rw [silent pos paid] at seen
    contradiction

theorem criterion (V : VerificationContract P) (ready : supplies emit)
    (pos : 0 < N) (left : ∀ s, Knows (t s)) (right : ∀ s, Knows (u s)) :
    (∃ q : Observer a, independent q work x μ emit N w t u P) ↔
      ∃ q : Observer a, ∀ᵐ v ∂μ, clean work q x N w t u P v := by
  constructor
  · rintro ⟨_,good⟩
    exact ⟨_,(conflict V ready pos left right good).mono fun _ => sufficient V pos⟩
  · rintro ⟨_,good⟩
    exact ⟨_,accepts V pos (good.mono fun _ => necessary V pos left right)⟩

#print axioms D0.Origin.Serial.extends_all
#print axioms D0.Origin.Serial.internal
#print axioms D0.Origin.Serial.conflict
#print axioms D0.Origin.Serial.accepts
#print axioms D0.Origin.Serial.criterion
end D0.Origin.Serial
