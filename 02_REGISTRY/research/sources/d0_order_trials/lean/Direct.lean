import SceneRate
import Mathlib.Analysis.SpecialFunctions.Log.Base
import Mathlib.Topology.Order.IntermediateValue

/-!
Apply stationarity to the *same* trajectory, with the actual alternative
executing the same requested destinations in the source dynamics.
-/
noncomputable section
namespace D0.Stationary
open D0.ScenePrice
open D0.Meter
open D0.Foundation.EndogenousActionQuantum

theorem roots : ∃ p r : ℝ, Scale p r (Real.logb p r) := by
  let f : ℝ → ℝ := fun x => x^2-x-1
  let g : ℝ → ℝ := fun x => x^3-359*x-2574
  obtain ⟨p,⟨lo,hi⟩,zero⟩ := intermediate_value_Icc
    (show (1.618:ℝ) ≤ 1.6181 by norm_num) (f := f)
    (by unfold f; fun_prop) (show (0:ℝ) ∈ Set.Icc (f 1.618) (f 1.6181) by
      norm_num [f])
  obtain ⟨r,⟨l,u⟩,z⟩ := intermediate_value_Icc
    (show (21.83:ℝ) ≤ 21.84 by norm_num) (f := g)
    (by unfold g; fun_prop) (show (0:ℝ) ∈ Set.Icc (g 21.83) (g 21.84) by
      norm_num [g])
  refine ⟨p,r,?_,?_,?_,?_,?_,?_,?_⟩
  · unfold f at zero
    linarith
  · exact lt_of_le_of_ne lo (fun e => by rw [← e] at zero; norm_num [f] at zero)
  · exact lt_of_le_of_ne hi (fun e => by rw [e] at zero; norm_num [f] at zero)
  · unfold g at z
    linarith
  · exact lt_of_le_of_ne l (fun e => by rw [← e] at z; norm_num [g] at z)
  · exact lt_of_le_of_ne u (fun e => by rw [e] at z; norm_num [g] at z)
  · exact Real.rpow_logb (by linarith) (by linarith) (by linarith)

def tape (A : ℕ → ℕ) (v : ℕ → Vertex) (d : ℕ) : Tape :=
  ⟨d, fun i => A (min i d), fun i => v (min i d)⟩

/-- No unobserved future is stored in this preparation. -/
theorem conserved (A : ℕ → ℕ) (v : ℕ → Vertex) (d n : ℕ) :
    bill (tape A v d).balance (tape A v d).zone d n = bill A (fun i => (v i).1) d n := by
  simp only [bill,required,tape,Tape.zone,min_self]
  congr 1
  apply Finset.sup_congr rfl
  intro t ht
  rw [min_eq_left (Nat.le_of_lt_succ (Finset.mem_range.mp ht))]

def Replacement (q : Tape) (v : ℕ → Vertex) (n paid : ℕ) : Prop :=
  ∃ l : List Move, device.executable q l ∧
    (finish q l).depth = q.depth+n ∧
    (∀ j ≤ n, (finish q l).point (q.depth+j) = v j) ∧
    device.totalPrice q l < (paid : ℝ)

theorem realize {A : ℕ → ℕ} {v : ℕ → Vertex} {d n : ℕ}
    (fund : Solvent A (fun i => (v i).1) d)
    (adjacent : ∀ i, (v i).1 ≠ (v (i+1)).1)
    (cost : A d + bill A (fun i => (v i).1) d n < A (d+n)) :
    Replacement (tape A v d) (fun i => v (d+i)) n (A (d+n)-A d) := by
  let q := tape A v d
  let w := fun i => v (d+i)
  have solvent' : solventAt q := by
    intro t ht
    change t ≤ d at ht
    simpa only [q,tape,Tape.zone,min_self,min_eq_left ht] using fund t ht
  have root : q.point q.depth = w 0 := by simp [q,tape,w]
  have req : request w n := fun i _ => adjacent (d+i)
  obtain ⟨ok,same⟩ := live solvent' root req
  refine ⟨plan q w n,ok,same.count,fun i h => (same.added i h).2,?_⟩
  rw [attained solvent' root req]
  have less : bill q.balance q.zone q.depth n < A (d+n)-A d := by
    rw [show q.depth = d from rfl,conserved]
    omega
  exact_mod_cast less

variable {p r k : ℝ} {Ω : Type*} {P : Set Ω → ℝ}
  {A : Ω → ℕ → ℕ} {v : Ω → ℕ → Vertex}

theorem actual (scale : Scale p r k)
    (funded : ∀ x j, Solvent (A x) (fun i => (v x i).1) j)
    (adjacent : ∀ x i, (v x i).1 ≠ (v x (i+1)).1)
    (law : Law (excess A k) P) :
    ∃ c : ℝ, 0 < c ∧ ∀ n, c ≤ P {x | ∀ d < n,
      Replacement (tape (A x) (v x) d) (fun i => v x (d+i)) (n-d) (A x n-A x d)} := by
  obtain ⟨c,pos,freq⟩ := stop_obstruction scale funded law
  refine ⟨c,pos,fun n => (freq n).trans (law.mono _ _ ?_)⟩
  intro x hx d hd
  have cheaper' := hx d hd
  have done := realize (n := n-d) (funded x d) (adjacent x)
  rw [Nat.add_sub_of_le hd.le] at done
  exact done cheaper'

#print axioms roots
#print axioms conserved
#print axioms realize
#print axioms actual
end D0.Stationary
