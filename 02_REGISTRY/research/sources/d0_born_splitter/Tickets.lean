import Digits

/-!
A finite input to the decision procedure and a finite list of already
settled tickets. A ticket certifies an outcome even if the rest have yet
to answer. Completeness only concerns their total, not the distribution.
-/
set_option autoImplicit false
noncomputable section
open Filter Topology Finset
namespace D0Audit.Splitter

variable {I H : Type} {t p : ℝ}

def budget (n : ℕ) := (2 * 3^n : ℕ)^2

/-- The procedure may use the entire finite record. The bare command
history, timing, or exact amplitudes do not enter its count. -/
abbrev Tickets (I : Type) := ℕ → (I → ℤ × ℤ) → I → ℕ

def paid (A : Tickets I) (n : ℕ) (z : I → ℂ) (i : I) : ℝ :=
  (A n (record n z) i : ℝ) / (budget n : ℝ)

def Full [Fintype I] (A : Tickets I) (z : I → ℂ) : Prop :=
  ∀ ε : ℝ, 0 < ε → ∃ n, 1 - ε ≤ ∑ i, paid A n z i

namespace Device
variable [Fintype I] {D : Device I H} {A : Tickets I} {u : H}

/-- A paid ticket cannot be reassigned on an execution with that record.
Each such statement is a lower bound, on the full set of trials. -/
def Honors (D : Device I H) (A : Tickets I) : Prop :=
  ∀ (w : H) (n : ℕ) (i : I), paid A n (D.amp w) i ≤ D.out w i

theorem Honors.capped (ok : D.Honors A) (w : H) (n : ℕ) :
    ∑ i, paid A n (D.amp w) i ≤ 1 :=
  (sum_le_sum (fun i _ => ok w n i)).trans_eq (D.one w)

theorem Honors.read (ok : D.Honors A) (all : Full A (D.amp u))
    (h : ∀ j, IntegralPair (D.amp u j)) : D.Reads u := by
  classical
  choose k hk using (fun m : ℕ => all (1 / ((m:ℝ) + 1)) (by positivity))
  intro i
  let yes (m : ℕ) := paid A (k m) (D.amp u) i
  let no (m : ℕ) := ∑ j ∈ univ.erase i, paid A (k m) (D.amp u) j
  refine ⟨yes, no, ?_, ?_⟩
  · have lim : Tendsto (fun m : ℕ => 1 - 1 / ((m:ℝ) + 1)) atTop (𝓝 1) := by
      simpa using (tendsto_const_nhds (x := (1:ℝ))).sub tendsto_one_div_add_atTop_nhds_zero_nat
    have total (m : ℕ) : yes m + no m = ∑ j, paid A (k m) (D.amp u) j :=
      add_sum_erase _ (paid A (k m) (D.amp u)) (mem_univ i)
    exact tendsto_of_tendsto_of_tendsto_of_le_of_le lim tendsto_const_nhds
      (fun m => (hk m).trans_eq (total m).symm)
      (fun m => (total m).trans_le (ok.capped u (k m)))
  intro m
  obtain ⟨ρ, pos, fixed⟩ := same_record h (k m)
  refine ⟨ρ, pos, fun w near => ?_⟩
  have bound (j : I) : paid A (k m) (D.amp u) j ≤ D.out w j := by
    have e := ok w (k m) j
    unfold paid at e
    rwa [fixed _ near] at e
  refine ⟨bound i, le_sub_iff_add_le.mpr ?_⟩
  calc
    no m + D.out w i ≤ (∑ j ∈ univ.erase i, D.out w j) + D.out w i :=
      add_le_add_left (sum_le_sum (fun j _ => bound j)) _
    _ = 1 := (sum_erase_add _ _ (mem_univ i)).trans (D.one w)

variable [DecidableEq I]

theorem Honors.word (ok : D.Honors A) (G : D.Golden t p)
    {a : I} (h : Made t p a (D.amp u)) (all : Full A (D.amp u)) : D.Reads u :=
  ok.read all (h.integral G.root G.square)

namespace Routing
variable (r : D.Routing t p)

theorem made_start : Made t p r.a (D.amp r.start) :=
  (funext r.initial).symm ▸ Made.basis

theorem made_tie : Made t p r.a (D.amp r.tie) := by
  rw [r.second, r.first]
  exact (r.made_start.gate r.ab).gate r.ac

theorem made_finish : Made t p r.a (D.amp r.finish) := by
  rw [r.fourth, r.third]
  exact (r.made_tie.gate r.bc.symm).gate r.ab

/-- The transfer starts with a preparation and commands. Only total
settlement, not the split of tickets, is needed at the four tested stops. -/
theorem square_by_tickets (G : D.Golden t p) (ok : D.Honors A)
    (s : Full A (D.amp r.start)) (f : Full A (D.amp r.finish)) (m : Full A (D.amp r.tie))
    (yes : D.out r.start r.a = 1) (order : D.out r.tie r.a ≤ D.out r.tie r.b)
    (word : Made t p r.a (D.amp u)) (done : Full A (D.amp u)) (j : I) :
    D.out u j = ‖D.amp u j‖ ^ 2 :=
  r.square_from_one_comparison G (ok.word G r.made_start s) (ok.word G r.made_finish f)
    (ok.word G r.made_tie m) yes order (ok.word G word done) j

end Routing
end Device
end D0Audit.Splitter
