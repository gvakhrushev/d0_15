import OrderBill
import Uniform

/-! Feed ordinary determinant differences to the two-sided book
response. Positivity of the aggregate comes from a real contact.
The leakage estimate uses the total, not the cheapest address. -/
namespace D0.Independent.Join
open D0.Independent.CommonCode D0.Independent.Fold D0.Independent.Charge
noncomputable section
open scoped Classical
variable {I D R S A X : Type} [Fintype I] [DecidableEq I] {L : Law (PairName I)}

theorem Step.actual [Nonempty I] (s : Step L) (h : s.Uniform) (j : ℝ → ℝ)
    {a b : Word I} (i : a ≠ b) (u : shape a = complete I) (v : shape b = complete I) :
    s.fee j a b = s.fixedFee j := by
  obtain ⟨k⟩ := ‹Nonempty I›
  obtain ⟨g,w,r,t⟩ := transport (x := fun _ => (false,true)) (y := fun _ => (true,false))
    i (fun e => by simpa using congrFun e k) u v
  have z := s.ordinary h j g w a b
  rw [r,t] at z
  exact z.symm

variable [Fintype R] [Fintype A]

def applied (e : A → R → Step L) (j : ℝ → ℝ)
    (lo : ℝ) (pos : 0 < lo) (h : ∀ a, lo ≤ price (e a) j) : Tariff A X :=
  exactFee (fun a => price (e a) j) lo pos h

/-- The contact set R already counts the two passes and the
individual detectors. The coefficient κ in this Schedule is 1. -/
theorem step_paid [Nonempty I] [Fintype D] [Fintype S]
    (c : Setup I D) {p q v : Equiv.Perm (Word I)}
    (u : c.Circuit p) (w : c.Circuit (placed v.symm q))
    (start : S → Bool) (dir : R → Bool) (a b : S → Step L)
    (e : A → R → Step L) (t : R → Step L) (x : A)
    (first : ∀ i, OpenTest (a i) (b i) (edge p (start i)) (edge q (start i)) v)
    (here : ∀ r, (e x r).Uniform) (there : ∀ r, (e x r).Matched (t r) v)
    (j : ℝ → ℝ) (lo : ℝ) (pos : 0 < lo) (h : ∀ y, lo ≤ price (e y) j)
    (heat : ℝ) (fromSet toSet : Finset X)
    (count : (Setup.fixed q).card + fromSet.card = (Setup.fixed p).card + toSet.card) :
    heat + (due q start dir b t j - due p start dir a (e x) j) =
      heat - ((applied e j lo pos h).amount x toSet -
        (applied e j lo pos h).amount x fromSet) := by
  have z : ((Setup.fixed q).card:ℝ) + fromSet.card = (Setup.fixed p).card + (toSet.card:ℝ) :=
    by exact_mod_cast count
  rw [net c u w start dir a b (e x) t first here there]
  simp only [applied,exactFee]
  linear_combination -price (e x) j * z

end
end D0.Independent.Join

namespace D0.Independent.Charge.Changes
open D0.GRFinish Filter Topology
noncomputable section
variable {s : Stage} (d : Changes s)

def averageLeak := d.p.cell * Fintype.card d.J *
  (Fintype.card d.p.A * (d.p.H + d.p.κ * d.p.fee.excess)) /
  (d.p.κ * d.p.total * d.p.U)

theorem totalLeak : d.count = s.gain * d.averageLeak := by
  have hk := d.p.count.ne'
  have ht := d.p.found.ne'
  have hU := d.p.unit.ne'
  have hv := d.p.volume.ne'
  rw [d.gain,count,averageLeak,Schedule.gain]
  field_simp

theorem rateAll (old : ℝ) (archive : ‖d.older‖ ≤ s.gain * old) :
    ‖d.response.history‖ ≤ s.gain * (old + d.averageLeak) := by
  rw [mul_add]
  exact d.paid_error.trans (add_le_add archive d.totalLeak.le)

variable {F : Family}

def combine (data : ∀ t n, Changes (F.stage t n))
    (old error : F.Tape → ℕ → ℝ)
    (past : ∀ t n, ‖(data t n).older‖ ≤ (F.stage t n).gain * old t n)
    (test : ∀ t n i, |(data t n).x i - (data t n).row i| ≤ error t n)
    (limit : ∀ t, Tendsto (fun n => (1 + ‖(F.stage t n).lift‖) *
      (old t n + (data t n).averageLeak + (data t n).response.size * error t n))
      atTop (𝓝 0)) : Record F :=
  ⟨fun t n => (data t n).response,error,fun t n => old t n + (data t n).averageLeak,
   test,fun t n => (data t n).rateAll _ (past t n),limit⟩

end
end D0.Independent.Charge.Changes
