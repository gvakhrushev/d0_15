import Fixed

/-!
Simultaneous limits of coordinate and label records. Only actual finite
executions in H supply a response. Steering concerns coordinates; probabilities
on touched wires are unconstrained apart from having one outcome overall.
-/
set_option autoImplicit false
noncomputable section
open Filter Topology Finset
namespace D0Audit.Splitter

variable {I H : Type} [Fintype I]

def sq (x : ℂ) : ℝ := ‖x‖ ^ 2

theorem sq_nonnegative (x : ℂ) : 0 ≤ sq x := sq_nonneg _
@[simp] theorem sq_zero : sq 0 = 0 := by simp [sq]
@[simp] theorem sq_one : sq 1 = 1 := by simp [sq]
theorem eq_zero_of_sq {x : ℂ} (h : sq x = 0) : x = 0 := by simpa [sq] using h
def posAmp (x : ℝ) : ℂ := (Real.sqrt x : ℂ)
theorem sq_posAmp {x : ℝ} (hx : 0 ≤ x) : sq (posAmp x) = x := by
  simp [sq, posAmp, Real.sq_sqrt hx]

def energy (A : Finset I) (z : I → ℂ) : ℝ := ∑ j ∈ A, sq (z j)

structure Device (I H : Type) [Fintype I] where
  amp : H → I → ℂ
  out : H → I → ℝ
  unit : ∀ h, energy univ (amp h) = 1
  prob : ∀ h j, out h j ∈ Set.Icc (0 : ℝ) 1
  one : ∀ h, ∑ j, out h j = 1

namespace Device
variable (D : Device I H)

/-- Only ask for approximations. The explicit allowance for a mismatch
of radii permits inputs close to, but different from, an ideal step. -/
def OnSet (A : Finset I) : Prop :=
  ∀ (h : H) (v : I → ℂ) (ε : ℝ), 0 < ε →
    ∃ w : H, (∀ j ∉ A, D.amp w j = D.amp h j ∧ D.out w j = D.out h j) ∧
      ∀ j ∈ A, dist (D.amp w j) (v j) ≤ ε +
        |Real.sqrt (energy A (D.amp h)) - Real.sqrt (energy A v)|

def Local : Prop := ∀ A : Finset I, 2 ≤ A.card → D.OnSet A

/-- At each depth a finite part of the trials has already answered the
given yes/no question. Its answers survive transmission of the same
finite information. No rate, fixed deadline or postselection. -/
def Reads (h : H) : Prop :=
  ∀ i : I, ∃ yes no : ℕ → ℝ,
    Tendsto (fun n => yes n + no n) atTop (𝓝 1) ∧
    ∀ n, ∃ ρ : ℝ, 0 < ρ ∧ ∀ w : H, (∀ j, dist (D.amp w j) (D.amp h j) < ρ) →
      yes n ≤ D.out w i ∧ no n ≤ 1 - D.out w i

/-- One sequence for the whole record, keeping each word finite. -/
def Frame (z : I → ℂ) (p : I → ℝ) : Prop :=
  ∃ r : ℕ → H, (∀ j, Tendsto (fun n => D.amp (r n) j) atTop (𝓝 (z j))) ∧
    ∀ j, Tendsto (fun n => D.out (r n) j) atTop (𝓝 (p j))

theorem actual (h : H) : D.Frame (D.amp h) (D.out h) :=
  ⟨fun _ => h, fun _ => tendsto_const_nhds, fun _ => tendsto_const_nhds⟩

variable {D} {z : I → ℂ} {p : I → ℝ} {h : H}

theorem Frame.bound (f : D.Frame z p) (j : I) : p j ∈ Set.Icc (0 : ℝ) 1 := by
  obtain ⟨r, _, hp⟩ := f
  exact isClosed_Icc.mem_of_tendsto (hp j) (Eventually.of_forall (fun n => D.prob (r n) j))

theorem Frame.sum (f : D.Frame z p) : ∑ j, p j = 1 := by
  obtain ⟨r, _, hp⟩ := f
  have conv := tendsto_finsetSum univ (fun j _ => hp j)
  simp only [D.one] at conv
  exact tendsto_nhds_unique conv tendsto_const_nhds

theorem Frame.norm (f : D.Frame z p) : energy univ z = 1 := by
  obtain ⟨r, hz, _⟩ := f
  have conv : Tendsto (fun n => energy univ (D.amp (r n))) atTop (𝓝 (energy univ z)) :=
    tendsto_finsetSum univ (fun j _ => (hz j).norm.pow 2)
  simp only [D.unit] at conv
  exact tendsto_nhds_unique conv tendsto_const_nhds

/-- Two possible limits at one completed input would require two answers
on more than the still unread mass. -/
theorem Reads.unique (read : D.Reads h) (f : D.Frame (D.amp h) p) :
    p = D.out h := by
  obtain ⟨r, hz, hp⟩ := f
  funext i
  obtain ⟨yes, no, done, same⟩ := read i
  have both (n : ℕ) : yes n ≤ p i ∧ no n ≤ 1 - p i ∧
      yes n ≤ D.out h i ∧ no n ≤ 1 - D.out h i := by
    obtain ⟨ρ, pos, stable⟩ := same n
    have near : ∀ᶠ k in atTop, ∀ j, dist (D.amp (r k) j) (D.amp h j) < ρ :=
      eventually_all.mpr (fun j => Metric.tendsto_nhds.mp (hz j) ρ pos)
    refine ⟨ge_of_tendsto (hp i) (near.mono (fun k hk => (stable (r k) hk).1)), ?_,
      stable h (fun _ => by simpa using pos)⟩
    exact ge_of_tendsto (tendsto_const_nhds.sub (hp i))
      (near.mono (fun k hk => (stable (r k) hk).2))
  have a : (1 : ℝ) ≤ p i + (1 - D.out h i) := le_of_tendsto done
    (Eventually.of_forall (fun n => add_le_add (both n).1 (both n).2.2.2))
  have b : (1 : ℝ) ≤ D.out h i + (1 - p i) := le_of_tendsto done
    (Eventually.of_forall (fun n => add_le_add (both n).2.2.1 (both n).2.1))
  linarith

/-- Take a common subsequence of the *whole* probability vector. -/
theorem OnSet.move {A : Finset I} (loc : D.OnSet A) (f : D.Frame z p)
    (v : I → ℂ) (mass : energy A z = energy A v) (outside : ∀ j ∉ A, z j = v j) :
    ∃ q, D.Frame v q ∧ ∀ j ∉ A, q j = p j := by
  obtain ⟨s, hz, hp⟩ := f
  choose w keep close using fun n : ℕ =>
    loc (s n) v (1 / ((n : ℝ) + 1)) (by positivity)
  have hc : Tendsto (fun n => energy A (D.amp (s n))) atTop (𝓝 (energy A v)) := by
    rw [← mass]
    exact tendsto_finsetSum A (fun j _ => (hz j).norm.pow 2)
  have radius := tendsto_one_div_add_atTop_nhds_zero_nat (𝕜 := ℝ)
  have conv (j : I) : Tendsto (fun n => D.amp (w n) j) atTop (𝓝 (v j)) := by
    by_cases hj : j ∈ A
    · have dev := radius.add ((hc.sqrt.sub
        (tendsto_const_nhds (x := Real.sqrt (energy A v)))).abs)
      simp only [sub_self, abs_zero, add_zero] at dev
      exact tendsto_iff_dist_tendsto_zero.mpr
        (squeeze_zero (fun n => dist_nonneg) (fun n => close n j hj) dev)
    · rw [← outside j hj]
      simp only [fun n => (keep n j hj).1]
      exact hz j
  have bounds (n : ℕ) : D.out (w n) ∈ Set.Icc (0 : I → ℝ) 1 :=
    ⟨fun j => (D.prob _ j).1, fun j => (D.prob _ j).2⟩
  obtain ⟨q, _, φ, rise, sub⟩ := isCompact_Icc.tendsto_subseq bounds
  have all := tendsto_pi_nhds.mp sub
  refine ⟨q, ⟨w ∘ φ, fun j => (conv j).comp rise.tendsto_atTop, all⟩, ?_⟩
  intro j hj
  apply tendsto_nhds_unique (all j)
  simpa only [Function.comp_apply, fun n => (keep n j hj).2] using
    (hp j).comp rise.tendsto_atTop

theorem Local.move (loc : D.Local) (f : D.Frame z p) (A : Finset I) (hA : 2 ≤ A.card)
    (v : I → ℂ) (mass : energy A z = energy A v) (outside : ∀ j ∉ A, z j = v j) :
    ∃ q, D.Frame v q ∧ ∀ j ∉ A, q j = p j :=
  (loc A hA).move f v mass outside

variable [DecidableEq I]

theorem sum_outside {a b : I → ℝ} (A : Finset I) (total : ∑ i, a i = ∑ i, b i)
    (same : ∀ j ∉ A, a j = b j) : ∑ i ∈ A, a i = ∑ i ∈ A, b i := by
  have hc : ∑ i ∈ Aᶜ, a i = ∑ i ∈ Aᶜ, b i :=
    sum_congr rfl (fun j hj => same j (mem_compl.mp hj))
  rw [← sum_add_sum_compl A a, ← sum_add_sum_compl A b, hc] at total
  exact add_right_cancel total

/-- Finish a comparison on the old input by restoring all the
other wires. Only this input needs finite reading. -/
theorem Local.restore (loc : D.Local) (f : D.Frame z p)
    (room : 3 ≤ Fintype.card I) (read : D.Reads h) (i : I) (old : z i = D.amp h i) :
    p i = D.out h i := by
  let A := univ.erase i
  have size : 2 ≤ A.card := by
    simp [A, card_erase_of_mem]
    omega
  have untouched : ∀ j ∉ A, z j = D.amp h j := by
    simpa [A] using old
  have mass : energy A z = energy A (D.amp h) :=
    sum_outside A (f.norm.trans (D.unit h).symm) (fun j nj => congrArg sq (untouched j nj))
  obtain ⟨q, w, keep⟩ := loc.move f A size _ mass untouched
  exact (keep i (by simp [A])).symm.trans (congrFun (read.unique w) i)

end Device
end D0Audit.Splitter
