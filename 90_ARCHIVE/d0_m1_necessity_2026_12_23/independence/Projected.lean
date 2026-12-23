import SignalFinish

/-! A clarification of the projection hypothesis. Only one old nonzero
response is required. The *same* finite transition must be the map that
projects the later probability. A bypass would change this map. -/
namespace D0.Independent
open Filter Topology
open scoped Classical BigOperators
noncomputable section

namespace Flag

/-- The listener may be biased. true denotes the negative orientation. -/
def carry (v : Flag) (f : Bool → ℝ) (i : Bool) :=
  let m := v.b + Order.spin i * v.c
  ((1+m)*f false + (1-m)*f true)/2

def projects (v : ℕ → Flag) :=
  ∃ k : ℕ, ∃ f : ℕ → Bool → ℝ, f 0 false ≠ f 0 true ∧
    (∀ j i, f j i ∈ Set.Icc (0:ℝ) 1) ∧
    ∀ j i, f j i = (v (j+k)).carry (f (j+1)) i

theorem old {v : ℕ → Flag} (h : projects v) :
    Relay.remembers (fun n => (v n).c) := by
  obtain ⟨k,f,d,b,a⟩ := h
  refine ⟨k,fun i => f i false - f i true,sub_ne_zero.mpr d,fun i => ?_,fun i => ?_⟩
  · exact abs_le.mpr ⟨by linarith [(b i false).1,(b i true).2],
      by linarith [(b i false).2,(b i true).1]⟩
  dsimp only
  rw [a i false,a i true]
  simp [carry,Order.spin]
  ring

theorem lift {v : ℕ → Flag} (h : ∀ n, (v n).b = 0)
    (a : Relay.remembers (fun n => (v n).c)) : projects v := by
  obtain ⟨k,f,d,b,r⟩ := (Relay.old_question _).mpr a
  refine ⟨k,f,d,b,fun j i => ?_⟩
  rw [r j i]
  cases i <;> simp [carry,Order.spin,h,Relay.pull]
  ring

end Flag

namespace Layout
variable {I : Type} [Fintype I] {x : I → ℝ} {v : Volume I x}
  (b : Layout v) (p : v.Plan)

/-- Mean zero is a fair answer after erasure, not discarding an input. -/
def balanced : b.Listener where
  f r y := if b.free p r then (b.decoder p).f r y else 0
  bounded r z := by
    split
    · exact (b.decoder p).bounded r z
    norm_num

theorem unbiased : (b.flag p (b.balanced p)).b = 0 := by
  have eq (r : b.Draw) : b.biasAt p (b.balanced p) r = 0 := by
    by_cases h : b.free p r
    · obtain ⟨j⟩ := b.settings
      have m : (𝔼 a : b.Start, Marks.sign a) = 0 := by
        simpa using Marks.cancel j (fun _ => 1) (fun _ => rfl)
      simp only [biasAt,balanced,if_pos h,b.read p h,m]
    simp [biasAt,balanced,h]
  change (𝔼 r, b.biasAt p (b.balanced p) r) = 0
  simp [eq]

theorem balance : (b.flag p (b.balanced p)).c = b.available p := by
  change b.coefficient p (b.balanced p) = _
  rw [← b.optimal p]
  refine Finset.expect_congr rfl fun r _ => ?_
  by_cases h : b.free p r
  · simp [signalAt,balanced,h]
  rw [b.lost p _ _ h,b.lost p _ _ h]

end Layout

namespace Signal
variable {J : ℕ → Type} [∀ n, Fintype (J n)] {y : ∀ n, J n → ℝ}
  {z : ∀ n, Volume (J n) (y n)} (e : ∀ n, Layout (z n))

def continues :=
  ∃ (p : ∀ n, (z n).Plan) (f : ∀ n, (e n).Listener),
    Flag.projects (fun n => (e n).flag (p n) (f n))

theorem serial (p : ∀ n, (z n).Plan) (f : ∀ n, (e n).Listener)
    (h : Relay.remembers (fun n => (e n).coefficient (p n) (f n))) :
    Summable (fun n => (z n).load) := by
  let c := fun n => (e n).coefficient (p n) (f n)
  have t : Summable (fun n => 1-|c n|) := Relay.necessary
    (fun n => sub_nonneg.mpr ((e n).flag (p n) (f n)).power)
    (fun n => by change |c n| ≤ 1-(1-|c n|); linarith) h
  obtain ⟨N,w⟩ := eventually_atTop.mp
    (t.tendsto_atTop_zero.eventually (gt_mem_nhds (by norm_num : (0:ℝ) < 1/2)))
  refine (summable_nat_add_iff N).mp ?_
  apply Summable.of_nonneg_of_le (fun n => by unfold Volume.load; positivity) _
    ((summable_nat_add_iff N).mpr (t.mul_left 2))
  intro n
  let i := n+N
  have k : 1 - |c i| < 1/2 := w i (Nat.le_add_left N n)
  have d : |c i| * (z i).load ≤ 1 - |c i| := (e i).variation _ _
  have a : 0 ≤ (z i).load := by unfold Volume.load; positivity
  change (z i).load ≤ 2*(1-|c i|)
  nlinarith only [k,d,a]

theorem series : continues e ↔ Summable (fun n => (z n).load) := by
  constructor
  · rintro ⟨p,f,h⟩
    exact serial e p f (Flag.old h)
  intro h
  choose p sorted using fun n i => ((z n).probe i).load
  let f := fun n => (e n).balanced (p n)
  refine ⟨p,f,Flag.lift (fun i => (e i).unbiased _) ?_⟩
  refine Relay.enough (fun n => by unfold Volume.load; positivity) (fun n => ?_) h
  simpa only [f,Layout.balance] using sub_le_comm.mp ((e n).cover (p n) (sorted n))

theorem stable (h : continues e) : Volume.robust z :=
  (Volume.threshold z).mpr ((series e).mp h).tendsto_atTop_zero

end Signal
end
end D0.Independent
