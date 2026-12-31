import Serial
import D0.Foundation.VerifiabilityNecessity

/-!
A verifiable distinction, not an assumption on frequencies. On the
original preparation two records agree. The old reply can hide a change
if its entire transcript is supplied in time. Compare on any registered
line with any catalogue on the same retained evidence.
-/
noncomputable section
namespace D0.Bias
open D0.Foundation.VerifiabilityNecessity D0.JointTest D0.ScenePrice
open D0.Stationary MeasureTheory

variable {d L : ℕ} {Ω : Type}

structure Shipping (d L : ℕ) (Ω : Type) where
  T : Ω → Ω
  loc : Ω → Zone
  issue : (y : Ω) → Packet d (steps L) (loc y)

abbrev Dictionary (d L : ℕ) := (s : Zone) → Ticket (Packet d (steps L) s)

namespace Shipping

variable (a : Shipping d L Ω)

/-- Two whole groups are open and already paid. One deadline for
each later group, including the first. -/
def turn (y : Ω) (i : ℕ) := a.T^[i] (a.T (a.T y))

def Replay (t : Dictionary d L) (y : Ω) (n : ℕ) (slots : ℕ → ℝ) : Prop :=
  ∃ w : ℕ → List Bool, ∀ i ≤ n,
    ((tape w (i+1)).length:ℝ) ≤ slots i ∧
    ∀ tail, tagged (t (a.loc (a.turn y i))) (w i ++ tail) =
      some ((fun q => a.issue (a.turn y i) = q),tail)

def cost (r : ℝ) (f : Feature d) (y : Ω) : ℝ :=
  charge r f L (a.loc y) (a.issue y)

theorem load {r : ℝ} {f : Feature d} {t : Dictionary d L}
    (ok : ∀ s, Reader r f L s (t s)) (y : Ω) (slots : ℕ → ℝ)
    (fit : ∀ i, ∑ j ∈ Finset.range (i+1), a.cost r f (a.turn y j) ≤ slots i) :
    ∀ n, a.Replay t y n slots := by
  choose w le read using fun i => address (ok _) (a.issue (a.turn y i))
  intro n
  refine ⟨w,fun i _ => ⟨?_,read i⟩⟩
  rw [tape_length,Nat.cast_sum]
  exact (Finset.sum_le_sum (fun j _ => Nat.cast_le.mpr (le j))).trans (fit i)

variable [MeasurableSpace Ω] {μ : Measure Ω}
variable {P : VerificationProtocol} {t : Dictionary d L}

/-- Slots are the already available OLD signs by the previous deadline,
after real decoding costs and side effects. The replacement acts on
the entire evidence, not just on the printed words. -/
structure Trial (P : VerificationProtocol) (μ : Measure Ω)
    (a : Shipping d L Ω) (t : Dictionary d L) where
  Outcome : Type
  Record : Type
  actual : Ω → Outcome
  left : Outcome → P.State
  right : Outcome → P.State
  same : ∀ y, left (actual y) = right (actual y)
  view : ℕ → Outcome → Record
  slots : Ω → ℕ → ℝ
  replace : ∀ y n, a.Replay t y n (slots y) →
    ∃ o, view n o = view n (actual y) ∧ left o ≠ right o
  check : ℕ → Record → Option Bool
  sound : ∀ n o b, check n (view n o) = some b →
    ∀ line cat, P.compare line cat (P.record (left o)) (P.record (right o)) = b
  ends : ∀ᵐ y ∂μ, ∃ n b, check n (view n (actual y)) = some b

theorem conflict (V : VerificationContract P) (z : Trial P μ a t) :
    ∀ᵐ y ∂μ, ∃ n, ¬ a.Replay t y n (z.slots y) := by
  filter_upwards [z.ends] with y yes
  obtain ⟨n,b,e⟩ := yes
  refine ⟨n,fun can => ?_⟩
  obtain ⟨o,same,different⟩ := z.replace y n can
  obtain ⟨l,u,_⟩ := V.line_nontrivial.exists_pair_ne
  obtain ⟨c⟩ := V.catalogue_nonempty
  have first := z.sound n _ _ e l c
  have next := z.sound n o b (by rwa [same]) u c
  rw [V.correct,z.same,decide_eq_false (by simp)] at first
  rw [V.correct,decide_eq_true different] at next
  exact Bool.false_ne_true (first.trans next.symm)

#print axioms load
#print axioms conflict
end Shipping
end D0.Bias
