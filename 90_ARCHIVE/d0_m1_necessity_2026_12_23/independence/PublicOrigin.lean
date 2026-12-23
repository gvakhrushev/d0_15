import PrivateReader

/-! A physical projection suffices for all feasible tables at a given
preparation. The receiver does not get the first holder's memory. -/
namespace D0.Independent.Echo
open Finset Joint
noncomputable section

variable {X H : Type} [Fintype X] [Fintype H] [DecidableEq H]

def reader (v : Option X → ℝ) (unit : ∑ x, v x ^ 2 = 1) : Observer X where
  yes f := ‖coherent v f‖ ^ 2
  pos _ := sq_nonneg _
  sub f := sub_nonneg.mp (Joint.nonneg v unit f)
  scale t f := by
    have t0 : coherent v (t • f) = t • coherent v f := by
      simp only [coherent,Pi.smul_apply,Finset.smul_sum,smul_comm t]
    rw [t0,norm_smul,mul_pow,Real.norm_eq_abs,sq_abs]

def target (s : Gate) (w : X → ℝ) : Option X → ℝ
  | none => s.a
  | some x => s.b*w x

theorem norm (s : Gate) (w : X → ℝ) (unit : ∑ x, w x ^ 2 = 1) :
    ∑ x, target s w x ^ 2 = 1 := by
  simp only [Fintype.sum_option,target,mul_pow,← mul_sum,unit,mul_one,s.one]

def oldReader (s : Gate) (w : X → ℝ) (unit : ∑ x, w x ^ 2 = 1) :=
  reader (target s w) (norm s w unit)

theorem accept (s : Gate) (w : X → ℝ) (unit : ∑ x, w x ^ 2 = 1) (f : X → H) (h : H)
    (restored : ∀ x, f x = h) :
    (delivery f h 1 (fun x => w x)).loss s (oldReader s w unit) = 0 := by
  let z := delivery f h 1 (fun x => w x)
  have zero (j : H) (ne : j ≠ h) (a b : ℝ) : z.column j a b = 0 := by
    funext i
    cases i <;> simp [Packet.column,z,delivery,ne,Ne.symm ne,restored]
  have early : energy (z.column h s.a s.b) = 1 := by
    simp only [energy,Fintype.sum_option,Packet.column,z,delivery,restored,if_true,mul_one,
      norm_smul,norm_one,Complex.norm_real,mul_pow,Real.norm_eq_abs,sq_abs,← mul_sum,
      unit,s.one]
  have read (a b : ℝ) :
      coherent (target s w) (z.column h a b) = ((s.a*a+s.b*b : ℝ) : ℂ) := by
    have sum : ∀ x, (s.b*w x) • b • (w x : ℂ) = ((s.b*b*(w x)^2 : ℝ) : ℂ) := by
      intro x
      simp only [Complex.real_smul,Complex.ofReal_mul,Complex.ofReal_pow]
      ring
    simp only [coherent,Fintype.sum_option,target,Packet.column,z,delivery,restored,
      if_true,mul_one,sum,← Complex.ofReal_sum,← mul_sum,unit]
    simp [Complex.real_smul]
  unfold Packet.loss
  apply sum_eq_zero
  intro j _
  change z.error s (oldReader s w unit) j = 0
  by_cases same : j = h
  · subst j
    have l : s.a*s.a+s.b*s.b = 1 := by simpa only [pow_two] using s.one
    simp [Packet.error,oldReader,reader,early,read,l]
    ring
  simp [Packet.error,oldReader,reader,zero j same,energy,coherent]

theorem criterion (s : Gate) (w : X → ℝ) (unit : ∑ x, w x ^ 2 = 1)
    (live : ∀ x, w x ≠ 0) (f : X → H) (h : H) :
    (∃ t : Observer X, (delivery f h 1 (fun x => w x)).loss s t ≤ 0) ↔
      ∀ x, f x = h := by
  constructor
  · rintro ⟨t,u⟩
    exact necessary _ _ _ (fun x => w x) (fun x => by simpa only [ne_eq,Complex.ofReal_eq_zero] using live x) s t u
  · exact fun ok => ⟨_,(accept s w unit f h ok).le⟩

end
end D0.Independent.Echo
