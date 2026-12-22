import D0.Foundation.EmpiricalTheoryFactorization
import Mathlib.Tactic

/-! Algebraic and limit steps for independent predictions in
M1_STATIONARITY_RU.md. The existence of physical continuations with the
required constraints and local response is not asserted here. -/

namespace D0.ConstraintPropagation

/-- No finite reproduction of a nonzero projection if every accessible prefix
extends to a constraint-preserving datum with a nonzero transverse curvature. -/
theorem prefix_obstruction {D R : Type*} (x : D) (record : ℕ → D → R) (answer : D → ℝ)
    (replay : ∀ ε : ℝ, 0 < ε → ∃ n, ∀ y, record n y = record n x →
        |answer y - answer x| < ε)
    (access : ∀ n, ∃ y, record n y = record n x ∧ ∃ t : ℝ, t ≠ 0 ∧ t * answer y = 0) :
    answer x = 0 := by
  by_contra h
  obtain ⟨n, hn⟩ := replay _ (abs_pos.mpr h)
  obtain ⟨y, same, _, ht, hz⟩ := access n
  have hy := (mul_eq_zero.mp hz).resolve_left ht
  simpa [hy] using hn y same

/-- If every gradient is killed by the leading divergence, a symmetric
two-tensor linear in that gradient vanishes. -/
theorem linear_symbol {I : Type*} (B : I → I → I → ℝ)
    (sym : ∀ i j k, B i j k = B j i k)
    (pol : ∀ i j k, B i j k + B i k j = 0) (i j k : I) : B i j k = 0 := by
  linarith only [sym i j k, sym i k j, sym j k i, pol i j k, pol j i k, pol k i j]

private theorem triangular (a b c x y z : ℝ)
    (ha : a ≠ 0) (hb : b ≠ 0) (hc : c ≠ 0)
    (h₁ : b*x+c*y = 0) (h₂ : a*x+c*z = 0) (h₃ : a*y+b*z = 0) :
    x = 0 ∧ y = 0 ∧ z = 0 := by
  have h : 2*a*b*x = 0 := by linear_combination a*h₁ + b*h₂ - c*h₃
  have hx := (mul_eq_zero.mp h).resolve_left (by exact mul_ne_zero (mul_ne_zero two_ne_zero ha) hb)
  rw [hx, mul_zero, zero_add] at h₁ h₂
  exact ⟨hx, (mul_eq_zero.mp h₁).resolve_left hc, (mul_eq_zero.mp h₂).resolve_left hc⟩

abbrev I := Fin 3

private theorem repeats : ∀ i j k l : I, i = j ∨ k = l ∨ i = k ∨ i = l ∨ j = k ∨ j = l := by
  decide

/-- Polarized quadratic symbol. T is symmetric in both pairs. In a principal
frame the eigenvalues of the second fundamental form are a,b,c. No sign
condition, trace-free condition, or assumed pair exchange is used. -/
theorem quadratic_symbol (T : I → I → I → I → ℝ)
    (fst : ∀ i j k l, T i j k l = T j i k l)
    (snd : ∀ i j k l, T i j k l = T i j l k)
    (div : ∀ i j k l, T i j k l + T i k j l + T i l j k = 0)
    (a b c : ℝ) (ha : a ≠ 0) (hb : b ≠ 0) (hc : c ≠ 0)
    (tr : ∀ k l, a*T 0 0 k l + b*T 1 1 k l + c*T 2 2 k l = 0)
    (i j k l : I) : T i j k l = 0 := by
  have thr (p q : I) : T p p p q = 0 := by
    linarith only [div q p p p, div p p p q, fst p q p p]
  have swap (p q : I) : T p p q q = T q q p p := by
    linarith only [div p p q q, div q q p p, snd p q p q, fst p q q p]
  have h₀ := tr 0 0
  have h₁ := tr 1 1
  have h₂ := tr 2 2
  rw [thr, swap 1 0, swap 2 0, mul_zero, zero_add] at h₀
  rw [thr, swap 2 1, mul_zero, add_zero] at h₁
  rw [thr, mul_zero, add_zero] at h₂
  obtain ⟨h01,h02,h12⟩ := triangular a b c _ _ _ ha hb hc h₀ h₁ h₂
  have pair (p q : I) : T p p q q = 0 := by
    fin_cases p <;> fin_cases q <;> first
      | exact thr _ _
      | exact h01
      | exact h02
      | exact h12
      | exact (swap _ _).trans h01
      | exact (swap _ _).trans h02
      | exact (swap _ _).trans h12
  have h01' := tr 0 1
  have h02' := tr 0 2
  have h12' := tr 1 2
  rw [thr, snd 1 1, thr, mul_zero, mul_zero, zero_add, zero_add] at h01'
  rw [thr, snd 2 2, thr, mul_zero, mul_zero, zero_add, add_zero] at h02'
  rw [thr, snd 2 2, thr, mul_zero, mul_zero, add_zero, add_zero] at h12'
  have d2 := (mul_eq_zero.mp h01').resolve_left hc
  have d1 := (mul_eq_zero.mp h02').resolve_left hb
  have d0 := (mul_eq_zero.mp h12').resolve_left ha
  have diag (p q r : I) : T p p q r = 0 := by
    by_cases h : p = q
    · subst q; exact thr _ _
    by_cases h' : p = r
    · subst r; exact (snd _ _ _ _).trans (thr _ _)
    by_cases h'' : q = r
    · subst r; exact pair _ _
    fin_cases p <;> fin_cases q <;> fin_cases r <;> first
      | contradiction
      | exact d0
      | exact d1
      | exact d2
      | exact (snd _ _ _ _).trans d0
      | exact (snd _ _ _ _).trans d1
      | exact (snd _ _ _ _).trans d2
  have cross (p q r : I) : T p q p r = 0 := by
    linarith only [div p p q r, div q p p r, div r p p q, diag p q r,
      fst p q p r, fst p r p q, fst q r p p]
  have endpair (p q r : I) : T p q r r = 0 := by
    linarith only [div p q r r, fst p r q r, snd r p q r, cross r p q]
  have some_eq := repeats i j k l
  rcases some_eq with h|h|h|h|h|h
  · subst j; exact diag _ _ _
  · subst l; exact endpair _ _ _
  · subst k; exact cross _ _ _
  · subst l; exact (snd _ _ _ _).trans (cross _ _ _)
  · subst k; exact (fst _ _ _ _).trans (cross _ _ _)
  · subst l; rw [fst, snd]; exact cross _ _ _

/-- The two actual signed counts have opposite, resolved signs when
    the linear term dominates both the readout resolution and the error. -/
def resolved (bar plus minus : ℝ) : Prop :=
  (bar < plus ∧ minus < -bar) ∨ (bar < minus ∧ plus < -bar)

theorem unresolved_bound {bar plus minus u err : ℝ}
    (p : |plus - u| ≤ err) (m : |minus + u| ≤ err)
    (h : ¬resolved bar plus minus) : |u| ≤ bar + err := by
  rw [abs_le] at p m ⊢
  constructor
  · by_contra! hn
    exact h (Or.inr ⟨by linarith, by linarith⟩)
  · by_contra! hn
    exact h (Or.inl ⟨by linarith, by linarith⟩)

theorem recovered_control {bar plus minus err : ℝ} (p : |plus| ≤ err)
    (m : |minus| ≤ err) (small : err ≤ bar) : ¬resolved bar plus minus := by
  rw [abs_le] at p m
  rintro (more | less)
  · exact (not_lt.mpr (p.2.trans small)) more.1
  · exact (not_lt.mpr (m.2.trans small)) less.1

/-- Pointwise, the frame and the old units mix with the angular rows.
    All these columns must be tested before solving any internal row.
    The geometric maps realizing the onto hypotheses are given in §0. -/
theorem four_comparisons {E A Y U : Type*}
    (e : E → ℝ) (a : A → ℝ) (y : Y → ℝ) (u : U → ℝ)
    {P Q R S : Type*}
    (L : P → A) (X : Q → E) (B : Q → A) (C : R → A) (Y' : R → Y) (F : S → U)
    (ontoL : Function.Surjective L) (ontoX : Function.Surjective X)
    (ontoY : Function.Surjective Y') (ontoF : Function.Surjective F)
    (angular : ∀ p, a (L p) = 0) (spatial : ∀ q, e (X q) + a (B q) = 0)
    (unit : ∀ s, u (F s) = 0) (origin : ∀ r, y (Y' r) + a (C r) = 0) :
    (∀ z, a z = 0) ∧ (∀ z, e z = 0) ∧ (∀ z, u z = 0) ∧ (∀ z, y z = 0) := by
  have ha : ∀ z, a z = 0 := by
    intro z
    obtain ⟨p,rfl⟩ := ontoL z
    exact angular p
  refine ⟨ha, ?_, ?_, ?_⟩
  · intro z
    obtain ⟨q,rfl⟩ := ontoX z
    simpa [ha] using spatial q
  · intro z
    obtain ⟨s,rfl⟩ := ontoF z
    exact unit s
  · intro z
    obtain ⟨r,rfl⟩ := ontoY z
    simpa [ha] using origin r


open Filter Topology

/-- Limits of actual predictions need only exist on the measured inputs.
    No boundedness of the fitted linear maps away from those inputs is needed. -/
theorem replay_from_controls {V : Type*} [AddCommGroup V] [Module ℝ V]
    (samples : Set V) (p : ℕ → V →ₗ[ℝ] ℝ) (f : V →ₗ[ℝ] ℝ)
    (cal : ∀ v ∈ samples, Tendsto (fun k => p k v) atTop (𝓝 (f v)))
    {x : V} (hx : x ∈ Submodule.span ℝ samples) {y : ℝ}
    (actual : Tendsto (fun k => p k x) atTop (𝓝 y)) : y = f x := by
  apply tendsto_nhds_unique actual
  clear actual
  induction hx using Submodule.span_induction with
  | mem v h => exact cal v h
  | zero => simp
  | add u v _ _ hu hv =>
    simp only [map_add]
    exact hu.add hv
  | smul r u _ hu =>
    simp only [map_smul, smul_eq_mul]
    exact hu.const_mul r

/-- Given isotropic spatial stress in the initial frame, the two tilted
    cuts force absence of flux and a single pure trace residual. -/
theorem opposite_tilts {c s a b x y z : ℝ}
    (hc : c ≠ 0) (hs : s ≠ 0) (lor : c^2 - s^2 = 1)
    (plus : s^2*a + 2*s*c*x + c^2*b = b)
    (minus : s^2*a - 2*s*c*x + c^2*b = b)
    (trans_y : s*y = 0) (trans_z : s*z = 0) :
    a = -b ∧ x = 0 ∧ y = 0 ∧ z = 0 := by
  have ht : s^2*(a+b) = 0 := by
    linear_combination (1/2)*plus + (1/2)*minus - b*lor
  have hu : (4*s*c)*x = 0 := by linear_combination plus - minus
  have ha := (mul_eq_zero.mp ht).resolve_left (pow_ne_zero _ hs)
  exact ⟨by linarith, (mul_eq_zero.mp hu).resolve_left (mul_ne_zero (mul_ne_zero (by norm_num) hs) hc),
    (mul_eq_zero.mp trans_y).resolve_left hs, (mul_eq_zero.mp trans_z).resolve_left hs⟩


/-- The two polarizations are tested separately; the odd-in-tilt parts
    exclude every real transverse response except the usual one. -/
theorem transverse_prediction {a b : ℝ}
    (h₁ : 2 - 2*a + b^2 = 0) (h₂ : b*(1+a) = 0) : a = 1 ∧ b = 0 := by
  have ha : 1 ≤ a := by nlinarith [sq_nonneg b]
  have hb := (mul_eq_zero.mp h₂).resolve_right (by linarith)
  rw [hb] at h₁
  exact ⟨by linarith, hb⟩

/-- With complete calibration of the kernel, a single extra vector in the
    image admits a lift with arbitrary prescribed representative. -/
theorem retained_representative {V W : Type*}
    [AddCommGroup V] [Module ℝ V] [AddCommGroup W] [Module ℝ W]
    (C : V →ₗ[ℝ] W) (U : Submodule ℝ V) (controls : LinearMap.ker C ≤ U)
    {x y : V} (hx : x ∈ U) (same : C y = C x) : y ∈ U := by
  have h : y - x ∈ LinearMap.ker C := by
    rw [LinearMap.mem_ker, map_sub, same, sub_self]
  simpa using U.add_mem (controls h) hx


/-- Any bounded decision made from a single pair has just these four
    entries. Their values may depend on the device and on the resolution. -/
theorem pair_readout (a b c d x y : ℝ) :
    (a*(1+x)*(1+y) + b*(1+x)*(1-y) + c*(1-x)*(1+y) + d*(1-x)*(1-y))/4 =
    ((a+b+c+d) + (a+b-c-d)*x + (a-b+c-d)*y + (a-b-c+d)*x*y)/4 := by
  ring

/-- Cancellation of the unknown normal acceleration in the earlier
    readout with multiplicities 3, 4 and 1. -/
theorem old_slope (p v w h : ℝ) :
    (3*p - 4*(p-h*v+h^2*w/2) + (p-2*h*v+2*h^2*w))/2 = h*v := by
  ring


/-- The weighted difference between tagging the first and the second
    insertion depends precisely on the two marginal sums. The two
    insertions need not have the same physical address. -/
theorem cut_balance {A : Type*} [Fintype A] (p : A → A → ℝ) :
    (∀ f : A → ℝ, ∑ i, ∑ j, (f i - f j)*p i j = 0) ↔
      ∀ i, ∑ j, p i j = ∑ j, p j i := by
  have rew (f : A → ℝ) :
      ∑ i, ∑ j, (f i - f j)*p i j =
      ∑ i, f i * (∑ j, p i j - ∑ j, p j i) := by
    simp only [sub_mul, Finset.sum_sub_distrib]
    rw [Finset.sum_comm (f := fun i j => f j * p i j)]
    simp only [mul_sub, Finset.mul_sum, Finset.sum_sub_distrib]
  constructor
  · intro h i
    classical
    specialize h (fun k => if k = i then 1 else 0)
    rw [rew] at h
    simpa [ite_mul, sub_eq_zero] using h
  · intro h f
    rw [rew]
    simp [h]

/-- The two tests need only vanish on the commutator generators.
    No rank condition on a matter background or its gradient appears. -/
theorem mixed_frames {V Y : Type*} [AddCommGroup V] [Module ℝ V]
    [AddCommGroup Y] [Module ℝ Y] (c : Set V)
    (gen : Submodule.span ℝ c = ⊤) (p : V →ₗ[ℝ] Y)
    (onto : Function.Surjective p)
    (a : V →ₗ[ℝ] ℝ) (b : Y →ₗ[ℝ] ℝ)
    (raw : ∀ v ∈ c, a v = 0)
    (paired : ∀ v ∈ c, a v + b (p v) = 0) :
    a = 0 ∧ b = 0 := by
  have kill (l : V →ₗ[ℝ] ℝ) (h : ∀ v ∈ c, l v = 0) (v : V) : l v = 0 := by
    have le : Submodule.span ℝ c ≤ LinearMap.ker l :=
      Submodule.span_le.mpr (fun x hx => LinearMap.mem_ker.mpr (h x hx))
    rw [gen] at le
    exact LinearMap.mem_ker.mp (le (show v ∈ (⊤ : Submodule ℝ V) from trivial))
  constructor
  · exact LinearMap.ext (kill a raw)
  · apply LinearMap.ext
    intro y
    obtain ⟨v,rfl⟩ := onto y
    apply kill (b.comp p) _ v
    intro x hx
    simpa [raw x hx] using paired x hx

/-- The coordinate tests isolate the trace. A change of the common
    scale tests that last coefficient; the unit translations test both
    scalar density components. -/
theorem mixed_coordinates {V : Type*} [One V] (m tr : V → ℝ)
    (u : Fin 2 → ℝ)
    (place : ∀ B, tr B*m 1 - 4*m B = 0)
    (unit : ∀ a, -4*u a = 0) (scale : m 1 - 3*m 1 = 0) :
    (∀ B, m B = 0) ∧ (∀ a, u a = 0) := by
  have h : m 1 = 0 := by linarith
  constructor
  · intro B
    specialize place B
    rw [h] at place
    linarith
  · intro a
    linarith [unit a]

/-- The archive part of the return Gram reduces to two resolvents.
H and K are the left and right inverses of the indicated factors. -/
theorem archive_gram {R : Type*} [Ring R] (D E H K F : R)
    (left : H * (1 - D) = 1) (right : (1 - E) * K = 1)
    (row : F = 1 - D * E) :
    H * F * K = H + K - 1 := by
  calc
    _ = H * ((1 - D) + (1 - E) - (1 - D) * (1 - E)) * K := by
      rw [row]
      noncomm_ring
    _ = H * (1 - D) * K + H * ((1 - E) * K) - H * (1 - D) * ((1 - E) * K) := by
      noncomm_ring
    _ = _ := by rw [left, right, one_mul, mul_one, mul_one, add_comm K H]

/-- Work with operators extended by zero on the complementary sectors.
L = X'X is a projection, tr(L M) measures overlap via the off-diagonal Gram. -/
theorem test_overlap {R : Type*} [Ring R] (X X' Y Y' L M : R) (tr : R → ℝ)
    (cycle : ∀ a b, tr (a*b) = tr (b*a))
    (atX : X * X' * X = X) (hx : L = X' * X) (hy : M = Y' * Y) :
    L * L = L ∧ tr (L*M) = tr ((X*Y')*(Y*X')) := by
  subst L M
  constructor
  · rw [show X' * X * (X' * X) = X' * (X * X' * X) by noncomm_ring, atX]
  · rw [mul_assoc X' X, cycle X']
    congr 1
    noncomm_ring

/-- Even if delayed amplitudes interfere, they cannot all cancel on a
given input unless the immediate column already has full norm. -/
theorem return_kernel {P Q : Type*} [NormedAddCommGroup P] [NormedAddCommGroup Q]
    (A S : P → P) (C : P → Q) (x : P)
    (col : ‖A x‖ ^ 2 + ‖C x‖ ^ 2 = ‖x‖ ^ 2)
    (full : ‖S x‖ = ‖x‖) (direct : C x = 0 → S x = A x) :
    S x - A x = 0 ↔ C x = 0 := by
  rw [sub_eq_zero]
  refine ⟨fun h ↦ ?_, direct⟩
  rw [← h, full] at col
  apply norm_eq_zero.mp
  nlinarith

/-- A full current memory and an exact old-name recovery leave no
room for a random change of the delivered permutation. The relation
can include any stochastic branches of nonzero weight. -/
theorem occupied_return {X : Type*} [Finite X] (path : X → X → Prop)
    (total : ∀ x, ∃ y, path x y)
    (old : ∀ x x' y, path x y → path x' y → x = x') :
    ∃ f : X → X, Function.Bijective f ∧ ∀ x y, path x y ↔ f x = y := by
  choose f hf using total
  have hinj : Function.Injective f := by
    intro x z eq
    apply old x z (f z) _ (hf z)
    rw [← eq]
    exact hf x
  have onto := Finite.surjective_of_injective hinj
  refine ⟨f, ⟨hinj, onto⟩, fun x y ↦ ⟨fun h ↦ ?_, fun eq ↦ eq ▸ hf x⟩⟩
  obtain ⟨z, rfl⟩ := onto y
  exact congrArg f (old x z (f z) h (hf z))

/-- Compare a proposed setting on one slice, with one distinguishing
input at a private slot of each uncertain bit. -/
theorem single_challenge {I X : Type*} (gate : I → Bool → X → X)
    (bit : ∀ i, ∃ x, gate i false x ≠ gate i true x) :
    ∃ x : I → X, ∀ a b : I → Bool,
      (∀ i, gate i (a i) (x i) = gate i (b i) (x i)) ↔ a = b := by
  choose x hx using bit
  refine ⟨x, fun a b ↦ ⟨fun h ↦ ?_, by rintro rfl i; rfl⟩⟩
  funext i
  specialize h i
  cases e : a i <;> cases d : b i <;> rw [e,d] at h
  · exact (hx i h).elim
  · exact (hx i h.symm).elim

/-- r is the price diameter after division by the actual gain. A set
of signed comparisons, each with an accessible witness, separates
the first variations. The converse uses a bound on *all* completions. -/
theorem old_precision_iff {I : Type*} (h r : ℕ → ℝ) (E : I → ℝ)
    (pos : ∀ n, 0 < h n) (small : Tendsto h atTop (𝓝 0))
    (hit : ∀ i, ∃ p : ℕ → ℝ, Tendsto p atTop (𝓝 (E i)) ∧
      ∀ᶠ n in atTop, |p n| * h n ^ 6 ≤ r n)
    (quiet : (∀ i, E i = 0) → ∃ C : ℝ, ∀ᶠ n in atTop, r n ≤ C * h n ^ 10) :
    (∀ᶠ n in atTop, r n ≤ h n ^ 7) ↔ ∀ i, E i = 0 := by
  constructor
  · intro almost i
    obtain ⟨p, hp, bound⟩ := hit i
    apply abs_nonpos_iff.mp
    apply le_of_tendsto_of_tendsto hp.abs small
    filter_upwards [almost,bound] with n a b
    have t := pos n
    apply le_of_mul_le_mul_right _ (pow_pos t 6)
    rw [← pow_succ']
    exact b.trans a
  · intro zero
    obtain ⟨C,bound⟩ := quiet zero
    have lim : Tendsto (fun n ↦ C * h n ^ 3) atTop (𝓝 0) := by
      simpa using (small.pow 3).const_mul C
    filter_upwards [bound,lim.eventually (gt_mem_nhds (show (0:ℝ) < 1 by norm_num))] with n b a
    have t := pos n
    apply b.trans
    calc
      _ = C * h n ^ 3 * h n ^ 7 := by ring
      _ ≤ 1 * h n ^ 7 := mul_le_mul_of_nonneg_right (le_of_lt a) (by positivity)
      _ = h n ^ 7 := one_mul _

/-- Among r² inputs any private label has r equal values or r different values. -/
private theorem thin_one {X V : Type*} (f : X → V) (s : Finset X) (r : ℕ)
    (hr : 0 < r) (hs : r^2 ≤ s.card) :
    ∃ t : Finset X, t ⊆ s ∧ r ≤ t.card ∧
      ((∀ x ∈ t, ∀ y ∈ t, f x = f y) ∨ Set.InjOn f ↑t) := by
  classical
  by_cases big : ∃ b, r ≤ (s.filter (fun x ↦ f x = b)).card
  · obtain ⟨b,hb⟩ := big
    refine ⟨_, Finset.filter_subset _ _, hb, Or.inl ?_⟩
    exact fun _ hx _ hy ↦ (Finset.mem_filter.mp hx).2.trans (Finset.mem_filter.mp hy).2.symm
  have cnt := Finset.card_le_mul_card_image (f := f) s r
    (fun b _ ↦ le_of_not_ge (fun h ↦ big ⟨b,h⟩))
  obtain ⟨t,ht,inj,im⟩ := Finset.exists_subset_injOn_image_eq_of_surjOn
    (s : Set X) (s.image f) (f := f) (by rw [Finset.coe_image]; exact Set.surjOn_image _ _)
  refine ⟨t,ht,?_,Or.inr inj⟩
  rw [← Finset.card_image_of_injOn inj, im]
  exact le_of_mul_le_mul_left (by rw [← sq]; exact hs.trans cnt) hr

private theorem thin_all {X V I : Type*} (f : I → X → V) (a : Finset I)
    (r : ℕ) (hr : 0 < r) (s : Finset X) (hs : r^(2^a.card) ≤ s.card) :
    ∃ t : Finset X, t ⊆ s ∧ r ≤ t.card ∧ ∀ i ∈ a,
      (∀ x ∈ t, ∀ y ∈ t, f i x = f i y) ∨ Set.InjOn (f i) ↑t := by
  classical
  induction a using Finset.induction_on generalizing s with
  | empty => exact ⟨s,Finset.Subset.refl _,by simpa using hs,by simp⟩
  | @insert i a hi ih =>
    rw [Finset.card_insert_of_notMem hi, pow_succ, pow_mul] at hs
    obtain ⟨u,hu,nu,prop⟩ := thin_one (f i) s _ (by positivity) hs
    obtain ⟨t,ht,nt,all⟩ := ih u nu
    refine ⟨t,ht.trans hu,nt,?_⟩
    intro j hj
    rcases Finset.mem_insert.mp hj with rfl | h
    · exact prop.imp (fun z x hx y hy ↦ z x (ht hx) y (ht hy)) (fun z ↦ z.mono ht)
    · exact all j h

/-- If a receiver can compute strict order on s from a fixed finite family
of equality tests, its size is bounded independently of the label alphabet.
A binary decision tree can list all of its potential tests. -/
theorem equality_budget {X V I : Type*} [LinearOrder X] [Fintype I] (s : Finset X)
    (f g : I → X → V)
    (read : ∀ x ∈ s, ∀ y ∈ s, ∀ z ∈ s,
      (∀ i, f i x = g i z ↔ f i y = g i z) → (z < x ↔ z < y)) :
    s.card < (2*(Fintype.card I + 1))^(2^Fintype.card I) := by
  classical
  by_contra! h
  let d := Fintype.card I
  obtain ⟨t,ht,nt,all⟩ := thin_all f Finset.univ (2*(d+1)) (by omega) s
    (by simpa [d] using h)
  let e := t.orderEmbOfFin (k := t.card) rfl
  have mem (i : Fin t.card) : e i ∈ s := ht (t.orderEmbOfFin_mem rfl i)
  let z : Fin t.card := ⟨d,by omega⟩
  let lo (i : Fin (d+1)) : Fin t.card := ⟨i.val,by omega⟩
  let hi (i : Fin (d+1)) : Fin t.card := ⟨d+1+i.val,by omega⟩
  have split (i : Fin (d+1)) : ∃ j, Set.InjOn (f j) ↑t ∧
      ∃ p, (p = lo i ∨ p = hi i) ∧ f j (e p) = g j (e z) := by
    by_contra! no
    have same : ∀ j, f j (e (lo i)) = g j (e z) ↔ f j (e (hi i)) = g j (e z) := by
      intro j
      rcases all j (Finset.mem_univ _) with c | inj
      · rw [c _ (t.orderEmbOfFin_mem rfl _) _ (t.orderEmbOfFin_mem rfl (hi i))]
      · exact iff_of_false (no j inj _ (Or.inl rfl)) (no j inj _ (Or.inr rfl))
    have ord := read _ (mem (lo i)) _ (mem (hi i)) _ (mem z) same
    simp only [OrderEmbedding.lt_iff_lt, Fin.lt_def, z, hi, lo] at ord
    omega
  choose j inj p side eq using split
  have one : Function.Injective j := by
    intro i k ik
    have same := eq k
    rw [← ik] at same
    have link : p i = p k := e.injective (inj i (t.orderEmbOfFin_mem rfl _)
      (t.orderEmbOfFin_mem rfl _) ((eq i).trans same.symm))
    have v := congrArg Fin.val link
    rcases side i with a | a <;> rcases side k with b | b <;>
      rw [a,b] at v <;> simp only [lo,hi] at v <;> omega
  have impossible := Fintype.card_le_of_injective j one
  rw [Fintype.card_fin] at impossible
  exact Nat.not_succ_le_self _ impossible

/-- On a complete balanced table, R records the return and S the unchanged
polarity. p and q are conditional probabilities of S on R and on its failure. -/
theorem retained_association (p q : ℝ) :
    let u := (p+q)/2
    let gap := (p/2-u/2)^2 + ((1-p)/2-(1-u)/2)^2 +
      (q/2-u/2)^2 + ((1-q)/2-(1-u)/2)^2
    let parity := p/2 - (1-p)/2 - q/2 + (1-q)/2
    parity = p-q ∧ 4*gap = parity^2 := by
  dsimp
  constructor <;> ring

/-- On the completed old record, truth under the actual version is
reconstructible even when the raw sign answered a wrong submission. -/
theorem recover_actual (S : Bool → Bool) (τ σ : Bool) :
    (S σ ^^ ((τ ^^ σ) && (S false ^^ S true))) = S τ := by
  cases τ <;> cases σ <;> cases a : S false <;> cases b : S true <;> rfl

/-- Cauchy-Schwarz before erasing the probe index. In particular angular
and matter responses of opposite sign cannot cancel in this estimate. -/
theorem full_association_bound {I : Type*} [Fintype I] (d y : I → ℝ)
    (D : ℝ) (scaled : ∀ i, (d i)^2 = D^2 * (y i)^2) :
    (∑ i, |d i|)^2 ≤ (Fintype.card I : ℝ) * (D^2 * ∑ i, (y i)^2) := by
  have hs := Finset.sum_mul_sq_le_sq_mul_sq Finset.univ (fun _ : I ↦ (1:ℝ)) (fun i ↦ |d i|)
  simpa [sq_abs,scaled,Finset.mul_sum] using hs

/-- Exact bounds on the overlap of a sign law and its reversal, for an
even number 2m of independent trials with squared bias x. -/
theorem finite_overlap (m : ℕ) (x : ℝ) (hx : 0 ≤ x) (hi : x ≤ 1) :
    1-(m:ℝ)*x ≤ (1-x)^m ∧ (1-x)^m * (1+(m:ℝ)*x) ≤ 1 := by
  constructor
  · simpa only [mul_neg, ← sub_eq_add_neg] using
      (one_add_mul_le_pow (a := -x) (by linarith) m)
  calc
    _ ≤ (1-x)^m * (1+x)^m :=
      mul_le_mul_of_nonneg_left (one_add_mul_le_pow (by linarith) m)
        (pow_nonneg (by linarith) _)
    _ = ((1-x)*(1+x))^m := (mul_pow ..).symm
    _ ≤ 1 := pow_le_one₀ (mul_nonneg (by linarith) (by linarith)) (by nlinarith [sq_nonneg x])

/-- With private draws the sign of the agreement advantage is the sign
of the product of the two biases. No uniform lower bound is needed. -/
theorem private_sign (p q : ℝ) :
    1/2 < p*q+(1-p)*(1-q) ↔ 0 < (2*p-1)*(2*q-1) := by
  constructor <;> intro h <;> linarith

/-- If two separately produced bits agree more often than chance on
each pair of consecutive encodings of the same centre, no such test
can distinguish the endpoints with opposite majorities. -/
theorem overlap_chain (p q : ℕ → ℝ) (N : ℕ)
    (initial : 1/2 < p 0)
    (same : ∀ j, j < N → 1/2 < p j * q j + (1-p j)*(1-q j))
    (step : ∀ j, j < N → 1/2 < p (j+1)*q j + (1-p (j+1))*(1-q j)) :
    1/2 < p N := by
  have forward (a b : ℝ) (h : 1/2 < a) (h' : 0 < (2*a-1)*(2*b-1)) :
      1/2 < b := by
    by_contra! he
    exact (not_lt_of_ge (mul_nonpos_of_nonneg_of_nonpos
      (show 0 ≤ 2*a-1 by linarith) (show 2*b-1 ≤ 0 by linarith))) h'
  suffices aux : ∀ j, j ≤ N → 1/2 < p j from aux N le_rfl
  intro j hj
  induction j with
  | zero => exact initial
  | succ j ih =>
    have a := forward (p j) (q j) (ih (by omega)) ((private_sign ..).mp (same j hj))
    exact forward (q j) (p (j+1)) a (by
      rw [mul_comm]
      exact (private_sign ..).mp (step j hj))

/-- Adding the measured drops on s^4 fine sites gives the transported
price of one old sign in the affine control. -/
theorem old_cell (b s : ℕ) (layer : ℕ)
    (h : layer * b^6 = 96*(b*s)^48) :
    (layer * s^4)*b^10 = 96*(b*s)^52 := by
  calc
    _ = (layer*b^6)*(b*s)^4 := by ring
    _ = _ := by rw [h]; ring

/-- A signed quadratic sector survives opposite perturbations even when
each issued price has an independent bounded error. -/
theorem paid_saddle (B a q r lo hi : ℝ)
    (neg : q + r < 0)
    (l : lo ≤ B-a+q+r) (h : hi ≤ B+a+q+r) :
    lo < B ∨ hi < B := by
  by_contra! hf
  linarith

/-- Any positive, already registered prior cancels. Its numerical value
and the total of the detector need not coincide between the two trials. -/
theorem preserve_origins (r d z : ℝ) (hr : 0 < r) (hz : 0 < z)
    (same : r*d/z = r) : d = z := by
  exact mul_left_cancel₀ hr.ne' ((div_eq_iff hz.ne').mp same)

/-- Two readings with the same terminal response and with no intermediate
filter give the raw mass of the *first* interval. Only reached successors
need to be available as starting names for the single reading. -/
theorem next_weight {X Y : Type*} [Fintype X] [Fintype Y]
    (k : X → ℝ) (l : X → Y → ℝ) (b : Y → ℝ) (r : X → ℝ)
    (c d : ℝ) (hc : 0 < c) (hd : 0 < d)
    (hr : ∀ x, k x ≠ 0 → 0 < r x)
    (one : ∀ x, k x ≠ 0 → r x * (∑ y, l x y * b y) / c = r x)
    (u : ℝ) (hu : 0 < u)
    (two : u * (∑ x, k x * (∑ y, l x y * b y)) / d = u) :
    ∑ x, k x = d / c := by
  apply (eq_div_iff hc.ne').mpr
  rw [Finset.sum_mul, ← preserve_origins _ _ _ hu hd two]
  refine Finset.sum_congr rfl fun x _ ↦ ?_
  by_cases h : k x = 0
  · simp [h]
  rw [preserve_origins _ _ _ (hr x h) hc (one x h)]

/-- A positive fraction q waits one more step. Apply the same row
identity to the first two A starts and to B at the root. -/
theorem delayed_unit (q a g w : ℝ) (hq : 0 < q) (ha : 0 < a)
    (h : g ≤ 1) (old : w = a)
    (wait : w ≤ a*((1-q)+q*g)) : g = 1 := by
  have top : 1 ≤ (1-q)+q*g := by
    apply le_of_mul_le_mul_left _ ha
    simpa [old] using wait
  exact le_antisymm h (le_of_mul_le_mul_left (by linarith : q*1 ≤ q*g) hq)

/-- Pairwise distortion at most 1/u in the ratios of the two readings.
The estimate is independent of the length and number of labels. -/
theorem receipt_precision (q a g w u s : ℝ)
    (hq : 0 < q) (ha : 0 < a) (hu : 0 ≤ u)
    (old : u*a ≤ w) (other : u*g ≤ s)
    (wait : w ≤ a*((1-q)+q*g)) :
    u*(1-(1-u)/q) ≤ s := by
  apply le_trans _ other
  apply mul_le_mul_of_nonneg_left _ hu
  rw [sub_le_comm, le_div_iff₀ hq]
  have t : u ≤ (1-q)+q*g := by
    apply le_of_mul_le_mul_left _ ha
    rw [mul_comm a u]
    exact old.trans wait
  linarith

#print axioms preserve_origins
#print axioms next_weight
#print axioms delayed_unit
#print axioms receipt_precision
/-- The same answer on every tested old origin once and twice forces
all sampled A fees to be nominal, with an unknown final response b. -/
theorem two_receipts {J X Y Z : Type*} [Fintype Y] [Fintype Z]
    (k : X → Y → ℝ) (l : Y → Z → ℝ) (b : Z → ℝ)
    (r : Y → ℝ) (u : X → ℝ) (c d : ℝ) (hc : 0 < c) (hd : 0 < d)
    (hr : ∀ y, 0 < r y) (hu : ∀ x, 0 < u x)
    (one : ∀ y, r y * (∑ z, l y z * b z) / c = r y)
    (two : ∀ x, u x * (∑ y, k x y * (∑ z, l y z * b z)) / d = u x)
    (A : J → X) (B : X) (g : J → ℝ) (i j : J)
    (instant : ∀ s, ∑ y, k (A s) y = g s)
    (q : ℝ) (hq : 0 < q) (bound : g j ≤ 1)
    (wait : ∑ y, k B y ≤ g i * ((1-q)+q*g j)) : ∀ s, g s = 1 := by
  have mass (x : X) : ∑ y, k x y = d/c :=
    next_weight (k x) l b r c d hc hd (fun y _ ↦ hr y)
      (fun y _ ↦ one y) _ (hu x) (two x)
  have fee (s : J) : g s = d/c := (instant s).symm.trans (mass (A s))
  rw [fee i] at wait
  have hj := delayed_unit _ _ _ _ hq (div_pos hd hc) bound (mass B) wait
  exact fun s ↦ (fee s).trans ((fee j).symm.trans hj)

#print axioms two_receipts
/-- Repeating a reading on a single occupied ray. There may be
arbitrarily many distinguishable internal paths in each terminal path. -/
theorem serial_on_ray {I J : Type*} [Fintype I] [Fintype J]
    (a : I → ℂ) (b : J → ℂ) :
    (∑ i, ∑ j, ‖b j * a i‖^2) = (∑ i, ‖a i‖^2) * (∑ j, ‖b j‖^2) := by
  simp only [norm_mul, mul_pow, ← Finset.sum_mul, ← Finset.mul_sum]
  exact mul_comm _ _

/-- A common receipt is paid only once. Compare the odds on two
deadlines in each of the three configurations of the two readers.
The B total can differ between configurations, not within a pair. -/
theorem paired_odds (leftRatio rightRatio joint a b u v w t s d : ℝ)
    (ha : 0 < a) (hb : 0 < b) (ht : 0 < t)
    (hs : 0 < s) (hd : 0 < d)
    (first : leftRatio * (a / t) = w * u / t)
    (second : rightRatio * (b / s) = w * v / s)
    (both : joint * (a*b / d) = w * (u*v) / d) :
    leftRatio * rightRatio = w * joint := by
  field_simp at first second both
  apply mul_right_cancel₀ (show a*b ≠ 0 by positivity)
  calc
    _ = (leftRatio*a)*(rightRatio*b) := by ring
    _ = (w*u)*(w*v) := by rw [first, second]
    _ = w*(w*u*v) := by ring
    _ = _ := by rw [← both]; ring

/-- The late reading may also have extra common attenuation h.
Unchanged odds force both the passage and that extra factor to be one. -/
theorem receipt_through (w h i j k : ℝ)
    (hw : w ≤ 1) (hh : h ≤ 1) (hp : 0 < h)
    (bill : i*j = (w*h)*k) (left : i=1) (right : j=1) (pair : k=1) :
    w=1 ∧ h=1 := by
  rw [left,right,pair,one_mul,mul_one] at bill
  have high := mul_le_mul_of_nonneg_right hw hp.le
  have h1 : h=1 := by linarith
  rw [h1,mul_one] at bill
  exact ⟨bill.symm,h1⟩

/-- If the B total is known only as a sum, one and two readings
of the same name give a sum of nonnegative discrepancies. -/
theorem double_check {I : Type*} [Fintype I] (μ w x : I → ℝ)
    (hm : ∀ i, 0 < μ i) (total : ∑ i, μ i = 1)
    (hw : ∀ i, 0 ≤ w i) (cost : ∀ i, w i ≤ 1)
    (test : 1+(∑ i, μ i*w i*x i^2) ≤ 2*(∑ i, μ i*w i*x i)) :
    ∀ i, w i = 1 := by
  have ht : (∑ i, μ i * (1-w i+w i*(x i-1)^2)) ≤ 0 := by
    calc
      _ = (∑ i, μ i) + (∑ i, μ i*w i*x i^2) - 2*(∑ i, μ i*w i*x i) := by
        rw [Finset.mul_sum, ← Finset.sum_add_distrib, ← Finset.sum_sub_distrib]
        exact Finset.sum_congr rfl fun i _ ↦ by ring
      _ ≤ 0 := by rw [total]; linarith
  have h (i : I) : 0 ≤ 1-w i+w i*(x i-1)^2 :=
    add_nonneg (sub_nonneg.mpr (cost i)) (mul_nonneg (hw i) (sq_nonneg _))
  intro i
  have hi : μ i * (1-w i+w i*(x i-1)^2) ≤ 0 :=
    le_trans (Finset.single_le_sum (f := fun j ↦ μ j * (1-w j+w j*(x j-1)^2))
      (fun j _ ↦ mul_nonneg (hm j).le (h j)) (Finset.mem_univ i)) ht
  have hi' := nonpos_of_mul_nonpos_right hi (hm i)
  linarith [cost i, mul_nonneg (hw i) (sq_nonneg (x i-1))]

/-- Weighted logarithmic deficit at one open cut. a is the ratio of
gross code mass to cylinder mass. b and c are the two information ratios.
No upper bound on individual a and no isometry are used. -/
theorem open_cut_deficit {I : Type*} [Fintype I] (μ a b c : I → ℝ)
    (hm : ∀ i, 0 < μ i) (ha : ∀ i, 0 < a i)
    (hb : ∀ i, 1 ≤ b i) (hc : ∀ i, 1 ≤ c i)
    (budget : ∑ i, μ i * a i ≤ ∑ i, μ i) :
    let d := ∑ i, μ i * (Real.log (b i) + Real.log (c i) - 2 * Real.log (a i))
    0 ≤ d ∧ (d = 0 → ∀ i, a i = 1 ∧ b i = 1 ∧ c i = 1) := by
  let f (i : I) := μ i * (Real.log (b i) + Real.log (c i) +
      2 * (a i - 1 - Real.log (a i)))
  have nonneg (i : I) : 0 ≤ f i := by
    apply mul_nonneg (hm i).le
    linarith [Real.log_nonneg (hb i), Real.log_nonneg (hc i),
      Real.log_le_sub_one_of_pos (ha i)]
  have bound : ∑ i, f i ≤
      ∑ i, μ i * (Real.log (b i) + Real.log (c i) - 2 * Real.log (a i)) := by
    calc
      _ = (∑ i, μ i * (Real.log (b i) + Real.log (c i) - 2 * Real.log (a i))) +
          2 * ((∑ i, μ i * a i) - ∑ i, μ i) := by
        rw [← Finset.sum_sub_distrib, Finset.mul_sum, ← Finset.sum_add_distrib]
        exact Finset.sum_congr rfl fun i _ ↦ by unfold f; ring
      _ ≤ _ := by linarith
  refine ⟨(Finset.sum_nonneg fun i _ ↦ nonneg i).trans bound, ?_⟩
  intro zero i
  have fi : f i ≤ 0 := (Finset.single_le_sum (f := f) (fun j _ ↦ nonneg j)
    (Finset.mem_univ i)).trans (bound.trans zero.le)
  have eq := nonpos_of_mul_nonpos_right fi (hm i)
  have h₁ := Real.log_nonneg (hb i)
  have h₂ := Real.log_nonneg (hc i)
  have h₃ := Real.log_le_sub_one_of_pos (ha i)
  refine ⟨?_, le_antisymm ?_ (hb i), le_antisymm ?_ (hc i)⟩
  · by_contra ne
    linarith [Real.log_lt_sub_one_of_pos (ha i) ne]
  · by_contra! lt
    linarith [Real.log_pos lt]
  · by_contra! lt
    linarith [Real.log_pos lt]

/-- A positive loss on a fixed prefix cannot be repaired by any continuation.
The profitable continuation may depend on the requested precision. -/
theorem extend_deficit {J : Type*} (d : ℝ) (bill : J → ℝ)
    (hd : 0 ≤ d) (held : ∀ j, d ≤ bill j)
    (test : ∀ ε : ℝ, 0 < ε → ∃ j, bill j < ε) : d = 0 := by
  by_contra hn
  obtain ⟨j, hj⟩ := test d (lt_of_le_of_ne hd (Ne.symm hn))
  exact (not_lt_of_ge (held j)) hj

/-- A fixed total attenuation on two successive parts of the walk
does not fix the charged entry in the determinant. -/
theorem split_entry (z d q : ℝ) (hz : 0 < z) (hz' : z < 1)
    (hd : 0 < d) (hq : d < q) (h : q < 1) :
    q * (d/q) = d ∧ 0 < d/q ∧ d/q < 1 ∧
      -Real.log (1-z*q) < -Real.log (1-z) := by
  have hp := hd.trans hq
  refine ⟨mul_div_cancel₀ _ hp.ne', div_pos hd hp, (div_lt_one hp).mpr hq, ?_⟩
  exact neg_lt_neg (Real.log_lt_log (by linarith) (by nlinarith))

/-- The first output may have unknown relative weight b on the ancestor
of the tested name. The early reference and its two readouts can also
have different gain. r is the ratio of late to mixed odds, h and j the
relative readings at the last and at the first actual handoff. -/
theorem single_tail (b w a u v t : ℝ)
    (hb : 0 < b) (hw : 0 < w) (ha : 0 < a)
    (hu : 0 < u) (hv : 0 < v) (ht : 0 < t) :
    let r := fun i : ℕ ↦ a * u^i
    let h := fun i : ℕ ↦ b * w / a * v^i
    let j := fun i : ℕ ↦ b * t^i
    (r 1 * h 1 / j 1)^2 / (r 2 * h 2 / j 2) = w := by
  dsimp
  field_simp

/-- Contractivity on the whole input, including the isometric
complement at the actual exchange, forces the two child amplitudes
to have the same multiplier. -/
theorem birth_alignment (m c x y : ℝ) (hm : 0 ≤ m) (hc : 0 < c)
    (test : ∀ t : ℝ, m + 2 * t * (c * (x-y)) + t^2 ≤ 1 + t^2) :
    x = y ∧ m ≤ 1 := by
  refine ⟨?_, by simpa using test 0⟩
  by_contra h
  have nz := mul_ne_zero hc.ne' (sub_ne_zero.mpr h)
  have he : 2 * (c * (x-y))⁻¹ * (c * (x-y)) = 2 := by
    rw [mul_assoc, inv_mul_cancel₀ nz, mul_one]
  have htest := test (c * (x-y))⁻¹
  rw [he] at htest
  linarith

/-- One signed component of the two internal vector squares, after
adding the symmetric charge. Summing with the metric signs gives
the same identity for both covectors. -/
theorem paid_matter_square (x w t : ℝ) (ht : 0 < t) :
    let κ := 3 / (3 + 2*t)
    0 < κ ∧ κ < 1 ∧
    (3/2)*((x+w)^2-w^2)+t*x^2 = (3+2*t)/2*(x+κ*w)^2-3*κ/2*w^2 ∧
    (3*(x+w)+2*t*x=0 ↔ x = -κ*w) := by
  have hp : 0 < 3+2*t := by positivity
  refine ⟨by positivity, (div_lt_one hp).mpr (by linarith), ?_, ?_⟩
  · dsimp
    field_simp
    ring
  · dsimp
    rw [neg_mul, eq_neg_iff_add_eq_zero]
    field_simp
    constructor <;> intro h <;> linarith

/-- In the early report, A and BA are complete after the first birth.
The BB mass z is read at the last delivery in both reports. -/
theorem two_calls (a b c d z : ℝ) (hc : 0 ≤ c) (hd : 0 ≤ d)
    (ha : c ≤ a) (hb : d ≤ b) (hz : 0 < z)
    (readout : z / (c+d+z) ≤ z / (a+b+z)) :
    c = a ∧ d = b := by
  have x := (div_le_div_iff₀ (by linarith : 0 < c+d+z)
    (by linarith : 0 < a+b+z)).mp readout
  have y := le_of_mul_le_mul_left x hz
  constructor <;> linarith

/-- Equality of the total mass on one subtree forces isometry on
every visited column. Each vertex has exactly one predecessor. -/
theorem paid_subtree {I : Type*} [Fintype I] (mass normSq : I → ℝ)
    (pos : ∀ i, 0 < mass i) (contract : ∀ i, normSq i ≤ 1)
    (held : ∑ i, mass i * normSq i = ∑ i, mass i) :
    ∀ i, normSq i = 1 := by
  have zero : ∑ i, mass i * (1 - normSq i) = 0 := by
    simp only [mul_sub, mul_one, Finset.sum_sub_distrib, held, sub_self]
  intro i
  have bound : mass i * (1 - normSq i) ≤ 0 :=
    (Finset.single_le_sum (f := fun j ↦ mass j * (1 - normSq j))
      (fun j _ ↦ mul_nonneg (pos j).le (sub_nonneg.mpr (contract j)))
      (Finset.mem_univ i)).trans zero.le
  exact le_antisymm (contract i) (sub_nonpos.mp (nonpos_of_mul_nonpos_right bound (pos i)))

/-- Coefficients of ALL delayed returns agree, even on coherent inputs in P.
The intertwiner can change the metric on Q. It need not be a unitary. -/
theorem identical_returns {R : Type*} [Monoid R] (P Q S T D : R)
    (flow : S * D = D * T) (active : D * P = P) (read : P * D = P)
    (waits : Q * D = D * Q) (n : ℕ) :
    P * S * (Q * S)^n * P = P * T * (Q * T)^n * P := by
  have move : (Q * S)^n * D = D * (Q * T)^n := by
    induction n with
    | zero => simp
    | succ n ih =>
      calc
        (Q * S)^(n+1) * D = Q * S * ((Q * S)^n * D) := by rw [pow_succ', mul_assoc]
        _ = Q * S * (D * (Q * T)^n) := by rw [ih]
        _ = D * (Q * T)^(n+1) := by
          rw [← mul_assoc, mul_assoc Q S D, flow, ← mul_assoc Q D T,
            waits, mul_assoc D Q T, mul_assoc D, ← pow_succ']
  calc
    _ = P * S * (Q * S)^n * (D * P) := by rw [active]
    _ = P * S * ((Q * S)^n * D) * P := by simp only [mul_assoc]
    _ = P * S * (D * (Q * T)^n) * P := by rw [move]
    _ = _ := by rw [← mul_assoc, mul_assoc P S D, flow, ← mul_assoc P D T, read]

/-- A parent label and its immediate answer are checked at the same time.
The two equations after transfer include both success and delay. -/
theorem active_delay_price (p m A x g hit miss r : ℝ)
    (hp : 0 < p) (hx : 0 < x) (before : p*x = m*A)
    (parent : p*(x*(hit+miss)) = m*(A*g))
    (received : p*(x*hit) = m*(A*g)*r) :
    miss = g*(1-r) := by
  apply mul_left_cancel₀ (mul_pos hp hx).ne'
  linear_combination parent - received - g*(1-r)*before

/-- The collision term must also balance, since equal lists are active. -/
theorem hidden_masses (p h : ℝ) (gold : p+p^2=1) :
    (p^5+p^8) - h*(p^10+p^16) =
    p^2 * ((2*p^5+2*p^6) - h*(2*p^10+2*p^12)) := by
  linear_combination (-p^6-p^5-h*(p^14-p^13-p^11-p^10))*gold

/-- Weighted separation of the two connection sectors. The variables
a,b,c are the pairings on each connection and their cross pairing. -/
theorem split_weighted_connection (a b c r s : ℝ) (norm : r+s=2) :
    (r*a+s*b)/2 = (r^2*a+2*r*s*c+s^2*b)/4 + r*s*(a-2*c+b)/4 := by
  linear_combination -(r*a+s*b)/4*norm

/-- A solution of the equal-weight problem with two nonzero time slopes
is rejected at the same retained field values unless the weights agree. -/
theorem retained_line_iff (r s : ℝ) (norm : r+s=2) :
    (1/3 : ℝ) = 3/2*(r*(32/225)+s*(18/225)) ↔ r=s := by
  constructor <;> intro h <;> linarith

/-- One fixed sequence of results of a possibly adaptive instrument.
Each intervention, as well as each command, has a paid realization
at either end of the comparison. No commutation with B is assumed.
All factors can be blocks on a direct sum, also with an observer. -/
theorem priced_instruments {R : Type*} [Monoid R]
    (B M U K K₂ raw seen : ℕ → R)
    (start : B 0 * raw 0 = seen 0)
    (paid : ∀ t, B (t+1) * M t = U t * B t)
    (same : ∀ t, B t * K t = K₂ t * B t)
    (step : ∀ t, raw (t+1) = M t * (K t * raw t))
    (read : ∀ t, seen (t+1) = U t * (K₂ t * seen t))
    (n : ℕ) : B n * raw n = seen n := by
  induction n with
  | zero => exact start
  | succ t ih =>
    rw [step, read, ← mul_assoc, paid, mul_assoc, ← mul_assoc (B t),
      same, mul_assoc, ih]

#print axioms priced_instruments

/-- One fixed sequence of results of a possibly adaptive instrument.
M is paid; U transports the same origins in unit operational norm.
B is the square root of the remaining Gram matrix on the current cut.
All factors can be blocks on a direct sum, also with an observer. -/
theorem chronological_instrument {R : Type*} [Monoid R]
    (B M U K raw seen : ℕ → R)
    (start : B 0 * raw 0 = seen 0)
    (paid : ∀ t, B (t+1) * M t = U t * B t)
    (same : ∀ t, B t * K t = K t * B t)
    (step : ∀ t, raw (t+1) = M t * (K t * raw t))
    (read : ∀ t, seen (t+1) = U t * (K t * seen t))
    (n : ℕ) : B n * raw n = seen n :=
  priced_instruments B M U K K raw seen start paid same step read n

/-- A return through the very same two ports that is physically
adjoint in BOTH realizations pins their relative endpoint charges.
The second equation follows from the reverse transition after
complex conjugation. No such statement holds for a mere undoing on
names, or if the return uses two different physical ports. -/
theorem paid_adjoint_anchor {x y : ℝ} (hx : 0 < x) (hy : 0 < y)
    {a b : ℂ} (nz : a ≠ 0)
    (outward : (x : ℂ) * b = (y : ℂ) * a)
    (back : (y : ℂ) * b = (x : ℂ) * a) : x = y := by
  have eq : (x : ℂ)^2 * a = (y : ℂ)^2 * a := by
    rw [sq, sq, mul_assoc, mul_assoc, ← back, ← outward]
    ring
  have sqeq := mul_right_cancel₀ nz eq
  have real : x^2 = y^2 := by exact_mod_cast sqeq
  nlinarith

#print axioms paid_adjoint_anchor

/-- A true report of equality on ONE occupied binary register must
place the two equal inputs in the same output sector. The two other
inputs are already used by inequality. The paid suffix on a single
register has weights 1 and t. After a common-scale unitary operation,
old-origin calibration preserves the mean on the equal pair. Its
only possible values are 1+t and t+t^2. -/
theorem stored_pair_forces_scale {t : ℝ} (ht : 0 < t)
    (one_slot : 1 + t^2 = 1 + t ∨ 1 + t^2 = t + t^2) :
    t = 1 := by
  rcases one_slot with h | h
  · apply mul_left_cancel₀ ht.ne'
    nlinarith
  · linarith

#print axioms chronological_instrument
#print axioms stored_pair_forces_scale


/-- Count the same delay before and after the waiting arm continues.
s is the prompt mass, h the first waiting mass and q*Z its late mass.
One-sided tests at the two entrances suffice for exposure_excess. -/
theorem two_delay_readings {s h q Z u r : ℝ} (hs : 0 < s)
    (hh : 0 < h) (hq : 0 < q) (hZ : 0 < Z)
    (now : u*(s+h) = h) (later : r*(s+q*Z) = q*Z)
    (first : u ≤ q) (last : q ≤ r) :
    s+h ≤ Z := by
  have h₁ := mul_le_mul_of_nonneg_right first (show 0 ≤ s+h by positivity)
  have h₂ := mul_le_mul_of_nonneg_right last (show 0 ≤ s+q*Z by positivity)
  have both : s + q*Z ≤ Z := le_of_mul_le_mul_left (h₂.trans_eq later) hq
  have lt : 0 < 1-q := by
    apply pos_of_mul_pos_left (b := Z) _ hZ.le
    nlinarith
  apply le_of_mul_le_mul_left _ lt
  linarith

#print axioms two_delay_readings


/-- Normalize the two observations of A by its common nominal mass.
Before the cut the other relative weights are v, after it 1/v.
Only the sum of the two inverse A frequencies is needed. -/
theorem two_sided_cut {X : Type*} [Fintype X] (μ v : X → ℝ)
    (pos : ∀ x, 0 < μ x) (total : ∑ x, μ x = 1)
    (good : ∀ x, 0 < v x)
    (read : (∑ x, μ x * v x) + (∑ x, μ x / v x) ≤ 2) :
    ∀ x, v x = 1 := by
  let loss := fun x => μ x * (v x - 1)^2 / v x
  have nn : ∀ x, 0 ≤ loss x := fun x =>
    div_nonneg (mul_nonneg (pos x).le (sq_nonneg _)) (good x).le
  have small : ∑ x, loss x ≤ 0 := by
    have identity : ∀ x, loss x = μ x * v x + μ x / v x - 2 * μ x := by
      intro x
      dsimp [loss]
      field_simp [(good x).ne']
      ring
    simp_rw [identity]
    rw [Finset.sum_sub_distrib, Finset.sum_add_distrib, ← Finset.mul_sum, total]
    linarith
  intro x
  by_contra bad
  have more : 0 < loss x :=
    div_pos (mul_pos (pos x) (sq_pos_of_ne_zero (sub_ne_zero.mpr bad))) (good x)
  exact more.not_ge ((Finset.single_le_sum (f := loss)
    (fun i _ => nn i) (Finset.mem_univ x)).trans small)

#print axioms two_sided_cut


#print axioms identical_returns
#print axioms active_delay_price
#print axioms hidden_masses
#print axioms split_weighted_connection
#print axioms retained_line_iff

#print axioms two_calls
#print axioms paid_subtree
#print axioms paid_matter_square
#print axioms single_tail
#print axioms birth_alignment
#print axioms open_cut_deficit
#print axioms extend_deficit
#print axioms split_entry

#print axioms serial_on_ray
#print axioms paired_odds
#print axioms receipt_through
#print axioms double_check
/-- The scale at one handoff is measurable from each complete physical
replay of the charge calculation. Two preparations can share just one
such input, with the nominal source ratio included. No equality of raw
charges on unrelated inputs is stipulated. -/
def Shared {S X H : Type*} (trace : S → X → H) (s t : S) : Prop :=
  ∃ i j, trace s i = trace t j

theorem paid_component {S X H : Type*} (trace : S → X → H)
    (μ : S → X → ℝ) (cost : H → ℝ) (scale : S → ℝ)
    (hp : ∀ s i, 0 < μ s i) (hz : ∀ s, 0 < scale s)
    (issue : ∀ s i, μ s i * cost (trace s i) / scale s = μ s i)
    {s t : S} (join : Relation.ReflTransGen (Shared trace) s t) :
    scale s = scale t := by
  have local_eq (v : S) (i : X) : cost (trace v i) = scale v :=
    mul_left_cancel₀ (hp v i).ne' ((div_eq_iff (hz v).ne').mp (issue v i))
  induction join with
  | refl => rfl
  | @tail a b _ h ih =>
    obtain ⟨i,j,hij⟩ := h
    exact ih.trans ((local_eq a i).symm.trans (hij ▸ local_eq b j))

/-- Exact converse for a table on the realized inputs. No claim that an
arbitrary table is physically required or allowed by M1. -/
theorem component_table {S X H : Type*} (trace : S → X → H)
    (scale : S → ℝ)
    (same : ∀ s t, Relation.ReflTransGen (Shared trace) s t → scale s = scale t) :
    ∃ cost : H → ℝ, ∀ s i, cost (trace s i) = scale s := by
  classical
  let hit (h : H) := ∃ s, ∃ i, trace s i = h
  refine ⟨fun h => if a : hit h then scale a.choose else 1, ?_⟩
  intro s i
  have a : hit (trace s i) := ⟨s, i, rfl⟩
  dsimp only
  rw [dif_pos a]
  obtain ⟨j, hj⟩ := a.choose_spec
  exact same _ _ (.single ⟨j,i,hj⟩)

/-- The previous clock has N = E^l addresses per list. Even the
unweighted maximum change of all internal fixed-point counts per
copy only needs l * E. -/
theorem tour_bound (E : ℕ) (he : 2 ≤ E) (l : ℕ) : l * E ≤ E^l := by
  induction l with
  | zero => simp
  | succ l ih =>
    cases l with
    | zero => simp
    | succ l =>
      have h : E ≤ E^(l+1) := by
        simpa only [pow_one] using Nat.pow_le_pow_right (show 0 < E by omega)
          (show 1 ≤ l+1 by omega)
      rw [Nat.succ_mul (l+1),pow_succ]
      exact (add_le_add ih h).trans (by rw [← mul_two]; gcongr)

/-- One working output can suffice, even if all the other responses
are arbitrarily weak. -/
theorem one_paid_slot {I : Type*} [Fintype I] (gain : I → ℝ)
    (q z : ℝ) (s : I) (hp : 0 < q) (hz : 0 ≤ z)
    (w : ℝ) (paid : 1 ≤ q*w)
    (nonneg : ∀ i, 0 ≤ gain i) (archive : z*w ≤ gain s) :
    z ≤ q * ∑ i, gain i := by
  calc
    z ≤ z*(q*w) := by simpa only [mul_one] using mul_le_mul_of_nonneg_left paid hz
    _ = q*(z*w) := by ring
    _ ≤ q * ∑ i, gain i := mul_le_mul_of_nonneg_left (archive.trans
      (Finset.single_le_sum (f := gain) (fun i _ ↦ nonneg i) (Finset.mem_univ s))) hp.le

#print axioms paid_component
#print axioms component_table
#print axioms tour_bound
#print axioms one_paid_slot
/-- One input subspace for each setting. U contains every part of an
intervention which can change the receiver itself. All controls carried
by the input belong to E. Only equality off the intervention is needed. -/
theorem paid_capacity {E U : Type*}
    [NormedAddCommGroup E] [NormedSpace ℂ E] [FiniteDimensional ℂ E]
    [AddCommGroup U] [Module ℂ U] [FiniteDimensional ℂ U]
    (V W : Submodule ℂ E) (wire : E →ₗ[ℂ] U)
    (first second : E → ℝ) (a b : ℝ)
    (old : ∀ x ∈ V, first x = a * ‖x‖^2)
    (new : ∀ x ∈ W, second x = b * ‖x‖^2)
    (common : ∀ x, wire x = 0 → first x = second x)
    (thin : Module.finrank ℂ E + Module.finrank ℂ U <
        Module.finrank ℂ V + Module.finrank ℂ W) :
    a = b := by
  by_contra h
  have separate : Disjoint (V ⊓ W) (LinearMap.ker wire) := by
    rw [disjoint_iff, Submodule.eq_bot_iff]
    intro x hx
    by_contra hne
    have eq := common x (LinearMap.mem_ker.mp hx.2)
    rw [old x hx.1.1, new x hx.1.2] at eq
    exact h (mul_right_cancel₀ (pow_ne_zero 2 (norm_ne_zero_iff.mpr hne)) eq)
  have hvw := V.finrank_sup_add_finrank_inf_eq W
  have hu := (V ⊔ W).finrank_le
  have hk := Submodule.finrank_add_finrank_le_of_disjoint separate
  have hw := wire.finrank_range_add_finrank_ker
  have hr := (LinearMap.range wire).finrank_le
  omega

/-- A paid square handoff may be assembled from different orders of
the *same* charged factors. No factor is assumed to be unitary. -/
theorem paid_volume {ι : Type*} [Fintype ι] [Nonempty ι] [DecidableEq ι]
    (L R : List (Matrix ι ι ℂ)) (a b : ℝ) (ha : 0 ≤ a) (hb : 0 ≤ b)
    (same : L.Perm R)
    (first : L.prod.conjTranspose * L.prod = (a : ℂ) • (1 : Matrix ι ι ℂ))
    (second : R.prod.conjTranspose * R.prod = (b : ℂ) • (1 : Matrix ι ι ℂ)) :
    a = b := by
  have det : L.prod.det = R.prod.det := by
    change Matrix.detMonoidHom L.prod = Matrix.detMonoidHom R.prod
    rw [map_list_prod, map_list_prod]
    exact (same.map _).prod_eq
  have x := congrArg Matrix.det first
  have y := congrArg Matrix.det second
  rw [Matrix.det_mul,Matrix.det_conjTranspose,Matrix.det_smul,Matrix.det_one,mul_one,det] at x
  rw [Matrix.det_mul,Matrix.det_conjTranspose,Matrix.det_smul,Matrix.det_one,mul_one] at y
  apply (pow_left_inj₀ ha hb (Fintype.card_ne_zero (α := ι))).mp
  apply Complex.ofReal_injective
  rw [Complex.ofReal_pow, Complex.ofReal_pow]
  exact x.symm.trans y

/-- A column of the last handoff, reached from BA, overlaps the first
detail. Saturation of that entire group forces the first hidden weight,
without reading a single late leaf separately. The inequality on real
combinations is the compression of full contractivity to two inputs. -/
theorem occupied_detail {ι : Type*} [Fintype ι] [Nonempty ι]
    (w k normSq : ι → ℝ) (d s p x y : ℝ) (hd : 0 ≤ d)
    (charged : ∀ j, 0 < w j) (overlap : ∀ j, k j ≠ 0)
    (gram : ∀ j, ∀ t : ℝ, t^2*d + 2*t*(k j*(s*y-p*x)) + normSq j ≤ t^2+1)
    (paid : ∑ j, w j * (1 - normSq j) ≤ 0) : s*y = p*x := by
  by_contra h
  have pos : 0 < ∑ j, w j * (1 - normSq j) := by
    apply Finset.sum_pos
    · intro j _
      apply mul_pos (charged j)
      let u := k j * (s*y-p*x)
      have nz : u ≠ 0 := mul_ne_zero (overlap j) (sub_ne_zero.mpr h)
      have g := gram j u
      change u^2*d + 2*u*u + normSq j ≤ u^2+1 at g
      nlinarith [sq_pos_of_ne_zero nz, mul_nonneg (sq_nonneg u) hd]
    · exact Finset.univ_nonempty
  exact (not_lt_of_ge paid) pos

/-- Only two ordinary terminal proportions and one stopped binary question.
The third implication is supplied by occupied_detail, not by a measurement
on the waiting child. The three observations need only one-sided bounds. -/
theorem wait_paid {α β δ a b c x y z : ℝ}
    (hb : 0 < β) (hc : 0 < δ) (total : α+β+δ = 1)
    (hx : 0 < x) (hy : 0 < y) (hz : 0 < z)
    (ax : x ≤ a) (by' : y ≤ b) (cz : z ≤ c)
    (detail : b = y → β*c = δ*b)
    (ordinaryA : α*(x+y+z) ≤ x) (ordinaryBB : δ*(x+y+z) ≤ z)
    (stopped : z/(x+y+z) ≤ z/(a+b+z)) :
    a = x ∧ b = y ∧ c = z ∧ x = α*(x+y+z) ∧
    y = β*(x+y+z) ∧ z = δ*(x+y+z) := by
  have ha' := hx.trans_le ax
  have hb' := hy.trans_le by'
  have h := (div_le_div_iff₀ (by positivity) (by positivity)).mp stopped
  have sum := le_of_mul_le_mul_left h hz
  have aeq : a = x := by linarith
  have beq : b = y := by linarith
  have rel : β*c = δ*y := by rw [detail beq, beq]
  have lower : β*(x+y+z) ≤ y := by
    apply le_of_mul_le_mul_left _ hc
    calc
      δ*(β*(x+y+z)) = β*(δ*(x+y+z)) := by ring
      _ ≤ β*c := mul_le_mul_of_nonneg_left (ordinaryBB.trans cz) hb.le
      _ = δ*y := rel
  have all := congrArg (fun t : ℝ => t*(x+y+z)) total
  dsimp at all
  have eqy : y = β*(x+y+z) := by linarith
  have eqz : z = δ*(x+y+z) := by linarith
  have eqc : c = z := by
    apply mul_left_cancel₀ hb.ne'
    rw [rel,eqy]
    conv_rhs => rw [eqz]
    ring
  exact ⟨aeq, beq, eqc, by linarith, eqy, eqz⟩

/-- Telescoping over a finite set of all occupied parents (including
the last exchange) detects even one loss at a rejected address. -/
theorem occupied_columns {ι : Type*} [Fintype ι] (w normSq : ι → ℝ)
    (pos : ∀ i, 0 < w i) (contract : ∀ i, normSq i ≤ 1)
    (loss : ∑ i, w i * (1 - normSq i) ≤ 0) :
    ∀ i, normSq i = 1 := by
  intro i
  have bound : w i * (1-normSq i) ≤ ∑ j, w j * (1-normSq j) :=
    Finset.single_le_sum (f := fun j => w j * (1-normSq j))
      (fun j _ => mul_nonneg (pos j).le (sub_nonneg.mpr (contract j))) (Finset.mem_univ i)
  exact le_antisymm (contract i) (by nlinarith [bound.trans loss, pos i])

/-- The early comparison is binary *within B*. Unknown, unequal
single and repeated responses at the end are grouped before taking the
two ratios. Each response is expressed in units of the one early BA. -/
theorem fixed_reception {ι : Type*} [Fintype ι] (w u : ι → ℝ)
    (pos : ∀ i, 0 < w i) {b : ℝ}
    (upper : ∑ i, w i ≤ b)
    (lower : b ≤ 2*(∑ i, w i*u i) - ∑ i, w i*(u i)^2) :
    (∑ i, w i) = b ∧ ∀ i, u i = 1 := by
  have eq : ∑ i, w i*(u i-1)^2 =
      (∑ i, w i) - (2*(∑ i, w i*u i) - ∑ i, w i*(u i)^2) := by
    rw [Finset.mul_sum, ← Finset.sum_sub_distrib, ← Finset.sum_sub_distrib]
    exact Finset.sum_congr rfl fun i _ => by ring
  have pos' : ∀ i, 0 ≤ w i*(u i-1)^2 :=
    fun i => mul_nonneg (pos i).le (sq_nonneg _)
  have h := Finset.sum_nonneg (s := Finset.univ) fun i _ => pos' i
  refine ⟨by linarith, ?_⟩
  intro i
  have hi : w i*(u i-1)^2 ≤ ∑ j, w j*(u j-1)^2 :=
    Finset.single_le_sum (f := fun j => w j*(u j-1)^2)
      (fun j _ => pos' j) (Finset.mem_univ i)
  have e : w i*(u i-1)^2 = 0 := by linarith [pos' i]
  exact sub_eq_zero.mp (sq_eq_zero_iff.mp ((mul_eq_zero.mp e).resolve_left (pos i).ne'))

/-- Use first the late BA inequality, then the one shared detail to
bound the entire hidden BB subtree. Neither branch A nor its fee occurs. -/
theorem wait_on_B {I J : Type*} [Fintype I] [Fintype J]
    (a u : I → ℝ) (c v : J → ℝ) (p : ℝ)
    (ha : ∀ i, 0 < a i) (hc : ∀ j, 0 < c j)
    (active : ∑ i, a i ≤ 1)
    (firstDetail : (∑ i, a i) = 1 → ∑ j, c j ≤ p)
    (BA : 1 ≤ 2*(∑ i, a i*u i) - ∑ i, a i*(u i)^2)
    (BB : p ≤ 2*(∑ j, c j*v j) - ∑ j, c j*(v j)^2) :
    (∑ i, a i) = 1 ∧ (∑ j, c j) = p ∧
    (∀ i, u i = 1) ∧ (∀ j, v j = 1) := by
  obtain ⟨h,hu⟩ := fixed_reception a u ha active BA
  obtain ⟨k,hv⟩ := fixed_reception c v hc (firstDetail h) BB
  exact ⟨h,k,hu,hv⟩

#print axioms fixed_reception
#print axioms wait_on_B
#print axioms occupied_detail
#print axioms wait_paid
#print axioms occupied_columns
#print axioms paid_capacity
#print axioms paid_volume
#print axioms private_sign
#print axioms overlap_chain
#print axioms old_cell
#print axioms paid_saddle
#print axioms retained_association
#print axioms recover_actual
#print axioms full_association_bound
#print axioms finite_overlap
#print axioms equality_budget
#print axioms occupied_return
#print axioms single_challenge
#print axioms old_precision_iff
#print axioms archive_gram
#print axioms test_overlap
#print axioms return_kernel
#print axioms cut_balance
#print axioms mixed_frames
#print axioms mixed_coordinates
#print axioms pair_readout
#print axioms old_slope
#print axioms transverse_prediction
#print axioms retained_representative
#print axioms replay_from_controls
#print axioms opposite_tilts
#print axioms unresolved_bound
#print axioms recovered_control
#print axioms four_comparisons
#print axioms prefix_obstruction
#print axioms linear_symbol
#print axioms quadratic_symbol

open D0.Foundation.EmpiricalTheoryFactorization

/-- All completed outputs of finite branches. Operators are listed in
product order. A test may include a whole adaptive continuation and a
resolved outcome. The Boolean selects the candidate implementation,
not a catalogue value. -/
def paidWords {R C T : Type} [Monoid R] (P : R)
    (word : Bool → C → T → List R) : EmpiricalTheory where
  State := Bool
  Catalogue := C
  Test := T
  Outcome := R
  observe u c t := P * (word u c t).prod * P

/-- Every priced test uses the same two endpoints as the commands.
An overlap at accessible ports pins D there. All allowed lengths of
tests and future branches can occur in T, including the empty list. -/
theorem priced_class {R C T : Type} [Monoid R] (P : R)
    (word : Bool → C → T → List R)
    (cover : ∀ c t, ∃ D, P * D = P ∧ D * P = P ∧
      List.Forall₂ (fun x y => D * x = y * D) (word false c t) (word true c t)) :
    empiricalClass (paidWords P word) false = empiricalClass (paidWords P word) true := by
  apply evaluate_injective
  funext c t
  change P * (word false c t).prod * P = P * (word true c t).prod * P
  obtain ⟨D, left, right, hw⟩ := cover c t
  have move {u v : List R} (h : List.Forall₂ (fun x y => D*x=y*D) u v) :
      D * u.prod = v.prod * D := by
    induction h with
    | nil => simp
    | cons a _ ih => rw [List.prod_cons, List.prod_cons, ← mul_assoc, a,
        mul_assoc, ih, ← mul_assoc]
  calc
    _ = P * (D * (word false c t).prod) * P := by rw [← mul_assoc P D, left]
    _ = _ := by rw [move hw, mul_assoc P _ P, mul_assoc _ D P, right, mul_assoc]

/-- Both field readings and the gain can be given to the estimator.
The estimator must still make an error at least 7δ/75 on one of the
two residuals on this retained line. No finite test budget is assumed. -/
theorem same_gain_obstruction {R C T : Type} [Monoid R] (P : R)
    (word : Bool → C → T → List R)
    (cover : ∀ c t, ∃ D, P * D = P ∧ D * P = P ∧
      List.Forall₂ (fun x y => D * x = y * D) (word false c t) (word true c t))
    (J K : ℝ) (low : 0 < K) (high : K < J)
    (estimate : EmpiricalState (paidWords P word) → ℝ → ℝ) :
    let h := (J + K) / 2
    let r := fun x y : ℝ => 1/3 - 3/2 * (x/h*(32/225) + y/h*(18/225))
    let e := fun b => estimate (empiricalClass (paidWords P word) b) h
    let gap := 7/75 * ((J-K)/(J+K))
    0 < gap ∧ r h h = 0 ∧ r J K = -gap ∧ r K J = gap ∧
      (gap ≤ |e false - r J K| ∨ gap ≤ |e true - r K J|) := by
  have pos : 0 < J+K := by linarith
  have ne := pos.ne'
  have gap : 0 < (7:ℝ)/75*((J-K)/(J+K)) :=
    mul_pos (by norm_num) (div_pos (by linarith) pos)
  dsimp only
  have h0 : 1/3-3/2*((J+K)/2/((J+K)/2)*(32/225)+(J+K)/2/((J+K)/2)*(18/225))=0 := by
    field_simp
    ring
  have hm : 1/3-3/2*(J/((J+K)/2)*(32/225)+K/((J+K)/2)*(18/225))=
      -(7/75*((J-K)/(J+K))) := by field_simp; ring
  have hp : 1/3-3/2*(K/((J+K)/2)*(32/225)+J/((J+K)/2)*(18/225))=
      7/75*((J-K)/(J+K)) := by field_simp; ring
  refine ⟨gap,h0,hm,hp,?_⟩
  rw [hm, hp, priced_class P word cover]
  rcases le_total 0 (estimate (empiricalClass (paidWords P word) true) ((J+K)/2)) with a|a
  · left
    exact le_trans (by linarith) (le_abs_self _)
  · right
    exact le_trans (by linarith) (neg_le_abs _)

#print axioms priced_class
#print axioms same_gain_obstruction
end D0.ConstraintPropagation
