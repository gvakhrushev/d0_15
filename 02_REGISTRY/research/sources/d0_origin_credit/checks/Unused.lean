import FirstMove

/-!
If one tick always fits, the switched policy keeps exactly that tick.
Every suffix action list may be copied at precisely the same price.
The initial choice uses only data available at that step.
-/
noncomputable section
namespace D0.Origin.Switch
open D0.Stationary D0.ScenePrice D0.Far D0.Bias D0.Origin.Work
open D0.Foundation.EndogenousActionQuantum D0.Foundation.VerifiabilityNecessity
open MeasureTheory Filter
open scoped Classical

variable {D : ProspectiveDynamics} {Ω : Type} {s : Run D Ω} {x : Ω}
  {p r k : ℝ} {Y : Ω → Ω} {P : VerificationProtocol}

def enough_always (s : Run D Ω) (x : Ω) := ∀ n, 0 < n → room s x n

def reduced (i : ℕ) (x : Ω) : Frame Ω := ⟨x,i,true⟩

def takeOne (s : Run D Ω) (x : Ω) : List (machine s).Action := [(true,s.step 0 x)]

variable (test : s.Replay) (fitsAll : enough_always s x)
include test fitsAll

omit test in
theorem minus_one {i : ℕ} (hi : 0 < i) :
    (paid s (reduced i x):ℝ) + 1 = (paid s (here i x):ℝ) := by
  have big := (five Zone.a hi).trans ((fitsAll i hi Zone.a).le)
  have pay : paid s (reduced i x) + 1 = paid s (here i x) := by
    simp only [paid,reduced,here,Bool.toNat_true,Bool.toNat_false,Nat.sub_zero]
    omega
  exact_mod_cast pay

theorem adopt :
    (machine s).run (here 0 x) (takeOne s x) = reduced 1 x := by
  change next s (here 0 x) true = _
  have yes : 0 < s.spent 0 x := lt_of_lt_of_le (by decide) (enough s test x 0)
  simp [next,on,here,yes,fitsAll 1 (by decide),reduced]

theorem paired {i : ℕ} (hi : 0 < i) (a : Bool) :
    next s (here i x) a = here (i+1) x ∧
    next s (reduced i x) a = reduced (i+1) x := by
  have yes : 0 < s.spent i x := lt_of_lt_of_le (by decide) (enough s test x i)
  simp [next,on,here,hi.ne',yes,fitsAll (i+1) (Nat.succ_pos _),reduced]

theorem same_tail {i : ℕ} (hi : 0 < i) (w : List (machine s).Action) :
    (machine s).executable (here i x) w = (machine s).executable (reduced i x) w ∧
    (machine s).run (here i x) w = here (i+w.length) x ∧
    (machine s).run (reduced i x) w = reduced (i+w.length) x := by
  induction w generalizing i with
  | nil => exact ⟨rfl,rfl,rfl⟩
  | cons a w ih =>
    have step := paired test fitsAll hi a.1
    have left : (machine s).step (here i x) a = here (i+1) x := step.1
    have right : (machine s).step (reduced i x) a = reduced (i+1) x := step.2
    have tail := ih (Nat.succ_pos i)
    simp only [ProspectiveDynamics.executable,ProspectiveDynamics.run,left,right,tail.1,
      tail.2.1,tail.2.2,List.length_cons,show i+(w.length+1) = i+1+w.length by omega]
    exact ⟨rfl,trivial,trivial⟩

theorem same_payment {i : ℕ} (hi : 0 < i) (w : List (machine s).Action) :
    (machine s).totalPrice (here i x) w = (machine s).totalPrice (reduced i x) w := by
  obtain ⟨_,old,new⟩ := same_tail test fitsAll hi w
  have a := receipt s (here i x) w
  have b := receipt s (reduced i x) w
  rw [old] at a
  rw [new] at b
  linarith only [a,b,minus_one fitsAll hi,
    minus_one fitsAll (show 0 < i+w.length by omega)]

theorem first_tick : (machine s).totalPrice (here 0 x) (takeOne s x) + 1 =
    (line s).priceAt x 0 1 := by
  have a := receipt s (here 0 x) (takeOne s x)
  rw [adopt test fitsAll] at a
  have b := receipt s (here 0 x) ((line s).prefixAt 0 1 x)
  have finish : (machine s).run (here 0 x) ((line s).prefixAt 0 1 x) = here 1 x :=
    ((line s).observed 0 1 x).2.1
  rw [finish] at b
  change _ = (machine s).totalPrice (here 0 x) ((line s).prefixAt 0 1 x)
  linarith only [a,b,minus_one fitsAll (by decide : 0 < 1)]

/-- Every old action list still works for the old order, not just an
alternative minimum at some newly chosen terminal time. -/
theorem all_orders (n : ℕ) (w : List (machine s).Action)
    (ok : (machine s).executable (here 1 x) w)
    (g : goal s (here 1 x) n ((machine s).run (here 1 x) w)) :
    (machine s).executable (reduced 1 x) w ∧
    goal s (here 0 x) (1+n) ((machine s).run (reduced 1 x) w) ∧
    (machine s).totalPrice (reduced 1 x) w = (machine s).totalPrice (here 1 x) w := by
  obtain ⟨go,old,new⟩ := same_tail test fitsAll (by decide : 0 < 1) w
  rw [old] at g
  rw [new]
  exact ⟨Eq.mp go ok,⟨g.1,by simpa [here,reduced] using g.2.1,
    (line s).inherit_task 0 1 n x _ g |>.2.2⟩,(same_payment test fitsAll (by decide) w).symm⟩

theorem missed : Loss (line s) x 0 := by
  refine ⟨1,takeOne s x,⟨rfl,trivial⟩,?_,?_,?_⟩
  · change goal s (here 0 x) 1 ((machine s).run (here 0 x) (takeOne s x))
    rw [adopt test fitsAll]
    exact ⟨rfl,rfl,(s.observed 0 1 x).2.2⟩
  · apply Eventually.of_forall
    rintro n b ⟨w,ok,g,pay⟩
    obtain ⟨go,done,amount⟩ := all_orders test fitsAll n w ok g
    change Comes (line s) x 0 1 n ((machine s).run (here 0 x) (takeOne s x)) b
    rw [adopt test fitsAll]
    exact ⟨w,go,done,amount.le.trans pay⟩
  · change (machine s).totalPrice (here 0 x) (takeOne s x) < _
    linarith only [first_tick test fitsAll]

theorem not_optimal : ¬ (line s).HasRun x 0 1 := by
  rintro ⟨E,start,task,actual⟩
  have pick : (machine s).executable (here 0 x) (takeOne s x) := ⟨rfl,trivial⟩
  have done : goal s (here 0 x) 1 ((machine s).run (here 0 x) (takeOne s x)) := by
    rw [adopt test fitsAll]
    exact ⟨rfl,rfl,(s.observed 0 1 x).2.2⟩
  have no := E.optimal (takeOne s x) (by rw [start]; exact pick)
    (by rw [start,task]; exact done)
  rw [start,actual] at no
  change (line s).priceAt x 0 1 ≤ (machine s).totalPrice (here 0 x) (takeOne s x) at no
  linarith only [first_tick test fitsAll,no]

omit test fitsAll
variable [MeasurableSpace Ω] {μ : Measure Ω}

theorem sufficient (h : Scale p r k) (v : Signal s Y μ)
    (near : carry s k x < 1/10) : enough_always s x := by
  intro n pos z
  have a := v.lower h x n
  have e : s.priceAt x 0 n = (gross s x n:ℝ) := by simp [Run.priceAt,s.sum,gross]
  rw [e] at a
  have b := (strict_gap h z n pos).1
  exact_mod_cast (show (price z n:ℝ) < (gross s x n:ℝ) by linarith)

variable [IsProbabilityMeasure μ]

theorem positive (h : Scale p r k) (V : VerificationContract P) (v : Signal s Y μ)
    (probes : Probes s μ P r k Y) : 0 < μ {y | carry s k y < 1/10} := by
  by_contra! fail
  have out : ∀ᵐ y ∂μ, ¬ carry s k y < 1/10 := by
    apply ae_iff.mpr
    simpa using le_zero_iff.mp fail
  have all : ∀ᵐ y ∂μ, ∀ i : ℕ, ¬ carry s k (Y^[i] y) < 1/10 :=
    ae_all_iff.mpr fun i => (v.stable.iterate i).quasiMeasurePreserving.ae out
  obtain ⟨y,clock,no⟩ := ((v.all h V probes).and all).exists
  obtain ⟨j,_,lt⟩ := low_again v clock 0 (by norm_num : (0:ℝ) < 1/10)
  exact no j lt

#print axioms D0.Origin.Switch.minus_one
#print axioms D0.Origin.Switch.adopt
#print axioms D0.Origin.Switch.paired
#print axioms D0.Origin.Switch.same_tail
#print axioms D0.Origin.Switch.same_payment
#print axioms D0.Origin.Switch.first_tick
#print axioms D0.Origin.Switch.all_orders
#print axioms D0.Origin.Switch.missed
#print axioms D0.Origin.Switch.not_optimal
#print axioms D0.Origin.Switch.sufficient
#print axioms D0.Origin.Switch.positive
end D0.Origin.Switch
