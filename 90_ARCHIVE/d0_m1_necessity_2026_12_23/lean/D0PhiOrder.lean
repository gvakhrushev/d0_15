import D0PhiRepeat

/-! Two deterministic realizations of the assignment in (Ск94). An
earlier AB or BA selects the rule. Both have the same multiset of
complete assignments, even though the raw weights on assignments differ. -/
namespace D0.PhiTest
open D0.M1Test

def countB {n : ℕ} (w : Word n) := ∑ i, (w i).toNat

def signedOrder {n : ℕ} (w : Word n) : ℤ := n - 2 * (countB w : ℤ)
def plain {n : ℕ} (w : Word n) := (signedOrder w).natAbs

def assign : (n : ℕ) → Word n → Word n
  | 0, w => w
  | n+1,w =>
    let u := assign n (fun i => w i.castSucc)
    Fin.snoc (α := fun _ => Bool) u
      (if 0 < signedOrder u then !(w (Fin.last n)) else w (Fin.last n))

variable {n : ℕ}

theorem earlier (w : Word (n+1)) (i : Fin n) :
    assign (n+1) w i.castSucc = assign n (fun i => w i.castSucc) i := by
  simp [assign]

theorem assign_bijective (n : ℕ) : Function.Bijective (assign n) := by
  suffices inj : Function.Injective (assign n) from
    (Fintype.bijective_iff_injective_and_card _).mpr ⟨inj,rfl⟩
  induction n with
  | zero => exact fun _ _ _ => Subsingleton.elim _ _
  | succ n ih =>
    intro w v e
    have same : (fun i : Fin n => w i.castSucc) = fun i => v i.castSucc := by
      apply ih
      exact funext fun i => by simpa only [earlier] using congrFun e i.castSucc
    funext i
    refine Fin.lastCases ?_ (fun j => congrFun same j) i
    have hit := congrFun e (Fin.last n)
    simp only [assign,same,Fin.snoc_last] at hit
    split at hit <;> simpa using hit

/-- Permutation of multiplicities, for an arbitrary real charge at
each complete assignment including the signs and the failed trials. -/
theorem trace_sum {R : Type} [AddCommMonoid R] (f : Word n → R) :
    ∑ w : Word n, f (assign _ w) = ∑ w : Word n, f w :=
  Equiv.sum_comp (Equiv.ofBijective (assign n) (assign_bijective n)) f

def sn (w : Word n) (b : Bool) : Word (n+1) := Fin.snoc (α := fun _ => Bool) w b

theorem signed_snoc (w : Word n) (b : Bool) :
    signedOrder (sn w b) = signedOrder w + (if b then -1 else 1) := by
  have e : countB (sn w b) = countB w + b.toNat := by
    simp [countB,sn,Fin.sum_univ_castSucc]
  rw [signedOrder,e,signedOrder]
  cases b <;> simp <;> omega

theorem actual_walk (n : ℕ) (w : Word n) : plain (assign n w) = walk n w := by
  induction n with
  | zero => simp [plain,assign,walk,signedOrder,countB]
  | succ n ih =>
    let u : Word n := fun i => w i.castSucc
    let v := assign n u
    change plain (sn v (if 0 < signedOrder v then !(w (Fin.last n))
      else w (Fin.last n))) = _
    rw [plain,signed_snoc,walk,← ih]
    change _ = if w (Fin.last n) then (signedOrder v).natAbs+1 else fall (signedOrder v).natAbs
    generalize signedOrder v = d
    by_cases sign : 0 < d <;> cases b : w (Fin.last n) <;>
      simp [sign,fall] <;> (try split_ifs) <;> omega

theorem inherited_mass (w : Word n) : weight w = p^(n+countB w) := by
  have e (i : Fin n) : letterWeight p (w i) = p^(1+(w i).toNat) := by
    cases w i <;> simp [letterWeight]
  simp only [weight,e,Finset.prod_pow_eq_pow_sum,Finset.sum_add_distrib,Finset.sum_const,
    Finset.card_univ,Fintype.card_fin,smul_eq_mul,mul_one,countB]

theorem equal_preparation (w : Word n) (b : Bool) :
    let u := code b
    letterWeight p u.1 * letterWeight p u.2 * weight w = p^3 * weight w :=
  congrArg (fun z => z * weight w) (two_orders p b).2.1

end D0.PhiTest
