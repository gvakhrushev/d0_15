import PathLeaves

/-!
A finite menu, fixed before the stream is known. Only two-letter
packets of the original graph are used. Each tree covers the actual
packet alphabet, with exactly as many leaves as meanings.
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
open D0.OneReader
variable {X : Type} {C : Finset X} {T T' : Ticket X}

abbrev ShortPacket (s : Zone) := Packet 1 (steps 1) s

def address (s : Zone) : ShortPacket s ≃ Fin (entries 2 s) :=
  let first : ShortPacket s ≃ Parts 1 1 s :=
    { toFun := fun u => ⟨u.1,u.2.1⟩
      invFun := fun u => ⟨u.1,u.2,()⟩
      left_inv := fun _ => rfl
      right_inv := fun _ => rfl }
  first.trans ((orderEquiv 1 1 s).trans (number 2 s))

theorem alphabet (s : Zone) : 458 ≤ entries 2 s ∧ entries 2 s ≤ 502 := by
  cases s <;> decide

theorem chosen_length (s : Zone) (b : ShortPacket s) (j : Fin 457) :
    ∃ T, plainTree Finset.univ T ∧ Blind.amount T (fun y => b=y) = j.val+3 := by
  have room : j.val+1 < (Finset.univ : Finset (ShortPacket s)).card := by
    rw [Finset.card_univ,Fintype.card_congr (address s),Fintype.card_fin]
    have high := alphabet s
    omega
  obtain ⟨t,ok,cost⟩ := assign_depth b (Finset.mem_univ _) j.val room
  have all : Knows t := fun x => (ok.2 x).mpr (Finset.mem_univ _)
  refine ⟨t,ok,?_⟩
  have short : Nat.find (all b) = j.val+1 :=
    le_antisymm (Nat.find_min' (all b) ((cost _).mpr le_rfl)) ((cost _).mp (Nat.find_spec (all b)))
  rw [Blind.actual all b,D0.Bias.least,short]

def shown (s : Zone) (j : Fin 502) : ShortPacket s :=
  (address s).symm ⟨j.val % entries 2 s,Nat.mod_lt _ (D0.ScenePrice.nonempty _ _)⟩

theorem all_shown (s : Zone) (b : ShortPacket s) : ∃ j, shown s j = b := by
  refine ⟨⟨((address s) b).val,lt_of_lt_of_le ((address s) b).isLt (alphabet s).2⟩,?_⟩
  unfold shown
  apply (address s).injective
  rw [Equiv.apply_symm_apply]
  exact Fin.ext (Nat.mod_eq_of_lt ((address s) b).isLt)

def bank (j : Fin 502) (l : Fin 457) : Dictionary 1 1 :=
  fun s => (chosen_length s (shown s j) l).choose

theorem complete_tree (j : Fin 502) (l : Fin 457) (s : Zone) :
    Knows (bank j l s) ∧ (bank j l s).outputs.length = entries 2 s := by
  have ok := (chosen_length s (shown s j) l).choose_spec.1
  refine ⟨fun x => (ok.2 x).mpr (Finset.mem_univ _),?_⟩
  rw [bank,ok.1,Finset.card_univ,Fintype.card_congr (address s),Fintype.card_fin]

theorem exact_pair (B : Stream 1 ℕ) (i : ℕ) :
    ∃ j : Fin 502, ∀ l : Fin 457, sumAt (B.send 1) (bank j l) (bank j 0) i 1 = l.val+6 := by
  let a := B.send 1
  let v := a.turn i 0
  obtain ⟨j,eq⟩ := all_shown (a.loc v) (a.issue v)
  have cost (l : Fin 457) : notice a (bank j l) i 0 = l.val+3 := by
    have yes := (chosen_length (a.loc v) (shown (a.loc v) j) l).choose_spec.2
    change Blind.amount (bank j l (a.loc v)) (fun y => shown (a.loc v) j=y) = _ at yes
    rw [eq] at yes
    exact yes
  refine ⟨j,fun l => ?_⟩
  change sumAt a _ _ _ _ = _
  rw [sumAt,Finset.sum_range_one,cost,cost]
  rfl

#print axioms D0.Origin.Path.alphabet
#print axioms D0.Origin.Path.chosen_length
#print axioms D0.Origin.Path.all_shown
#print axioms D0.Origin.Path.complete_tree
#print axioms D0.Origin.Path.exact_pair
end D0.Origin.Path
