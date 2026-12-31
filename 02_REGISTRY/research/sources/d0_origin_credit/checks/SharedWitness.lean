import SharedDevice

/-!
The preparation selects an admissible path and two internal phases.
No external list of rates or future names is passed to the reader.
-/
noncomputable section
namespace D0.Origin.SingleBill
open D0.ScenePrice D0.Stationary D0.Far D0.Bias D0.Origin.Competition
open D0.Foundation.VerifiabilityNecessity D0.Foundation.EndogenousActionQuantum
open MeasureTheory Filter
open scoped Topology

variable {Ω : Type} {D : ProspectiveDynamics} {x : Run D Ω}
  {p r k : ℝ} {N K w d i n : ℕ} {C : ℕ → Prop} {W F : ℕ → ℕ} {P : VerificationProtocol}
  {z : Zone}
open D0.Meter D0.JointTest
variable {B u : ℕ} (a : Pulse.Plan B Ω)

theorem destinations (h : Scale p r k) (v : Ω) (u i n : ℕ) :
    ((run a h u).prefixAt i n v).map Prod.fst = Pulse.walk a v i n := by
  induction n generalizing i with
  | zero => rfl
  | succ n ih =>
    rw [Run.prefixAt]
    exact congrArg (List.cons (a.v v (i+1))) (ih (i+1))

variable [MeasurableSpace Ω] {μ : Measure Ω} {H : HistoryBook μ z} {T U : Ω → Ω}

structure Source (a : Pulse.Plan B Ω) (H : HistoryBook μ z) (T : Ω → Ω) (k : ℝ) where
  sync : Pulse.Rotates a (2*k) T
  stable : MeasurePreserving T μ μ
  phase : Measurable a.phase
  off : Measurable a.offset
  jumps : ∀ d, (H.frame d).jump = T^[d]
  read : (d : ℕ) → Vertex → List Vertex → Item d
  names : ∀ d v, read d (a.v v 0) (Pulse.walk a v 0 d) =
    ⟨(H.frame d).loc v,(H.frame d).run v⟩

variable {a}

theorem signal (h : Scale p r k) (given : Source a H T k) (u : ℕ) :
    Signal (run a h u) T μ := by
  have firstAt : starting (run a h u) = fun v => (Pulse.total a (2*k) u v 1:ℝ) := by
    funext v
    rw [← spent,D0.Bias.first]; rfl
  have pos : 0 < 2*k := by linarith [D0.Bias.strict h]
  refine ⟨replay (checked a h u),given.stable,?_,?_⟩
  · rw [firstAt]
    exact Pulse.observed pos given.phase given.off u
  · intro i v
    have bill := (run a h u).chain v 0 i 1
    rw [zero_add,D0.Bias.first,spent,spent,Pulse.rotate pos given.sync,Nat.cast_add] at bill
    rw [firstAt]
    exact (add_left_cancel bill).symm

def instrument (h : Scale p r k) (given : Source a H T k) (u : ℕ) :
    Instrument (run a h u) H T where
  signal := signal h given u
  time := given.jumps
  identify d q w := given.read d (q.point q.depth) (w.map Prod.fst)
  issued d v := by rw [destinations]; exact given.names d v

omit [MeasurableSpace Ω] in
theorem initial (a : Pulse.Plan B Ω) (h : Scale p r k) (v : Ω) (u t : ℕ) :
    (run a h u).here 0 v = (run a h t).here 0 v := by
  change Pulse.state a (2*k) u v 0 = Pulse.state a (2*k) t v 0
  simp only [Pulse.state,D0.Stationary.tape,min_zero,Pulse.zero]

theorem discount (h : Scale p r k) (given : Source a H T k) :
    ∃ b : Ω → ℝ, Measurable b ∧ (∀ v, b v + 1 = rate (run a h 6) 0 B v) ∧
      ∀ v, reusable (run a h 6) T 0 B b v := by
  let s := run a h 6
  let t := run a h 5
  let b := fun v => rate s 0 B v - 1
  have live := signal h given 6
  refine ⟨b,(published live 0 B).sub measurable_const,fun v => sub_add_cancel _ _,fun v => ?_⟩
  refine ⟨0,fun n => ⟨n,le_rfl,t.priceAt v 0 (B*n),?_,?_⟩⟩
  · obtain ⟨w,ok,done,cost⟩ := Competition.paid t v 0 (B*n)
    refine ⟨w,?_,?_,?_⟩
    · rw [initial a h v 6 5]; exact ok
    · rw [initial a h v 6 5]; exact done
    · rw [initial a h v 6 5]; exact cost
  · have eq := chunks live v 0 B n
    unfold chunk at eq
    simp only [b,s,t,chunk,Finset.sum_sub_distrib,Finset.sum_const,Finset.card_range,
      nsmul_eq_mul,mul_one,zero_add]
    rw [eq,spent,spent]
    simp only [Pulse.total,Pulse.many,Nat.cast_add,Nat.cast_mul]
    push_cast
    linarith

#print axioms D0.Origin.SingleBill.destinations
#print axioms D0.Origin.SingleBill.signal
#print axioms D0.Origin.SingleBill.initial
#print axioms D0.Origin.SingleBill.discount
end D0.Origin.SingleBill
