import D0.Foundation.VerificationCore
import Mathlib.LinearAlgebra.Dual.Lemmas

/-!
# Transporting a signed assertion through an internal verification

The two signs refer to a claim and to the answer against which it is
checked. They need not be stored in single physical bits. First we derive
the forced change of coordinates when the same verdict is compared again.
Then we count actual executions, including arbitrary internal relays.
No closure of the histories under splicing, preferred clock, or rule for
pricing a comparison is postulated here.
-/

namespace D0.Foundation.ComparisonExchange

/-- Express the same truth value relative to another reference. -/
def carry (p q b : Bool) : Bool := (b ^^ p) ^^ q

/-- Denying the unique recoding changes the verdict in this very history. -/
theorem verdict_iff (b p B q : Bool) :
    (b = p ↔ B = q) ↔ B = carry p q b := by
  cases b <;> cases p <;> cases B <;> cases q <;> decide

theorem join (p q r b : Bool) : carry q r (carry p q b) = carry p r b := by
  cases p <;> cases q <;> cases r <;> cases b <;> decide

theorem same_sign_iff (b p B q : Bool) (faithful : b = p ↔ B = q) :
    b = B ↔ p = q := by
  rw [(verdict_iff _ _ _ _).mp faithful]
  cases b <;> cases p <;> cases q <;> decide

/-- The number of intermediate presentations can depend on the run.
Only places where the same question is actually interpreted are indexed. -/
theorem along_path (b p : ℕ → Bool) (n : ℕ)
    (faithful : ∀ i < n, b i = p i ↔ b (i+1) = p (i+1)) :
    b n = carry (p 0) (p n) (b 0) := by
  induction n with
  | zero => exact (verdict_iff _ _ _ _).mp Iff.rfl
  | succ n ih =>
    rw [(verdict_iff _ _ _ _).mp (faithful n (Nat.lt_succ_self _)),
        ih (fun i hi => faithful i (Nat.lt_succ_of_lt hi)), join]

section Cuts

variable {H Y : Type}

/-- On a complete cut an exact answer may be reached by any later
computation. Even a relational (many-valued) continuation cannot serve
two incompatible old obligations at a common possible outcome. -/
theorem shared_outcome {Z : Type} (claim : H → Bool) (view : H → Y)
    (later : Y → Set Z) (answer : Z → Bool)
    (faithful : ∀ h z, z ∈ later (view h) → answer z = claim h)
    {h k : H} {z : Z} (hz : z ∈ later (view h)) (kz : z ∈ later (view k)) :
    claim h = claim k :=
  (faithful h z hz).symm.trans (faithful k z kz)

end Cuts

section Counts

variable {X Y : Type} [Fintype X] [Fintype Y]

/-- A count on occupied names. Its unit is one history, independent
of any measure that might be used for physically preparing the inputs. -/
def hit (b B : Bool) : ℤ := if b = B then 1 else 0

def total (b : X → Bool) (B : Y → Bool) (F : X ≃ Y) : ℤ :=
  ∑ x, hit (b x) (B (F x))

omit [Fintype Y] in
theorem difference_at_input (b : X → Bool) (B : Y → Bool) (F G : X ≃ Y) :
    total b B F - total b B G =
      ∑ x, (hit (b x) (B (F x)) - hit (b x) (B (G x))) := by
  simp only [total, Finset.sum_sub_distrib]

theorem count_at_output (b : X → Bool) (B : Y → Bool) (F : X ≃ Y) :
    total b B F = ∑ y, hit (b (F.symm y)) (B y) := by
  unfold total
  exact Fintype.sum_equiv F _ _ fun x => by rw [F.symm_apply_apply]

/-- A nonzero discrepancy needs both collisions, in opposite directions.
The two pairs are taken from the two given maps, never from an asserted
ability to splice runs or freely choose a third map. -/
theorem both_collisions (b : X → Bool) (B : Y → Bool) (F G : X ≃ Y)
    (hne : total b B F ≠ total b B G) :
    (∃ x, B (F x) ≠ B (G x)) ∧ (∃ y, b (F.symm y) ≠ b (G.symm y)) := by
  constructor
  · by_contra! h
    exact hne (Finset.sum_congr rfl (fun x _ => by rw [h x]))
  · by_contra! h
    apply hne
    rw [count_at_output, count_at_output b B G]
    exact Finset.sum_congr rfl fun y _ => by rw [h y]

omit [Fintype Y] in
private theorem hit_expansion (b B : Bool) :
    hit b B = 1 - hit b true - hit B true + 2 * hit b true * hit B true := by
  cases b <;> cases B <;> decide

def bothTrue (b : X → Bool) (B : Y → Bool) (F : X ≃ Y) : ℤ :=
  ∑ x, hit (b x) true * hit (B (F x)) true

/-- The two marginals cancel. Only a change of the pairing can contribute. -/
theorem twice_joint (b : X → Bool) (B : Y → Bool) (F G : X ≃ Y) :
    total b B F - total b B G = 2 * (bothTrue b B F - bothTrue b B G) := by
  have expand (E : X ≃ Y) :
      total b B E = (∑ x, (1 - hit (b x) true)) - (∑ y, hit (B y) true) +
        2 * bothTrue b B E := by
    have count : (∑ x, hit (B (E x)) true) = ∑ y, hit (B y) true :=
      E.sum_comp (fun y => hit (B y) true)
    unfold total bothTrue
    simp_rw [fun x => hit_expansion (b x) (B (E x)), mul_assoc]
    rw [Finset.sum_add_distrib, Finset.sum_sub_distrib, count, Finset.mul_sum]
  rw [expand F, expand G]
  ring

end Counts

section Registration

variable {H J : Type} [Fintype H] [Fintype J]

/-- Multiplicity of a complete accessible record, before selecting an
answer. The record may include a clock, work, memory and failed trials. -/
def mass [DecidableEq J] (view : H → J) (j : J) : ℤ :=
  ∑ x, if view x = j then 1 else 0

private theorem regroup [DecidableEq J] (view : H → J) (w : J → ℤ) :
    ∑ x, w (view x) = ∑ j, mass view j * w j := by
  unfold mass
  simp_rw [Finset.sum_mul]
  rw [Finset.sum_comm]
  simp

/-- Count discrepancies of a proposed internal reading on all inputs.
In particular, two wrong registrations are never cancelled here. -/
def mistakes (f g : H → Bool) : ℤ := ∑ x, (1 - hit (f x) (g x))

def yes (f : H → Bool) : ℤ := ∑ x, hit (f x) true

private theorem mistakes_bound (f g : H → Bool) :
    |yes f - yes g| ≤ mistakes f g := by
  unfold yes mistakes
  rw [← Finset.sum_sub_distrib]
  refine (Finset.abs_sum_le_sum_abs _ _).trans (Finset.sum_le_sum fun x _ => ?_)
  cases f x <;> cases g x <;> decide

/-- Twice the change of any common binary registration is at most the
total change of multiplicities. No independence of records is assumed. -/
theorem registration_bound [DecidableEq J] (u v : H → J) (read : J → Bool) :
    2 * |yes (read ∘ u) - yes (read ∘ v)| ≤ ∑ j, |mass u j - mass v j| := by
  let w : J → ℤ := fun j => 2 * hit (read j) true - 1
  have counted (a : H → J) : 2 * yes (read ∘ a) - (∑ _x : H, (1 : ℤ)) =
      ∑ j, mass a j * w j := by
    rw [← regroup, yes, Finset.mul_sum, ← Finset.sum_sub_distrib]
    rfl
  have delta : 2 * (yes (read ∘ u) - yes (read ∘ v)) =
      ∑ j, (mass u j - mass v j) * w j := by
    simp_rw [sub_mul, Finset.sum_sub_distrib, ← counted]
    ring
  rw [← abs_of_pos (show (0 : ℤ) < 2 from by decide), ← abs_mul, delta]
  refine (Finset.abs_sum_le_sum_abs _ _).trans (Finset.sum_le_sum fun j _ => ?_)
  have hw : |w j| = 1 := by unfold w; cases read j <;> decide
  rw [abs_mul, hw, mul_one]

/-- The verdict may be issued at different places and times. Include
that information in J whenever it participates in the decision. -/
theorem discrepancy_bound [DecidableEq J] (f g : H → Bool)
    (u v : H → J) (read : J → Bool) :
    2 * |yes f - yes g| ≤ (∑ j, |mass u j - mass v j|) +
      2 * (mistakes f (read ∘ u) + mistakes g (read ∘ v)) := by
  have h0 := mistakes_bound f (read ∘ u)
  have h1 := mistakes_bound g (read ∘ v)
  have h2 := registration_bound u v read
  have h3 := abs_sub_le (yes f) (yes (read ∘ u)) (yes g)
  have h4 := abs_sub_le (yes (read ∘ u)) (yes (read ∘ v)) (yes g)
  rw [abs_sub_comm (yes (read ∘ v)) (yes g)] at h4
  omega

omit [Fintype J] in
/-- Equal occupancy is derived when the same occupied states are
permuted before a common projection. Individual records may all move. -/
theorem occupied [DecidableEq J] {Y : Type} [Fintype Y] (view : Y → J)
    (F G : H ≃ Y) (j : J) : mass (view ∘ F) j = mass (view ∘ G) j := by
  let w := fun y => if view y = j then (1 : ℤ) else 0
  exact (F.sum_comp w).trans (G.sum_comp w).symm

omit [Fintype H] [Fintype J] in
/-- The old questions can be answered at different later times, with
the submission known. They need only separate the prepared inputs. -/
theorem injection_of_answers {Q : Type} (view : H → J)
    (old : Q → H → Bool) (reply : Q → J → Bool)
    (sep : ∀ x y, (∀ q, old q x = old q y) → x = y)
    (correct : ∀ q x, reply q (view x) = old q x) :
    Function.Injective view := by
  intro x y he
  apply sep
  intro q
  rw [← correct q x, he, correct]

private theorem yes_le (u : H → J) (hu : Function.Injective u) (read : J → Bool) :
    yes (read ∘ u) ≤ yes read := by
  unfold yes hit
  rw [Finset.sum_boole, Finset.sum_boole]
  apply Int.ofNat_le.mpr
  apply Finset.card_le_card_of_injOn u
  · intro x hx
    exact Finset.mem_filter.mpr ⟨Finset.mem_univ _, (Finset.mem_filter.mp hx).2⟩
  · intro x _ y _ he
    exact hu he

private theorem yes_and_no (f : H → Bool) :
    yes f + yes (fun x => !(f x)) = Fintype.card H := by
  unfold yes
  rw [← Finset.sum_add_distrib]
  have h (x : H) : hit (f x) true + hit (!(f x)) true = 1 := by
    cases f x <;> decide
  simp [h]

/-- One common recording of the sign test before disclosure, with
separate recovery of the old questions allowed after disclosure.
No equality of the two images or particular wiring is required. -/
theorem spare_capacity (u v : H → J)
    (hu : Function.Injective u) (hv : Function.Injective v) (read : J → Bool) :
    (Fintype.card H : ℤ) + |yes (read ∘ u) - yes (read ∘ v)| ≤ Fintype.card J := by
  have bounds (a : H → J) (ha : Function.Injective a) :
      yes (read ∘ a) ≤ yes read ∧
      yes (read ∘ a) + (Fintype.card J : ℤ) ≥ yes read + Fintype.card H := by
    have hn : yes (fun x => !(read (a x))) ≤ yes (fun j => !(read j)) :=
      yes_le a ha (fun j => !(read j))
    have h := yes_and_no (read ∘ a)
    have h' := yes_and_no read
    simp only [Function.comp_apply] at h
    exact ⟨yes_le a ha read, by omega⟩
  have h0 := bounds u hu
  have h1 := bounds v hv
  rw [← le_sub_iff_add_le', abs_le]
  constructor <;> omega

end Registration

section Circulation

variable {X : Type} {n : ℕ}

/-- Local commands on a cyclic list of length n+1. Only the first n+1
entries of g are used. No commutation of commands is required. -/
def circulate (g : ℕ → X ≃ X) (x : Fin (n+1) → X) (i : Fin (n+1)) : X :=
  if i.val = 0 then g n (x (Fin.last n))
  else g (i.val-1) (x ⟨i.val-1, by omega⟩)

def before (g : ℕ → X ≃ X) : ℕ → X ≃ X
  | 0 => Equiv.refl X
  | k+1 => (before g k).trans (g k)

/-- Use the coordinates of the same marked junction on every slot.
This is a change of variables on the actual inputs. -/
def atSlots (g : ℕ → X ≃ X) : (Fin (n+1) → X) ≃ (Fin (n+1) → X) :=
  Equiv.piCongrRight (fun i => before g i.val)

private def rotate (G : X ≃ X) (x : Fin (n+1) → X) (i : Fin (n+1)) : X :=
  if i.val = 0 then G (x (Fin.last n)) else x ⟨i.val-1, by omega⟩

private theorem rotate_at (G : X ≃ X) (x : Fin (n+1) → X)
    (k : ℕ) (hk : k ≤ n+1) (i : Fin (n+1)) :
    ((rotate G)^[k] x) i =
      if h : k ≤ i.val then x ⟨i.val-k, by omega⟩
      else G (x ⟨n+1+i.val-k, by omega⟩) := by
  induction k generalizing i with
  | zero => simp
  | succ k ih =>
    rw [Function.iterate_succ_apply', rotate]
    split
    · rw [ih (by omega)]
      simp only [Fin.val_last]
      split_ifs <;> first | omega | (congr 3; omega)
    · rw [ih (by omega)]
      dsimp only
      split_ifs
      · apply congrArg x
        apply Fin.ext
        dsimp only
        omega
      · omega
      · omega
      · apply congrArg G
        apply congrArg x
        apply Fin.ext
        dsimp only
        omega

/-- All entries undergo one complete, ordered composition in the very
same run. This proves a joint preparation, not simultaneous readability
of the resulting signs at a specified physical port. -/
theorem full_lap (g : ℕ → X ≃ X) (x : Fin (n+1) → X) :
    (circulate g)^[n+1] (atSlots g x) = atSlots g (fun i => before g (n+1) (x i)) := by
  have step : Function.Semiconj (atSlots (n := n) g)
      (rotate (before g (n+1))) (circulate g) := by
    intro y
    funext i
    change before g i.val (rotate _ y i) = circulate g (fun j => before g j.val (y j)) i
    rcases i with ⟨_|k, _⟩
    · rfl
    · rfl
  rw [← step.iterate_right (n+1) x]
  apply congrArg (atSlots g)
  funext i
  rw [rotate_at _ _ _ le_rfl, dif_neg (by omega)]
  congr 3
  omega

end Circulation

section AmbiguousWord

variable {X Y I Z : Type}

/-- A useful output is an actual place with both old alternatives,
after allowing a designated set of exceptions. -/
theorem outside_exceptions [Fintype X] [Fintype Y] (F : Bool → X ≃ Y)
    (b : X → Bool) (B : Y → Bool) (skip : Finset Y)
    (large : (skip.card : ℤ) < |total b B (F false) - total b B (F true)|) :
    ∃ y ∉ skip, b ((F false).symm y) ≠ b ((F true).symm y) := by
  classical
  by_contra! agree
  apply (not_le_of_gt large)
  rw [count_at_output, count_at_output b B (F true), ← Finset.sum_sub_distrib]
  refine (Finset.abs_sum_le_sum_abs _ _).trans ?_
  have size : (∑ y : Y, if y ∈ skip then (1 : ℤ) else 0) = skip.card := by
    rw [Finset.sum_boole]
    simp
  rw [← size]
  refine Finset.sum_le_sum fun y _ => ?_
  by_cases h : y ∈ skip
  · rw [if_pos h]
    cases b ((F false).symm y) <;> cases b ((F true).symm y) <;> cases B y <;> decide
  · simp [h, agree y h]

/-- A single ambiguous output, repeated in occupied slots, requires a
full word of supplementary distinctions. The verifier may ask just one
index after delivery. The supplementary profile can include every
permitted continuation, including direct access to the submitted word. -/
theorem all_words_needed (F : Bool → X ≃ Y) (b : X → Bool) (y : Y)
    (opposite : b ((F false).symm y) ≠ b ((F true).symm y))
    (extra : (I → Bool) → (I → X) → Z)
    (answers : ∀ s t x w, (∀ i, F (s i) (x i) = y) → (∀ i, F (t i) (w i) = y) →
      extra s x = extra t w → ∀ i, b (x i) = b (w i)) :
    Function.Injective (fun s => extra s (fun i => (F (s i)).symm y)) := by
  have distinguish : Function.Injective (fun a => b ((F a).symm y)) := by
    intro a c h
    cases a <;> cases c
    · rfl
    · exact (opposite h).elim
    · exact (opposite h.symm).elim
    · rfl
  intro s t he
  funext i
  apply distinguish
  exact answers s t (fun j => (F (s j)).symm y) (fun j => (F (t j)).symm y)
    (by intro j; simp) (by intro j; simp) he i

/-- If even one complete binary word cannot be kept distinct on the
supplementary routes, the discrepancy is bounded by the exceptional
places. No restrictions are made on the algorithm for recovering b. -/
theorem insufficient_extra [Fintype X] [Fintype Y] [Fintype I] [Fintype Z]
    (F : Bool → X ≃ Y) (b : X → Bool) (B : Y → Bool) (skip : Finset Y)
    (extra : (I → Bool) → (I → X) → Z)
    (answers : ∀ s t x w, (∀ i, F (s i) (x i) = F (t i) (w i)) →
      (∀ i, F (s i) (x i) ∉ skip) →
      extra s x = extra t w → ∀ i, b (x i) = b (w i))
    (small : Fintype.card Z < 2 ^ Fintype.card I) :
    |total b B (F false) - total b B (F true)| ≤ (skip.card : ℤ) := by
  classical
  by_contra! h
  obtain ⟨y, hy, hdiff⟩ := outside_exceptions F b B skip h
  have hinj := all_words_needed F b y hdiff extra (by
    intro s t x w hx hw
    exact answers s t x w (fun j => (hx j).trans (hw j).symm)
      (fun j => by rw [hx j]; exact hy))
  have bound := Fintype.card_le_of_injective _ hinj
  rw [Fintype.card_fun, Fintype.card_bool] at bound
  exact (not_le_of_gt small) bound

/-- Fill the physical list with the actual preimages of one proposed
terminal name, using the common origin of the gates at each slot. -/
def prepare {E : Type} {n : ℕ} (g : ℕ → E ≃ E) (mark : Bool → X → E)
    (F : Bool → X ≃ Y) (y : Y) (s : Fin (n+1) → Bool) : Fin (n+1) → E :=
  atSlots g (fun i => mark (s i) ((F (s i)).symm y))

/-- A discrepancy on more than the exceptional names forces a full
binary word of distinctions on the other paths. This concerns actual
joint preparations of a single cyclic run. Access to old evidence can
depend on the entire history, including the initial state and all gates.
The submitted bits themselves can supply exactly these distinctions. -/
theorem lap_obstruction [Fintype X] [Fintype Y] {E : Type} {n : ℕ}
    (g : ℕ → E ≃ E) (mark : Bool → X → E) (read : E → Y)
    (F : Bool → X ≃ Y) (b : X → Bool) (B : Y → Bool) (skip : Finset Y)
    (effect : ∀ s x, read (before g (n+1) (mark s x)) = F s x)
    (extra : (Fin (n+1) → E) → Z)
    (answers : ∀ (s t : Fin (n+1) → Bool) (x w : Fin (n+1) → X),
      let a := atSlots g (fun i => mark (s i) (x i))
      let c := atSlots g (fun i => mark (t i) (w i))
      let out := fun d => (atSlots g).symm ((circulate g)^[n+1] d)
      (∀ i, read (out a i) = read (out c i)) →
      (∀ i, read (out a i) ∉ skip) →
      extra a = extra c → ∀ i, b (x i) = b (w i))
    (large : (skip.card : ℤ) < |total b B (F false) - total b B (F true)|) :
    ∃ y ∉ skip, Function.Injective (fun s : Fin (n+1) → Bool =>
      extra (prepare g mark F y s)) := by
  obtain ⟨y, good, diff⟩ := outside_exceptions F b B skip large
  refine ⟨y, good, all_words_needed F b y diff
    (fun s x => extra (atSlots g (fun i => mark (s i) (x i)))) ?_⟩
  intro s t x w hx hw
  have h := answers s t x w
  dsimp only at h
  simp only [full_lap, Equiv.symm_apply_apply, effect] at h
  exact h (fun i => (hx i).trans (hw i).symm) (fun i => (hx i).symm ▸ good)

end AmbiguousWord

section SharedMemory

variable {H I Y : Type}

/-- Keep the affirmative inputs of one submission and the negative
inputs of the other. The tags distinguish two real kinds of history. -/
abbrev Selected (f : Bool → H → Bool) :=
  {x : H // f false x = true} ⊕ {x : H // f true x = false}

def proposal {f : Bool → H → Bool} : Selected f → Bool
  | .inl _ => false
  | .inr _ => true

def initial {f : Bool → H → Bool} : Selected f → H
  | .inl x => x.1
  | .inr x => x.1

theorem selected_answer {f : Bool → H → Bool} (s : Selected f) :
    f (proposal s) (initial s) = !(proposal s) := by
  cases s with
  | inl x => exact x.2
  | inr x => exact x.2

private theorem selected_ext {f : Bool → H → Bool} (u v : Selected f)
    (tag : proposal u = proposal v) (name : initial u = initial v) : u = v := by
  cases u <;> cases v
  · exact congrArg Sum.inl (Subtype.ext name)
  · cases tag
  · cases tag
  · exact congrArg Sum.inr (Subtype.ext name)

/-- A single code is used for the entire record. The only experiments
needed here are the selected words. For any two such words that leave
the same record, each separately requestable comparison must agree.
Recovery of the old names may use the disclosed submissions. -/
theorem selected_injection (f : Bool → H → Bool) (code : (I → Selected f) → Y)
    (same : ∀ x y, code x = code y → ∀ i,
      f (proposal (x i)) (initial (x i)) = f (proposal (y i)) (initial (y i)))
    (old : ∀ x y, code x = code y → (∀ i, proposal (x i) = proposal (y i)) →
      ∀ i, initial (x i) = initial (y i)) :
    Function.Injective code := by
  intro x y h
  have tags (i : I) : proposal (x i) = proposal (y i) := by
    have hi := same x y h i
    rw [selected_answer (x i), selected_answer (y i)] at hi
    simpa using congrArg Bool.not hi
  funext i
  exact selected_ext _ _ (tags i) (old x y h tags i)

/-- In particular a shared memory cannot in general replace independent
records with just one extra bit. There is no product assumption on the
encoding, or on the times, order and location of the individual requests. -/
theorem word_capacity [Fintype I] [Fintype H] [Fintype Y]
    (f : Bool → H → Bool) (code : (I → Selected f) → Y)
    (same : ∀ x y, code x = code y → ∀ i,
      f (proposal (x i)) (initial (x i)) = f (proposal (y i)) (initial (y i)))
    (old : ∀ x y, code x = code y → (∀ i, proposal (x i) = proposal (y i)) →
      ∀ i, initial (x i) = initial (y i)) :
    (Fintype.card {x : H // f false x = true} +
      Fintype.card {x : H // f true x = false}) ^ Fintype.card I ≤ Fintype.card Y := by
  classical
  have h := Fintype.card_le_of_injective code (selected_injection f code same old)
  rwa [Fintype.card_fun, Fintype.card_sum] at h

end SharedMemory

section Distributed

variable {J D : Type} [Fintype J] [AddCommGroup D] [Module ℚ D]

/-- The domain can be the rational span of differences of *actual*
protocols. This criterion does not require every recombination of
partial histories to be executable. A coefficient is a certificate
of cancellation, not an assumption about the physical cost of a step. -/
theorem balance_iff (events : J → D →ₗ[ℚ] ℚ) (result : D →ₗ[ℚ] ℚ) :
    (∀ d, (∀ j, events j d = 0) → result d = 0) ↔
    ∃ coeff : J → ℚ, ∀ d, (∑ j, coeff j * events j d) = result d := by
  constructor
  · intro h
    have hk : ⨅ j, LinearMap.ker (events j) ≤ LinearMap.ker result := by
      intro d hd
      exact h d (fun j => (Submodule.mem_iInf _).mp hd j)
    obtain ⟨c, hc⟩ := (Submodule.mem_span_range_iff_exists_fun ℚ).mp
      (mem_span_of_iInf_ker_le_ker hk)
    refine ⟨c, fun d => ?_⟩
    simpa only [LinearMap.sum_apply, LinearMap.smul_apply, smul_eq_mul] using
      LinearMap.congr_fun hc d
  · rintro ⟨c, hc⟩ d hd
    rw [← hc]
    simp [hd]

end Distributed

end D0.Foundation.ComparisonExchange
