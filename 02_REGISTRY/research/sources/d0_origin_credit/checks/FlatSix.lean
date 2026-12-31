import SixTape

/-!
Converse control at the same scale. Use the ordinary complete Fibonacci
tree, whose leaves have one of two adjacent lengths. Even an arbitrary
string of observed orders can pass the origin test on a 40-tick cycle.
-/
noncomputable section
namespace D0.Origin.Blind
open D0.ScenePrice D0.Bias D0.JointTest D0.OneReader D0.Stationary D0.Far
open D0.Foundation.VerifiabilityNecessity MeasureTheory Filter
open scoped Classical

variable {A : Type}

/-- The same two smaller subtrees as the original full_tree, retaining
a lower bound on *each* admissible route through the tree. -/
theorem flat (b : ℕ) (f : ℕ → A → Prop) :
    ∃ t : Ticket A, t.work ≤ b ∧ (∀ i < Nat.fib (b+1), Fits (f i) t b) ∧
      ∀ g k, Fits g t k → b ≤ k+1 := by
  induction b using Nat.twoStepInduction generalizing f with
  | zero =>
    refine ⟨.stop (f 0),le_rfl,fun i hi => ?_,by intros; omega⟩
    norm_num at hi
    simp [Fits,hi]
  | one =>
    refine ⟨.stop (f 0),Nat.zero_le _,fun i hi => ?_,by intros; omega⟩
    norm_num at hi
    simp [Fits,hi]
  | more b short long =>
    obtain ⟨l,c,all,low⟩ := long f
    obtain ⟨r,d,rest,high⟩ := short (fun i => f (Nat.fib (b+2)+i))
    refine ⟨.fork l r,by simp only [Ticket.work,max_le_iff]; omega,?_,?_⟩
    · intro i hi
      by_cases e : i < Nat.fib (b+2)
      · exact Or.inl ⟨by omega,all i e⟩
      · rw [show b+2+1=b+1+2 by omega,Nat.fib_add_two,show b+1+1=b+2 by omega] at hi
        exact Or.inr ⟨by omega,by
          simpa only [Nat.add_sub_of_le (Nat.le_of_not_gt e)] using rest (i-Nat.fib (b+2)) (by omega)⟩
    · intro g k paid
      rw [Fits] at paid
      rcases paid with ⟨_,x⟩|⟨_,x⟩
      · have := low g _ x; omega
      · have := high g _ x; omega

theorem dictionary : ∃ t, compact t ∧ ∀ s g k, Fits g (t s) k → 39 ≤ k := by
  have build (s : Zone) : ∃ t : Ticket (Packet 3 (steps 1) s),
      (t.work ≤ 40 ∧ ∀ u, Fits (fun q => u=q) t 40) ∧ ∀ g k, Fits g t k → 39 ≤ k := by
    let e := (sixWords s).trans (number 6 s)
    let f := fun i => if hi : i < entries 6 s then (fun q => e.symm ⟨i,hi⟩ = q) else fun _ => False
    obtain ⟨t,c,all,b⟩ := flat 40 f
    refine ⟨t,⟨c,fun u => ?_⟩,fun g k yes => by have := b g k yes; omega⟩
    have cap := D0.ScenePrice.fits s 6
    rw [(MeterLaw.prices s).2.2] at cap
    simpa [f] using all (e u).val (lt_of_lt_of_le (Fin.isLt _) cap)
  choose t yes using build
  exact ⟨t,fun s => (yes s).1,fun s => (yes s).2⟩

variable {Ω R : Type} [MeasurableSpace Ω] [MeasurableSpace R] {μ : Measure Ω}
  {P : VerificationProtocol} {a : Shipping 3 1 Ω} {slots : Ω → ℕ → ℝ} {t : Dictionary 3 1}

omit [MeasurableSpace Ω] in
/-- The fifth answer costs at least 205 ticks in total. -/
theorem fifth (small : compact t) (deep : ∀ s g k, Fits g (t s) k → 39 ≤ k)
    (y : Ω) (late : slots y 4 < 205) : ¬ a.Replay t y 4 (slots y) := by
  have ok (s) : Knows (t s) := fun u => ⟨_,(small s).2 u⟩
  intro replay
  have all := (a.ledger t ok slots y 4).mp replay
  have paid : ((∑ j ∈ Finset.range (4+1), a.fees t ok y j:ℕ):ℝ) ≤ slots y 4 :=
    all _ (List.mem_map.mpr ⟨4,List.mem_range.mpr (by decide),rfl⟩)
  have lower (i : ℕ) : 41 ≤ a.fees t ok y i :=
    Nat.add_le_add_right (deep _ _ _ (Nat.find_spec (ok _ _))) 2
  have cost : 205 ≤ ∑ j ∈ Finset.range (4+1), a.fees t ok y j := by
    simpa using Finset.sum_le_sum (s:=Finset.range (4+1)) (fun j _ => lower j)
  exact late.not_ge ((show (205:ℝ) ≤ _ by exact_mod_cast cost).trans paid)

theorem both (V : VerificationContract P) (a : Shipping 3 1 Ω)
    (ν : Measure R) (draw : R → List Bool) :
    ∃ t, compact t ∧ ∀ slots : Ω → ℕ → ℝ, (∀ᵐ y ∂μ, slots y 4 < 205) →
      (monitor a t slots).sound t slots μ ν draw P := by
  obtain ⟨t,small,deep⟩ := dictionary
  refine ⟨t,small,fun slots time => monitor_ok a t slots ν draw V
    (fun s u => ⟨_,(small s).2 u⟩) ?_⟩
  filter_upwards [time] with y late
  exact ⟨4,fifth small deep y late⟩

#print axioms D0.Origin.Blind.flat
#print axioms D0.Origin.Blind.dictionary
#print axioms D0.Origin.Blind.fifth
#print axioms D0.Origin.Blind.both
end D0.Origin.Blind
