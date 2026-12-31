import GridLimit

/-!
Tight price trade-off on *one and the same* reader.
Profiles are answer functions, even if the encoders and path costs vary.
-/
noncomputable section
namespace D0.TwoPrices
open D0.JointTest D0.OneReader D0.Addressed
open scoped Classical

variable {Q A : Type}

abbrev cap (b : ℕ) := Nat.fib (b+1)

theorem plus (b : ℕ) : cap (b+2) = cap (b+1) + cap b := by
  unfold cap
  rw [show b+2+1=b+1+2 by omega, Nat.fib_add_two]
  exact Nat.add_comm _ _

theorem positive (b : ℕ) : 1 ≤ cap b :=
  Nat.fib_mono (show 1 ≤ b+1 by omega)

theorem prod (b d : ℕ) : cap b * cap d ≤ cap (b+d) := by
  induction b using Nat.twoStepInduction with
  | zero => simp [cap]
  | one =>
    rw [show cap 1 = 1 by rfl,one_mul]
    exact Nat.fib_mono (by omega)
  | more b h g =>
    rw [plus, add_mul,show b+2+d=b+d+2 by omega, plus (b+d)]
    rw [show b+1+d=b+d+1 by omega] at g
    exact Nat.add_le_add g h

def seen : Ticket Q → ℕ → Finset (Q → Prop)
  | .stop f, _ => {f}
  | .fork _ _, 0 => ∅
  | .fork t _, 1 => seen t 0
  | .fork t u, b+2 => seen t (b+1) ∪ seen u b

theorem path_iff (t : Ticket Q) (f : Q → Prop) (b : ℕ) :
    Fits f t b ↔ f ∈ seen t b := by
  induction t generalizing b with
  | stop g =>
    simp only [Fits,seen,Finset.mem_singleton]
    exact ⟨fun h => (funext (fun q => propext (h q))).symm, fun e => by rw [e]; simp⟩
  | fork t u ht hu =>
    match b with
    | 0 => simp [Fits, seen]
    | 1 => simp [Fits, seen, ht]
    | b+2 => simp [Fits, seen, ht, hu]

theorem limited (t : Ticket Q) (b : ℕ) : (seen t b).card ≤ cap b := by
  induction t generalizing b with
  | stop g => simpa [seen] using positive b
  | fork t u ht hu =>
    match b with
    | 0 => simp [seen]
    | 1 => exact ht 0
    | b+2 =>
      rw [seen,plus]
      exact (Finset.card_union_le _ _).trans (Nat.add_le_add (ht _) (hu _))

/-- Long capacity plus the space occupied by the short leaves. -/
theorem occupancy (t : Ticket Q) (b d : ℕ) :
    (seen t (b+d)).card + (seen t b).card * (cap d - 1) ≤ cap (b+d) := by
  induction t generalizing b with
  | stop g =>
    simp only [seen,Finset.card_singleton,one_mul]
    have h : cap d ≤ cap (b+d) := Nat.fib_mono (by omega)
    have := positive d
    omega
  | fork t u ht hu =>
    match b with
    | 0 => simpa [seen] using limited (t.fork u) d
    | 1 =>
      cases d with
      | zero => simpa [show cap 0 = 1 by rfl] using limited (t.fork u) 1
      | succ d =>
        rw [show 1+(d+1)=d+2 by omega,seen,seen,plus d]
        have l := ht 0
        rw [Nat.zero_add] at l
        have r := limited u d
        have w := Finset.card_union_le (seen t (d+1)) (seen u d)
        omega
    | b+2 =>
      rw [show b+2+d=b+d+2 by omega,seen,seen,plus (b+d)]
      have l := ht (b+1)
      rw [show b+1+d=b+d+1 by omega] at l
      have r := hu b
      have w := Finset.card_union_le (seen t (b+d+1)) (seen u (b+d))
      have v := Nat.mul_le_mul_right (cap d-1) (Finset.card_union_le (seen t (b+1)) (seen u b))
      rw [add_mul] at v
      omega

theorem count_bound [Fintype A] {ask : A → Q → Prop}
    (sep : Separates ask) (t : Ticket Q) (b : ℕ) (h : ∀ x, Fits (ask x) t b) :
    Fintype.card A ≤ (seen t b).card := by
  let f : A → ↥(seen t b) := fun x => ⟨ask x, (path_iff t _ _).mp (h x)⟩
  have inject : Function.Injective f := by
    intro i j he
    have e : ask i = ask j := congrArg Subtype.val he
    exact sep i j (by rw [e]; simp)
  simpa using Fintype.card_le_of_injective f inject

theorem necessary [Fintype A] {ask : A → Q → Prop}
    (sep : Separates ask) (t : Ticket Q) (b d : ℕ)
    (all : ∀ x, Fits (ask x) t (b+d))
    (S : Finset A) (short : ∀ x ∈ S, Fits (ask x) t b) :
    S.card ≤ cap b ∧ Fintype.card A + S.card * (cap d - 1) ≤ cap (b+d) := by
  have sep' : Separates (fun x : ↥S => ask x) :=
    fun _ _ h => Subtype.ext (sep _ _ h)
  have k := count_bound sep' t b (fun x => short x x.property)
  rw [Fintype.card_coe] at k
  exact ⟨k.trans (limited _ _),
    (Nat.add_le_add (count_bound sep t _ all) (Nat.mul_le_mul_right _ k)).trans
      (occupancy _ _ _)⟩

#print axioms path_iff
#print axioms occupancy
#print axioms necessary
end D0.TwoPrices
