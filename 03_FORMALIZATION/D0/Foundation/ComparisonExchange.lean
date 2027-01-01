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

section ProofByContradiction

variable {H X Q : Type}

/-- A presentation may last a different number of comparisons in each
history. Earlier and later evidence have their own languages. Only
the actual verified propositions are used. -/
structure Presentation (H X Q : Type) where
  origin : H → X
  covers : Function.Surjective origin
  length : H → ℕ
  sign : H → Q → ℕ → Bool
  reference : H → Q → ℕ → Bool
  initial : X → Q → Bool
  terminal : X → Q → Bool
  start : ∀ h q, reference h q 0 = initial (origin h) q
  finish : ∀ h q, reference h q (length h) = terminal (origin h) q
  sound : ∀ h q i, i < length h →
    (sign h q i = reference h q i ↔ sign h q (i+1) = reference h q (i+1))

namespace Presentation

def unchanged (p : Presentation H X Q) (h : H) : Prop :=
  ∀ q, p.sign h q 0 = p.sign h q (p.length h)

/-- Any branch of the proof, including branches of different lengths,
has the same answer about literal retention in the identified languages. -/
theorem unchanged_iff (p : Presentation H X Q) (h : H) :
    p.unchanged h ↔ p.initial (p.origin h) = p.terminal (p.origin h) := by
  have point (q : Q) : p.sign h q 0 = p.sign h q (p.length h) ↔
      p.initial (p.origin h) q = p.terminal (p.origin h) q := by
    have hs := along_path (p.sign h q) (p.reference h q) (p.length h) (p.sound h q)
    rw [p.start, p.finish] at hs
    exact same_sign_iff _ _ _ _ ((verdict_iff _ _ _ _).mpr hs)
  exact ⟨fun hs => funext (fun q => (point q).mp (hs q)),
    fun eq q => (point q).mpr (congrFun eq q)⟩

/-- Count each old origin once. There can be arbitrarily many ways
to reach it and a different set of ways for each origin. -/
def retained (p : Presentation H X Q) : Set X :=
  {x | ∃ h, p.origin h = x ∧ p.unchanged h}

theorem retained_eq (p : Presentation H X Q) :
    p.retained = {x | p.initial x = p.terminal x} := by
  ext x
  constructor
  · rintro ⟨h, rfl, good⟩
    exact (p.unchanged_iff h).mp good
  · intro eq
    obtain ⟨h, rfl⟩ := p.covers x
    exact ⟨h, rfl, (p.unchanged_iff h).mpr eq⟩

theorem same_returns {K : Type} (p : Presentation H X Q) (r : Presentation K X Q)
    (start : p.initial = r.initial) (finish : p.terminal = r.terminal) :
    p.retained = r.retained := by
  rw [p.retained_eq, r.retained_eq, start, finish]

/-- An alternative proof can have more questions, fewer questions,
or different encodings. The translations must work at *both* ends
without being told which endpoint they are interpreting. -/
theorem transfer {K Y R : Type} (p : Presentation H X Q) (r : Presentation K Y R)
    (e : X ≃ Y) (toR : X → (Q → Bool) → R → Bool)
    (toQ : X → (R → Bool) → Q → Bool)
    (i : ∀ x, toR x (p.initial x) = r.initial (e x))
    (t : ∀ x, toR x (p.terminal x) = r.terminal (e x))
    (j : ∀ x, toQ x (r.initial (e x)) = p.initial x)
    (u : ∀ x, toQ x (r.terminal (e x)) = p.terminal x) :
    Set.BijOn e p.retained r.retained := by
  rw [p.retained_eq, r.retained_eq]
  constructor
  · intro x hx
    exact (i x).symm.trans ((congrArg (toR x) hx).trans (t x))
  constructor
  · exact e.injective.injOn
  · intro y hy
    obtain ⟨x, rfl⟩ := e.surjective y
    exact ⟨x, (j x).symm.trans ((congrArg (toQ x) hy).trans (u x)), rfl⟩

end Presentation

/-- For an arbitrary cut of a proof the two parts need not be
invertible. Their restrictions to the consistent returns are inverse
by the fixed-point identity in Mathlib. -/
theorem move_cut {Y : Type} (f : X → Y) (g : Y → X) :
    Set.BijOn f (Function.fixedPoints (g ∘ f)) (Function.fixedPoints (f ∘ g)) :=
  Function.bijOn_fixedPoints_comp g f

/-- A working context is only required to distinguish earlier claims
that can still be challenged. The live value can be spread over all
of it. -/
def live (h : H → X) (a c : H → Bool) : Prop :=
  ∀ i j, h i = h j → a i = a j ∧ c i = c j

/-- A challenge and the outcome of refutation already keep the two
original meanings distinct. Conversely the old pair suffices for these
two functions. There is no requirement of four attainable pairs. -/
theorem live_iff (h : H → X) (a c : H → Bool) :
    live h a c ↔ live h c (fun i => a i ^^ c i) := by
  constructor
  · intro old i j he
    obtain ⟨ha, hc⟩ := old i j he
    exact ⟨hc, by simp only [ha, hc]⟩
  · intro later i j he
    obtain ⟨hc, hd⟩ := later i j he
    dsimp only at hd
    rw [hc] at hd
    refine ⟨?_, hc⟩
    revert hd
    cases a i <;> cases a j <;> cases c j <;> decide

/-- When the active question is c, another single binary place can
keep the old claim a only by storing it up to a change of polarity
depending on c. Several real histories may carry the same pair.
No cancellation of the two polarities is assumed. -/
theorem minimal_exchange {Z : Type} (a : H → Bool) (c : H → Z) (z : H → Bool)
    (both : ∀ i, ∃ j, c i = c j ∧ a i ≠ a j)
    (old : ∀ i j, c i = c j → z i = z j → a i = a j) :
    ∃ flip : Z → Bool, ∀ i, z i = (a i ^^ flip (c i)) := by
  have agrees (i j : H) (hc : c i = c j) :
      a i = a j ↔ z i = z j := by
    refine ⟨?_, old i j hc⟩
    intro ha
    obtain ⟨k, hk, hne⟩ := both i
    have hi : z i ≠ z k := fun h => hne (old i k hk h)
    have hj : z j ≠ z k := fun h => hne (ha.trans (old j k (hc.symm.trans hk) h))
    revert hi hj
    cases z i <;> cases z j <;> cases z k <;> decide
  have sameMask (i j : H) (hc : c i = c j) :
      (a i ^^ z i) = (a j ^^ z j) := by
    have h := agrees i j hc
    revert h
    cases a i <;> cases a j <;> cases z i <;> cases z j <;> decide
  classical
  refine ⟨fun b => if h : ∃ i, c i = b then a h.choose ^^ z h.choose else false, ?_⟩
  intro i
  dsimp only
  have hi : ∃ j, c j = c i := ⟨i, rfl⟩
  rw [dif_pos hi, sameMask hi.choose i hi.choose_spec]
  cases a i <;> cases z i <;> decide

/-- If the second role is also independently meaningful, the
conditional change of orientation has to be constant. -/
theorem separate_exchange (a z : H → Bool)
    (acts : ∃ k l, a k ≠ a l)
    (alone : ∀ i j, z i = z j → a i = a j) :
    ∃ flip : Bool, ∀ i, z i = (a i ^^ flip) := by
  obtain ⟨k, l, diff⟩ := acts
  have both : ∀ i, ∃ j, false = false ∧ a i ≠ a j := by
    intro i
    by_cases h : a i = a l
    · exact ⟨k, rfl, h.symm ▸ diff.symm⟩
    · exact ⟨l, rfl, h⟩
  obtain ⟨f, mask⟩ := minimal_exchange a (fun _ => false) z both (fun i j _ => alone i j)
  exact ⟨f false, mask⟩

/-- Before a decisive step both old answers are still possible at
the very same accessible context. This is tested on actual histories. -/
def unresolved {Z : Type} (a : H → Bool) (view : H → Z) (h : H) : Prop :=
  ∃ k, view h = view k ∧ a h ≠ a k

/-- The change of orientation of a decisive binary premise is already
fixed before that premise is used. This is pointwise on unresolved
contexts. No such assertion is made where the answer was already known. -/
theorem before_decision {Z : Type} (a B : H → Bool) (view : H → Z)
    (settled : ∀ i j, view i = view j → B i = B j → a i = a j) :
    ∃ retains : Z → Bool, ∀ i, unresolved a view i →
      (retains (view i) = true ↔ a i = B i) := by
  let U := {i : H // unresolved a view i}
  have both : ∀ i : U, ∃ j : U, view i.val = view j.val ∧ a i.val ≠ a j.val := by
    intro i
    obtain ⟨j, hz, ha⟩ := i.property
    exact ⟨⟨j, i.val, hz.symm, ha.symm⟩, hz, ha⟩
  obtain ⟨f, mask⟩ := minimal_exchange (fun i : U => a i.val)
    (fun i => view i.val) (fun i => B i.val) both (fun i j => settled i.val j.val)
  refine ⟨fun z => !(f z), ?_⟩
  intro i hi
  have h : B i = (a i ^^ f (view i)) := mask ⟨i, hi⟩
  dsimp only
  rw [h]
  cases a i <;> cases f (view i) <;> decide

/-- Two submitted copies of an earlier name can change their
retention only at the exceptional origins. Different time, memory,
and archive access can all distinguish the earlier contexts. -/
theorem prior_difference {Z : Type} [Fintype X]
    (a B : H → Bool) (view : H → Z)
    (settled : ∀ i j, view i = view j → B i = B j → a i = a j)
    (f g : X → H) (except : Finset X)
    (common : ∀ x, x ∉ except → view (f x) = view (g x) ∧ unresolved a view (f x)) :
    |(∑ x, hit (a (f x)) (B (f x))) - (∑ x, hit (a (g x)) (B (g x)))| ≤
      (except.card : ℤ) := by
  classical
  obtain ⟨r, hr⟩ := before_decision a B view settled
  rw [← Finset.sum_sub_distrib]
  refine (Finset.abs_sum_le_sum_abs _ _).trans ?_
  have card : (∑ x : X, if x ∈ except then (1 : ℤ) else 0) = except.card := by
    rw [Finset.sum_boole]
    simp
  rw [← card]
  refine Finset.sum_le_sum fun x _ => ?_
  by_cases hx : x ∈ except
  · rw [if_pos hx]
    unfold hit
    split_ifs <;> decide
  · obtain ⟨hv, h⟩ := common x hx
    have hg : unresolved a view (g x) := by
      obtain ⟨k, hk, ha⟩ := h
      by_cases eq : a (g x) = a (f x)
      · exact ⟨k, hv.symm.trans hk, eq.symm ▸ ha⟩
      · exact ⟨f x, hv.symm, eq⟩
    have same : a (f x) = B (f x) ↔ a (g x) = B (g x) := by
      rw [← hr _ h, ← hr _ hg, hv]
    simp [hit, same, hx]

end ProofByContradiction

section AlternativeCarriers

variable {E H X Q : Type} {n : ℕ}

/-- A common answer to each objection survives both checks exactly
when the two old profiles agree. No physical receiver is specified. -/
theorem common_answer_iff (test : Q → X → Bool)
    (separates : ∀ x y, (∀ q, test q x = test q y) → x = y) (x y : X) :
    (∀ q, ∃ b, (b ≠ test q x → False) ∧ (b ≠ test q y → False)) ↔ x = y := by
  constructor
  · intro ok
    apply separates
    intro q
    obtain ⟨b, hx, hy⟩ := ok q
    exact (not_not.mp hx).symm.trans (not_not.mp hy)
  · rintro rfl q
    exact ⟨test q x, (· rfl), (· rfl)⟩

/-- The complete list along a compatible closed traversal. -/
def tour (n : ℕ) (g : ℕ → E ≃ E) (x : E) : Fin (n+1) → E :=
  fun i => before g i.val x

theorem fixed_iff_tour (g : ℕ → E ≃ E) (a : Fin (n+1) → E) :
    circulate g a = a ↔
      before g (n+1) (a 0) = a 0 ∧ tour n g (a 0) = a := by
  constructor
  · intro fix
    have ha : tour n g (a 0) = a := by
      funext i
      rcases i with ⟨i, hi⟩
      change before g i (a 0) = a ⟨i, hi⟩
      induction i with
      | zero => rfl
      | succ i ih =>
        change g i (before g i (a 0)) = a ⟨i+1, hi⟩
        rw [ih (by omega)]
        exact congrFun fix ⟨i+1, hi⟩
    refine ⟨?_, ha⟩
    change g n (tour n g (a 0) (Fin.last n)) = a 0
    rw [ha]
    exact congrFun fix 0
  · rintro ⟨loop, ha⟩
    funext i
    rw [← ha]
    rcases i with ⟨_|i, hi⟩
    · exact loop
    · rfl

variable [Fintype E] [DecidableEq E]

/-- Fixed lists are counted once by their first name, with no
uniformity of multiplicities and with all rejected formats retained. -/
theorem fixed_tour_sum (g : ℕ → E ≃ E) (weight : (Fin (n+1) → E) → ℤ) :
    (∑ a, if circulate g a = a then weight a else 0) =
      ∑ x, if before g (n+1) x = x then weight (tour n g x) else 0 := by
  rw [← Finset.sum_filter, ← Finset.sum_filter]
  refine Finset.sum_bij' (fun a _ => a 0) (fun x _ => tour n g x) ?_ ?_ ?_ ?_ ?_
  · intro a ha
    exact Finset.mem_filter.mpr ⟨Finset.mem_univ _,
      ((fixed_iff_tour g a).mp (Finset.mem_filter.mp ha).2).1⟩
  · intro x hx
    exact Finset.mem_filter.mpr ⟨Finset.mem_univ _,
      (fixed_iff_tour g _).mpr ⟨(Finset.mem_filter.mp hx).2, rfl⟩⟩
  · intro a ha
    exact ((fixed_iff_tour g a).mp (Finset.mem_filter.mp ha).2).2
  · intro x _
    rfl
  · intro a ha
    exact (congrArg weight ((fixed_iff_tour g a).mp (Finset.mem_filter.mp ha).2).2).symm

omit [Fintype E] [DecidableEq E] in
/-- A reversible operation on the real supporting records proves equal
multiplicities. It need only transport one specified class. -/
theorem same_mass [Fintype H] [DecidableEq X] (view : H → X) (a b : X)
    (route : ∃ e : H ≃ H, ∀ h, view h = a ↔ view (e h) = b) :
    mass view a = mass view b := by
  obtain ⟨e, he⟩ := route
  unfold mass
  rw [← e.sum_comp (fun h => if view h = b then (1 : ℤ) else 0)]
  exact Finset.sum_congr rfl (fun h _ => if_congr (he h) rfl rfl)

variable [Fintype H]

/-- All auxiliary histories of a successful handover are counted.
A delay occurs if the two old profiles no longer admit a common answer. -/
def delays (view : H → Fin (n+1) → E) (g : ℕ → E ≃ E) : ℤ :=
  ∑ h, if circulate g (view h) = view h then 0 else 1

def returns (n : ℕ) (g : ℕ → E ≃ E) : ℤ :=
  ∑ x, if before g (n+1) x = x then 1 else 0

private theorem delays_eq (view : H → Fin (n+1) → E) (g : ℕ → E ≃ E) :
    delays view g = (∑ _h : H, (1 : ℤ)) -
      ∑ x, if before g (n+1) x = x then mass view (tour n g x) else 0 := by
  rw [← fixed_tour_sum g (mass view)]
  have hsum := regroup view (fun a => if circulate g a = a then (1 : ℤ) else 0)
  simp only [mul_ite, mul_one, mul_zero] at hsum
  rw [← hsum, ← Finset.sum_sub_distrib]
  exact Finset.sum_congr rfl (fun h _ => by split <;> decide)

/-- Two different programs can use arbitrary extra records. Only
common old comparisons are billed. All valid tours can be reached
by changing occupied labels from a reference. For rejected inputs
only the two tours of that very input need be related. -/
theorem delay_difference (view : H → Fin (n+1) → E) (f g : ℕ → E ≃ E)
    (valid : E → Prop) (ref : Fin (n+1) → E)
    (reachable : ∀ x, valid x → ∀ k ∈ ({f, g} : Set (ℕ → E ≃ E)),
      ∃ e : H ≃ H, ∀ h, view h = ref ↔ view (e h) = tour n k x)
    (reject : ∀ x, ¬valid x →
      (before f (n+1) x = x ↔ before g (n+1) x = x) ∧
      (∃ e : H ≃ H, ∀ h, view h = tour n f x ↔ view (e h) = tour n g x)) :
    delays view f - delays view g =
      mass view ref * (returns n g - returns n f) := by
  rw [delays_eq, delays_eq, sub_sub_sub_cancel_left, returns, returns,
      ← Finset.sum_sub_distrib, ← Finset.sum_sub_distrib, Finset.mul_sum]
  apply Finset.sum_congr rfl
  intro x _
  by_cases h : valid x
  · rw [← same_mass view _ _ (reachable x h f (by simp)),
        ← same_mass view _ _ (reachable x h g (by simp))]
    split_ifs <;> ring
  · obtain ⟨he, hroute⟩ := reject x h
    simp [he, same_mass view _ _ hroute]

end AlternativeCarriers

/-! ## Substitution in a proof by contradiction

A continuation says which of two opposed assertions to use after
each possible answer. Its four truth tables are meanings. No assumption
that four separately resettable pieces of hardware are accessible.
-/
namespace Discharge

abbrev Branches := Bool → Bool

def fixed (b : Bool) : Branches := fun _ => b
def deny (h : Branches) : Branches := fun i => !(h i)
def mark (b : Bool) (h : Branches) : Branches :=
  fun i => if i = b then h i else !(h i)

theorem forms (h : Branches) :
    h = fixed false ∨ h = fixed true ∨ h = id ∨ h = deny id := by
  cases a : h false <;> cases b : h true
  · exact .inl (by funext i; cases i <;> assumption)
  · exact .inr (.inr (.inl (by funext i; cases i <;> assumption)))
  · exact .inr (.inr (.inr (by funext i; cases i <;> assumption)))
  · exact .inr (.inl (by funext i; cases i <;> assumption))

/-- No prior choice of an "answer slot" in an implementation. A completed
use which respects the two constants and opposition is already evaluation
at one determined branch. -/
structure Use where
  apply : Branches → Bool
  on_fixed : ∀ b, apply (fixed b) = b
  opposite : ∀ h, apply (deny h) = !(apply h)

def Use.answer (u : Use) := u.apply id

theorem Use.evaluate (u : Use) (h : Branches) : u.apply h = h u.answer := by
  rcases forms h with e|e|e|e <;> rw [e]
  · exact u.on_fixed _
  · exact u.on_fixed _
  · rfl
  · exact u.opposite _

/-- Refutation at one old proposition suffices. If the downstream use
selects a different sign, it proves the negation of that very proposition. -/
theorem Use.sound (u : Use) (m : Bool) :
    u.apply (fun x => x != m) = false ↔ u.answer = m := by
  rw [u.evaluate]
  simp

theorem mark_involutive (b : Bool) : Function.Involutive (mark b) := by
  intro h
  funext i
  by_cases eq : i = b <;> simp [mark,eq]

theorem mark_unique (b : Bool) (h g : Branches) :
    g = mark b h ↔ g b = h b ∧ g ≠ h := by
  constructor
  · rintro rfl
    exact ⟨by simp [mark], fun eq => by simpa [mark] using congrFun eq (!b)⟩
  · rintro ⟨same,diff⟩
    funext i
    by_cases e : i = b
    · simp [e, mark, same]
    simp only [mark, if_neg e]
    have hne : g i ≠ h i := by
      intro eq
      apply diff
      funext j
      have : j = i ∨ j = b := by
        cases j <;> cases i <;> cases b <;> simp_all
      rcases this with rfl|rfl <;> assumption
    cases gi : g i <;> cases hi : h i <;> simp_all

theorem fixed_after (m : Bool) (h : Branches) (open_case : h false ≠ h true) :
    mark m h = fixed (h m) := by
  symm
  apply (mark_unique m h _).mpr
  exact ⟨rfl, fun eq => open_case ((congrFun eq false).symm.trans (congrFun eq true))⟩

/-- The nonidentity change preserving the submitted use has no free
entry. This applies to every representation of the two consequences. -/
theorem Use.discharge (u : Use) (h g : Branches) :
    g = mark u.answer h ↔ u.apply g = u.apply h ∧ g ≠ h := by
  rw [mark_unique, u.evaluate, u.evaluate]

def pass {α : Type} (choice : Bool) (pair : α × α) :=
  if choice then pair.swap else pair

/-- Named roles, not coordinates of a storage device. -/
def exchange {α : Type} (h : Branches) (m : Bool) := @pass α (h m)

theorem pair {α : Type} (m b : Bool) (h : Branches) (v : α × α) :
    exchange (mark b h) m (exchange h m v) = pass (m != b) v := by
  cases v
  by_cases e : m = b
  · subst m
    cases t : h b <;> simp [exchange, pass, mark, t]
  cases t : h m <;> simp [exchange, pass, mark, e, t]

/-- One pair of opposite claims is sufficient. No second physical
detector, timing or limit in this statement. -/
theorem first_iff {α : Type} {a c : α} (different : a ≠ c)
    (m b : Bool) (h : Branches) :
    (exchange (mark b h) m (exchange h m (a,c))).1 = a ↔ b = m := by
  rw [pair]
  cases m <;> cases b <;> simp [pass, different.symm]

/-- Without assuming the control bit, the three operations of a proof
determine it. On either ordering of the two names, their composition
selects the premise that must be returned. -/
theorem Use.exchanges {α : Type} {a c : α} (different : a ≠ c)
    (u : Use) (m : Bool) (h : Branches) :
    (exchange (mark u.answer h) m (exchange h m (a,c))).1 = a ↔
    u.apply (fun x => x != m) = false :=
  (first_iff different m u.answer h).trans (u.sound m).symm


/-- All the auxiliary proof data may have fixed a different reading of
the issued sign. How an old question is to be used at that later binary
argument is itself determined by constants and opposition. -/
structure Context where
  send : Branches → Branches
  on_fixed : ∀ b, send (fixed b) = fixed b
  opposite : ∀ h, send (deny h) = deny (send h)

def Context.read (f : Context) := f.send id

theorem Context.translate (f : Context) (h : Branches) (b : Bool) :
    f.send h b = h (f.read b) := by
  let use : Use := ⟨fun p => f.send p b, fun c => congrFun (f.on_fixed c) b,
      fun p => congrFun (f.opposite p) b⟩
  exact use.evaluate h

/-- Even at one starting question: does changing the rejected branch
translate to the same change, including on the *other* possible answer?
This forces the entire reading. -/
theorem Context.same_step (f : Context) (m b : Bool) (h : Branches) :
    f.send (mark m h) = mark b (f.send h) ↔ ∀ x, f.read x = carry b m x := by
  rw [funext_iff]
  apply forall_congr'
  intro x
  simp only [mark, f.translate]
  cases u : f.read x <;> cases x <;> cases m <;> cases b <;>
    simp [carry]

/-- Complete dichotomy. When the answer has been carried faithfully,
either it was available without the issued sign or the actual discharge
commutes with every continuation. -/
theorem Context.alternatives (f : Context) (m b : Bool) (correct : f.read b = m) :
    (∀ x, f.read x = m) ∨ ∀ h, f.send (mark m h) = mark b (f.send h) := by
  by_cases e : f.read (!b) = m
  · left
    intro x
    have : x = b ∨ x = !b := by cases b <;> cases x <;> decide
    rcases this with rfl|rfl <;> assumption
  right
  intro h
  apply (f.same_step m b h).mpr
  intro x
  have : x = b ∨ x = !b := by cases b <;> cases x <;> decide
  rcases this with rfl|rfl
  · rw [correct]; cases x <;> cases m <;> rfl
  cases v : f.read (!b) <;> cases b <;> cases m <;> simp_all [carry]

theorem Context.shift (f : Context) (m b : Bool) (h : Branches)
    (step : f.send (mark m h) = mark b (f.send h)) :
    f.read false = (b ^^ m) :=
  (f.same_step m b h).mp step false |>.trans (by simp [carry])

/-- Repeated translation remains in the same class, even if the new
codings depend on all the earlier data. -/
def Context.thenSend (f g : Context) : Context where
  send h := g.send (f.send h)
  on_fixed b := by rw [f.on_fixed, g.on_fixed]
  opposite h := by rw [f.opposite, g.opposite]

theorem Context.compose (f g : Context) (x : Bool) :
    (f.thenSend g).read x = f.read (g.read x) :=
  g.translate (f.send id) x

theorem Context.compose_step (f g : Context) (m b c : Bool) (h : Branches)
    (one : f.send (mark m h) = mark b (f.send h))
    (two : g.send (mark b (f.send h)) = mark c (g.send (f.send h))) :
    (f.thenSend g).send (mark m h) = mark c ((f.thenSend g).send h) := by
  change g.send (f.send (mark m h)) = _
  rw [one, two]
  rfl


/-- The old answer has two possible continuations using a granted bit.
The proof need not call both. A single shared evaluation of any
distinguishing consequence fixes the orientation. -/
theorem separates (h : Branches) (diff : h false ≠ h true) : Function.Injective h := by
  intro x y
  cases x <;> cases y <;> simp [diff, diff.symm]

theorem Context.same_sign (f g : Context) (m n b c : Bool) (p q h : Branches)
    (one : f.send (mark m p) = mark b (f.send p))
    (two : g.send (mark n q) = mark c (g.send q))
    (diff : h false ≠ h true) (x : Bool)
    (control : f.send h x = g.send h x) : m = b ↔ n = c := by
  rw [f.translate, g.translate] at control
  have same := separates h diff control
  rw [(f.same_step m b p).mp one, (g.same_step n c q).mp two] at same
  cases x <;> cases m <;> cases n <;> cases b <;> cases c <;> simp_all [carry]

/-- A change in a retention cannot affect just one carefully chosen test.
Every nonconstant continuation disagrees under each of the two
interpretations of the delivered sign. -/
theorem Context.disagrees (f g : Context) (m n b c : Bool) (p q : Branches)
    (one : f.send (mark m p) = mark b (f.send p))
    (two : g.send (mark n q) = mark c (g.send q))
    (diff : ¬(m = b ↔ n = c)) :
    ∀ h : Branches, h false ≠ h true → ∀ x, f.send h x ≠ g.send h x :=
  fun h ne x agree => diff (f.same_sign g m n b c p q h one two ne x agree)

/-- The reference to the old order has to enter through any faithful
translation, whenever its two possible values affect the proposition.
The formula holds even when we did not specify either literal recoding. -/
theorem Context.recovers (f : Context) (p : Bool → Bool) (diff : p false ≠ p true)
    (a q actual proposed : Bool) (h : Branches)
    (step : f.send (mark (carry (p actual) q a) h) =
      mark (carry (p proposed) q a) (f.send h)) :
    (f.read false ^^ proposed) = actual := by
  rw [f.shift _ _ _ step]
  have aux : ∀ t u w z : Bool, ((carry t w z ^^ carry u w z) : Bool) = (t ^^ u) :=
    by decide +kernel
  rw [aux]
  cases actual <;> cases proposed <;> cases x : p false <;> cases y : p true <;> simp_all

/-- In the other case, the auxiliary data already decide the original
assertion. With the old sign and its questions they also decide the
actual order, without needing the provisional output. -/
theorem Context.recovers_constant (f : Context) (p : Bool → Bool)
    (diff : p false ≠ p true) (a q actual : Bool)
    (known : ∀ b, f.read b = carry (p actual) q a) :
    (f.read false ^^ a ^^ q ^^ p false) = actual := by
  rw [known]
  have aux : ∀ x y z : Bool, (carry z y x ^^ x ^^ y) = z := by decide +kernel
  rw [aux]
  cases actual <;> cases x : p false <;> cases y : p true <;> simp_all


end Discharge

/-! ## Several provisional choices in one proof

Keep arbitrary old signs z, and allow the *whole* answer to depend
on all these signs. The two occupied updates are the ones in (P4).
The classification concerns what survives independently of which
hypothesis was used. An additional record of that hypothesis may still
be used, but in that case its contribution must also be accounted for.
-/
namespace Objections

abbrev Word (I : Type) := I → Bool

variable {I Y : Type}

def zero : Word I := fun _ => false
def plus (s t : Word I) : Word I := fun i => s i ^^ t i

theorem assoc (s t u : Word I) : plus (plus s t) u = plus s (plus t u) := by
  funext i
  exact Bool.xor_assoc _ _ _

theorem comm (s t : Word I) : plus s t = plus t s := by
  funext i
  exact Bool.xor_comm _ _

@[simp] theorem cancel (s t : Word I) : plus (plus s t) t = s := by
  funext i
  simp [plus]

@[simp] theorem self (s : Word I) : plus s s = zero := by
  funext i
  simp [plus,zero]

@[simp] theorem right_zero (s : Word I) : plus s zero = s := by
  funext i
  simp [plus,zero]

@[simp] theorem left_zero (s : Word I) : plus zero s = s := by
  rw [comm, right_zero]

def slope (f : Word I → Bool) (s : Word I) := f s ^^ f zero

def additive (a : Word I → Bool) :=
  ∀ s t, a (plus s t) = (a s ^^ a t)

def shared (f : Word I → Bool) (actual : Word I) (r : Word I → Bool → Y) : Prop :=
  ∀ s z b, r (plus (plus z actual) s) (b ^^ f s) = r (plus z actual) (b ^^ f zero)

def responds (r : Word I → Bool → Y) : Prop :=
  ∃ z, r z false ≠ r z true

theorem moves {f : Word I → Bool} {actual : Word I} {r : Word I → Bool → Y}
    (same : shared f actual r) (s z : Word I) (b : Bool) :
    r (plus z s) (b ^^ slope f s) = r z b := by
  have h := same s (plus z actual) (b ^^ f zero)
  rw [cancel] at h
  have e : ∀ a u v : Bool, ((a ^^ v) ^^ u) = (a ^^ (u ^^ v)) := by decide
  simpa [slope, e b (f s) (f zero)] using h

theorem factors {f : Word I → Bool} {actual : Word I} {r : Word I → Bool → Y}
    (same : shared f actual r) (z : Word I) (b : Bool) :
    r z b = r zero (b ^^ slope f z) := by
  have h := moves same z z b
  simpa using h.symm

theorem necessary {f : Word I → Bool} {actual : Word I} {r : Word I → Bool → Y}
    (same : shared f actual r) (use : responds r) : additive (slope f) := by
  obtain ⟨z, ne⟩ := use
  have nz : r zero false ≠ r zero true := by
    intro eq
    apply ne
    rw [factors same z false, factors same z true]
    cases slope f z <;> simp [eq]
  have inj : Function.Injective (r zero) := by
    intro a b h
    cases a <;> cases b
    · rfl
    · exact (nz h).elim
    · exact (nz h.symm).elim
    · rfl
  intro s t
  have first := moves same s zero false
  have second := moves same t s (slope f s)
  have last := moves same (plus s t) zero false
  simp only [left_zero, Bool.false_xor] at first last
  have path := (second.trans first).trans last.symm
  rw [factors same, factors same (plus s t) (slope f (plus s t))] at path
  have e := inj path
  cases a : slope f s <;> cases b : slope f t <;>
    cases c : slope f (plus s t) <;> simp_all

/-- No selection of a zero-valued starting word. The same change of
sign on the old and new arguments works for every occupied word. -/
def recoded (f : Word I → Bool) (z : Word I) (b : Bool) := b ^^ slope f z

theorem conjugate {f : Word I → Bool} (lin : additive (slope f))
    (z actual s : Word I) (b : Bool) :
    recoded f (plus (plus z actual) s) (b ^^ f s) =
    (recoded f z b ^^ f actual) := by
  unfold recoded
  rw [lin, lin]
  have law : ∀ x y z u v : Bool,
      ((x ^^ y) ^^ (((z ^^ v) ^^ (u ^^ v)) ^^ (y ^^ v))) =
      ((x ^^ (z ^^ v)) ^^ u) := by decide
  exact law _ _ _ _ _

theorem iff_additive (f : Word I → Bool) (actual : Word I) :
    (∃ r : Word I → Bool → Bool, shared f actual r ∧ responds r) ↔
    additive (slope f) := by
  constructor
  · rintro ⟨r, same, use⟩
    exact necessary same use
  intro lin
  refine ⟨recoded f, ?_, zero, by simp [recoded,slope]⟩
  intro s z b
  rw [conjugate lin]
  simpa using (conjugate lin z actual zero b).symm

theorem paired {f : Word I → Bool} {actual : Word I} {r : Word I → Bool → Y}
    (same : shared f actual r) (use : responds r)
    (s t : Word I) (equal : f s = f t) :
    f zero = f (plus s t) := by
  have e := necessary same use s t
  simp [slope,equal] at e
  exact e.symm

theorem no_answer {f : Word I → Bool} {actual : Word I} {r : Word I → Bool → Y}
    (same : shared f actual r) (bad : ¬additive (slope f)) (z w : Word I) (a b : Bool) :
    r z a = r w b := by
  have no : ¬responds r := fun h => bad (necessary same h)
  have e : r zero false = r zero true := by_contra fun ne => no ⟨zero, ne⟩
  rw [factors same, factors same w]
  cases (a ^^ slope f z) <;> cases (b ^^ slope f w) <;> simp [e]

/-- The common response is allowed to use a relative sign across all
the old starts. If the start itself can be renamed, this requires a
trivial slope only along the renamings of the *very same* question. -/
theorem along_name {f : Word I → Bool} {actual : Word I} {r : Word I → Bool → Y}
    (same : shared f actual r) (s z : Word I) (a : Bool)
    (used : r z false ≠ r z true) (rename : r (plus z s) a = r z a) :
    f zero = f s := by
  have keep := moves same s z (a ^^ slope f s)
  simp only [Bool.xor_assoc, Bool.xor_self, Bool.xor_false, rename] at keep
  cases ea : f zero <;> cases es : f s <;> cases a <;> simp_all [slope]

/-- The four challenges are indexed by two independently variable words
s,t. Any other information or right to a later answer is a component
of extra. Equality is used at only two pairs of occurrences. -/
structure Square (f : Word I → Bool) (s t : Word I) where
  Y : Type
  actual : Word I
  extra : Word I → Word I → Bool → Y
  ground : Word I → Bool → Bool
  reader : Y → Word I → Bool → Bool
  correct : ∀ a, a = zero ∨ a = s ∨ a = t ∨ a = plus s t →
    ∀ z b, reader (extra a z b) (plus (plus z actual) a) (b ^^ f a) = ground z b

variable {f : Word I → Bool} {s t : Word I}

/-- For a disagreement in the two outer answers, the other two uses
of the consequence return from !b, on opposite old starts. The old
question need not be constant in those starts. -/
def Square.linked (p : Square f s t) : Prop :=
  ∃ z b, p.ground z b ≠ p.ground z (!b) ∧
    p.extra zero z b = p.extra (plus s t) (plus z (plus s t)) (!b) ∧
    p.extra t (plus z (plus s t)) (!b) = p.extra s z (!b)

private theorem combine (z a s t : Word I) :
    plus (plus (plus z (plus s t)) a) (plus s t) = plus z a ∧
    plus (plus (plus z (plus s t)) a) t = plus (plus z a) s := by
  have e : plus (plus z (plus s t)) a = plus (plus z a) (plus s t) := by
    rw [assoc, comm (plus s t), ← assoc]
  rw [e, cancel, assoc, cancel]
  exact ⟨rfl,rfl⟩

theorem Square.closed (p : Square f s t) (h : p.linked)
    (same : f s = f t) : f zero = f (plus s t) := by
  by_contra diff
  obtain ⟨z,b,bad,one,two⟩ := h
  obtain ⟨path₁,path₂⟩ := combine z p.actual s t
  have eq : ((!b) ^^ f (plus s t)) = (b ^^ f zero) := by
    cases x : f zero <;> cases y : f (plus s t) <;> cases b <;> simp_all
  have a := p.correct zero (Or.inl rfl) z b
  have b₁ := p.correct (plus s t) (.inr (.inr (.inr rfl))) (plus z (plus s t)) (!b)
  have b₂ := p.correct t (.inr (.inr (.inl rfl))) (plus z (plus s t)) (!b)
  have c := p.correct s (.inr (.inl rfl)) z (!b)
  rw [right_zero,one] at a
  rw [path₁,eq] at b₁
  rw [path₂,two,← same] at b₂
  exact bad ((a.symm.trans b₁).trans (b₂.symm.trans c))

end Objections


/-! ## Substitution of a settled conclusion

An intermediate argument can change the name of its accepted row, include
arbitrary records or even use a different set of conclusions. For a realised
input we only need its actual two outcomes and those on its settled form.
-/
namespace Substitute

variable {X Y Z : Type}

def takeRow (m : Bool) (v : X × X) : X := if m then v.2 else v.1
def doneAt (m : Bool) (v : X × X) := (takeRow m v,takeRow m v)

theorem settled (m : Bool) (v : X × X) : takeRow m (doneAt m v) = takeRow m v := by
  cases m <;> rfl

theorem identifies (m : Bool) (x y : X × X) :
    doneAt m x = doneAt m y ↔ takeRow m x = takeRow m y := by
  simp [doneAt]

/-- The only information needed about a single use is that no new
dependency appears on a settled input and that the accepted row is
unchanged by the rejected alternative. No choice of the output is fixed. -/
theorem local_iff (m b : Bool) (T : X × X → Y × Y) (x : X × X) :
    doneAt b (T x) = T (doneAt m x) ↔
    ((T (doneAt m x)).1 = (T (doneAt m x)).2 ∧
     takeRow b (T x) = takeRow b (T (doneAt m x))) := by
  constructor
  · intro same
    refine ⟨?_,?_⟩
    · rw [← same]
      rfl
    · rw [← same,settled]
  · rintro ⟨ha,hb⟩
    exact Prod.ext (by cases b <;> simp only [doneAt,takeRow] at * <;> grind)
                   (by cases b <;> simp only [doneAt,takeRow] at * <;> grind)

/-- A consequence can be any function of the established statement and
fixed other grounds. Its implementation may retain or inspect a history. -/
theorem through_iff (m b : Bool) (T : X × X → Y × Y) :
    (∀ x, doneAt b (T x) = T (doneAt m x)) ↔
      ∃ out : X → Y, (∀ x, takeRow b (T x) = out (takeRow m x)) ∧
                      (∀ a, T (a,a) = (out a,out a)) := by
  constructor
  · intro each
    refine ⟨fun a => (T (a,a)).1, fun x => congrArg Prod.fst (each x), ?_⟩
    intro a
    have pair : doneAt m (a,a) = (a,a) := by cases m <;> rfl
    have h := ((local_iff _ _ _ _).mp (each (a,a))).1
    rw [pair] at h
    exact Prod.ext rfl h.symm
  · rintro ⟨out,k,c⟩ x
    unfold doneAt
    rw [k,c]

theorem via (m b c : Bool) (T : X × X → Y × Y) (U : Y × Y → Z × Z) (x : X × X)
    (one : doneAt b (T x) = T (doneAt m x))
    (two : doneAt c (U (T x)) = U (doneAt b (T x))) :
    doneAt c ((U ∘ T) x) = (U ∘ T) (doneAt m x) := by
  simp only [Function.comp_apply,two,one]

/-- A record handed on with a settled input is allowed to come from
any source. A change of the accepted consequence, with the same previous
answer, distinguishes the supplied records. -/
theorem needs_record {M : Type} (m b : Bool) (T : X × X → Y × Y) (x : X × X)
    (data : X × X → M) (read : X → M → Y)
    (now : takeRow b (T x) = read (takeRow m x) (data x))
    (then_ : takeRow b (T (doneAt m x)) = read (takeRow m (doneAt m x)) (data (doneAt m x)))
    (stable : (T (doneAt m x)).1 = (T (doneAt m x)).2)
    (bad : doneAt b (T x) ≠ T (doneAt m x)) : data x ≠ data (doneAt m x) := by
  intro eq
  apply bad
  rw [local_iff]
  exact ⟨stable, by rw [now, then_, settled, eq]⟩

/-- What the submitted 'mark' implements just on unresolved continuations. -/
theorem actually (m : Bool) (h : Discharge.Branches) (open_ : h false ≠ h true) :
    doneAt m (h false,h true) =
    (Discharge.mark m h false,Discharge.mark m h true) := by
  rw [Discharge.fixed_after m h open_]
  cases m <;> rfl

variable {V : Type} [AddCommGroup V]

/-- Signed difference of discharging before and after one continuation. -/
def error (m : Bool) (T : X × X → V × V) (x : X × X) : V × V :=
  doneAt m (T x) - T (doneAt m x)

theorem error_eq (m : Bool) (T : X × X → V × V) (x : X × X) :
    error m T x = 0 ↔ doneAt m (T x) = T (doneAt m x) := sub_eq_zero

/-- The angular response on two rows has the shape (A,B;B,-A).
Only its two values on g,-g and g,g enter the argument. -/
theorem recover (T : X × X → V × V) (x y : X) (a b : V)
    (open_ : T (x,y) = (a-b,-a-b)) (fixed : T (x,x) = (a+b,b-a)) :
    let d := error false T (x,y)
    d.2 - d.1 = a+a ∧ -d.1 = b+b := by
  change ((T (x,y)).1 - (T (x,x)).2) - ((T (x,y)).1 - (T (x,x)).1) = a+a ∧
          -((T (x,y)).1 - (T (x,x)).1) = b+b
  rw [open_,fixed]
  simp only
  constructor <;> abel

theorem from_one [IsAddTorsionFree V] (T : X × X → V × V) (x y : X) (a b : V)
    (open_ : T (x,y) = (a-b,-a-b)) (fixed : T (x,x) = (a+b,b-a))
    (use : doneAt false (T (x,y)) = T (x,x)) : a = 0 ∧ b = 0 := by
  have e : error false T (x,y) = 0 := (error_eq _ _ _).mpr use
  have ⟨ha,hb⟩ := recover T x y a b open_ fixed
  rw [e] at ha hb
  simp only [Prod.fst_zero, Prod.snd_zero, sub_self, neg_zero, ← two_nsmul] at ha hb
  have cancel : ∀ v : V, (0:V) = (2:ℕ) • v → v = 0 := by
    intro v hv
    apply IsAddTorsionFree.nsmul_right_injective (by decide : 2 ≠ (0:ℕ))
    exact hv.symm.trans (nsmul_zero _).symm
  exact ⟨cancel a ha,cancel b hb⟩

/-- Unconstrained responses A,B,C,D, including changes of extra records.
The two vector components are independent of the other two combinations. -/
theorem projected_errors (T : X × X → V × V) (x y : X) (a b c d : V)
    (open_ : T (x,y) = (a-b,c-d))
    (fixed : T (x,x) = (a+b,c+d)) (opposite : T (y,y) = (-(a+b),-(c+d))) :
    let d₀ := error false T (x,y)
    let d₁ := error true T (x,y)
    d₀.2 + d₁.1 = (a-d)+(a-d) ∧ d₁.2 - d₀.1 = (b+c)+(b+c) := by
  simp only [error, doneAt, takeRow, Bool.false_eq_true, if_false, if_true,
    open_,fixed,opposite,Prod.fst_sub,Prod.snd_sub]
  constructor <;> abel

/-- Follow the original proof, moving substitution from the very first
position to the very last. Each place may have a different type, and the
suffix may be nonlinear. Only the two uses at each cut are read. -/
structure History (V : Type) (n : ℕ) where
  Ground : Fin (n+1) → Type
  current : ∀ i, Ground i
  put : ∀ i, Ground i → Ground i
  step : ∀ i : Fin n, Ground i.castSucc → Ground i.succ
  rest : ∀ i, Ground i → V
  next : ∀ i, current i.succ = step i (current i.castSucc)
  followed : ∀ i, rest i.castSucc (put i.castSucc (current i.castSucc)) =
                 rest i.succ (step i (put i.castSucc (current i.castSucc)))

namespace History
variable {n : ℕ} (h : History V n)

def answer (i : Fin (n+1)) := h.rest i (h.put i (h.current i))

def difference (i : Fin n) : V :=
  h.rest i.succ (h.put i.succ (h.step i (h.current i.castSucc))) -
  h.rest i.succ (h.step i (h.put i.castSucc (h.current i.castSucc)))

theorem one (i : Fin n) : h.difference i = h.answer i.succ - h.answer i.castSucc := by
  unfold answer difference
  rw [h.next i,h.followed i]

theorem total :
    (∑ i, h.difference i) = h.answer (Fin.last n) - h.answer 0 := by
  simp_rw [h.one]
  have a : h.answer 0 + (∑ i : Fin n, h.answer i.succ) =
           (∑ i : Fin n, h.answer i.castSucc) + h.answer (Fin.last n) :=
    (Fin.sum_univ_succ h.answer).symm.trans (Fin.sum_univ_castSucc h.answer)
  rw [Finset.sum_sub_distrib]
  rw [sub_eq_sub_iff_add_eq_add, add_comm (∑ i : Fin n, h.answer i.succ),
      add_comm (h.answer (Fin.last n))]
  exact a

theorem obstruction (ne : h.answer (Fin.last n) ≠ h.answer 0) :
    ∃ i, h.difference i ≠ 0 ∧
      h.put i.succ (h.step i (h.current i.castSucc)) ≠
      h.step i (h.put i.castSucc (h.current i.castSucc)) := by
  have ex : ∃ i, h.difference i ≠ 0 := by
    by_contra! bad
    apply ne
    have eq := h.total
    simp only [bad,Finset.sum_const_zero] at eq
    exact sub_eq_zero.mp eq.symm
  obtain ⟨i,d⟩ := ex
  exact ⟨i,d,fun e => d (sub_eq_zero.mpr (congrArg (h.rest i.succ) e))⟩

end History

end Substitute

/-! ## Comparing presentations before choosing a method of transfer -/
namespace Delivery

variable {V Y : Type*} [AddCommGroup V]

/-- Only two questions on an actual old name. The subtracted copy of x
is the one already issued, before the new translation was proposed. -/
theorem end_value (A B : V ≃ Y) (transfer : Y → Y) (x : V)
    (no_two : ∀ v : V, v = -v → v = 0)
    (opposite : A.symm (transfer (B (-0))) = -A.symm (transfer (B 0)))
    (earlier : A.symm (transfer (B (x - x))) = A.symm (transfer (B x)) - x) :
    transfer (B x) = A x := by
  rw [neg_zero] at opposite
  rw [sub_self,no_two _ opposite] at earlier
  exact A.symm_apply_eq.mp (sub_eq_zero.mp earlier.symm)

/- A translation between presentations may also be determined by
composition. Here the group records actions on meanings. No topology,
linearity of the proposed rule or formula for its comparison is given. -/
variable {G : Type*} [Group G]

structure Compare (G : Type*) [Group G] where
  way : G → G → G
  via : ∀ a b c, way a b * way b c = way a c
  before : ∀ a b t, way (a*t) (b*t) = way a b
  after : ∀ a b t, way (t*a) (t*b) = t * way a b * t⁻¹

def Compare.read (c : Compare G) (x : G) := c.way x 1

theorem Compare.relative (c : Compare G) (a b : G) : c.way a b = c.read (a*b⁻¹) := by
  rw [← c.before a b b⁻¹, mul_inv_cancel]; rfl

theorem Compare.product (c : Compare G) (a b : G) :
    c.read (a*b) = c.read a * c.read b := by
  have e := c.before a 1 b
  rw [one_mul] at e
  unfold read
  rw [← c.via (a*b) b 1,e]

theorem Compare.inverse (c : Compare G) (a : G) : c.read a⁻¹ = (c.read a)⁻¹ := by
  have e : c.read 1 = 1 := by
    apply mul_left_cancel (a := c.read 1)
    rw [← c.product,one_mul,mul_one]
  exact inv_eq_of_mul_eq_one_right (by rw [← c.product,mul_inv_cancel,e] :
    c.read a * c.read a⁻¹ = 1) |>.symm

theorem Compare.natural (c : Compare G) (x t : G) :
    c.read (t*x*t⁻¹) = t * c.read x * t⁻¹ := by
  simpa only [Compare.read, mul_one, c.relative (t*x) t] using c.after x 1 t

theorem Compare.fixes (c : Compare G) (t x : G) :
    (t⁻¹*c.read t) * c.read x = c.read x * (t⁻¹*c.read t) := by
  have k := c.natural x t
  rw [c.product,c.product,c.inverse] at k
  calc
    _ = t⁻¹ * (c.read t * c.read x * (c.read t)⁻¹) * c.read t := by
      simp only [mul_assoc,inv_mul_cancel,mul_one]
    _ = _ := by rw [k]; simp only [mul_assoc,inv_mul_cancel_left]

/-- Only the conjugates of one observed response need to have
trivial common centralizer. -/
theorem Compare.forced (c : Compare G) (x : G)
    (separates : ∀ d : G,
      (∀ t, d * (t * c.read x * t⁻¹) = t * c.read x * t⁻¹ * d) → d = 1)
    (a b : G) : c.way a b = a*b⁻¹ := by
  have apply_one (v : G) : c.read v = v := by
    have k := separates (v⁻¹*c.read v)
      (fun t => by rw [← c.natural]; exact c.fixes _ _)
    exact (inv_mul_eq_one.mp k).symm
  rw [c.relative,apply_one]


/-- Use a comparison inside a longer proof, on the same old starts.
Composing the old uses or moving their names must give the same
conjugation. The set of such uses can be small. -/
theorem from_tests {J : Type*} (target issued : G) (act : J → G)
    (interior : ∀ j, issued * act j * issued⁻¹ = target * act j * target⁻¹)
    (separates : ∀ d, (∀ j, d * act j = act j * d) → d = 1) :
    issued = target := by
  have k := separates (target⁻¹ * issued) (fun j => by
    calc
      _ = target⁻¹ * (issued * act j * issued⁻¹) * issued := by
        simp only [mul_assoc,inv_mul_cancel,mul_one]
      _ = _ := by rw [interior]; simp only [mul_assoc,inv_mul_cancel_left])
  exact (inv_mul_eq_one.mp k).symm

/-- It even suffices to preserve a test which was ineffective on the
old name. This form includes transfers which need not be bijections. -/
theorem silent {J X : Type*} (act : J → X → X)
    (separates : ∀ x y, x ≠ y → ∃ j, act j x = x ∧ act j y ≠ y)
    (x y : X) (same : ∀ j, act j x = x → act j y = y) : x = y := by
  by_contra diff
  obtain ⟨j,h,n⟩ := separates x y diff
  exact n (same j h)

/-- A controlled opposition of two different old answers. -/
def ask {I : Type*} [DecidableEq I] (i j : I) (b : Bool) (x : I → Bool) :=
  fun k => if k = j ∧ x i = b then !(x k) else x k

theorem twice {I : Type*} [DecidableEq I] (i j : I) (d : i ≠ j) (b : Bool) :
    Function.Involutive (ask i j b) := by
  intro x
  funext k
  by_cases e : k = j <;> by_cases h : x i = b <;> simp [ask,d,e,h]

/-- Each required contrast can be exhibited by a *single* old
controlled opposition. No general symmetry group is postulated. -/
theorem detects {I : Type*} [DecidableEq I] [Nontrivial I]
    (x y : I → Bool) (d : x ≠ y) :
    ∃ i j b, i ≠ j ∧ ask i j b x = x ∧ ask i j b y ≠ y := by
  obtain ⟨i,h⟩ : ∃ i, x i ≠ y i := by
    by_contra! bad
    exact d (funext bad)
  obtain ⟨j,hj⟩ := exists_ne i
  refine ⟨i,j,y i,hj.symm,?_,?_⟩
  · funext k; simp [ask,h]
  · intro e
    have bad := congrFun e j
    simp [ask] at bad

def request {I : Type*} [DecidableEq I] (i j : I) (d : i ≠ j) (b : Bool) :
    Equiv.Perm (I → Bool) :=
  ⟨ask i j b,ask i j b,twice i j d b,twice i j d b⟩

theorem unique {I : Type*} [DecidableEq I] [Nontrivial I]
    (target issued : Equiv.Perm (I → Bool))
    (interior : ∀ i j (d : i ≠ j) b,
      issued * request i j d b * issued⁻¹ = target * request i j d b * target⁻¹) :
    issued = target := by
  apply Equiv.ext
  intro x
  by_contra ne
  have diff : x ≠ target.symm (issued x) := fun e =>
    ne (target.eq_symm_apply.mp e).symm
  obtain ⟨i,j,b,d,eq,une⟩ := detects x _ diff
  have k := DFunLike.congr_fun (interior i j d b) (issued x)
  change issued (ask i j b (issued.symm (issued x))) =
    target (ask i j b (target.symm (issued x))) at k
  rw [Equiv.symm_apply_apply,eq] at k
  exact une (target.eq_symm_apply.mpr k.symm)

end Delivery

end D0.Foundation.ComparisonExchange
