import MarkChoice

/-!
The controller is arbitrary except for consistency on replays of
actual relative name histories. The state after the word has to be
the same when both the starting state and the word agree.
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

def causal (F : ∀ d : ℕ, D0.Bias.Stream d ℕ) (σ : ℕ → S) :=
  ∀ {i j d : ℕ}, σ i = σ j → item F d i = item F d j → σ (i+d) = σ (j+d)

def returnsTo (F : ∀ d : ℕ, D0.Bias.Stream d ℕ) (σ : ℕ → S) (i : ℕ) :=
  ∀ M : ℕ, ∃ j ≥ M, σ j = σ i ∧ (item F 0 j).1 = (item F 0 i).1

def accessible (x : Run D Ω) (v : Ω) (F : ∀ d : ℕ, D0.Bias.Stream d ℕ)
    (σ : ℕ → S) (i : ℕ) :=
  ∀ d M l : ℕ, ∃ j ≥ M, item F d j = item F d i ∧ σ j = σ i ∧ quiet x v j l

theorem splice (rec : Record F) (zone : (item F 0 (i+d)).1 = (item F 0 j).1) (n : ℕ) :
    ∃ w : Item (n+d), ∀ a, item F (n+d) a = w →
      item F d a = item F d i ∧ item F n (a+d) = item F n j := by
  obtain ⟨s,u,_,left,right,_⟩ := pieces rec i 0 d
  have eq : arriving d s u = (item F n j).1 :=
    (congrArg Sigma.fst right).symm.trans (zone.trans (same_zone rec j n).symm)
  let tail : Orders n (arriving d s u) := eq.symm ▸ (item F n j).2
  refine ⟨⟨s,appendTail n d s u tail⟩,fun a got => ?_⟩
  exact ⟨(initial rec a d s u n tail got).trans left.symm,
    (suffix rec a d s u n tail got).trans (recast eq.symm (item F n j).2)⟩

theorem home (rec : Record F) (ok : anchor x v F σ i q) :
    accessible x v F σ i := by
  intro d M l
  obtain ⟨j,late,word,eq,small⟩ := ok (max d q) (by omega) i rfl M l
  exact ⟨_,late,shrink rec (by omega) word,eq,small⟩

theorem back_home (ok : accessible x v F σ i) : returnsTo F σ i := by
  intro M
  obtain ⟨j,late,word,eq,_⟩ := ok 0 M 0
  exact ⟨_,late,eq,congrArg Sigma.fst word⟩

theorem visit (h : Scale p r k) (V : VerificationContract P) (ready : supplies emit)
    (old : SingleBill.retest x) (rec : Record F) (live : tests x v P emit work F c)
    (same : causal F σ) (ok : anchor x v F σ a q) (often : returnsTo F σ i) :
    ∀ b, (item F 0 b).1 = (item F 0 i).1 → ∀ n M l : ℕ, ∃ j ≥ M,
      item F n j = item F n b ∧ σ j = σ i ∧ quiet x v j l := by
  intro b fromHere n M l
  obtain ⟨e,late,memory,zone⟩ := often (a+q)
  obtain ⟨d,rfl⟩ := Nat.exists_eq_add_of_le (show a ≤ e by omega)
  obtain ⟨w,good⟩ := splice rec (zone.trans fromHere.symm) n
  obtain ⟨s,word,_⟩ := smooth_copy h V ready old rec live w 0
  obtain ⟨first,_⟩ := good s word
  obtain ⟨j,after,hit,eq,fine⟩ := ok (n+d) (by omega) s (shrink rec (by omega) first) M (d+l)
  obtain ⟨fst,snd⟩ := good j (hit.trans word)
  exact ⟨j+d,by omega,snd,(same eq fst).trans memory,inside_quiet fine le_rfl⟩

#print axioms D0.Origin.Path.splice
#print axioms D0.Origin.Path.home
#print axioms D0.Origin.Path.back_home
#print axioms D0.Origin.Path.visit
end D0.Origin.Path
