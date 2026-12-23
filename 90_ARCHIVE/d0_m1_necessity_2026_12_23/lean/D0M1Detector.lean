import D0M1Controls

/-!
Finite positive readout for the actual pulse registers. The question here is
whether retaining both operator and response under refinement repairs the
implication. The raw number of ticks is recovered prior to any rescaling.
-/

namespace D0.M1Test
open Matrix

/-- Three public detector cells. Each activated cell has unit response. -/
def pulse (r : Request) (j : Fin 3) : ℝ :=
  if j.val < (observe r).length then 1 else 0

theorem length_range (r : Request) :
    1 ≤ (observe r).length ∧ (observe r).length ≤ 3 := by
  refine ⟨ticks_pos r.setup r.inputs r.channel r.polarity,?_⟩
  change ticks r.setup r.inputs r.channel r.polarity ≤ 3
  unfold ticks
  cases flag r.inputs r.channel r.polarity <;>
    cases (r.setup.reread && r.inputs.2 && (r.channel == 0) && r.polarity) <;> decide

theorem pulse_sum (r : Request) :
    ∑ j : Fin 3, pulse r j = ((observe r).length : ℝ) := by
  have b := length_range r
  have h : (observe r).length = 1 ∨ (observe r).length = 2 ∨
      (observe r).length = 3 := by omega
  rw [Fin.sum_univ_succ,Fin.sum_univ_succ,Fin.sum_univ_succ]
  rcases h with h | h | h <;> norm_num [pulse,h]

noncomputable section
variable {I J : Type} [DecidableEq I] [DecidableEq J]

def detector (w : I → Request) : Matrix (I × Fin 3) (I × Fin 3) ℝ :=
  diagonal (fun z => pulse (w z.1) z.2)

def restriction (e : I ↪ J) : Matrix (I × Fin 3) (J × Fin 3) ℝ :=
  fun u v => if (e u.1,u.2) = v then 1 else 0

variable [Fintype I] [Fintype J]

def response (w : I → Request) := (detector w)ᴴ * detector w

theorem positive_response (w : I → Request) : (response w).PosSemidef :=
  Matrix.posSemidef_conjTranspose_mul_self _

theorem response_eq (w : I → Request) : response w = detector w := by
  rw [response,detector,diagonal_conjTranspose,diagonal_mul_diagonal]
  congr 1
  funext x
  by_cases h : x.2.val < (observe (w x.1)).length <;> simp [pulse,h]

theorem natural (e : I ↪ J) (w : I → Request) (v : J → Request)
    (retain : ∀ i, v (e i) = w i) :
    restriction e * detector v = detector w * restriction e ∧
    restriction e * response v = response w * restriction e := by
  rw [response_eq,response_eq,and_self]
  ext i j
  rw [detector,detector,mul_diagonal,diagonal_mul]
  by_cases h : (e i.1,i.2) = j
  · subst j
    simp [restriction, retain]
  · simp [restriction,h]

/-- The raw quadratic readout agrees with the actual price for every request. -/
theorem read_price (w : I → Request) (i : I) (h : History) :
    ∑ j : Fin 3, response w (i,j) (i,j) = meter.action h (w i :: h) := by
  rw [meter_exact,response_eq]
  simpa [detector] using pulse_sum (w i)

abbrev Inputs (n : ℕ) := Fin (n+1) × Fin 74 × Bool

def panel (a : Setup) (x : Pair) (n : ℕ) (u : Inputs n) : Request :=
  ⟨a,x,n,u.1,u.2.1,u.2.2⟩

def charge (a : Setup) (x : Pair) (n : ℕ) (u : Inputs n) : ℝ :=
  ∑ j : Fin 3, response (panel a x n) (u,j) (u,j)

/-- All signed responses and the *entire* paid covector agree, including
off-shell probes and every copy. -/
theorem same_observable (a : Setup) (x : Pair) (n : ℕ) (v : Bank n) :
    ((family a).stage x n).paid v =
      ∑ c : Fin (n+1), ∑ i : Fin 74,
        (charge a x n (c,i,true) - charge a x n (c,i,false)) * v c i := by
  have z (u : Inputs n) : charge a x n u = meter.action [] (panel a x n u :: []) :=
    read_price _ _ _
  simp only [z]
  exact all_columns a x n v []

/-- Explicit cumulative panels. The old blocks keep their own original
requests. No remeasurement of an old tick in a new unit is needed. -/
abbrev Archive (n : ℕ) := (k : Fin (n+1)) × Inputs k.val

def saved (a : Setup) (x : Pair) (n : ℕ) (u : Archive n) :=
  panel a x u.1.val u.2

def extend (n : ℕ) : Archive n ↪ Archive (n+1) where
  toFun u := ⟨u.1.castSucc,u.2⟩
  inj' := by
    rintro ⟨i,u⟩ ⟨j,v⟩ h
    have ij : i = j := Fin.castSucc_injective _ (congrArg Sigma.fst h)
    subst j
    have uv : u = v := eq_of_heq (Sigma.mk.inj h).2
    rw [uv]

theorem keep_both (a : Setup) (x : Pair) (n : ℕ) :
    restriction (extend n) * detector (saved a x (n+1)) =
      detector (saved a x n) * restriction (extend n) ∧
    restriction (extend n) * response (saved a x (n+1)) =
      response (saved a x n) * restriction (extend n) :=
  natural _ _ _ (fun _ => rfl)

/-- A reversible readout. On each old pulse coordinate keep the reported
port for an active tick and swap the two ports otherwise. -/
def stepPort (w : I → Request) (u : (I × Fin 3) × Bool) : (I × Fin 3) × Bool :=
  (u.1,if u.1.2.val < (observe (w u.1.1)).length then u.2 else !u.2)

omit [Fintype I] [DecidableEq I] in
theorem port_twice (w : I → Request) : Function.Involutive (stepPort w) := by
  rintro ⟨⟨i,j⟩,b⟩
  by_cases h : j.val < (observe (w i)).length <;> simp [stepPort,h]

def readPerm (w : I → Request) : Equiv.Perm ((I × Fin 3) × Bool) :=
  ⟨stepPort w, stepPort w, port_twice w, port_twice w⟩

omit [Fintype I] in
/-- Compression to the first port gives exactly the operator used above. -/
theorem first_port (w : I → Request) (u v : I × Fin 3) :
    detector w u v = if readPerm w (v,false) = (u,false) then 1 else 0 := by
  by_cases h : v.2.val < (observe (w v.1)).length
  · by_cases e : u = v
    · subst u
      simp [detector,readPerm,stepPort,pulse,h]
    · simp [detector,readPerm,stepPort,h,e, Ne.symm e]
  · by_cases e : u = v
    · subst u
      simp [detector,readPerm,stepPort,pulse,h]
    · simp [detector,readPerm,stepPort,h,e, Ne.symm e]

/-- A binary register uses the two orders of the old letters. This is
a representation, not a derivation of the letter weights. -/
def code (b : Bool) : Pair := (b,!b)
def decodePair (p : Pair) : Option Bool := if p.1 == p.2 then none else some p.1
def letterWeight (p : ℝ) (b : Bool) : ℝ := if b then p^2 else p

theorem two_orders (p : ℝ) (b : Bool) :
    decodePair (code b) = some b ∧
    letterWeight p (code b).1 * letterWeight p (code b).2 = p^3 ∧
    decodePair (b,b) = none := by
  cases b <;> simp [code,decodePair,letterWeight] <;> ring

end
end D0.M1Test
