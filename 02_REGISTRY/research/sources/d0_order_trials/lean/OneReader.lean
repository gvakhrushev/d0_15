import ArchiveTest

/-!
A nonuniform price for each individual history. Find one attainable
history before taking *any* competing execution. The decoding tree is
shared; encoders, prices, continuations and transmitted packets need
not be shared. No re-packing of arbitrary inputs at another input's price.
-/
noncomputable section
namespace D0.OneReader
open D0.JointTest D0.Fourteen D0.ArchiveTest
open D0.Foundation.EndogenousActionQuantum

variable {A Q : Type}

/-- Only one branch has to fit. This is a semantic condition on a
particular charged operation, not a bound on the reader's worst case. -/
def Fits (f : Q → Prop) : Ticket Q → ℕ → Prop
  | .stop g, _ => ∀ q, g q ↔ f q
  | .fork l r, b =>
    (1 ≤ b ∧ Fits f l (b-1)) ∨ (2 ≤ b ∧ Fits f r (b-2))

def truncate : Ticket Q → ℕ → Ticket Q
  | .stop f, _ => .stop f
  | .fork _ _, 0 => .stop (fun _ => False)
  | .fork l _, 1 => truncate l 0
  | .fork l r, b+2 => .fork (truncate l (b+1)) (truncate r b)

theorem work_truncate (t : Ticket Q) (b : ℕ) : (truncate t b).work ≤ b := by
  induction t generalizing b with
  | stop f => simp [truncate, Ticket.work]
  | fork l r ih jh =>
    match b with
    | 0 => simp [truncate, Ticket.work]
    | 1 => simpa [truncate] using (ih 0).trans (show 0 ≤ 1 by decide)
    | k+2 =>
      rw [truncate, Ticket.work]
      exact max_le (Nat.add_le_add_right (ih (k+1)) _) (Nat.add_le_add_right (jh k) _)

theorem truncation_preserves {f : Q → Prop} {t : Ticket Q} {b B : ℕ}
    (legal : Fits f t b) (cap : b ≤ B) :
    ∃ g ∈ (truncate t B).outputs, ∀ q, g q ↔ f q := by
  induction t generalizing b B with
  | stop g => exact ⟨g, by simp [truncate, Ticket.outputs], legal⟩
  | fork l r left right =>
    rw [Fits] at legal
    match B with
    | 0 => omega
    | 1 =>
      rcases legal with h | h
      · rw [truncate]
        exact left h.2 (by omega)
      · omega
    | k+2 =>
      rw [truncate, Ticket.outputs]
      rcases legal with h | h
      · obtain ⟨g,hg,p⟩ := left h.2 (show b-1 ≤ k+1 by omega)
        exact ⟨g, List.mem_append_left _ hg, p⟩
      · obtain ⟨g,hg,p⟩ := right h.2 (show b-2 ≤ k by omega)
        exact ⟨g, List.mem_append_right _ hg, p⟩

def Hard (t : Ticket Q) (f : Q → Prop) (b : ℕ) :=
  ∀ n : ℕ, Fits f t n → b ≤ n

theorem witness [Fintype A] {ask : A → Q → Prop} {b : ℕ}
    (reader : Ticket Q) (sep : Separates ask) (many : Nat.fib (b+1) < Fintype.card A) :
    ∃ x, Hard reader (ask x) (b+1) := by
  by_contra! miss
  have all : (truncate reader b).covers ask := by
    intro x
    have h := miss x
    unfold Hard at h
    push Not at h
    obtain ⟨n, fits, small⟩ := h
    exact truncation_preserves fits (by omega)
  have c := (truncate reader b).lower sep all
  exact (not_le.mpr many) (c.trans (Nat.fib_mono (Nat.add_le_add_right
    (work_truncate reader b) 1)))

theorem populous {U : ℕ} (covered : allOrders ≤ U + 79 * maxCell) :
    Nat.fib (180+1) < U := by
  have mm : Nat.fib (180+1) + 79*maxCell < allOrders := by
    unfold maxCell allOrders
    rw [sizes.2.2.2.2, sizes.2.2.2.1]
    norm_num
  omega

/-- This condition tests only the transcript for the actual job f.
Different job instances may have different costs. -/
def Charged (D : ProspectiveDynamics) (s : D.State) (goal : D.State → Prop)
    (reader : Ticket Q) (f : Q → Prop) : Prop :=
  ∀ a, D.executable s a → goal (D.run s a) →
    ∃ n : ℕ, Fits f reader n ∧ (n : ℝ) ≤ D.totalPrice s a + 3

def chosen_optimal {D : ProspectiveDynamics} {s : D.State} {goal : D.State → Prop}
    {reader : Ticket Q} {f : Q → Prop}
    (hard : Hard reader f 181) (charged : Charged D s goal reader f)
    (a : List D.Action) (runs : D.executable s a) (ok : goal (D.run s a))
    (measured : D.totalPrice s a ≤ 178) : ProspectiveExecution D where
  initial := s
  goal := goal
  chosen := a
  chosen_executable := runs
  chosen_goal := ok
  optimal := by
    intro z h e
    obtain ⟨n, valid, paid⟩ := charged z h e
    have big : (181 : ℝ) ≤ n := by exact_mod_cast hard n valid
    linarith

/-- Same retained datum in the three runs. The common decoder receives
no free tag that changes the answer at any leaf. The physical input is
an actual path in that decoder, not the ability to test all other jobs
at the observed price. -/
theorem one_witness_three_clocks
    {reader : Ticket Q} {f : Q → Prop}
    (hard : Hard reader f 181)
    (lc mc hc lo mo ho : ℤ)
    (L : ∃ n : ℕ, Fits f reader n ∧ (n : ℤ) ≤ lc + lo + 3)
    (M : ∃ n : ℕ, Fits f reader n ∧ (n : ℤ) ≤ mc + mo + 3)
    (H : ∃ n : ℕ, Fits f reader n ∧ (n : ℤ) ≤ hc + ho + 3)
    (start l2 m2 m7 h7 h8 : ℤ)
    (bound : lo + mo + ho + (h8-start) + (l2-m2) + (m7-h7) ≤ 530) :
    2 ≤ lc - (l2-start) ∨ 2 ≤ mc - (m7-m2) ∨ 2 ≤ hc - (h8-h7) := by
  obtain ⟨p,lp,lc'⟩ := L
  obtain ⟨q,mq,mc'⟩ := M
  obtain ⟨r,hr,hc'⟩ := H
  have L' := hard p lp
  have M' := hard q mq
  have H' := hard r hr
  omega

open D0.Foundation.EmpiricalTheoryFactorization D0.Foundation.VerifiabilityNecessity
open D0.Foundation.VerificationCore

theorem one_archive {F : FutureExecution} {E : TheoryVerification F.futureEmpiricalTheory}
    {I : Type} {S : Set (I → F.Outcome)} [Fintype ↥S]
    (W : SigmaWitness E) (history : ↥S → List (F.State × E.protocol.Line))
    (position : I → ℕ) {exp : I → List F.Action} {obs : I → F.Test}
    (reads : Reads history position exp obs)
    (reader : Ticket (I × ↥S)) (large : allOrders ≤ Fintype.card ↥S + 79*maxCell) :
    ∃ x : ↥S, Hard reader (probe W history position x) 181 :=
  witness (b := 180) reader (separates W history position reads) (populous large)

#print axioms work_truncate
#print axioms truncation_preserves
#print axioms witness
#print axioms populous
#print axioms chosen_optimal
#print axioms one_witness_three_clocks
#print axioms one_archive

end D0.OneReader
