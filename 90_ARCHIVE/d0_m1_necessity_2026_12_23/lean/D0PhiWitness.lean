import D0PhiRelay
import D0M1Controls

/-! Every observed rank comes from an actual occupied address. Only
the working address is needed in the receipt. The first address can be
reconstructed with the one fixed inverse, independently by either line. -/
namespace D0.PhiTest
open D0.GRFinish D0.M1Test D0.Physical D0.Resolution Filter Topology
open D0.Foundation.VerifiabilityNecessity D0.Foundation.M1ClassAdmissibility

abbrev Task := {r : Request // r.setup = wide}
abbrev Event := (u : Task) × Fin (slots u.val.level)
abbrev Evidence := Receipt × ℕ × ℕ × Bool × ℕ

def trace (e : Event) : Evidence :=
  let u := e.1.val
  let v := relocate u.level e.2
  (observe u,v.val,v.val % copies u.level,decide (v.val ≤ middle u.level),
    (observe u).length * copies u.level)

theorem trace_injective : Function.Injective trace := by
  rintro ⟨x,a⟩ ⟨y,b⟩ eq
  have same : x = y := Subtype.ext (congrArg (fun u : Evidence => u.1.request) eq)
  subst y
  have hit : relocate x.val.level a = relocate x.val.level b :=
    Fin.ext (congrArg (fun u : Evidence => u.2.1) eq)
  rw [(twice _).injective hit]

def oldEvent (k : ℕ) (u : Fin (bits k) → Bool) : Event :=
  ⟨⟨⟨wide,(false,true),k,0,0,true⟩,rfl⟩,
    ⟨copies k + encode _ u,by
      have h := enc_lt _ u
      change _ < copies k at h
      change _ < slots k
      have := wide_room k
      have t : middle k < slots k := (base k).isLt
      omega⟩⟩

/-- All 2^(5+80k) tags actually lie in the moving part of this probe. -/
theorem moving_name (k : ℕ) (u : Fin (bits k) → Bool) :
    (trace (oldEvent k u)).2.1 = middle k + encode _ u ∧
    (trace (oldEvent k u)).2.2.1 = encode _ u := by
  have h : encode _ u < copies k := enc_lt _ u
  have z : (trace (oldEvent k u)).2.1 = middle k + encode _ u := by
    change (relocate k ⟨copies k + encode _ u,_⟩).val = _
    rw [relocate,dif_pos (by simp only; omega)]
    simp
  refine ⟨z,?_⟩
  change (trace (oldEvent k u)).2.1 % copies k = _
  rw [z,Nat.add_mod,extra_multiple,zero_add,Nat.mod_mod,Nat.mod_eq_of_lt h]

theorem separates_moving :
    ∀ x y : Path, (∀ k, (trace (oldEvent k (front (bits k) x))).2.2.1 =
      (trace (oldEvent k (front (bits k) y))).2.2.1) → x = y := by
  intro x y e
  apply read_all x y
  intro k
  have g := e k
  rw [(moving_name _ _).2,(moving_name _ _).2] at g
  change (tag k (front (bits k) x)).castSucc = (tag k (front (bits k) y)).castSucc
  rw [enc_inj _ g]

def replayLine (b : Bool) (x y : List Event) : Bool :=
  if b then decide (x.map trace ≠ y.map trace)
       else decide (y.map trace ≠ x.map trace)

def protocol : VerificationProtocol where
  State := List Event
  Line := Bool
  Catalogue := Bool
  Record := List Evidence
  record x := x.map trace
  compare _ b x y := if b then decide (x ≠ y) else decide (y ≠ x)

theorem valid : VerificationContract protocol where
  state_nontrivial := ⟨[],[oldEvent 0 (fun _ => false)],by
    change ([] : List Event) ≠ [_]
    simp⟩
  line_nontrivial := ⟨false,true,by change (false:Bool) ≠ true; decide⟩
  catalogue_nonempty := ⟨false⟩
  correct := by
    intro _ b x y
    change Bool at b
    change List Event at x y
    change replayLine b x y = decide (x ≠ y)
    have inj : Function.Injective (List.map trace) := List.map_injective_iff.mpr trace_injective
    cases b <;> simp [replayLine,inj.eq_iff,ne_comm]

def double (a b : Bool) (x y : List Event × List Event) :=
  (replayLine a x.1 x.2,replayLine b y.1 y.2)

theorem independent (a b c : Bool) (x y z : List Event × List Event) :
    (double a b x y).1 = (double a c x z).1 ∧
    (double a b x y).2 = (double c b z y).2 := ⟨rfl,rfl⟩

theorem can_differ :
    ∃ x y, (double false true x y).1 ≠ (double false true x y).2 := by
  refine ⟨([],[]),([],[oldEvent 0 (fun _ => true)]),?_⟩
  simp [double,replayLine]

theorem readings (e : Event) :
    let u := e.1.val
    let r := request u.level u.inputs u.channel u.polarity
    let h := trace e
    (r.possible ↔ h.1.early = true) ∧
    (openClock.issued u.inputs ↔ h.1.accept = true) ∧
    r.left.card = h.2.2.2.2 ∧ h.2.2.1 = e.2.val % copies u.level := by
  rcases e with ⟨⟨⟨a,x,k,c,i,s⟩,ok⟩,j⟩
  change a = wide at ok
  subst a
  exact ⟨order_read k x i s,Iff.rfl,(ledger_eq _ _ _ _).1,same_tag _ _⟩

/-- The two comparisons can inspect both the transposition and the
actual sign counts. There is no unobserved change in the price. -/
theorem full_counterexample :
    VerificationContract protocol ∧
    (∀ line, M1ClassAdmissible (verificationCatalogueSystem protocol) line) ∧
    separates readAll ∧
    (∀ x : Path, Tendsto (mass x) atTop (𝓝 0)) ∧
    Tendsto (fun k => (perRow k : ℝ) / slots k) atTop (𝓝 0) ∧
    Tendsto (fun k => (16:ℝ) / (16 * copies k)) atTop (𝓝 0) ∧
    (∀ k, (16:ℝ) * perRow k / (16 * copies k) = 18) ∧
    openClock.Admission ∧ openClock.Work ∧ ¬ openClock.Limits ∧ ¬ openClock.Conclusion :=
  ⟨valid, m1_as_verifiability_necessity valid,read_all,mass_shrinks,
    tiny_slots.1,tiny_slots.2,fun k => (unit_does_not_shrink k).1,still_open⟩

end D0.PhiTest
