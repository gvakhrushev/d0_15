import FarApply

/-! Consume the measured equality in the original prospective problem. -/
noncomputable section
open MeasureTheory Filter
namespace D0.Far.Run
open D0.Foundation.EndogenousActionQuantum

variable {D : ProspectiveDynamics} {Ω : Type} (s : Run D Ω)

def balance (x : Ω) (i d n : ℕ) : Prop :=
  D.totalPrice (s.here i x) (s.prefixAt i d x) + s.quote (i+d) n x =
    (s.quote i (d+n) x : ℝ)

/-- The entire saving made by any alternative must reappear in the
rest of the bill, even if the alternative ends at a different state. -/
theorem transfer {x : Ω} {i d n : ℕ} (h : s.balance x i d n)
    (w v : List D.Action)
    (ok : D.executable (s.here i x) w)
    (live : D.executable (D.run (s.here i x) w) v)
    (answer : s.goal (s.here i x) (d+n) (D.run (D.run (s.here i x) w) v)) :
    D.totalPrice (s.here i x) (s.prefixAt i d x) - D.totalPrice (s.here i x) w ≤
      D.totalPrice (D.run (s.here i x) w) v - s.quote (i+d) n x := by
  have full := s.against i (d+n) x (w++v)
    ((D.executable_append _ w v).mpr ⟨ok,live⟩) (by rw [D.run_append]; exact answer)
  rw [D.totalPrice_append] at full
  unfold balance at h
  linarith

/-- For a fixed short task, replace neither the starting state nor its
goal. Only the independently guaranteed follow-up is used for rivals. -/
def still_short {x : Ω} {i d n : ℕ} (h : s.balance x i d n)
    (follow : ∀ w, D.executable (s.here i x) w →
      s.goal (s.here i x) d (D.run (s.here i x) w) →
      ∃ v, D.executable (D.run (s.here i x) w) v ∧
        s.goal (s.here i x) (d+n) (D.run (D.run (s.here i x) w) v) ∧
        D.totalPrice (D.run (s.here i x) w) v ≤ s.quote (i+d) n x) :
    ProspectiveExecution D where
  initial := s.here i x
  goal := s.goal (s.here i x) d
  chosen := s.prefixAt i d x
  chosen_executable := (s.observed i d x).1
  chosen_goal := by rw [(s.observed i d x).2.1]; exact (s.observed i d x).2.2
  optimal := by
    intro w ok g
    obtain ⟨v,go,a,cheap⟩ := follow w ok g
    have := s.transfer h w v ok go a
    linarith

def long_order {x : Ω} {i d n : ℕ} (h : s.balance x i d n)
    (v : List D.Action)
    (ok : D.executable (s.here (i+d) x) v)
    (g : s.goal (s.here (i+d) x) n (D.run (s.here (i+d) x) v))
    (price : D.totalPrice (s.here (i+d) x) v = s.quote (i+d) n x) :
    ProspectiveExecution D where
  initial := s.here i x
  goal := s.goal (s.here i x) (d+n)
  chosen := s.prefixAt i d x ++ v
  chosen_executable := by
    rw [D.executable_append,(s.observed i d x).2.1]
    exact ⟨(s.observed i d x).1,ok⟩
  chosen_goal := by
    rw [D.run_append,(s.observed i d x).2.1]
    exact s.inherit_task i d n x _ g
  optimal := by
    intro w go result
    rw [D.totalPrice_append,(s.observed i d x).2.1,price]
    exact h.le.trans (s.against i (d+n) x w go result)

/- One prospective goal is the original long task. No extra test is
imposed on its alternatives. The prefix is the actual observed history. -/
variable [MeasurableSpace Ω] {μ : Measure Ω} [IsProbabilityMeasure μ] {k C : ℝ}

theorem prospective (law : Evidence s μ k C) :
    ∀ᵐ x ∂μ, ∀ i d, ∀ᶠ n in atTop,
      ∃ (E : ProspectiveExecution D) (v : List D.Action),
        E.initial = s.here i x ∧ E.goal = s.goal (s.here i x) (d+n) ∧
        E.chosen = s.prefixAt i d x ++ v ∧
        D.executable (s.here (i+d) x) v ∧
        s.goal (s.here (i+d) x) n (D.run (s.here (i+d) x) v) ∧
        D.totalPrice (s.here (i+d) x) v = s.quote (i+d) n x := by
  filter_upwards [s.settle law] with x all
  intro i d
  filter_upwards [all i d] with n h
  obtain ⟨v,ok,g,price⟩ := s.quoted (i+d) n x
  exact ⟨s.long_order (i:=i) (d:=d) (n:=n) (x:=x) h v ok g price, v,
    rfl,rfl,rfl,ok,g,price⟩

#print axioms transfer
#print axioms still_short
#print axioms long_order
#print axioms prospective
end D0.Far.Run
