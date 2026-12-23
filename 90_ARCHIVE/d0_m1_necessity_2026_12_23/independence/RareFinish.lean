import Reserve

/-! Sporadic inspections may leave arbitrarily many levels uncontrolled.
The upper row estimate, separately from the lower estimate, is what
recovers stationarity at *every* late resolution. -/
namespace D0.Independent
open Filter Topology D0.GRFinish
noncomputable section

namespace Sweep

variable {v : ℕ → ℝ}

def often (v : ℕ → ℝ) := ∀ r : ℝ, 0 < r → ∃ᶠ n in atTop, v n < r

/-- b is the logarithmic cost of extra concentration. w is a certified
lower bound on how often an arbitrary earlier information direction
is exposed, given that at least one of the selected ranks is blind. -/
def sporadic (v : ℕ → ℝ) :=
  ∃ b w l, keeps b l ∧ thin b w ∧ (∀ i, 0 ≤ w i) ∧ (∀ i, 0 ≤ l i) ∧
    ∀ i, w i * (v i / (1+v i)) ≤ l i

theorem from_layout {J : Type} [Fintype J] {y : J → ℝ} {z : Volume J y}
    (e : Layout z) (p : z.Plan) : z.load / (1+z.load) ≤ 1-e.available p := by
  have q : 0 ≤ z.load := by unfold Volume.load; positivity
  rw [div_le_iff₀ (by positivity : 0 < 1+z.load)]
  linarith only [e.price p]

theorem extract (h : sporadic v) (pos : ∀ n, 0 ≤ v n) : often v := by
  obtain ⟨b,w,l,k,u,p,q,f⟩ := h
  intro r a
  refine (rare k u p f q (show 0 < r/(1+r) by positivity)).mono fun i g => ?_
  rw [div_lt_div_iff₀ (by linarith [pos i] : 0 < 1+v i) (by positivity)] at g
  linarith only [g]

/-- A and B can be the integrals of the absolute auxiliary connection
and node rows, respectively, evaluated on a regular representative. -/
structure Comparison (v : ℕ → ℝ) where
  A : ℝ
  B : ℝ
  C : ℝ
  scale : ℕ → ℝ
  error : ℕ → ℝ
  edge : 0 ≤ A
  node : 0 ≤ B
  positive : 0 < C
  decay : Tendsto error atTop (𝓝 0)
  lower : ∀ᶠ n in atTop, A+B ≤ C*v n + error n
  upper : ∀ᶠ n in atTop, v n ≤ C*(scale n*A+B) + error n

namespace Comparison
variable (c : Comparison v)

theorem rows (h : often v) : c.A = 0 ∧ c.B = 0 := by
  suffices c.A + c.B ≤ 0 by constructor <;> linarith only [c.edge,c.node,this]
  by_contra! pos
  obtain ⟨i,k,u,t⟩ := ((h _ (div_pos (half_pos pos) c.positive)).and_eventually
    (c.lower.and (c.decay.eventually (gt_mem_nhds (half_pos pos))))).exists
  rw [lt_div_iff₀' c.positive] at k
  linarith only [k,u,t]

include c in
theorem all (h : often v) (p : ∀ n, 0 ≤ v n) : Tendsto v atTop (𝓝 0) := by
  obtain ⟨a,b⟩ := c.rows h
  apply squeeze_zero' (Eventually.of_forall p) _ c.decay
  simpa only [a,b,mul_zero,zero_add] using c.upper

end Comparison
end Sweep

namespace Registers
variable {F : Family} {d : Ledger F} (r : Registers d)

def charge (t : F.Tape) (n : ℕ) := (r.a t n).load

theorem positive_charge (t n) : 0 ≤ r.charge t n := by
  unfold charge Volume.load
  positivity

theorem rare_force {t} (h : Sweep.sporadic (r.charge t))
    (c : Sweep.Comparison (r.charge t)) : F.stationary t :=
  r.force t ((Volume.threshold _).mpr
    (c.all (Sweep.extract h (r.positive_charge t)) (r.positive_charge t)))

theorem rare_finish
    (reduce : ∀ t x, F.tends t x →
      Tendsto (fun n => ‖(F.stage t n).source‖) atTop (𝓝 0) → F.solves x)
    (need : ∀ t, F.issued t → Sweep.sporadic (r.charge t) ∧
      Nonempty (Sweep.Comparison (r.charge t)))
    (lift : ∀ x, F.solves x →
      ∃ t, F.liftCandidate t ∧ F.tends t x ∧ Summable (r.charge t))
    (allow : ∀ t, F.liftCandidate t → Summable (r.charge t) → F.issued t)
    (curved : ∃ x, F.curved x ∧ F.solves x)
    (wrong : ∃ t x, F.tends t x ∧ ¬ F.solves x) : F.Conclusion := by
  have stat (t) (u : F.issued t) : F.stationary t := by
    obtain ⟨h,⟨c⟩⟩ := need t u
    exact r.rare_force h c
  have build (x) (h : F.solves x) : ∃ t, F.issued t ∧ F.tends t x := by
    obtain ⟨t,c,v,s⟩ := lift x h
    exact ⟨t,allow t c s,v⟩
  refine ⟨d.work.positive,stat,?_,?_,fun x => ⟨?_,?_⟩⟩
  · obtain ⟨t,x,v,k⟩ := wrong
    exact ⟨t,x,v,k,fun h => k (reduce t x v (F.recoverSource d.work t h))⟩
  · obtain ⟨x,b,h⟩ := curved
    obtain ⟨t,i,v⟩ := build x h
    exact ⟨t,x,i,v,b,h⟩
  · intro h
    obtain ⟨t,i,v⟩ := build x h
    exact ⟨t,i,v,stat t i⟩
  · rintro ⟨t,_,v,h⟩
    exact reduce t x v (F.recoverSource d.work t h)

end Registers
end
end D0.Independent
