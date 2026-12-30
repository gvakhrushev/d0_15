import Protocol

/-!
An operational obstruction already at the certain initial signal.
A whole cell of the delivered data is shared with preparations that
can give a different label. A uniform precision cap is impossible.
-/
set_option autoImplicit false
noncomputable section
open MeasureTheory Real Filter Topology
namespace D0Audit.Splitter

def halfCell (n : ℕ) : ℝ := 1 / (2 * 3^n)

theorem halfCell_pos (n : ℕ) : 0 < halfCell n := by unfold halfCell; positivity

theorem halfCell_lt (n : ℕ) : halfCell n < 1 := by
  apply (div_lt_iff₀ (by positivity : (0:ℝ) < 2*3^n)).mpr
  linarith [one_le_pow₀ (by norm_num : (1:ℝ) ≤ 3) (n := n)]

theorem cell_int {n : ℕ} {u : ℝ} (m : ℤ) (close : |u - m| < halfCell n) :
    digit n u = (3:ℤ)^n * m := by
  have small := (lt_div_iff₀ (by positivity : (0:ℝ) < 2*3^n)).mp close
  have b : |(3:ℝ)^n * (u - m)| < 1/2 := by
    rw [abs_mul, abs_of_pos (by positivity : (0:ℝ) < 3^n)]
    linarith
  rw [abs_lt] at b
  apply Int.floor_eq_iff.mpr
  push_cast
  constructor <;> linarith

variable {I H Ω : Type} {n : ℕ}

theorem cell_basis [DecidableEq I] {a : I} {z w : I → ℂ}
    (basis : ∀ j, z j = if j = a then 1 else 0)
    (close : ∀ j, dist (w j) (z j) < halfCell n) : record n w = record n z := by
  funext j
  have gap := close j
  rw [dist_eq_norm] at gap
  have re := (Complex.abs_re_le_norm _).trans_lt gap
  have im := (Complex.abs_im_le_norm _).trans_lt gap
  rw [Complex.sub_re] at re
  rw [Complex.sub_im] at im
  have stay {u v : ℝ} (m : ℤ) (e : v = m) (h : |u - v| < halfCell n) :
      digit n u = digit n v := by
    subst v
    exact (cell_int m h).trans (cell_int m (by simpa using halfCell_pos n)).symm
  apply Prod.ext
  · by_cases ja : j = a
    · exact stay 1 (by simp [basis,ja]) re
    · exact stay 0 (by simp [basis,ja]) re
  · exact stay 0 (by rw [basis]; split <;> simp) im

namespace Device.Protocol
variable [Fintype I] [DecidableEq I] [MeasurableSpace Ω] {D : Device I H}
  {μ : Measure Ω} [IsProbabilityMeasure μ] {t p : ℝ} (P : D.Protocol μ) (r : D.Routing t p)

theorem at_start (yes : D.out r.start r.a = 1)
    {z : I → ℂ} {q : I → ℝ} (f : D.Frame z q)
    (near : ∀ j, dist (z j) (D.amp r.start j) < halfCell n) :
    μ.real (P.stopped r.start n) ≤ q r.a := by
  have null : μ.real {ω | P.result r.start ω = r.a}ᶜ = 0 := by
    rw [measureReal_compl (P.event _ _),probReal_univ,← P.law,yes,sub_self]
  have full := measureReal_inter_add_diff (P.event r.start r.a)
    (measure_ne_top μ (P.stopped r.start n))
  have zero := measureReal_mono_null (Set.diff_subset_compl (P.stopped r.start n) _) null
  rw [zero,add_zero] at full
  obtain ⟨w,hz,hq⟩ := f
  have close : ∀ᶠ k in atTop, ∀ j, dist (D.amp (w k) j) (D.amp r.start j) < halfCell n :=
    eventually_all.mpr (fun j => ((hz j).dist tendsto_const_nhds).eventually
      (gt_mem_nhds (near j)))
  rw [← full]
  exact ge_of_tendsto (hq r.a) (close.mono fun _ h => P.lower_yes (cell_basis r.initial h) r.a)

theorem tail (G : D.Golden t p) (start : P.Finishes r.start) (mid : P.Finishes r.tie)
    (yes : D.out r.start r.a = 1) (order : D.out r.tie r.a ≤ D.out r.tie r.b) (n : ℕ) :
    halfCell n ^ 2 ≤ 1 - μ.real (P.stopped r.start n) := by
  by_contra! small
  obtain ⟨y,lo,hi⟩ := exists_between ((Real.sqrt_lt' (halfCell_pos n)).mpr small)
  have pos := (Real.sqrt_nonneg _).trans_lt lo
  have one := hi.trans (halfCell_lt n)
  have gap : 1 - μ.real (P.stopped r.start n) < y^2 := (Real.sqrt_lt' pos).mp lo
  have room : 0 ≤ 1 - y^2 := by nlinarith
  obtain ⟨z,q,f,za,zb,_,rest⟩ := G.localControl.two (D.actual r.start) r.ab
    (posAmp (1-y^2)) (y:ℂ) (by rw [sq_posAmp room]; simp [r.initial,r.ab.symm,sq])
  have near (j : I) : dist (z j) (D.amp r.start j) < halfCell n := by
    by_cases ja : j = r.a
    · rw [ja,za,r.initial,if_pos rfl,dist_eq_norm,posAmp,← Complex.ofReal_one,
        ← Complex.ofReal_sub,Complex.norm_real,Real.norm_eq_abs]
      have upper : √(1-y^2) ≤ 1 := by nlinarith [Real.sq_sqrt room]
      have lower : 1 - y ≤ √(1-y^2) :=
        (Real.le_sqrt (by linarith) room).mpr (by nlinarith)
      rw [abs_lt]
      constructor <;> linarith
    by_cases jb : j = r.b
    · simpa [jb,zb,r.initial,r.ab.symm,abs_of_pos pos] using hi
    rw [(rest j ja jb).1, dist_self]
    exact halfCell_pos n
  have claim := P.at_start r yes f near
  have answer := r.two_stops_square G (P.reads start (r.made_start.integral G.root G.square))
    (P.reads mid (r.made_tie.integral G.root G.square)) yes order f r.a
  change q r.a = sq (z r.a) at answer
  rw [za, sq_posAmp room] at answer
  linarith

end Device.Protocol
end D0Audit.Splitter
