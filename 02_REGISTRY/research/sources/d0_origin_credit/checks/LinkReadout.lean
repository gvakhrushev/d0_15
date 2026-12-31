import LinkLaw

/-!
The old quotes determine the answers for each individual action list.
Ordinary permission and the two-sided final goal are kept separate.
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
open D0.Foundation.M1ClassAdmissibility
variable {b₀ a₀ : Run device Unit} {H U : ℕ → ℕ}
variable {S : Type} {σ : ℕ → S} {a l t₀ : ℕ}

open D0.Origin.SingleBill

theorem fits_at (y : ℕ → Vertex) (f : ℕ → ℕ) (i n b : ℕ) (R : Zone → ℕ → ℕ) :
    SingleBill.fits (D0.Stationary.tape f y i) R n b ↔
      ∀ t ≤ i, f t + R (y t).1 (i-t+n) ≤ f i+b := by
  unfold SingleBill.fits
  apply forall_congr'
  intro t
  apply forall_congr'
  intro le
  change t ≤ i at le
  simp only [D0.Stationary.tape,Tape.zone,Tape.now,min_eq_left le,min_self]

theorem ordinary_at (fund : Funded y f) (i n b : ℕ) :
    SingleBill.fits (D0.Stationary.tape f y i) price n b ↔ price (y i).1 n ≤ b := by
  rw [fits_at]
  constructor
  · intro yes
    simpa using yes i le_rfl
  intro le t early
  rcases early.eq_or_lt with rfl|earlier
  · simpa using le
  obtain ⟨_,_,scale⟩ := D0.Stationary.roots
  have old : f t+D0.Shared.joint (y t).1 (i-t) ≤ f i := fund.old i t earlier.le
  have less : price (y t).1 (i-t) + price (y t).1 (i-t) ≤ D0.Shared.joint (y t).1 (i-t) :=
    D0.Shared.separate_le ((y t).1,(y t).1) _
  have hi := Pulse.bridge scale (y t).1 (y i).1 (i-t) n
  have lo := five (y t).1 (show 0 < i-t by omega)
  omega

theorem joint_at (fund : Funded y f) (i n b : ℕ) :
    SingleBill.fits (D0.Stationary.tape f y i) D0.Shared.joint n b ↔
      (account fund).quote i n () ≤ b := by
  rw [fits_at]
  constructor
  · intro yes
    obtain ⟨t,le,eq⟩ := inherited_charge fund i n
    have ok := yes t le
    omega
  intro le t early
  exact (inherited_bound fund early _).trans (Nat.add_le_add_left le _)

structure Close (q r : Tape) (L : ℕ) : Prop where
  depth : q.depth = r.depth
  name : q.zone q.depth = r.zone r.depth
  single : ∀ n b, SingleBill.fits q price n b ↔ SingleBill.fits r price n b
  both : ∀ n < L, ∀ b, SingleBill.fits q D0.Shared.joint n b ↔
    SingleBill.fits r D0.Shared.joint n b

def sameList (q r : Tape) (w : List Move) :=
  (device.executable q w ↔ device.executable r w) ∧
  device.totalPrice q w = device.totalPrice r w ∧
  ∀ n, SingleBill.goal q n (finish q w) ↔ SingleBill.goal r n (finish r w)

theorem follow_list {q r : Tape} (nearby : Close q r L) (w : List Move) (short : w.length < L) :
    (device.executable q w ↔ device.executable r w) ∧
    device.totalPrice q w = device.totalPrice r w ∧ Close (finish q w) (finish r w) (L-w.length) := by
  induction w generalizing q r L with
  | nil => exact ⟨Iff.rfl,rfl,nearby⟩
  | cons m w ih =>
    rw [List.length_cons] at short ⊢
    have another : Close (post q m) (post r m) (L-1) := by
      refine ⟨congrArg Nat.succ nearby.depth,by simp [post,Tape.zone],?_,?_⟩
      · intro n b
        rw [after,after,nearby.single]
      intro n le b
      rw [after,after,nearby.both (1+n) (by omega)]
    obtain ⟨ok,pay,tail⟩ := ih another (by omega)
    have allow : permitted q m ↔ permitted r m := by
      rw [SingleBill.next,SingleBill.next,nearby.name,nearby.single]
    rw [show L-(w.length+1)=L-1-w.length by omega]
    exact ⟨and_congr allow ok,congrArg (fun c : ℝ => (m.2:ℝ)+c) pay,tail⟩

theorem all_lists (a : Funded y f) (b : Funded y g) (i : ℕ)
    (eq : ∀ n < L, (account a).quote i n () = (account b).quote i n ())
    (w : List Move) (short : w.length < L) :
    sameList ((account a).here i ()) ((account b).here i ()) w := by
  have st : Close (D0.Stationary.tape f y i) (D0.Stationary.tape g y i) L := by
    refine ⟨rfl,rfl,?_,?_⟩
    · intro n c
      rw [ordinary_at a,ordinary_at b]
    intro n le c
    rw [joint_at a,joint_at b,eq n le]
  obtain ⟨ok,pay,done⟩ := follow_list st w short
  refine ⟨ok,pay,?_⟩
  intro n
  change SingleBill.goal (D0.Stationary.tape f y i) n (finish (D0.Stationary.tape f y i) w) ↔
    SingleBill.goal (D0.Stationary.tape g y i) n (finish (D0.Stationary.tape g y i) w)
  rw [endpoint,endpoint,st.depth,done.depth,done.both 0 (by omega)]

#print axioms D0.Origin.Path.fits_at
#print axioms D0.Origin.Path.ordinary_at
#print axioms D0.Origin.Path.joint_at
#print axioms D0.Origin.Path.follow_list
#print axioms D0.Origin.Path.all_lists
end D0.Origin.Path
