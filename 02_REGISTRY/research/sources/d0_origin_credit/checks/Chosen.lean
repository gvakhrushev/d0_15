import Six

/-!
The first actual action starts an optimum for the pre-specified depth
six, for every allowed five-step named continuation. The same theorem
rules out a cheaper current action keeping the full five-step budget.
-/
noncomputable section
namespace D0.Origin.MeterLaw
open D0.ScenePrice D0.Meter D0.Foundation.EndogenousActionQuantum
open D0.Foundation.VerifiabilityNecessity D0.Bias D0.Stationary D0.Far
open MeasureTheory Filter

/-- Even at the first cut. Every competitor must actually enter the
old meter, which enforces solvency from its first action. -/
theorem cost_bound {q : Tape} {w : List Move} {n : ℕ}
    (pos : 0 < n) (go : device.executable q w) (endAt : q.depth+n ≤ (finish q w).depth) :
    (later q n:ℝ) ≤ device.totalPrice q w ∧ solventAt (finish q w) := by
  cases w with
  | nil => rw [begin_here] at endAt; omega
  | cons m w =>
    have paid : solventAt (post q m) := post_solvent (q:=q) (m:=m) go.1
    refine ⟨?_,solvent w paid go.2⟩
    obtain ⟨j,rfl⟩ := Nat.exists_eq_add_of_le pos
    have depth : (post q m).depth+j ≤ (finish (post q m) w).depth := by
      change q.depth+1+j ≤ (finish q (m::w)).depth
      rwa [add_assoc]
    have a : (later (post q m) j : ℝ) ≤ device.totalPrice (post q m) w :=
      lower (l:=w) paid go.2 depth
    change (later q (1+j):ℝ) ≤ (m.2:ℝ) + device.totalPrice (post q m) w
    have b : later q (1+j) ≤ m.2 + later (post q m) j := by
      rw [recursion]; exact le_max_left _ _
    exact (show (later q (1+j):ℝ) ≤ m.2 + (later (post q m) j:ℝ)
      by exact_mod_cast b).trans (add_le_add_right a _)

/-- Budget demanded by a *fixed* announced later check. A rival may
change the path, final state, length, clock and distribution of work. -/
theorem old_right {q : Tape} {w : List Move} {d n b : ℕ}
    (pos : 0 < d) (go : device.executable q w)
    (ready : service q d (D0.Meter.single n b) (finish q w)) :
    (later q (d+n):ℝ) ≤ device.totalPrice q w + b := by
  obtain ⟨l,ok,hit,cost⟩ := ready.2 n b ⟨rfl,rfl⟩
  have endAt : q.depth+(d+n) ≤ (finish q (w++l)).depth := by
    rw [show finish q (w++l) = finish (finish q w) l from device.run_append _ _ _,← add_assoc]
    exact hit
  have a := (cost_bound (by omega) ((device.executable_append q w l).mpr ⟨go,ok⟩) endAt).1
  rw [device.totalPrice_append] at a
  exact a.trans (add_le_add_right cost _)

theorem path (q : Tape) (n : ℕ) :
    ∃ v, q.point q.depth = v 0 ∧ request v n := by
  have edge : ∃ w : Vertex, (q.point q.depth).1 ≠ w.1 := by
    by_cases h : (q.point q.depth).1 = Zone.a
    · exact ⟨y,by rw [h]; intro e; cases e⟩
    · exact ⟨x,h⟩
  obtain ⟨w,diff⟩ := edge
  exact ⟨walk _ w,rfl,fun i _ => walks diff i⟩

theorem offers {q r : Tape} {d : ℕ} (seen : q.depth+d = r.depth) (paid : solventAt r)
    (j : ℕ) : service q d (D0.Meter.single j (later r j)) r := by
  refine ⟨seen.le,?_⟩
  rintro n b ⟨rfl,rfl⟩
  obtain ⟨v,root,path⟩ := MeterLaw.path r n
  obtain ⟨ok,endAt⟩ := live paid root path
  exact ⟨_,ok,by rw [seen]; exact endAt.count.ge,(attained paid root path).le⟩

/-- One pre-registered frontier point, selected for comparison through
its posted budget. Existence of such a test is not selection of a budget. -/
theorem tight {q : Tape} {w : List Move} {d n : ℕ}
    (pos : 0 < d) (go : device.executable q w)
    (depth : q.depth+d = (finish q w).depth)
    (price : device.totalPrice q w + (later (finish q w) n:ℝ) = later q (d+n)) :
    ∃ E : ProspectiveExecution device, E.initial = q ∧ E.chosen = w ∧
      E.goal = service q d (D0.Meter.single n (later (finish q w) n)) := by
  have paid := (cost_bound pos go depth.le).2
  refine ⟨⟨q,_,w,go,offers depth paid n,?_⟩,rfl,rfl,rfl⟩
  intro other ok answer
  exact le_of_add_le_add_right (price.le.trans (old_right pos ok answer))

/-- One optimal completion for each prescribed continuation. The
physical execution is not asserted to follow this plan beyond step one. -/
theorem complete {q : Tape} {w : List Move} {d n : ℕ}
    (pos : 0 < d) (go : device.executable q w)
    (depth : q.depth+d = (finish q w).depth)
    (price : device.totalPrice q w + (later (finish q w) n:ℝ) = later q (d+n))
    {v : ℕ → Vertex} (start : (finish q w).point (finish q w).depth = v 0)
    (route : request v n) :
    ∃ E : ProspectiveExecution device, E.initial = q ∧
      E.goal = (fun r : Tape => q.depth+(d+n) ≤ r.depth) ∧
      E.chosen = w ++ plan (finish q w) v n := by
  let l := plan (finish q w) v n
  have paid := (cost_bound pos go depth.le).2
  obtain ⟨ok,endAt⟩ := live paid start route
  refine ⟨⟨q,_,w++l,(device.executable_append q w l).mpr ⟨go,ok⟩,?_,?_⟩,rfl,rfl,rfl⟩
  · change q.depth+(d+n) ≤ (finish q (w++l)).depth
    rw [show finish q (w++l) = finish (finish q w) l from device.run_append _ _ _,
      ← add_assoc,depth]
    exact endAt.count.ge
  · intro other allowed goal
    have a := (cost_bound (by omega : 0 < d+n) allowed goal).1
    have b : device.totalPrice q (w++l) = later q (d+n) := by
      rw [show device.totalPrice q (w++l) = device.totalPrice q w +
        device.totalPrice (finish q w) l from device.totalPrice_append _ _ _]
      unfold l
      rw [attained paid start route]
      exact price
    exact b.le.trans a

variable {Ω : Type} {s : Run device Ω} {p r k : ℝ} {Y : Ω → Ω}
  [MeasurableSpace Ω] {μ : Measure Ω} [IsProbabilityMeasure μ] {P : VerificationProtocol}

/-- Simultaneously for every cut and every permissible name of the
five future moves. The six-step comparison is fixed before the run. -/
theorem realized (h : Scale p r k) (V : VerificationContract P)
    (v : Signal s Y μ) (probes : Probes s μ P r k Y) :
    ∀ᵐ a ∂μ, ∀ i : ℕ, let q := s.here i a
                       let e := s.here (i+1) a
                       let w : List Move := s.step i a
                       (∃ E : ProspectiveExecution device, E.initial = q ∧ E.chosen = w ∧
                         E.goal = service q 1 (D0.Meter.single 5 (later e 5))) ∧
                       (∀ u, e.point e.depth = u 0 → request u 5 →
                         ∃ E : ProspectiveExecution device, E.initial = q ∧
                         E.goal = (fun r : Tape => q.depth+6 ≤ r.depth) ∧
                         E.chosen = w ++ plan e u 5) := by
  filter_upwards [observed_six h V v probes,v.all h V probes] with a f clock
  intro i
  obtain ⟨m,_,_,_,arrived⟩ := single s a i v.tests (Work.seven h v clock i)
  have last : finish (s.here i a) (s.step i a) = s.here (i+1) a := s.endAt i a
  have depth : (s.here i a : Tape).depth + 1 = (finish (s.here i a) (s.step i a)).depth := by
    rw [last,arrived]; rfl
  have price : device.totalPrice (s.here i a) (s.step i a) +
      (later (finish (s.here i a) (s.step i a)) 5:ℝ) = later (s.here i a) (1+5) := by
    rw [last,s.paid,show 1+5=6 by rfl]
    exact_mod_cast f i
  dsimp only
  rw [← last]
  exact ⟨tight (by decide) (s.live i a) depth price,
    fun _ start route => complete (by decide) (s.live i a) depth price start route⟩

#print axioms D0.Origin.MeterLaw.cost_bound
#print axioms D0.Origin.MeterLaw.old_right
#print axioms D0.Origin.MeterLaw.path
#print axioms D0.Origin.MeterLaw.offers
#print axioms D0.Origin.MeterLaw.tight
#print axioms D0.Origin.MeterLaw.complete
#print axioms D0.Origin.MeterLaw.realized
end D0.Origin.MeterLaw
