import PathEqual

/-!
Take arbitrary simultaneous accumulation values of the actual finite
counts. Compactness is used for numbers in [0,1], never for a space of
allowed executions or for the existence of a randomly chosen history.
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

theorem empirical_bounds (F : ∀ d : ℕ, D0.Bias.Stream d ℕ) (a : Orders q z) (n : ℕ) :
    empirical F z a n ∈ Set.Icc (0:ℝ) 1 := by
  have low : 0 ≤ ∑ i ∈ Finset.range n, occurs F z a i :=
    Finset.sum_nonneg (fun _ _ => (possible _ _ _).1)
  unfold empirical
  refine ⟨div_nonneg low (Nat.cast_nonneg _),?_⟩
  by_cases zero : n=0
  · simp [zero]
  rw [div_le_iff₀ (by positivity : 0 < (n:ℝ)),one_mul]
  apply le_trans (Finset.sum_le_sum (s:=Finset.range n) (fun i _ => (possible F a i).2))
  simp

def value (F : ∀ d : ℕ, D0.Bias.Stream d ℕ) (U : Ultrafilter ℕ)
    (z : Zone) {q : ℕ} (a : Orders q z) :=
  limUnder (U : Filter ℕ) (empirical F z a)

def origin (F : ∀ d : ℕ, D0.Bias.Stream d ℕ) (U : Ultrafilter ℕ) (z : Zone) :=
  value F U z (q:=0) ()

theorem follows (F : ∀ d : ℕ, D0.Bias.Stream d ℕ) (U : Ultrafilter ℕ) (a : Orders q z) :
    Tendsto (empirical F z a) (U : Filter ℕ) (𝓝 (value F U z a)) := by
  have inside : (↑(U.map (empirical F z a)) : Filter ℝ) ≤
      principal (Set.Icc (0:ℝ) 1) := by
    rw [Ultrafilter.coe_map,le_principal_iff,mem_map]
    exact Eventually.of_forall (empirical_bounds F a)
  obtain ⟨b,_,ok⟩ := isCompact_Icc.ultrafilter_le_nhds _ inside
  rw [Ultrafilter.coe_map] at ok
  have t : Tendsto (empirical F z a) (U : Filter ℕ) (𝓝 b) := ok
  rwa [value,t.limUnder_eq]

theorem nonnegative (F : ∀ d : ℕ, D0.Bias.Stream d ℕ) (U : Ultrafilter ℕ) (a : Orders q z) :
    0 ≤ value F U z a :=
  ge_of_tendsto (follows F U a) (Eventually.of_forall fun n => (empirical_bounds F a n).1)

theorem split (rec : Record F) (a : Orders q z) (i : ℕ) :
    occurs F z a i = ∑ e, occurs F z (D0.Bias.attach q z a e) i := by
  by_cases yes : item F q i = ⟨z,a⟩
  · obtain ⟨e,hit⟩ := (rec.extend i q z a).mp yes
    rw [Finset.sum_eq_single e]
    · simp [occurs,yes,hit]
    · intro b _ different
      have no : item F (q+1) i ≠ ⟨z,D0.Bias.attach q z a b⟩ := by
        intro got
        exact different (D0.Bias.different _ _ _ (eq_of_heq (Sigma.mk.inj (got.symm.trans hit)).2))
      simp [occurs,no]
    · simp
  have no (b) : item F (q+1) i ≠ ⟨z,D0.Bias.attach q z a b⟩ :=
    fun hit => yes ((rec.extend i q z a).mpr ⟨b,hit⟩)
  simp [occurs,no,yes]

theorem longer (rec : Record F) (U : Ultrafilter ℕ) (a : Orders q z) :
    value F U z a = ∑ e, value F U z (D0.Bias.attach q z a e) := by
  have all := tendsto_finsetSum Finset.univ (fun e _ =>
    follows F U (D0.Bias.attach q z a e))
  apply tendsto_nhds_unique (follows F U a)
  apply all.congr'
  refine Eventually.of_forall (fun n => ?_)
  simp only [empirical,← Finset.sum_div]
  rw [Finset.sum_comm]
  exact congrArg (fun b : ℝ => b/(n:ℝ)) (Finset.sum_congr rfl (fun i _ => (split rec a i).symm))

theorem from_origin (rec : Record F) (d i : ℕ) :
    (item F d i).1 = (item F 0 i).1 := by
  induction d with
  | zero => rfl
  | succ d ih =>
    let y := item F d i
    have yes : item F d i = ⟨y.1,y.2⟩ := rfl
    obtain ⟨e,loc⟩ := (rec.extend i d _ _).mp yes
    rw [loc]
    exact ih

theorem by_zone (rec : Record F) (z : Zone) (d i : ℕ) :
    (∑ u : Orders d z, occurs F z u i) = occurs F z (q:=0) () i := by
  have identity (b : Item d) :
      (∑ u : Orders d z, (if b = ⟨z,u⟩ then (1:ℝ) else 0)) =
      if b.1=z then 1 else 0 := by
    obtain ⟨s,e⟩ := b
    by_cases agree : s=z
    · subst s
      simp
    · have no (u : Orders d z) : (⟨s,e⟩ : Item d) ≠ ⟨z,u⟩ :=
        fun eq => agree (congrArg Sigma.fst eq)
      simp [no,agree]
  have trivialHead (b : Item 0) : b.1=z ↔ b = ⟨z,()⟩ := by
    obtain ⟨s,e⟩ := b
    constructor
    · intro g
      change s=z at g
      subst s
      cases e
      rfl
    · intro he
      exact congrArg Sigma.fst he
  unfold occurs
  rw [identity,from_origin rec,trivialHead]
  split_ifs <;> rfl

theorem total (rec : Record F) (U : Ultrafilter ℕ) (z : Zone) (d : ℕ) :
    (∑ u : Orders d z, value F U z u) = origin F U z := by
  have all := tendsto_finsetSum Finset.univ (fun u _ => follows F U (z:=z) (q:=d) u)
  symm
  apply tendsto_nhds_unique (follows F U (z:=z) (q:=0) ())
  apply all.congr'
  refine Eventually.of_forall fun n => ?_
  simp only [empirical,← Finset.sum_div]
  rw [Finset.sum_comm]
  simp only [by_zone rec]

#print axioms D0.Origin.Path.empirical_bounds
#print axioms D0.Origin.Path.follows
#print axioms D0.Origin.Path.nonnegative
#print axioms D0.Origin.Path.split
#print axioms D0.Origin.Path.longer
#print axioms D0.Origin.Path.from_origin
#print axioms D0.Origin.Path.by_zone
#print axioms D0.Origin.Path.total
end D0.Origin.Path
