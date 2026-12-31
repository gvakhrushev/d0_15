import TailGap
import LinkPair

/-!
Spend one more tick exactly once, on the same name. Every earlier
action is unchanged. Even the long tests can still be met on this
altered continuation at all scales.
-/
noncomputable section
namespace D0.Origin.Path
open D0.ScenePrice D0.Stationary D0.Far D0.Bias D0.JointTest D0.Origin.Competition
open D0.Foundation.VerifiabilityNecessity D0.Foundation.EndogenousActionQuantum
open D0.Meter D0.Shared Filter Serial
open scoped Classical Topology

variable {p r k : ℝ} {i j n l d t M N c : ℕ} {s u : Zone}
  {y : ℕ → Vertex} {f : ℕ → ℕ} {F : ∀ d, D0.Bias.Stream d ℕ}
  {P : VerificationProtocol} {R : Type} {emit : R → List Bool} {work : Expenses ℕ}

def extraOnce (f : ℕ → ℕ) (i j : ℕ) := f j + if i < j then 1 else 0

theorem extra_old (f : ℕ → ℕ) (i : ℕ) : ∀ j ≤ i, f j = extraOnce f i j :=
  fun _ le => by rw [extraOnce,if_neg (not_lt.mpr le),Nat.add_zero]

theorem extra_fund (fund : Funded y f) (i : ℕ) : Funded y (extraOnce f i) := by
  apply fund_plus fund
  · exact if_neg (by omega)
  intro j l le
  dsimp
  split_ifs <;> omega

theorem extra_price (fund : Funded y f) (i j : ℕ) :
    (account (extra_fund fund i)).spent j () =
      (account fund).spent j () + if i = j then 1 else 0 := by
  have one := paid_nat fund j
  have two := paid_nat (extra_fund fund i) j
  have obs (x : ℕ) (ok : extraOnce f i j + x = extraOnce f i (j+1)) :
      x = (account fund).spent j () + if i = j then 1 else 0 := by
    unfold extraOnce at ok
    split_ifs at * <;> omega
  exact obs _ two

theorem extra_past (fund : Funded (routeOf F) f) (i : ℕ) :
    samePreparation fund (extra_fund fund i) i := by
  refine ⟨fun j le => preserved fund _ (fun t lo => extra_old _ i t (lo.trans le)),?_⟩
  intro j le
  change [advance (routeOf F) f j] = [advance _ (extraOnce f i) j]
  rw [advance,advance,← extra_old f i _ le,← extra_old f i _ le.le]

theorem extra_success (h : Scale p r k) (fund : Funded (routeOf F) f) (rec : Record F)
    (V : VerificationContract P) (ready : supplies emit)
    (live : tests (account fund) () P emit work F c) (i : ℕ) :
    acceptsAll (account (extra_fund fund i)) F ∧
    tests (account (extra_fund fund i)) () P emit work F 1 := by
  have old := retained fund
  have scales := ((uniform_readers h V old rec ready).mp ⟨_,live⟩).1
  obtain ⟨speed,light⟩ := (equivalent h V old rec ready scales).mp ⟨_,live⟩
  have good : pace (account (extra_fund fund i)) () k := by
    intro ε pos
    obtain ⟨b,ok⟩ := speed ε pos
    refine ⟨b+1,fun n => ?_⟩
    have upper := ok n
    rw [amount,Nat.zero_add] at upper ⊢
    rw [← extra_old f i 0 (by omega),extraOnce,Nat.cast_add]
    split <;> push_cast <;> linarith
  have all : acceptsAll (account (extra_fund fund i)) F :=
    fun {_} v {_} _ _ => sound h v rec light _ good
  exact ⟨all,probes h scales (all V emit work).2.2.2⟩

#print axioms D0.Origin.Path.extra_old
#print axioms D0.Origin.Path.extra_fund
#print axioms D0.Origin.Path.extra_price
#print axioms D0.Origin.Path.extra_past
#print axioms D0.Origin.Path.extra_success
end D0.Origin.Path
