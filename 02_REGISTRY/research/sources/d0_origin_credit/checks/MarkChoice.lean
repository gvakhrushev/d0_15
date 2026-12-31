import MarkWindow

/-!
Only a single name context with finitely many controller states
is used. Between these contexts the state set can be infinite.
A minimal finite covering yields a state from which every extension
still admits copies with small balances.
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
variable {S : Type} {σ : ℕ → S} {a l t₀ : ℕ}

def finiteAt (F : ∀ d : ℕ, D0.Bias.Stream d ℕ) (σ : ℕ → S) :=
  ∃ q i M, ∃ C : Finset S, ∀ j ≥ M, item F q j = item F q i → σ j ∈ C

def coversAt (x : Run D Ω) (v : Ω) (F : ∀ d : ℕ, D0.Bias.Stream d ℕ)
    (σ : ℕ → S) (n : ℕ) :=
  ∃ C : Finset S, C.card=n ∧ ∃ q i M l, ∀ j ≥ M,
    item F q j = item F q i → quiet x v j l → σ j ∈ C

def anchor (x : Run D Ω) (v : Ω) (F : ∀ d : ℕ, D0.Bias.Stream d ℕ)
    (σ : ℕ → S) (i q : ℕ) :=
  ∀ d ≥ q, ∀ a, item F q a = item F q i → ∀ M l : ℕ, ∃ j ≥ M,
    item F d j = item F d a ∧ σ j = σ i ∧ quiet x v j l

theorem limited [Finite S] (F : ∀ d : ℕ, D0.Bias.Stream d ℕ) (σ : ℕ → S) :
    finiteAt F σ := by
  letI := Fintype.ofFinite S
  exact ⟨0,0,0,Finset.univ,fun _ _ _ => Finset.mem_univ _⟩

theorem find_anchor (h : Scale p r k) (V : VerificationContract P) (ready : supplies emit)
    (old : SingleBill.retest x) (rec : Record F) (live : tests x v P emit work F c)
    (somewhere : finiteAt F σ) : ∃ i q, anchor x v F σ i q := by
  have size : ∃ n, coversAt x v F σ n := by
    obtain ⟨q,i,M,C,low⟩ := somewhere
    exact ⟨C.card,C,rfl,q,i,M,0,fun j le hit _ => low j le hit⟩
  obtain ⟨C,card,q,i,M,l,small⟩ := Nat.find_spec size
  obtain ⟨u,late,yes,ok⟩ := later_copy h V ready old rec live (item F q i) M l
  have mem := small u late yes ok
  refine ⟨u,q,fun d big a hit N m => ?_⟩
  by_contra no
  have less : coversAt x v F σ (C.erase (σ u)).card := by
    refine ⟨_,rfl,d,a,max M N,max l m,fun j after eq good => Finset.mem_erase.mpr ⟨?_,?_⟩⟩
    · exact fun same => no ⟨j,by omega,eq,same,smaller_quiet good (by omega)⟩
    exact small j (by omega) ((shrink rec big eq).trans (hit.trans yes))
      (smaller_quiet good (by omega))
  have minimal := Nat.find_min' size less
  exact (Finset.card_erase_lt_of_mem mem).not_ge (card ▸ minimal)

#print axioms D0.Origin.Path.limited
#print axioms D0.Origin.Path.find_anchor
end D0.Origin.Path
