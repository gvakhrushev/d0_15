import SignPorts

/-! The exact question for transfer from a local empirical theory.
Does just one old probability descend to its observed classes? -/
namespace D0.Independent.Echo.Frame
open Finset D0.Foundation.EmpiricalTheoryFactorization
noncomputable section

def descends (T : EmpiricalTheory) {Y : Type} (f : T.State → Y) :=
  ∃ g : EmpiricalState T → Y, ∀ s, g (empiricalClass T s) = f s

theorem sameClass (T : EmpiricalTheory) {Y : Type} (f : T.State → Y) :
    descends T f ↔ ∀ s t, signature T s = signature T t → f s = f t := by
  constructor
  · rintro ⟨g,h⟩ s t eq
    have e : empiricalClass T s = empiricalClass T t := Quotient.sound eq
    exact (h s).symm.trans ((congrArg g e).trans (h t))
  intro h
  exact (universal_factorization T f h).exists

/-- One output at the old receiver. No knowledge of the law of
the fields is used to specify this test. -/
def rate {X : Type} [Fintype X] (g : Gate) (d : X → Bool) (w : X → ℝ) (s : Bool) :=
  common (beginAt g d w false false) (beginAt g d w s true)^2

variable {X : Type} [Fintype X] (g : Gate) (d : X → Bool) (w : X → ℝ)

theorem baseline (unit : ∑ x, w x^2 = 1) : rate g d w false = 0 := by
  rw [rate,normal g d w unit _ _ _ _ rfl]
  norm_num

theorem signal (unit : ∑ x, w x^2 = 1) :
    rate g d w true = 4*g.a^2*g.b^2*(Instrument.mass d w)^2 := by
  simp only [rate,beginAt,Bool.false_eq_true,↓reduceIte,inner_basis,difference d w unit]
  ring

theorem transfer (unit : ∑ x, w x^2 = 1) (live : ∀ x, w x ≠ 0)
    (T : EmpiricalTheory) (s : T.State → Bool) :
    descends T (fun t => rate g d w (s t)) ↔
      descends T s ∨ ∀ x, d x ≠ true := by
  rw [sameClass,sameClass]
  constructor
  · intro h
    by_cases e : Instrument.mass d w = 0
    · exact Or.inr ((mass_zero d w live).mp e)
    have a := lt_of_lt_of_le (sq_pos_of_pos g.pos) g.ordered
    have b := sq_pos_of_pos g.pos
    have pos : 0 < rate g d w true := by
      rw [signal g d w unit]
      positivity
    left
    intro i j sig
    have k := h i j sig
    cases x : s i <;> cases y : s j <;>
      simp [x,y,baseline g d w unit,pos.ne',pos.ne] at k ⊢
  rintro (h|zero) i j sig
  · rw [h i j sig]
  have z (u : Bool) : rate g d w u = 0 := by
    cases u
    · exact baseline g d w unit
    rw [signal g d w unit,(mass_zero d w live).mpr zero]
    ring
  rw [z,z]

/-- Any two payload coefficients, at every fixed command, after
the known payload permutation. This includes all real coherences.
An extra experiment can be added to the local record below. -/
def localChannel : EmpiricalTheory where
  State := Bool
  Test := Bool × ℝ × ℝ
  Catalogue := Unit
  Outcome := ℝ
  observe s _ u := (sign s u.1 * u.2.1) * (sign s u.1 * u.2.2)

theorem unseen : ¬ descends localChannel (fun s => (s : Bool)) := by
  intro h
  apply Bool.false_ne_true
  apply (sameClass localChannel _).mp h false true
  funext c t
  change sign false t.1 * t.2.1 * (sign false t.1 * t.2.2) =
    sign true t.1 * t.2.1 * (sign true t.1 * t.2.2)
  rw [channel,channel]

/-- Allow the two command sectors to interfere on an equal payload.
One old preparation suffices to identify the orientation by its
frequency, even though a single sample can be inconclusive. -/
def opened (g : Gate) : EmpiricalTheory where
  State := Bool
  Test := Unit
  Catalogue := Unit
  Outcome := ℝ
  observe s _ _ := (-g.b*g.a + sign s true*g.a*g.b)^2

theorem separated (i j : Bool)
    (eq : (-g.b*g.a + sign i true*g.a*g.b)^2 =
      (-g.b*g.a + sign j true*g.a*g.b)^2) : i = j := by
  have a := lt_of_lt_of_le (sq_pos_of_pos g.pos) g.ordered
  have pos := mul_pos a (sq_pos_of_pos g.pos)
  cases i <;> cases j <;> simp [sign] at eq ⊢ <;> nlinarith only [eq,pos]

theorem known : descends (opened g) (fun s => (s : Bool)) := by
  rw [sameClass]
  intro i j h
  have eq := congrFun (congrFun h ()) ()
  change (-g.b*g.a + sign i true*g.a*g.b)^2 =
    (-g.b*g.a + sign j true*g.a*g.b)^2 at eq
  exact separated g i j eq

end
end D0.Independent.Echo.Frame
namespace D0.Independent.Echo
open D0.GRFinish Frame D0.Foundation.EmpiricalTheoryFactorization
noncomputable section

namespace Issue
variable {I : Type} {q : I → Reading} (b : Issue q) (d : Contact) (s : Gate)

/-- The measured number must come from the given local theory,
with no preferred unitary matrix among equal observed channels. -/
def predicts (T : EmpiricalTheory) (key : T.State → Bool) :=
  ∃ p, descends T (fun t => rate s (b.toRun.flags d p) b.w (key t))

theorem either (T : EmpiricalTheory) (key : T.State → Bool) :
    b.predicts d s T key ↔ descends T key ∨ b.acceptsBoth d s := by
  unfold predicts acceptsBoth
  simp only [Frame.transfer _ _ _ b.unit b.live,b.toRun.changes d,
    b.accepts_iff d s]
  constructor
  · rintro ⟨p,known|fit⟩
    · exact Or.inl known
    exact Or.inr ⟨p,fit⟩
  rintro (yes|⟨p,f⟩)
  · obtain ⟨p,_⟩ := common_program
    exact ⟨fun j => p (q j),Or.inl yes⟩
  exact ⟨p,Or.inr f⟩

theorem local_iff :
    b.predicts d s localChannel (fun t => t) ↔ b.acceptsBoth d s := by
  rw [b.either]
  exact or_iff_right unseen

end Issue

namespace Use
variable (F : Family) (d : Contact) (s : Gate) (u : Application F)

theorem transfer (limits : F.Limits) (work : F.Work)
    (supply : ∀ t, F.issued t → ∀ n, (u t n).predicts d s localChannel (fun a => a))
    (issue : ∀ t, F.liftCandidate t →
      (∀ n, (u t n).predicts d s localChannel (fun a => a)) → F.issued t) :
    F.Conclusion :=
  replacements F d s u limits work
    (fun t ht n => ((u t n).local_iff d s).mp (supply t ht n))
    (fun t ht h => issue t ht fun n => ((u t n).local_iff d s).mpr (h n))

theorem transfer_image (limits : F.Limits) (work : F.Work) (x : F.Field) :
    F.solves x ↔ ∃ t, F.tends t x ∧ ∀ n, (u t n).predicts d s localChannel (fun a => a) := by
  simp only [Issue.local_iff]
  exact replacement_image F d s u limits work x

end Use
end
end D0.Independent.Echo
