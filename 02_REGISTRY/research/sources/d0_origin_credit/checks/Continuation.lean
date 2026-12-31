import CutLaw

/-!
A simultaneous comparison with every executable rival. For arbitrarily
late tests even the cheapest successful suffix cannot hide an unpaid gain.
-/
noncomputable section
namespace D0.Origin.Work
open D0.Stationary D0.ScenePrice D0.Spot D0.Far D0.Bias
open D0.Foundation.EndogenousActionQuantum D0.Foundation.VerifiabilityNecessity
open MeasureTheory Filter
open scoped Classical

variable {D : ProspectiveDynamics} {Ω : Type} {s : Run D Ω} {x : Ω}
  {p r k : ℝ} {Y : Ω → Ω}

/-- Prices of all successful continuations at the actual cut, without
mentioning the cost of getting to that cut. -/
def Comes (s : Run D Ω) (x : Ω) (i d n : ℕ) (q : D.State) (b : ℝ) :=
  ∃ l, D.executable q l ∧ s.goal (s.here i x) (d+n) (D.run q l) ∧
    D.totalPrice q l ≤ b

/-- A rival may end in another state. It can answer the original orders
at every attainable suffix budget, at least for all sufficiently long orders. -/
def Preserves (s : Run D Ω) (x : Ω) (i d : ℕ) (q : D.State) :=
  ∀ᶠ n : ℕ in atTop, ∀ b : ℝ,
    (∃ l, D.executable (s.here (i+d) x) l ∧
      s.goal (s.here (i+d) x) n (D.run (s.here (i+d) x) l) ∧
      D.totalPrice (s.here (i+d) x) l ≤ b) → Comes s x i d n q b

theorem retained (s : Run D Ω) (x : Ω) (i d : ℕ) :
    Preserves s x i d (s.here (i+d) x) := by
  apply Eventually.of_forall
  rintro n b ⟨l,go,g,c⟩
  exact ⟨l,go,s.inherit_task i d n x _ g,c⟩

theorem by_offer {i d : ℕ} {q : D.State} :
    Preserves s x i d q ↔
      ∀ᶠ n : ℕ in atTop, Comes s x i d n q (s.quote (i+d) n x) := by
  constructor
  · intro a
    filter_upwards [a] with n yes
    obtain ⟨w,go,g,pay⟩ := s.quoted (i+d) n x
    exact yes _ ⟨w,go,g,pay.le⟩
  · intro a
    filter_upwards [a] with n yes
    obtain ⟨w,go,g,pay⟩ := yes
    rintro b ⟨u,live,ans,c⟩
    exact ⟨w,go,g,pay.trans ((s.against _ _ _ u live ans).trans c)⟩

theorem concatenate {i d n : ℕ} {w l : List D.Action}
    (go : D.executable (s.here i x) w) (ok : D.executable (D.run (s.here i x) w) l)
    (answer : s.goal (s.here i x) (d+n) (D.run (D.run (s.here i x) w) l)) :
    (s.quote i (d+n) x:ℝ) ≤ D.totalPrice (s.here i x) w +
      D.totalPrice (D.run (s.here i x) w) l := by
  rw [← D.totalPrice_append]
  exact s.against _ _ _ _ ((D.executable_append ..).mpr ⟨go,ok⟩)
    (by rw [D.run_append]; exact answer)

theorem discrete {i n : ℕ} {t : ℕ} (more : (s.quote i n x:ℝ) + t < s.priceAt x i n) :
    (s.quote i n x:ℝ) + (↑(t+1 : ℕ):ℝ) ≤ s.priceAt x i n := by
  unfold Run.priceAt at more ⊢
  rw [s.sum] at more ⊢
  have h : s.quote i n x + t < ∑ j ∈ Finset.range n, s.spent (i+j) x := by
    exact_mod_cast more
  exact_mod_cast (show s.quote i n x + (t+1) ≤ _ from by rw [← Nat.add_assoc]; exact h)

def gap (s : Run D Ω) (x : Ω) (i d : ℕ) := left s x i - left s x (i+d)

variable [MeasurableSpace Ω] {μ : Measure Ω}
  (h : Scale p r k) (v : Signal s Y μ) (clock : Clock s k Y x)
include h v clock

/-- One terminal comparison works for *all* rival prefixes and suffixes.
We may ask for a deadline beyond any prescribed bound. -/
theorem late (i d N : ℕ) :
    ∃ n ≥ N, s.priceAt x i d + (s.quote (i+d) n x : ℝ) ≤
      (s.quote i (d+n) x : ℝ) + gap s x i d := by
  obtain ⟨M,yes⟩ := eventually_atTop.1 (balance s x (i+d))
  by_contra! no
  have larger : Keeps s x i (left s x i+1) := by
    apply eventually_atTop.2
    refine ⟨d+M+N,fun m hm => ?_⟩
    obtain ⟨n,rfl⟩ := Nat.exists_eq_add_of_le (show d ≤ m by omega)
    apply discrete
    rw [s.chain]
    have bad := no n (by omega)
    rw [gap,Nat.cast_sub (drops h v clock i d)] at bad
    linarith only [bad,yes n (by omega)]
  exact Nat.not_succ_le_self _ (maximal h v clock i larger)

/-- The same deadline exposes a claimed saving even if the alternative
is selected *after* the deadline and pays some of the old debt later. -/
theorem audit (i d N : ℕ) :
    ∃ n ≥ N, ∀ w l, D.executable (s.here i x) w →
      D.executable (D.run (s.here i x) w) l →
      s.goal (s.here i x) (d+n) (D.run (D.run (s.here i x) w) l) →
      s.priceAt x i d + (s.quote (i+d) n x:ℝ) ≤
        D.totalPrice (s.here i x) w + D.totalPrice (D.run (s.here i x) w) l +
        gap s x i d := by
  obtain ⟨n,above,ok⟩ := late h v clock i d N
  exact ⟨n,above,fun w l go live g => ok.trans (add_le_add_left
    (concatenate (d:=d) (n:=n) go live g) _)⟩

theorem saving {i d : ℕ} {w : List D.Action} (go : D.executable (s.here i x) w)
    (same : Preserves s x i d (D.run (s.here i x) w)) :
    s.priceAt x i d ≤ D.totalPrice (s.here i x) w + gap s x i d := by
  obtain ⟨N,take⟩ := eventually_atTop.1 (by_offer.mp same)
  obtain ⟨n,above,all⟩ := audit h v clock i d N
  obtain ⟨l,live,g,pay⟩ := take n above
  linarith only [all w l go live g,pay]

theorem one (i d : ℕ) : left s x (i+d) + gap s x i d = left s x i ∧ gap s x i d ≤ 1 :=
  ⟨Nat.add_sub_of_le (drops h v clock i d),(Nat.sub_le _ _).trans (at_most s x i)⟩

theorem compose (i d n : ℕ) : gap s x i (d+n) = gap s x i d + gap s x (i+d) n := by
  have a := (one h v clock i d).1
  have b := (one h v clock (i+d) n).1
  have c := (one h v clock i (d+n)).1
  rw [← Nat.add_assoc] at c
  omega

theorem separate {i d j n : ℕ} (apart : i+d ≤ j) :
    gap s x i d + gap s x j n ≤ 1 := by
  obtain ⟨m,rfl⟩ := Nat.exists_eq_add_of_le apart
  have a := (one h v clock i (d+(m+n))).2
  rw [compose h v clock i d,compose h v clock (i+d) m] at a
  omega

/-- G is the pre-existing task. It can be the original d-step task when
its successful alternatives retain the requested service. -/
theorem prospective {i d : ℕ} {G : D.State → Prop} (done : G (s.here (i+d) x))
    (usable : ∀ w, D.executable (s.here i x) w → G (D.run (s.here i x) w) →
      Preserves s x i d (D.run (s.here i x) w)) (settled : gap s x i d = 0) :
    ∃ E : ProspectiveExecution D, E.initial = s.here i x ∧ E.goal = G ∧
      E.chosen = s.prefixAt i d x := by
  refine ⟨⟨s.here i x,G,s.prefixAt i d x,(s.observed i d x).1,?_,?_⟩,rfl,rfl,rfl⟩
  · rwa [(s.observed i d x).2.1]
  · intro w go good
    have paid := saving h v clock go (usable w go good)
    simpa only [settled,Nat.cast_zero,add_zero,Run.priceAt] using paid

theorem eventual :
    ∃ a : ℕ, ∀ i ≥ a, ∀ d : ℕ, (∀ w, D.executable (s.here i x) w →
      s.goal (s.here i x) d (D.run (s.here i x) w) →
      Preserves s x i d (D.run (s.here i x) w)) → s.HasRun x i d := by
  obtain ⟨a,endAt⟩ := clears h v clock
  refine ⟨a,fun i ai d ok => ?_⟩
  exact prospective h v clock (s.observed i d x).2.2 ok
    (by simp [gap,endAt i ai])

#print axioms D0.Origin.Work.retained
#print axioms D0.Origin.Work.by_offer
#print axioms D0.Origin.Work.concatenate
#print axioms D0.Origin.Work.discrete
#print axioms D0.Origin.Work.late
#print axioms D0.Origin.Work.audit
#print axioms D0.Origin.Work.saving
#print axioms D0.Origin.Work.one
#print axioms D0.Origin.Work.compose
#print axioms D0.Origin.Work.separate
#print axioms D0.Origin.Work.prospective
#print axioms D0.Origin.Work.eventual
end D0.Origin.Work
