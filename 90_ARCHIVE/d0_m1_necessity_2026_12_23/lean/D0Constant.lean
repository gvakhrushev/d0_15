import D0PhysicalLimit
import Mathlib.Analysis.Calculus.MeanValue
import Mathlib.Analysis.SpecialFunctions.ExpDeriv

/-!
One actual first-return measurement discharges the undetermined constant
left by the reduced continuum equations of the closure study, §7.
The trace identity, contracted Bianchi identity and convergence of
the signed price are explicit inputs. No volume constraint is imposed.
-/
namespace D0.Physical
open D0.GRFinish D0.Resolution Filter Topology

noncomputable section

variable {F : Family} {t : F.Tape} {q : ℕ → ℕ} {V : ℝ}

/-- This sign on this copy is already among the 74 independent coordinates. -/
def scaleIndex (F : Family) (t : F.Tape) (k : ℕ) : Index F t k :=
  (0,64,true)

def scaleBill (a : ∀ k, Panel F t k (q k) V) (k : ℕ) :=
  (a k).dK (scaleIndex F t k) / (a k).U

theorem old_scale_zero (a : ∀ k, Panel F t k (q k) V)
    (pos : 0 < V) (growth : cofinal (Set.range q))
    (read : ∀ᶠ k in atTop, (ask F t k (scaleIndex F t k)).possible)
    {d : ℝ} (law : Tendsto (scaleBill a) atTop (𝓝 d)) : d = 0 := by
  have pass : ∀ᶠ k in atTop, width (q k) * |scaleBill a k| ≤ V := by
    filter_upwards [read] with k h
    rw [scaleBill,magnitude]
    exact (score_iff V pos _ _ ((a k).places _)).mp h
  have err : Tendsto (fun k => |d| - |scaleBill a k|) atTop (𝓝 0) := by
    simpa using (tendsto_const_nhds (x := |d|)).sub law.abs
  exact abs_eq_zero.mp (single_sound growth (abs_nonneg d) err
    (Eventually.of_forall fun k => by linarith) pass)

/-- The expansion has a free constant on one connected component.
These are the three reduced tests and the integrated Bianchi identity.
Scale is exp(2 Σ), with no preferred unit. -/
structure Component (X : Type) where
  g : X → Fin 4 → Fin 4 → ℝ
  E : X → Fin 4 → Fin 4 → ℝ
  lam : X → ℝ
  b₀ : X → ℝ
  b₁₅ : X → ℝ
  scale : X → ℝ
  c : ℝ
  nz : ∀ x, 0 < scale x
  mixed : ∀ x i j, E x i j = lam x * g x i j
  localScale : ∀ x, 4*lam x + 3*(b₀ x + b₁₅ x) = 0
  relative : ∀ x, b₀ x - b₁₅ x = 0
  connected : ∀ x, lam x = c * scale x

variable {X : Type}

theorem scale_row (r : Component X) (x : X) :
    3*r.b₀ x = -2*r.c*r.scale x := by
  linarith [r.localScale x,r.relative x,r.connected x]

/-- C is observable irrespective of success or failure of the old return. -/
theorem estimate_constant (r : Component X) (x : X) (a : ∀ k, Panel F t k (q k) V)
    {D L : ℝ} (volume : 0 < D) (ruler : 0 < L)
    (law : Tendsto (scaleBill a) atTop (𝓝 (3*D*r.b₀ x/L))) :
    Tendsto (fun k => (-L/(2*D*r.scale x)) * scaleBill a k) atTop (𝓝 r.c) := by
  have eq : (-L/(2*D*r.scale x)) * (3*D*r.b₀ x/L) = r.c := by
    have h := r.nz x
    field_simp
    linarith [scale_row r x]
  simpa only [eq] using law.const_mul (-L/(2*D*r.scale x))

/-- No pointwise restriction on the other signs is needed for this last
step. Those signs remain in the hypotheses used to reach this component. -/
theorem one_old_scalar (r : Component X) (x : X) (a : ∀ k, Panel F t k (q k) V)
    {D L : ℝ} (volume : 0 < D) (ruler : 0 < L)
    (pos : 0 < V) (growth : cofinal (Set.range q))
    (read : ∀ᶠ k in atTop, (ask F t k (scaleIndex F t k)).possible)
    (law : Tendsto (scaleBill a) atTop (𝓝 (3*D*r.b₀ x/L))) :
    r.c = 0 ∧ ∀ y, r.b₀ y = 0 ∧ r.b₁₅ y = 0 ∧ ∀ i j, r.E y i j = 0 := by
  have zero := old_scale_zero a pos growth read law
  have seen := estimate_constant r x a volume ruler law
  have eq : r.c = 0 := by
    have also := (zero ▸ law : Tendsto (scaleBill a) atTop (𝓝 0)).const_mul
      (-L/(2*D*r.scale x))
    exact tendsto_nhds_unique seen (by simpa using also)
  refine ⟨eq,fun y => ?_⟩
  have h : r.lam y = 0 := by rw [r.connected,eq,zero_mul]
  exact ⟨by linarith [r.localScale y,r.relative y],by linarith [r.localScale y,r.relative y],
    fun i j => by rw [r.mixed,h,zero_mul]⟩

theorem repeated_refusal (r : Component X) (x : X) (a : ∀ k, Panel F t k (q k) V)
    {D L : ℝ} (volume : 0 < D) (ruler : 0 < L)
    (pos : 0 < V) (growth : cofinal (Set.range q)) (nonzero : r.c ≠ 0)
    (law : Tendsto (scaleBill a) atTop (𝓝 (3*D*r.b₀ x/L))) :
    ∀ K : ℕ, ∃ k ≥ K, ¬ (ask F t k (scaleIndex F t k)).possible := by
  intro K
  by_contra! all
  exact nonzero (one_old_scalar r x a volume ruler pos growth (eventually_atTop.mpr ⟨K,all⟩) law).1


variable {U : Type} [NormedAddCommGroup U] [NormedSpace ℝ U] {Ω : Set U}

/-- These inputs are local. The contracted Bianchi identity below is the
one after the traceless equation and the 32 internal rows have been checked.
No constant, absolute energy equation or vanishing individual scalar
source occurs in the data. -/
structure Patch (Ω : Set U) where
  domain : IsOpen Ω
  connected : IsPreconnected Ω
  g : U → Fin 4 → Fin 4 → ℝ
  E : U → Fin 4 → Fin 4 → ℝ
  lam : U → ℝ
  a : U → ℝ
  b : U → ℝ
  u : U → ℝ
  v : U → ℝ
  mixed : ∀ x ∈ Ω, ∀ i j, E x i j = lam x * g x i j
  scale : ∀ x ∈ Ω, 4*lam x + 3*(u x + v x) = 0
  current : ∀ x ∈ Ω, u x - v x = 0
  bianchi : ∀ x ∈ Ω, ∃ f g : U →L[ℝ] ℝ, HasFDerivAt a f x ∧ HasFDerivAt b g x ∧
    HasFDerivAt lam ((-3*u x) • f + (-3*v x) • g) x

def value (s : Patch Ω) (x : U) :=
  s.lam x * Real.exp ((-2:ℝ) * (s.a x + s.b x))

theorem no_gradient (s : Patch Ω) (x : U) (hx : x ∈ Ω) :
    HasFDerivAt (value s) (0 : U →L[ℝ] ℝ) x := by
  obtain ⟨f,g,hf,hg,hl⟩ := s.bianchi x hx
  have u : -3*s.u x = 2*s.lam x := by linarith [s.scale x hx,s.current x hx]
  have v : -3*s.v x = 2*s.lam x := by linarith [s.scale x hx,s.current x hx]
  rw [u,v] at hl
  have d := hl.mul (((hf.add hg).const_mul (-2:ℝ)).exp)
  convert d using 1
  ext y
  simp only [ContinuousLinearMap.zero_apply,ContinuousLinearMap.add_apply,
    ContinuousLinearMap.smul_apply,smul_eq_mul,Pi.add_apply]
  ring

theorem constant_on_patch (s : Patch Ω) (x y : Ω) :
    value s x = value s y := by
  have h : DifferentiableOn ℝ (value s) Ω :=
    fun z hz => (no_gradient s z hz).differentiableAt.differentiableWithinAt
  exact s.domain.is_const_of_fderiv_eq_zero s.connected h
    (fun z hz => (no_gradient s z hz).fderiv) x.property y.property

def from_patch (s : Patch Ω) (x : Ω) : Component Ω where
  g y := s.g y
  E y := s.E y
  lam y := s.lam y
  b₀ y := s.u y
  b₁₅ y := s.v y
  scale y := Real.exp (2*(s.a y+s.b y))
  c := value s x
  nz _ := Real.exp_pos _
  mixed y := s.mixed y y.property
  localScale y := s.scale y y.property
  relative y := s.current y y.property
  connected y := by
    rw [constant_on_patch s x y,value,mul_assoc,← Real.exp_add]
    rw [show -2*(s.a y+s.b y) + 2*(s.a y+s.b y) = 0 by ring,Real.exp_zero,mul_one]

theorem from_one_address (s : Patch Ω) (x : Ω) (p : Sequence F q V)
    (mesh : Mesh q V) (m : Menus F) (ok : supplied m t)
    {D L : ℝ} (volume : 0 < D) (ruler : 0 < L)
    (law : Tendsto (scaleBill (p.panels t)) atTop (𝓝 (3*D*s.u x/L))) :
    value s x = 0 ∧ ∀ y ∈ Ω, s.u y = 0 ∧ s.v y = 0 ∧ ∀ i j, s.E y i j = 0 := by
  have growth : cofinal (Set.range q) := by
    intro B
    obtain ⟨k,hk⟩ := (mesh.go.eventually (eventually_gt_atTop B)).exists
    exact ⟨q k,⟨k,rfl⟩,hk⟩
  have passes : ∀ᶠ k in atTop, (ask F t k (scaleIndex F t k)).possible :=
    Eventually.of_forall (fun k => enough m t ok k 0 64 true)
  have z := one_old_scalar (from_patch s x) x (p.panels t) volume ruler mesh.positive
    growth passes law
  exact ⟨z.1,fun y hy => z.2 ⟨y,hy⟩⟩

end
end D0.Physical
