import PathStop

/-!
The observed trials admit an exact converse. Arbitrary fixed known
reader pairs work at every aligned depth and every feasible period.
The same meter suffices at all cutoffs and accuracy factors.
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


def aligned (F : ∀ d : ℕ, D0.Bias.Stream d ℕ) :=
  ∀ L : ℕ, ∃ d > L, ∀ i, (F d).jump i = i+d

def all_readers (x : Run D Ω) (v : Ω) (P : VerificationProtocol) (emit : R → List Bool)
    (work : Expenses ℕ) (F : ∀ d : ℕ, D0.Bias.Stream d ℕ) :=
  ∀ {d N w}, 0 < d → (∀ i, (F d).jump i=i+d) → Calendar.fitsAt N w d →
  ∀ t u : Dictionary d d, (∀ z, Knows (t z)) → (∀ z, Knows (u z)) →
    ∃ q : Observer ((F d).send d), ∀ M : ℕ, 0 < M →
      ∃ b : ℕ, ∃ L : ℕ → ℕ, ∀ i,
        M*Calendar.width d*L i ≤ b+i ∧ byTime q work (cuts x v) emit N w t u P i (L i)

variable (h : Scale p r k) (V : VerificationContract P) (old : SingleBill.retest x)
  (rec : Record F)
include h

include V old rec in
theorem admitted (speed : pace x v k) (light : diffuse F r) :
    all_readers x v P emit work F := by
  intro d N w hd jump fit t u left right
  have pos : 0 < N := lt_of_lt_of_le (Calendar.width_pos hd) (Calendar.afford fit hd).1
  refine ⟨meter work ((F d).send d) (cuts x v) N w t u,fun M mp => ?_⟩
  obtain ⟨b,L,first⟩ := early_enough h old speed rec light hd jump fit work left right M mp
  exact ⟨b,L,fun i => ⟨(first i).1,at_shortage V pos (first i).2⟩⟩

theorem probes (scales : aligned F) (served : all_readers x v P emit work F) :
    tests x v P emit work F 1 := by
  intro L
  obtain ⟨d,big,jump⟩ := scales L
  have hd := Nat.zero_lt_of_lt big
  let N := 3*Calendar.width d+1
  have fit : Calendar.fitsAt N 0 d := Nat.lt_succ_self _
  obtain ⟨t,left⟩ := OneReader.table h hd hd .a
  obtain ⟨u,right⟩ := OneReader.table h hd hd .b
  obtain ⟨q,go⟩ := served hd jump fit t u (fun s a => ⟨_,(left s).2.1 a⟩)
    (fun s a => ⟨_,(right s).2.1 a⟩)
  obtain ⟨b,cap,all⟩ := go 1 (by decide)
  refine ⟨d,big,N,0,b,hd,fit,jump,t,u,left,right,q,cap,?_⟩
  simpa only [one_mul] using all

variable (ready : supplies emit)
include V old rec ready

theorem equivalent (scales : aligned F) :
    (∃ c, tests x v P emit work F c) ↔ pace x v k ∧ diffuse F r := by
  constructor
  · rintro ⟨c,yes⟩
    exact ⟨pace_of_limit (rate h V ready old yes 0),spread h V ready old rec yes⟩
  rintro ⟨speed,light⟩
  exact ⟨1,probes h scales (admitted h V old rec speed light)⟩

theorem uniform_readers :
    (∃ c, tests x v P emit work F c) ↔ aligned F ∧ all_readers x v P emit work F := by
  constructor
  · rintro ⟨c,yes⟩
    refine ⟨fun L => ?_,admitted h V old rec (pace_of_limit (rate h V ready old yes 0))
      (spread h V ready old rec yes)⟩
    obtain ⟨d,big,N,w,b,ok⟩ := yes L
    exact ⟨d,big,ok.jump⟩
  exact fun ⟨scales,good⟩ => ⟨1,probes h scales good⟩

theorem law_equivalent (scales : aligned F) :
    (∃ c, tests x v P emit work F c) ↔
      Tendsto (fun n : ℕ => x.priceAt v 0 n/(n:ℝ)) atTop (𝓝 (2*k)) ∧
        ∀ {q z} (a : Orders q z),
          Tendsto (empirical F z a) atTop (𝓝 (D0.Bias.weight r q z a * share r z)) := by
  constructor
  · rintro ⟨c,yes⟩
    exact ⟨rate h V ready old yes 0,fun a => entire h V ready old rec yes a⟩
  rintro ⟨speed,stats⟩
  exact (equivalent h V old rec ready scales).mpr ⟨pace_of_limit speed,diffuse_of_law h stats⟩

#print axioms D0.Origin.Path.admitted
#print axioms D0.Origin.Path.probes
#print axioms D0.Origin.Path.equivalent
#print axioms D0.Origin.Path.uniform_readers
#print axioms D0.Origin.Path.law_equivalent
end D0.Origin.Path
