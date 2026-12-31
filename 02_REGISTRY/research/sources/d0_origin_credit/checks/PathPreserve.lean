import PathKeep

/-!
Preserve the whole future menu, all actual per-interval inequalities
and every deadline by which a fresh confirmation was possible before.
The previous payment totals remain distinguishable in the tape.
-/
noncomputable section
namespace D0.Origin.Path
open D0.ScenePrice D0.Stationary D0.Far D0.Bias D0.JointTest D0.Origin.Competition
open D0.Foundation.VerifiabilityNecessity D0.Foundation.EndogenousActionQuantum
open Filter
open scoped Classical Topology

variable {Ω : Type} {D : ProspectiveDynamics} {x : Run D Ω} {v : Ω}
  {p r k : ℝ} {N w d i j n K L M c b : ℕ} {P : VerificationProtocol}
  {t u : Dictionary d d} {z z' : Zone}

open Serial
variable {R : Type} {emit : R → List Bool} {A : Stream d ℕ} {work : Expenses ℕ}

variable {F : ∀ d : ℕ, D0.Bias.Stream d ℕ} {s : Zone} {g q : ℕ}

open D0.Meter
variable {y : ℕ → Vertex} {f g : ℕ → ℕ}
open D0.Origin.SingleBill
variable {H : ℕ → ℕ} {l : ℕ}

def menu (x a : Run device Unit) :=
  ∀ i (w : List Move) n, let q := x.here i ()
                        let r := a.here i ()
                        (device.executable q w ↔ device.executable r w) ∧
                        device.totalPrice q w = device.totalPrice r w ∧
                        (x.goal q n (device.run q w) ↔ a.goal r n (device.run r w))

def deadlines (x a : Run device Unit) (F : ∀ d : ℕ, D0.Bias.Stream d ℕ)
    (P : VerificationProtocol) (emit : R → List Bool) (work : Expenses ℕ) :=
  ∀ {d N w i L}, 0 < N → ∀ t u : Dictionary d d, (∀ s, Knows (t s)) → (∀ s, Knows (u s)) →
    ∀ q : Observer ((F d).send d), byTime q work (cuts x ()) emit N w t u P i L →
      byTime (meter work ((F d).send d) (cuts a ()) N w t u)
        work (cuts a ()) emit N w t u P i L

theorem preserves {b a : Run device Unit} (V : VerificationContract P) (ready : supplies emit)
    (less : ∀ i n, a.priceAt () i n ≤ b.priceAt () i n) :
    deadlines b a F P emit work := by
  intro d N w i L pos t u left right q yes
  obtain ⟨m,early,miss⟩ := before V ready pos left right yes
  apply at_shortage V pos
  refine ⟨m,early,lt_of_le_of_lt ?_ miss⟩
  unfold Serial.available free
  rw [same_work,same_work]
  exact sub_le_sub (add_le_add (sub_le_sub (sub_le_sub (less _ _) le_rfl) le_rfl) le_rfl) le_rfl

variable (h : Scale p r k) (sp : Sparse H)
include h sp

theorem keep_menu {U : ℕ → ℕ} (sel : Savings H U) (edge : ∀ i, (y i).1 ≠ (y (i+1)).1) :
    menu (account (funded h sp (untouched sp) edge)) (account (funded h sp sel edge)) := by
  intro i w n q r
  have heads : SingleBill.Same q r := ⟨rfl,rfl,holds sp sel k y price (ordinary_two h) i,
    holds sp sel k y D0.Shared.joint (reserve_two h) i⟩
  obtain ⟨ok,pay,suffix⟩ := SingleBill.lists heads w
  refine ⟨ok,pay,?_⟩
  change SingleBill.goal q n (finish q w) ↔ SingleBill.goal r n (finish r w)
  rw [SingleBill.endpoint,SingleBill.endpoint,heads.depth,suffix.depth,suffix.both]

omit h sp in
def acceptsAll (b : Run device Unit) (F : ∀ d : ℕ, D0.Bias.Stream d ℕ) :=
  ∀ {P : VerificationProtocol}, VerificationContract P →
    ∀ {R : Type} (emit : R → List Bool) (work : Expenses ℕ), verified b F P emit work

omit h sp in
def improves (b a : Run device Unit) (F : ∀ d : ℕ, D0.Bias.Stream d ℕ) (U : ℕ → ℕ) :=
  b.goal = a.goal ∧ acceptsAll a F ∧ menu b a ∧
    (∀ {P : VerificationProtocol}, VerificationContract P →
      ∀ {R : Type} {emit : R → List Bool}, supplies emit →
      ∀ work, deadlines b a F P emit work) ∧
    (∀ i n, a.priceAt () i n ≤ b.priceAt () i n) ∧
    (∀ i n, b.priceAt () i n = a.priceAt () i n + (U (i+n)-U i:ℕ)) ∧
    (∀ i, U i = 0 → b.here i () = a.here i ()) ∧
    ∀ i, U (i+1) = U i → b.step i () = a.step i ()

theorem economical (rec : Record F) (light : diffuse F r) :
    ∃ b : Run device Unit, acceptsAll b F ∧
      ∀ {U : ℕ → ℕ}, Savings H U → ∃ a : Run device Unit, improves b a F U := by
  let edge := legal rec
  let b := funded h sp (untouched sp) edge
  refine ⟨account b,fun {_} V {_} _ _ => sound h V rec light b (paced h sp (untouched sp) edge),?_⟩
  intro U sel
  let a := funded h sp sel edge
  have less := ordered_work h sp sel edge
  refine ⟨account a,rfl,fun {_} V {_} _ _ => sound h V rec light a (paced h sp sel edge),
    keep_menu h sp sel edge,fun {_} V {_} {_} ready _ => preserves V ready less,less,
    extra h sp sel edge,?_,?_⟩
  · intro i zero
    apply preserved b a
    intro j le
    rw [← give_back sp sel k j,Nat.eq_zero_of_le_zero ((sel.grows le).trans zero.le),Nat.add_zero]
  intro i same
  change [advance (routeOf F) (charge k H (fun _ => 0)) i] =
    [advance (routeOf F) (charge k H U) i]
  rw [advance,advance,← give_back sp sel k (i+1),← give_back sp sel k i,same,
    Nat.add_sub_add_right]

#print axioms D0.Origin.Path.preserves
#print axioms D0.Origin.Path.keep_menu
#print axioms D0.Origin.Path.economical
end D0.Origin.Path
