import D0PhiWitness

/-! Both projection equations at old pulse coordinates. This preserves
the pre-normalization charge, including the tag multiplicity, for actual
comparisons in the model. No claim of a projection onto an old position
inside the assignment is implicit in this choice of readout. -/
namespace D0.PhiTest
open D0.M1Test
noncomputable section

abbrev Tagged (n : ℕ) := (k : Fin (n+1)) × (Inputs k.val × Fin (copies k.val))

def original (x : Pair) (n : ℕ) (a : Tagged n) : Request :=
  panel wide x a.1.val a.2.1

def keepTags (n : ℕ) : Tagged n ↪ Tagged (n+1) where
  toFun a := ⟨a.1.castSucc,a.2⟩
  inj' := by
    rintro ⟨i,u⟩ ⟨j,v⟩ h
    have ij : i = j := Fin.castSucc_injective _ (congrArg Sigma.fst h)
    subst j
    have uv : u = v := eq_of_heq (Sigma.mk.inj h).2
    rw [uv]

theorem paid_naturality (x : Pair) (n : ℕ) :
    restriction (keepTags n) * detector (original x (n+1)) =
      detector (original x n) * restriction (keepTags n) ∧
    restriction (keepTags n) * response (original x (n+1)) =
      response (original x n) * restriction (keepTags n) :=
  natural _ _ _ (fun _ => rfl)

def detection (x : Pair) (n : ℕ) (u : Inputs n) :=
  ∑ t : Fin (copies n), ∑ j : Fin 3,
    let a : Tagged n := ⟨Fin.last n,u,t⟩
    response (original x n) (a,j) (a,j)

theorem all_pulses (x : Pair) (n : ℕ) (c : Fin (n+1)) (i : Fin 74) (s : Bool) :
    detection x n (c,i,s) = ((request n x i s).left.card : ℝ) := by
  have h (t : Fin (copies n)) :
      let a : Tagged n := ⟨Fin.last n,(c,i,s),t⟩
      (∑ j : Fin 3, response (original x n) (a,j) (a,j)) = (ticks wide x i s : ℝ) := by
    exact (read_price (original x n) ⟨Fin.last n,(c,i,s),t⟩ []).trans (meter_exact _ _)
  unfold detection
  dsimp only at h ⊢
  calc
    _ = ∑ _t : Fin (copies n), (ticks wide x i s : ℝ) := by
      apply Finset.sum_congr rfl
      exact fun t _ => h t
    _ = _ := by
      rw [Finset.sum_const,Finset.card_univ,Fintype.card_fin,nsmul_eq_mul,
        (ledger_eq _ _ _ _).1,Nat.cast_mul,mul_comm]

theorem detection_bill (x : Pair) (n : ℕ) (v : Bank n) :
    (expanded x n).paid v = ∑ c : Fin (n+1), ∑ i : Fin 74,
      (detection x n (c,i,true) - detection x n (c,i,false)) * v c i := by
  rw [actual_charge]
  simp only [all_pulses,(ledger_eq _ _ _ true).2,(ledger_eq _ _ _ false).1,Bool.not_true]

end
end D0.PhiTest
