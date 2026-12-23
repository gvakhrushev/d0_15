import D0M1Detector
import D0Necessary

/-! Converse and minimality. This uses the exact logical endpoint in
GRFinish, not the stronger physical acceptance criteria A-D. -/
namespace D0.M1Test

open D0.GRFinish
open Filter Topology

/-- The ordinary output, an alternative delivery route, and the same
meter on a test port. A probe has a full reading but cannot issue an order. -/
inductive Route where
  | main | second | probe
  deriving DecidableEq

open Route
def setting (a : Setup) : Route → Setup
  | main => ordinary
  | second => ⟨a.shared,false,false⟩
  | probe => ⟨false,a.reread,a.defer⟩

noncomputable def routed (a : Setup) : Family where
  Tape := Route × Pair
  Field := Pair
  issued t := t.1 ≠ probe ∧ deliver (setting a t.1) t.2 = true
  liftCandidate t := t.1 ≠ probe
  tends t x := t.2 = x
  curved := (family ordinary).curved
  equation := (family ordinary).equation
  extraCopies _ n := n
  question t _ _ := reading (setting a t.1) t.2
  stage t := station (setting a t.1) t.2

theorem route_access (a : Setup) (r : Route) (x : Pair) :
    (routed a).tests (r,x) Reading.possible ↔ contact (setting a r) x 0 true = true :=
  possible_iff _ _

theorem route_stationary (a : Setup) (r : Route) (x : Pair) :
    (routed a).stationary (r,x) ↔ amount (setting a r) x = 0 := stationary_iff _ _

theorem route_solved (a : Setup) (x : Pair) : (routed a).solves x ↔ x.1 = x.2 :=
  solves_iff ordinary x

theorem route_issued (a : Setup) (t : (routed a).Tape) (h : (routed a).issued t) :
    (routed a).stationary t ∧ (routed a).solves t.2 := by
  rcases t with ⟨r,x⟩
  change r ≠ probe ∧ deliver (setting a r) x = true at h
  have nd : (setting a r).defer = false := by
    cases r <;> first | rfl | exact (h.1 rfl).elim
  have nr : (setting a r).reread = false := by
    cases r <;> first | rfl | exact (h.1 rfl).elim
  have eq : x.1 = x.2 :=
    ((contact_eq _ _).mp (Bool.and_eq_true_iff.mp h.2).1).resolve_right
      (fun e => Bool.false_ne_true (nd.symm.trans e.1))
  exact ⟨(route_stationary _ _ _).mpr ((amount_eq _ nr x).trans ((defect_zero x).mpr eq)),
    (route_solved a _).mpr eq⟩

theorem main_issued (a : Setup) (x : Pair) (eq : x.1 = x.2) :
    (routed a).issued (main,x) := by
  refine ⟨by change main ≠ probe; decide,?_⟩
  change deliver ordinary x = true
  have ok := (contact_eq ordinary x).mpr (Or.inl eq)
  simp [deliver, free,ok,show ordinary.shared = false from rfl]

theorem routed_success (a : Setup) : (routed a).Conclusion := by
  refine ⟨fun _ n => gain_pos n,fun t h => (route_issued a t h).1,?_,?_,?_⟩
  · refine ⟨(main,true,false),(true,false),rfl,?_,?_⟩
    · rw [route_solved]; decide
    · rw [route_stationary, amount_eq _ rfl, defect_zero]; decide
  · exact ⟨(main,false,false),(false,false),main_issued a _ rfl,rfl,
           mixed_ne _,(route_solved _ _).mpr rfl⟩
  · intro x
    constructor
    · intro sol
      have ok := main_issued a x ((route_solved a x).mp sol)
      exact ⟨(main,x),ok,rfl,(route_issued a _ ok).1⟩
    · rintro ⟨t,ok,e,_⟩
      change t.2 = x at e
      exact e ▸ (route_issued a t ok).2

theorem routed_admission (a : Setup) : (routed a).Admission ↔ a.shared = false := by
  constructor
  · intro adm
    have ok := adm.allowed (second,true,true) (by change second ≠ probe; decide)
      ((route_access a _ _).mpr ((contact_eq _ _).mpr (Or.inl rfl)))
    have b := (Bool.and_eq_true_iff.mp ok.2).2
    change free (setting a second) (true,true) = true at b
    simpa [free,setting,both] using b
  · intro e
    constructor
    · rintro ⟨r,x⟩ h
      exact (route_access _ _ _).mpr (Bool.and_eq_true_iff.mp h.2).1
    · rintro ⟨r,x⟩ active pass
      refine ⟨active,?_⟩
      have hs : (setting a r).shared = false := by cases r <;> simp [setting,ordinary,e]
      change deliver (setting a r) x = true
      have ok := (route_access a r x).mp pass
      simp [deliver,free,ok,hs]

theorem routed_work (a : Setup) : (routed a).Work ↔ a.reread = false := by
  constructor
  · intro w
    apply (price_iff (setting a probe)).mp
    exact ⟨fun _ n => gain_pos n,fun _ n => right n,fun x => w.residual (probe,x)⟩
  · intro e
    refine ⟨fun _ n => gain_pos n,fun _ n => right n,?_⟩
    rintro ⟨r,x⟩
    have h : (setting a r).reread = false := by cases r <;> simp [setting,ordinary,e]
    exact ((price_iff (setting a r)).mpr h).residual x

theorem routed_limits (a : Setup) : (routed a).Limits ↔ a.defer = false := by
  have base := (limits_iff ordinary).mpr rfl
  constructor
  · intro l
    apply (limits_iff (setting a probe)).mp
    exact ⟨base.inhabited,base.offShell,fun t p => l.count (probe,t) p,
      forward _,backward _⟩
  · intro e
    refine ⟨base.inhabited,?_,?_,?_,?_⟩
    · exact ⟨(main,true,false),(true,false),rfl,
        fun h => absurd ((route_solved a _).mp h) (by decide)⟩
    · rintro ⟨r,x⟩ p
      have h : (setting a r).defer = false := by cases r <;> simp [setting,ordinary,e]
      exact ((limits_iff _).mpr h).count x p
    · rintro ⟨r,t⟩ x hx h
      exact forward (setting a r) t x hx h
    · intro x sol
      refine ⟨(main,x),by change main ≠ probe; decide,rfl,?_⟩
      exact ((routed a).capacity _).mp
        ((route_access a main x).mpr ((contact_eq _ _).mpr (Or.inl ((route_solved a _).mp sol))))

/-- All eight truth assignments occur with the same logical endpoint.
Tests still charge all copies. No change of the geometric equation is made. -/
theorem eight_successes (a : Setup) :
    (routed a).Conclusion ∧
    ((routed a).Admission ↔ a.shared = false) ∧
    ((routed a).Work ↔ a.reread = false) ∧
    ((routed a).Limits ↔ a.defer = false) :=
  ⟨routed_success a,routed_admission a,routed_work a,routed_limits a⟩

theorem no_converse : ∃ F : Family, F.Conclusion ∧ ¬ F.Admission ∧ ¬ F.Work ∧ ¬ F.Limits := by
  let a : Setup := ⟨true,true,true⟩
  refine ⟨routed a,routed_success a,?_⟩
  rw [routed_admission,routed_work,routed_limits]
  decide


/- The converse for Limits has three factors. Vary them independently on
one carrier with unchanged positive gain, right inverse and exact Work.
The source meter can miss the 10 probe. This is a logical test of what
GRFinish can infer even if that defect is allowed outside the issued set. -/
structure Ports where
  reserve : Bool
  delay : Bool
  bypass : Bool

def relay (c : Ports) : Setup := ⟨false,false,c.delay⟩

def input (c : Ports) (x : Pair) : Pair :=
  if c.bypass && x == (true,false) then (false,false) else x

noncomputable def ports (c : Ports) : Family :=
  { family (relay c) with
    liftCandidate := fun x => x ≠ (false,true) ∧ (x = (true,true) → c.reserve = false)
    stage := fun t => station ordinary (input c t) }

theorem ports_work (c : Ports) : (ports c).Work := by
  have w := (price_iff ordinary).mpr rfl
  exact ⟨fun t => w.positive (input c t),fun t => w.right (input c t),
    fun t => w.residual (input c t)⟩

theorem ports_pass (c : Ports) (x : Pair) :
    (ports c).available x ↔ x.1 = x.2 ∨ c.delay = true ∧ x.2 = true :=
  (possible_iff (relay c) x).trans (contact_eq (relay c) x)

theorem ports_still (c : Ports) (t : Pair) :
    (ports c).stationary t ↔ (input c t).1 = (input c t).2 :=
  (stationary_iff ordinary (input c t)).trans (by rw [amount_eq ordinary rfl,defect_zero])

theorem ports_issue (c : Ports) (I : Pair → Prop) :
    ((ports c).give I).Conclusion ↔ ∀ x : Pair, I x ↔ x.1 = x.2 := by
  have law (x : Pair) : ((ports c).give I).solves x ↔ x.1=x.2 := solves_iff ordinary x
  constructor
  · intro h x
    constructor
    · intro p
      exact (law x).mp ((h.2.2.2.2 x).mpr ⟨x,p,rfl,h.2.1 x p⟩)
    · intro e
      obtain ⟨t,p,tx,_⟩ := (h.2.2.2.2 x).mp ((law x).mpr e)
      change Pair at t
      change t = x at tx
      subst t
      exact p
  · intro good
    have z (x : Pair) (p : I x) : (ports c).stationary x := by
      apply (ports_still c x).mpr
      have e := (good x).mp p
      unfold input
      split <;> first | rfl | exact e
    refine ⟨(ports_work c).positive,z,?_,?_,?_⟩
    · refine ⟨(false,true),(false,true),rfl,fun e => absurd ((law _).mp e) (by decide),?_⟩
      intro s
      have e := (ports_still c (false,true)).mp s
      simp [input] at e
    · exact ⟨(false,false),(false,false),(good _).mpr rfl,rfl,mixed_ne _,(law _).mpr rfl⟩
    · intro x
      constructor
      · intro sol
        have p := (good x).mpr ((law x).mp sol)
        exact ⟨x,p,rfl,z x p⟩
      · rintro ⟨t,p,tx,_⟩
        change Pair at t
        change t = x at tx
        subst t
        exact (law x).mpr ((good x).mp p)

theorem smallest (c : Ports) :
    ((ports c).give (ports c).least).Conclusion ↔ c.reserve = false := by
  rw [ports_issue c]
  constructor
  · intro h
    exact ((h (true,true)).mpr rfl).1.2 rfl
  · rintro clear ⟨g,b⟩
    change (((g,b) ≠ (false,true) ∧ ((g,b) = (true,true) → c.reserve = false)) ∧
      (ports c).available (g,b)) ↔ g=b
    rw [ports_pass]
    cases g <;> cases b <;> simp [clear,Prod.mk.injEq]

theorem largest (c : Ports) :
    ((ports c).give (ports c).available).Conclusion ↔ c.delay = false := by
  rw [ports_issue c]
  constructor
  · intro p
    cases h : c.delay
    · rfl
    · exact absurd ((p (false,true)).mp ((ports_pass _ _).mpr (Or.inr ⟨h,rfl⟩))) (by decide)
  · intro h x
    simp [ports_pass,h]

theorem coverage_iff (c : Ports) : (ports c).coverage ↔ c.bypass = false := by
  constructor
  · intro h
    cases e : c.bypass
    · rfl
    · have z : (ports c).fading (true,false) := by
        change Tendsto (fun _ : ℕ => ‖component (defect (input c (true,false)))‖) atTop (𝓝 0)
        have u : input c (true,false) = (false,false) := by simp [input,e]
        rw [u,(component_zero _).mpr ((defect_zero (false,false)).mpr rfl),norm_zero]
        exact tendsto_const_nhds
      obtain ⟨t,p,tx⟩ := h (true,false) ⟨(true,false),z,rfl⟩
      change Pair at t
      change t = (true,false) at tx
      subst t
      exact absurd ((ports_pass c _).mp p) (by simp)
  · rintro clear x ⟨t,zero,tx⟩
    have e : Tendsto (fun _ : ℕ => ‖component (defect (input c t))‖) atTop (𝓝 0) := zero
    have eq := (defect_zero _).mp ((component_zero _).mp
      (norm_eq_zero.mp (tendsto_nhds_unique tendsto_const_nhds e)))
    have same : input c t = t := by simp [input,clear]
    rw [same] at eq
    exact ⟨t,(ports_pass c t).mpr (Or.inl eq),tx⟩

theorem exact_controls (c : Ports) :
    (ports c).Work ∧ ((ports c).Limits ↔
      c.reserve = false ∧ c.delay = false ∧ c.bypass = false) := by
  refine ⟨ports_work c,?_⟩
  rw [(ports c).exact_limits (ports_work c),smallest,largest,coverage_iff]

end D0.M1Test
