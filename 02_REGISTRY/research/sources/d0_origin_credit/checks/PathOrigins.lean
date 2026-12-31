import PathIncoming

/-!
Two distinct starting zones suffice. A word from the third zone must
have been preceded by an edge from one of the two tested zones.
The absolute normalization follows from the empty word.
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

variable {U : Ultrafilter ℕ}

theorem third (rec : Record F) (later : (U : Filter ℕ) ≤ atTop)
    (left : swaps F U .a) (right : swaps F U .b) : swaps F U .c := by
  intro n a b eq
  rw [into_c rec later a,into_c rec later b]
  apply congrArg₂ (· + ·)
  · exact Finset.sum_congr rfl fun i _ => left (n+1) _ _ eq
  · exact Finset.sum_congr rfl fun i _ => right (n+1) _ _ eq

theorem all_zones (h : Scale p r k) (V : VerificationContract P) (ready : supplies emit)
    (old : SingleBill.retest x) (rec : Record F) (live : tests x v P emit work F c)
    (later : (U : Filter ℕ) ≤ atTop) (s : Zone) : swaps F U s := by
  have a := tested h V ready old rec live later (z:=.a) (Or.inl rfl)
  have b := tested h V ready old rec live later (z:=.b) (Or.inr rfl)
  cases s
  · exact a
  · exact b
  · exact third rec later a b

theorem norm (F : ∀ d : ℕ, D0.Bias.Stream d ℕ) (later : (U : Filter ℕ) ≤ atTop) :
    origin F U .a + origin F U .b + origin F U .c = 1 := by
  have one (y : Item 0) :
      ((if y = ⟨.a,()⟩ then (1:ℝ) else 0) + (if y = ⟨.b,()⟩ then 1 else 0) +
        (if y = ⟨.c,()⟩ then 1 else 0)) = 1 := by
    rcases y with ⟨s,v⟩
    cases v; cases s <;> simp
  have lim := ((follows F U (q:=0) (z:=.a) ()).add
    (follows F U (q:=0) (z:=.b) ())).add (follows F U (q:=0) (z:=.c) ())
  apply tendsto_nhds_unique lim
  have hi : ∀ᶠ n : ℕ in (U : Filter ℕ), 0 < n := (eventually_gt_atTop 0).filter_mono later
  apply (tendsto_const_nhds (x:=(1:ℝ))).congr'
  filter_upwards [hi] with n hn
  simp only [empirical,← add_div,← Finset.sum_add_distrib,occurs,one,
    Finset.sum_const,Finset.card_range,nsmul_eq_mul,mul_one,div_self (by positivity : (n:ℝ) ≠ 0)]

def denominator (r : ℝ) (M : Zone → ℝ) :=
  M .a / amp r .a + M .b / amp r .b + M .c / amp r .c

def rawMass (r : ℝ) (s : Zone) := size s * amp r s / (r + size s)
def normMass (r : ℝ) := rawMass r .a + rawMass r .b + rawMass r .c
def share (r : ℝ) (s : Zone) := rawMass r s / normMass r

theorem raw_pos (h : Scale p r k) (s : Zone) : 0 < rawMass r s := by
  have each : 0 < size s := by cases s <;> norm_num [size]
  have pos : 0 < r := by linarith [h.left]
  have a := amp_pos h s
  unfold rawMass
  positivity

theorem normal_pos (h : Scale p r k) : 0 < normMass r :=
  add_pos (add_pos (raw_pos h _) (raw_pos h _)) (raw_pos h _)

theorem normalized (h : Scale p r k) (s : Zone) : 0 < share r s :=
  div_pos (raw_pos h _) (normal_pos h)

theorem inlet (h : Scale p r k) (rec : Record F) (later : (U : Filter ℕ) ≤ atTop)
    (fair : ∀ s, swaps F U s) (s : Zone) :
    origin F U s = rawMass r s * denominator r (origin F U) := by
  have p0 : 0 < r := by linarith [h.left]
  have pa := amp_pos h .a
  have pb := amp_pos h .b
  have pc := amp_pos h .c
  have equal (z : Zone) (a : Orders 1 z) :
      value F U z a = amp r (arriving 1 z a)/(r*amp r z)*origin F U z := by
    rw [proportional h rec (fair z) a,D0.Bias.weight,pow_one]
  cases s with
  | a =>
    have now := into_a rec later (q:=0) ()
    simp only [equal,arriving,Finset.sum_const,Finset.card_univ,Fintype.card_fin,
      nsmul_eq_mul,Nat.cast_ofNat] at now
    change origin F U .a = _ at now
    unfold rawMass denominator size
    field_simp at now ⊢
    linarith
  | b =>
    have now := into_b rec later (q:=0) ()
    simp only [equal,arriving,Finset.sum_const,Finset.card_univ,Fintype.card_fin,
      nsmul_eq_mul,Nat.cast_ofNat] at now
    change origin F U .b = _ at now
    unfold rawMass denominator size
    field_simp at now ⊢
    linarith
  | c =>
    have now := into_c rec later (q:=0) ()
    simp only [equal,arriving,Finset.sum_const,Finset.card_univ,Fintype.card_fin,
      nsmul_eq_mul,Nat.cast_ofNat] at now
    change origin F U .c = _ at now
    unfold rawMass denominator size
    field_simp at now ⊢
    linarith

theorem determines (h : Scale p r k) (rec : Record F) (later : (U : Filter ℕ) ≤ atTop)
    (fair : ∀ s, swaps F U s) (s : Zone) : origin F U s = share r s := by
  have scale := norm F later
  rw [inlet h rec later fair .a,inlet h rec later fair .b,inlet h rec later fair .c,
    ← add_mul,← add_mul] at scale
  change normMass r * denominator r (origin F U) = 1 at scale
  unfold share
  rw [eq_div_iff (normal_pos h).ne',inlet h rec later fair s,mul_assoc,
    mul_comm (denominator _ _),scale,mul_one]

#print axioms D0.Origin.Path.third
#print axioms D0.Origin.Path.all_zones
#print axioms D0.Origin.Path.norm
#print axioms D0.Origin.Path.raw_pos
#print axioms D0.Origin.Path.normal_pos
#print axioms D0.Origin.Path.normalized
#print axioms D0.Origin.Path.inlet
#print axioms D0.Origin.Path.determines
end D0.Origin.Path
