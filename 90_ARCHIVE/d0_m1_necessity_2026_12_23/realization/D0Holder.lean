import D0IssuedComparison
import D0Occurrence

/-! Use the one-hit theorem on the actual pair of exchanges. A binary
certificate can refuse. It sees only the returned letter. The launch
domain includes the same return as a legal new input. -/
namespace D0.Response
open D0GRExecution D0.GRFinish

/-- Apply the existing two-letter theorem *to the control itself*. A
nonconstant joint comparison is preserved exactly when the two individual
observations either both change or both stay. No prior XOR convention. -/
theorem simultaneous (C : Turn Names) (q : Bool → Bool → Bool)
    (rename : ∀ a b, q (!a) (!b) = q a b)
    (live : ∃ a b c d, q a b ≠ q c d) (m b : Bool) :
    Old C (fun h => q (slot h.1 m) (slot h.2 m)) b ↔
    ∀ h, (slot (C.act b h).1 m = slot h.1 m ↔ slot (C.act b h).2 m = slot h.2 m) := by
  rw [old_iff, Preserved]
  apply forall_congr'
  intro h
  have e := D0.TwoQuestions.compare_second q rename live
    (slot (C.act b h).1 m) (slot (C.act b h).2 m) (slot h.1 m) (slot h.2 m)
  tauto

theorem joint_or_single (q : Bool → Bool → Bool)
    (rename : ∀ a b, q (!a) (!b) = q a b)
    (live : ∃ a b c d, q a b ≠ q c d) (m b : Bool) :
    let control := fun h : Names => q (slot h.1 m) (slot h.2 m)
    Old both control b ∧ (Old separate control b ↔ b = m) := by
  dsimp only
  rw [simultaneous _ q rename live, simultaneous _ q rename live]
  revert m b
  decide

namespace Holder
variable {I H : Type}
abbrev Input (I H : Type) := (Bool × I × H) × Bool

variable (C : Turn H) (d : I → H → Bool) (out : I → Bool → Bool)

def exchange (x : Input I H) : Input I H :=
  if d x.1.2.1 x.1.2.2 then ((x.2,x.1.2),x.1.1) else x

def mark (x : Input I H) : Input I H :=
  ((x.1.1,x.1.2.1,C.act (out x.1.2.1 x.1.1) x.1.2.2),x.2)

def run (x : Input I H) := exchange d (mark C out (exchange d x))

theorem exchange_twice : Function.Involutive (exchange d) := by
  rintro ⟨⟨a,i,h⟩,c⟩
  cases p : d i h <;> simp [exchange,p]

theorem twice : Function.Involutive (run C d out) := by
  have twice' : Function.Involutive (mark C out) := by
    rintro ⟨⟨a,i,h⟩,c⟩
    simp [mark,C.again _ h]
  intro x
  simp only [run,exchange_twice d _,twice' _]

theorem pairs (x : Input I H) :
    ((run C d out x).1.1 = x.1.1 ∧ (run C d out x).2 = x.2) ∨
    ((run C d out x).1.1 = x.2 ∧ (run C d out x).2 = x.1.1) := by
  rcases x with ⟨⟨a,i,h⟩,c⟩
  cases p : d i h <;> simp [run,exchange,mark,p] <;> split <;> simp

theorem letters (a c : Bool) (i : I) (h : H) :
    (run C d out ((a,i,h),c)).1.1 = (pair C (d i) (out i) h (a,c)).1 := by
  cases p : d i h <;> simp [run,exchange,mark,p,pair,pass_pair] <;> split <;> rfl

def one :=
  ∃ a : Bool, ∃ cert : Bool → Prop,
    (∃ x, cert (run C d out x).1.1) ∧
      ∀ x, cert (run C d out x).1.1 → x.1.1 = a

theorem iff_holds [Nonempty I] [Nonempty H] :
    one C d out ↔ ∀ i β, Preserved C (d i) (out i β) := by
  constructor
  · rintro ⟨a,cert,hit,sound⟩ i
    have all := (D0.TwoQuestions.one_hit (run C d out) (pairs C d out)
      (twice C d out) a cert hit sound).1
    apply (pair_iff _ _ _).mp
    rintro h ⟨u,v⟩
    exact (letters C d out u v i h).symm.trans (all ((u,i,h),v))
  · intro ok
    have all (x : Input I H) : (run C d out x).1.1 = x.1.1 := by
      rcases x with ⟨⟨a,i,h⟩,c⟩
      exact (letters C d out a c i h).trans ((pair_iff _ _ _).mpr (ok i) h (a,c))
    obtain ⟨i⟩ := ‹Nonempty I›
    obtain ⟨h⟩ := ‹Nonempty H›
    exact ⟨false, (· = false), ⟨((false,i,h),true),all _⟩, fun x hx => (all x).symm.trans hx⟩

end Holder

variable (q : Reading) (s : Mask)

def oneCertificate :=
  ∃ (p r : Equiv.Perm (Fin q.size)) (w : Fin q.size → Equiv.Perm Bool),
    Holder.one both (fun i : Fin q.size × Bool × Bool => port q s i.1 i.2.1)
      (fun i _ => delivered (if i.2.2 then q.right.image r else q.left.image p)
        i.1 (w i.1 i.2.1))

theorem one_iff (size : 0 < q.size) :
    oneCertificate q s ↔ (wired q s).returns := by
  letI : Nonempty (Fin q.size) := ⟨⟨0,size⟩⟩
  constructor
  · rintro ⟨p,r,w,ok⟩
    have h := (Holder.iff_holds _ _ _).mp ok
    exact ⟨p,r,w, fun x m =>
      ⟨(old_iff _ _ _).mpr (h (x,m,false) false),(old_iff _ _ _).mpr (h (x,m,true) false)⟩⟩
  · rintro ⟨p,r,w,ok⟩
    refine ⟨p,r,w,(Holder.iff_holds _ _ _).mpr ?_⟩
    rintro ⟨x,m,side⟩ _
    cases side
    · exact (old_iff _ _ _).mp (ok x m).1
    · exact (old_iff _ _ _).mp (ok x m).2

/-- Replacing the old full answer with a single possible sound confirmation
does not change the quantitative separation. -/
theorem first_confirmation {F : Family} {m : Mask} (P : Schedule F m)
    (t : F.Tape) (e : Example P t) (k : ℕ) :
    (∀ c i sign, oneCertificate (F.question t k c i sign) m) ∧
    ((∀ c i sign, oneCertificate (F.question t k c i sign) none) ↔ k = 0) := by
  have eq (mask : Mask) :
      (∀ c i sign, oneCertificate (F.question t k c i sign) mask) ↔
       ∀ c i sign, (wired (F.question t k c i sign) mask).returns :=
    forall_congr' fun c => forall_congr' fun i => forall_congr' fun sign =>
      one_iff _ mask (P.size_pos t k c i sign)
  exact ⟨(eq m).mpr (example_issued P t e k),(eq none).trans (single_test P t e k)⟩

end D0.Response
