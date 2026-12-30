import Spin
import Protocol

/-! One physical splitter acts on the two record values in parallel.
The only untouched-label tests concern the specified complete blocks.
The coherent reuse of the old record as a program bit and the
repeatable schedule are additional physical access requirements. -/
set_option autoImplicit false
noncomputable section
open MeasureTheory Finset
namespace D0Audit.Splitter.Board
variable {H Ω : Type} {D : Device Addr H} {t p : ℝ}

/-- Access is required at the ends of the specified lists. The buffer
may leave the slice or have no readable answer during a block. Nothing
is required of 'after' on other inputs. -/
structure Bench (D : Device Addr H) (t p : ℝ) where
  ht : 0 < t
  hp : 0 < p
  root : p + p^2 = 1
  square : t^2 = p
  after : H → List Letter → H
  programs : ∀ h (i j : Addr), high i ≠ high j → ∀ imag : Bool, needed i j imag →
    slice (D.amp (after h ((program i j imag).flatMap expand))) =
      play t p ((program i j imag).flatMap expand) (slice (D.amp h))
  preparation : ∀ s, D.amp s = start →
    slice (D.amp (after s (prepare.flatMap expand))) =
      play t p (prepare.flatMap expand) (slice (D.amp s))

namespace Bench
variable (A : Bench D t p)

def mixed (s : H) := A.after s (prepare.flatMap expand)

def block (h : H) (i j : Addr) (imag : Bool) :=
  A.after h ((program i j imag).flatMap expand)

def Quiet := ∀ h (i j : Addr), high i ≠ high j → ∀ imag, needed i j imag → ∀ k, k ≠ i → k ≠ j →
    D.out (A.block h i j imag) k = D.out h k

theorem operation (h : H) {i j : Addr} (edge : high i ≠ high j) (imag : Bool)
    (use : needed i j imag) :
    D.amp (A.block h i j imag) = act i j (turn (high i) imag t p) (D.amp h) := by
  apply slice_inj
  unfold block
  rw [A.programs _ _ _ edge _ use, restricted_word, compile (by rw [A.square,A.root]) _ _ edge]

theorem outside (h : H) {i j : Addr} (edge : high i ≠ high j) (imag : Bool)
    (use : needed i j imag) {k : Addr}
    (ki : k ≠ i) (kj : k ≠ j) : D.amp (A.block h i j imag) k = D.amp h k := by
  rw [A.operation h edge _ use]
  simp [act,put,ki,kj]

theorem square_quiet (yes : ∀ h i, D.out h i = ‖D.amp h i‖^2) : A.Quiet := by
  intro h i j edge imag use k ki kj
  rw [yes,yes,A.outside h edge imag use ki kj]

end Bench

structure BoardControl (D : Device Addr H) (t p : ℝ) extends Bench D t p where
  isolated : toBench.Quiet

namespace BoardControl
variable (B : BoardControl D t p)

include B in
theorem command {i j : Addr} (edge : high i ≠ high j) (imag : Bool)
    (use : needed i j imag) :
    D.AtPair i j (turn (high i) imag t p) := by
  intro h
  refine ⟨_,?_,B.isolated h i j edge imag use⟩
  exact B.toBench.operation h edge imag use

include B in
theorem straight {i j : Addr} (edge : high i ≠ high j) (same : bit i = bit j)
    {h : H} {A : Finset Addr} (hi : i ∈ A) (hj : j ∈ A) (z : Vector) (x y : ℂ)
    (eq : sq (z i) + sq (z j) = sq x + sq y) :
    z ∈ closure (D.delivered h A) ↔ put i j z (x,y) ∈ closure (D.delivered h A) := by
  have ne : i ≠ j := fun e => edge (congrArg high e)
  let K := put i j z ⁻¹' closure (D.delivered h A)
  have lift {g} (cmd : D.AtPair i j g) (cont : Continuous g) :
      Set.MapsTo g K K := cmd.acts cont hi hj ne z
  have e := Rotor.double_sphere (isClosed_closure.preimage (continuous_put i j z))
    B.ht B.hp B.root B.square (high i)
    (lift (B.command edge false (.inl rfl)) (by unfold twice mix; fun_prop))
    (lift (B.command edge true (.inr same)) (by unfold crossTurn twice J₂ mix; fun_prop))
    _ _ _ _ eq
  simpa only [Set.mem_preimage,put_back] using e

include B in
theorem star (k : Addr) : D.Star (univ.erase k) (mate k) := by
  constructor
  intro j h hj ne z x y eq
  have edge := (centre k).2 j (mem_erase.mp hj).1 ne
  have ha : mate k ∈ univ.erase k := mem_erase.mpr ⟨(centre k).1,mem_univ _⟩
  let K := put (mate k) j z ⁻¹' closure (D.delivered h (univ.erase k))
  have quarter : Set.MapsTo J₁ K K := by
    obtain ⟨other,_,same,straightEdge⟩ := path k
    let c := partner (mate k)
    have hc : c ∈ univ.erase k := mem_erase.mpr ⟨other,mem_univ _⟩
    intro v hv
    let w := put (mate k) j z v
    have norm : sq (w (mate k)) + sq (w c) = sq (Complex.I*v.1) + sq (w c) := by
      simp [w,put,sq]
    have ok := (B.straight (h := h) straightEdge same ha hc w _ _ norm).mp hv
    have equal : put (mate k) c w (Complex.I*v.1,w c) = put (mate k) j z (J₁ v) := by
      funext i
      by_cases i1 : i = mate k
      · simp [put,i1,J₁]
      by_cases i2 : i = c
      · subst i
        simp [put,w,J₁,i1]
      simp [put,w,J₁,i1,i2]
    rw [equal] at ok
    exact ok
  have go : Set.MapsTo (twice t (if high (mate k) then -p else p)) K K :=
    (B.command edge false (.inl rfl)).acts (by unfold turn; simp; unfold twice mix; fun_prop)
      ha hj ne z
  have e := Rotor.double_sphere (isClosed_closure.preimage (continuous_put (mate k) j z))
    B.ht B.hp B.root B.square (high (mate k)) go
    (recover_axis (high (mate k)) quarter go) _ _ _ _ eq
  simpa only [Set.mem_preimage,put_back] using e

include B in
theorem hold : D.Hold := by
  apply Device.hold_of_erase
  intro k
  exact (B.star k).onSet (mem_erase.mpr ⟨(centre k).1,mem_univ _⟩)
    (by simp [card_erase_of_mem,Addr])

variable {s : H}

theorem signal (initial : D.amp s = start) :
    D.amp (B.mixed s) = ![(p:ℂ),-(p:ℂ)^2,p*t,p*t] := by
  apply slice_inj
  unfold Bench.mixed
  rw [B.preparation s initial,restricted_word,initial,anchors B.square]

theorem shares (initial : D.amp s = start) :
    sq (D.amp (B.mixed s) 0) = p^2 ∧
    sq (D.amp (B.mixed s) 1) + sq (D.amp (B.mixed s) 3) = p^2 ∧
    sq (D.amp (B.mixed s) 3) = 1 - p^2 - p^2 := by
  rw [B.signal initial]
  change sq (p:ℂ) = p^2 ∧ sq (-(p:ℂ)^2) + sq ((p:ℂ)*t) = p^2 ∧
    sq ((p:ℂ)*t) = 1 - p^2 - p^2
  simp only [sq, norm_mul, norm_neg, norm_pow, Complex.norm_real, Real.norm_eq_abs,
    mul_pow, sq_abs, B.square]
  constructor
  · trivial
  constructor
  · linear_combination p^2 * B.root
  linear_combination (p+1) * B.root

def cost (s : H) (i : Addr) := D.out (B.mixed s) i - D.out s i

def joint (s : H) := B.cost s 1 + B.cost s 3

def gain (s : H) := 2 * B.joint s + B.cost s 3

theorem basis {z : Vector} (eq : z = start) (j : Addr) : z j = if j = 0 then 1 else 0 := by
  rw [eq]
  fin_cases j <;> rfl

theorem moves (initial : D.amp s = start) (atStart : D.Reads s) (mid : D.Reads (B.mixed s)) :
    Shift (D.Wire 0) (p^2) (B.joint s) ∧
    Shift (D.Wire 0) (1 - p^2 - p^2) (B.cost s 3) := by
  have loc := B.hold
  have room : 3 ≤ Fintype.card Addr := by decide
  have b := loc.shift room (by decide : (0:Addr) ≠ 1) atStart mid (basis initial)
  have c := loc.shift room (by decide : (0:Addr) ≠ 3) atStart mid (basis initial)
  have d := b.add c
  rw [(B.shares initial).2.1] at d
  rw [(B.shares initial).2.2] at c
  exact ⟨d,c⟩

theorem first (initial : D.amp s = start) (atStart : D.Reads s) (mid : D.Reads (B.mixed s))
    {x y : ℝ} (w : D.Wire 0 x y) : y = D.out s 0 - B.gain s + B.gain s*x := by
  obtain ⟨b,c⟩ := B.moves initial atStart mid
  have back : Shift (D.Wire 0) (1 - p^2) (B.gain s - B.joint s) := by
    unfold gain
    convert b.add c using 1 <;> ring
  exact b.forced back (fun f => f.bounds) (D.closed_wire 0)
    (Device.irrational_share B.hp B.root)
    (fun f => f.endpoint B.hold atStart (basis initial)) w

theorem affine (initial : D.amp s = start) (atStart : D.Reads s) (mid : D.Reads (B.mixed s))
    (u : H) (i : Addr) :
    D.out u i = (if i = 0 then D.out s 0 - B.gain s else D.out s i) +
      B.gain s * sq (D.amp u i) :=
  B.hold.from_first (by decide) atStart (basis initial)
    (B.first initial atStart mid) (D.actual u) i

theorem calibrated (initial : D.amp s = start) (atStart : D.Reads s) (mid : D.Reads (B.mixed s))
    (yes : D.out s 0 = 1) (order : D.out (B.mixed s) 0 ≤ D.out (B.mixed s) 1 + D.out (B.mixed s) 3)
    (u : H) (i : Addr) : D.out u i = ‖D.amp u i‖ ^ 2 := by
  have zero (j : Addr) (ne : j ≠ 0) : D.out s j = 0 := by
    have small := sum_le_sum_of_subset_of_nonneg (subset_univ ({j,0} : Finset Addr))
      (f := D.out s) (fun k _ _ => (D.prob _ k).1)
    rw [D.one,sum_pair ne,yes] at small
    linarith [(D.prob s j).1]
  have b := (B.moves initial atStart mid).1
  have x := b.down ((D.actual (B.mixed s)).wire 0) (by rw [(B.shares initial).1])
  rw [(B.shares initial).1, sub_self, joint, cost, cost, zero 1 (by decide), zero 3 (by decide)] at x
  have cost := B.first initial atStart mid x
  have gainOne : B.gain s = 1 := by linarith [x.bounds.2.1]
  rw [B.affine initial atStart mid,gainOne,yes]
  by_cases i0 : i = 0
  · simp [i0,sq]
  simp [i0,zero i i0,sq]

theorem regular (initial : D.amp s = start) :
    (∀ j, IntegralPair (D.amp s j)) ∧ (∀ j, IntegralPair (D.amp (B.mixed s) j)) := by
  obtain ⟨ht,hp⟩ := golden_integral B.root B.square
  rw [B.signal initial,initial]
  constructor
  · intro j
    rw [basis rfl]
    split <;> simp [IntegralPair,isIntegral_zero,isIntegral_one]
  intro j
  have e : IntegralPair (-(p:ℂ)^2) := by
    rw [← Complex.ofReal_pow]
    exact ⟨by simpa only [Complex.neg_re,Complex.ofReal_re] using (hp.pow 2).neg,
      by simpa only [Complex.neg_im,Complex.ofReal_im,neg_zero] using (isIntegral_zero : IsIntegral ℤ (0:ℝ))⟩
  have f : IntegralPair ((p:ℂ)*t) := by simp [IntegralPair,isIntegral_zero,hp.mul ht]
  have g : IntegralPair (p:ℂ) := by simp [IntegralPair,isIntegral_zero,hp]
  fin_cases j
  · exact g
  · exact e
  · exact f
  · exact f

/-- No abstract pair commands in the input. The actual two anchors and
the board program provide the whole substitution, conditional on access
and the two empirical comparisons. -/
theorem square_from_board [MeasurableSpace Ω] {μ : Measure Ω} [IsProbabilityMeasure μ]
    (P : D.Protocol μ) (initial : D.amp s = start)
    (firstRead : P.Finishes s) (secondRead : P.Finishes (B.mixed s))
    (yes : D.out s 0 = 1) (order : D.out (B.mixed s) 0 ≤ D.out (B.mixed s) 1 + D.out (B.mixed s) 3)
    (u : H) (i : Addr) : D.out u i = ‖D.amp u i‖ ^ 2 :=
  B.calibrated initial (P.reads firstRead (B.regular initial).1)
    (P.reads secondRead (B.regular initial).2) yes order u i

end BoardControl
end D0Audit.Splitter.Board
