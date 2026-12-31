import PulseBound

/-!
The counterexample uses the original stationarity interface.
One common shift changes the two phases and the named word, with
no look-ahead into a future order or the old random text.
-/
noncomputable section
namespace D0.Origin.Pulse
open D0.ScenePrice D0.Meter D0.Stationary D0.Far D0.Bias D0.Origin.Competition
open D0.Foundation.VerifiabilityNecessity D0.Foundation.EndogenousActionQuantum
open MeasureTheory Filter

variable {Ω : Type} {p r k : ℝ} {B : ℕ} {a : Plan B Ω} {Y : Ω → Ω}

structure Rotates (a : Plan B Ω) (k : ℝ) (Y : Ω → Ω) : Prop where
  phase : ∀ x i, a.phase (Y^[i] x) + ⌊a.phase x + k*i⌋₊ = a.phase x + k*i
  offset : ∀ x i, a.offset (Y^[i] x) = (a.offset x+i)%B

theorem rotate (pos : 0 < k) (sync : Rotates a k Y) (u : ℕ) (x : Ω) (i n : ℕ) :
    total a k u x (i+n) = total a k u x i + total a k u (Y^[i] x) n := by
  have period := Nat.lt_of_le_of_lt (Nat.zero_le _) (a.early x)
  have eq : a.phase x + k*((i+n:ℕ):ℝ) =
      (a.phase (Y^[i] x) + k*n) + (⌊a.phase x + k*i⌋₊:ℝ) := by
    rw [Nat.cast_add]; linarith [sync.phase x i]
  have cnt : hits a x (i+n) = hits a (Y^[i] x) n + hits a x i := by
    unfold hits
    rw [sync.offset,← Nat.add_assoc,← Nat.add_mul_div_left _ _ period,
      Nat.add_right_comm ((a.offset x+i)%B),Nat.mod_add_div]
  have nn : 0 ≤ a.phase (Y^[i] x) + k*n := by have := a.nonneg (Y^[i] x); positivity
  unfold total
  rw [eq,Nat.floor_add_natCast nn,cnt,Nat.mul_add]
  omega

theorem add (h : Scale p r k) (sync : Rotates a k Y) (u : ℕ) (x : Ω) (i n : ℕ) :
    total a k u x (i+n) = total a k u x i + total a k u (Y^[i] x) n :=
  rotate (D0.Bias.strict h) sync u x i n

variable [MeasurableSpace Ω] {μ : Measure Ω}

theorem observed (pos : 0 < k) (phase : Measurable a.phase)
    (off : Measurable a.offset) (u : ℕ) :
    Measurable (fun x => (total a k u x 1:ℝ)) := by
  have m : Measurable (fun x => ⌊a.phase x + k*(1:ℕ)⌋₊) := by
    apply measurable_to_countable'
    intro n
    have m1 : Measurable (fun x => a.phase x + k*(1:ℕ)) := phase.add measurable_const
    have eq : (fun x => ⌊a.phase x + k*(1:ℕ)⌋₊) ⁻¹' {n} =
        (fun x => a.phase x + k*(1:ℕ)) ⁻¹' Set.Ico n ((n:ℝ)+1) := by
      ext x
      exact Nat.floor_eq_iff (show 0 ≤ a.phase x + k*(1:ℕ) by
        have := a.nonneg x; positivity)
    rw [eq]
    exact m1 measurableSet_Ico
  have t : Measurable (fun x => u*hits a x 1) :=
    (measurable_of_countable (fun i : ℕ => u*((i+1)/B))).comp off
  exact (measurable_of_countable (fun i : ℕ => (i:ℝ))).comp (m.add t)

theorem signal (h : Scale p r k) (sync : Rotates a k Y) (stable : MeasurePreserving Y μ μ)
    (phase : Measurable a.phase) (off : Measurable a.offset) (u : ℕ) :
    Signal (line a h u) Y μ := by
  have firstAt : starting (line a h u) = fun x => (total a k u x 1:ℝ) := by
    funext x
    rw [← ledger,D0.Bias.first]; rfl
  refine ⟨checked _ h _,stable,?_,?_⟩
  · rw [firstAt]
    exact observed (D0.Bias.strict h) phase off u
  · intro i x
    have bill := (line a h u).chain x 0 i 1
    rw [zero_add,D0.Bias.first,ledger,ledger,add h sync,Nat.cast_add] at bill
    rw [firstAt]
    exact (add_left_cancel bill).symm

/-- Reading only destinations is insensitive to the surcharge. -/
def walk (a : Plan B Ω) (x : Ω) (i : ℕ) : ℕ → List Vertex
  | 0 => []
  | n+1 => a.v x (i+1) :: walk a x (i+1) n

omit [MeasurableSpace Ω] in
theorem destinations (a : Plan B Ω) (h : Scale p r k) (x : Ω) (u i n : ℕ) :
    ((line a h u).prefixAt i n x).map Prod.fst = walk a x i n := by
  induction n generalizing i with
  | zero => rfl
  | succ n ih =>
    rw [Run.prefixAt]
    exact congrArg (List.cons (a.v x (i+1))) (ih (i+1))

def instrument {z : Zone} {H : HistoryBook μ z} (h : Scale p r k)
    (sync : Rotates a k Y) (stable : MeasurePreserving Y μ μ)
    (phase : Measurable a.phase) (off : Measurable a.offset)
    (jumps : ∀ d, (H.frame d).jump = Y^[d])
    (read : (d : ℕ) → Vertex → List Vertex → Item d)
    (names : ∀ d x, read d (a.v x 0) (walk a x 0 d) =
      ⟨(H.frame d).loc x,(H.frame d).run x⟩) (u : ℕ) :
    Instrument (line a h u) H Y where
  signal := signal h sync stable phase off u
  time := jumps
  identify d q w := read d (q.point q.depth) (w.map Prod.fst)
  issued d x := by rw [destinations]; exact names d x

theorem discount (h : Scale p r k) (v : Signal (line a h 3) Y μ) :
    ∃ b : Ω → ℝ, Measurable b ∧ (∀ x, b x + 1 = rate (line a h 3) 0 B x) ∧
      ∀ x, reusable (line a h 3) Y 0 B b x := by
  let s := line a h 3
  let t := line a h 2
  let b := fun x => rate s 0 B x - 1
  refine ⟨b,(published v 0 B).sub measurable_const,fun x => sub_add_cancel _ _,fun x => ?_⟩
  refine ⟨0,fun n => ⟨n,le_rfl,t.priceAt x 0 (B*n),?_,?_⟩⟩
  · have eq := (repeatable a h x n).1
    obtain ⟨w,ok,answer,cost⟩ := Competition.paid t x 0 (B*n)
    refine ⟨w,?_,?_,?_⟩
    · rw [eq]; exact ok
    · rw [eq]; exact answer
    · rw [eq]; exact cost
  · have eq := chunks v x 0 B n
    unfold chunk at eq
    simp only [b,chunk,Finset.sum_sub_distrib,Finset.sum_const,Finset.card_range,
      nsmul_eq_mul,mul_one,zero_add]
    rw [eq,(repeatable a h x n).2.1,add_sub_cancel_right]

#print axioms D0.Origin.Pulse.rotate
#print axioms D0.Origin.Pulse.add
#print axioms D0.Origin.Pulse.observed
#print axioms D0.Origin.Pulse.signal
#print axioms D0.Origin.Pulse.destinations
#print axioms D0.Origin.Pulse.discount
end D0.Origin.Pulse
