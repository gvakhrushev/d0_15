import D0FirstReturn
import D0Origin
import D0FromContacts

/-!
Transfer from the actual per-copy integer changes in (Ск43ч), (Ск86я.5).
The clock count, source stencil and chart are physical inputs. No weighted
operator residual or stationarity assumption occurs in the panel data.
-/
namespace D0.Physical
open D0.GRFinish D0.Resolution Filter Topology

noncomputable section

/-- Arithmetic on a window of side 1/8.  q includes the common multiplicity D₂.
The volume, count and whole-clock gain must be kept separate. -/
theorem window (n s q : ℝ) (hn : 0 < n) (hs : 0 < s) (hq : 0 < q) :
    let T := s*n^12
    let G := 192*3*q*(16*T)^3*(n/8)^4
    let U := 32*q*(2*T)^4/n^8
    0 < G ∧ 0 < U ∧ 16*G/U = 18/s := by
  dsimp
  exact ⟨by positivity,by positivity,by field_simp; ring⟩

/-- A fixed signed address includes its old copy and the site. -/
abbrev ask (F : Family) (t : F.Tape) (k : ℕ) (i : Index F t k) :=
  F.question t k i.1 i.2.1 i.2.2

def weighted {I V : Type} [Fintype I] [NormedAddCommGroup V] [NormedSpace ℝ V]
    (w : I → V →L[ℝ] ℝ) (u : I → ℝ) := ∑ i, u i • w i

theorem weighted_le {I V : Type} [Fintype I] [NormedAddCommGroup V] [NormedSpace ℝ V]
    (w : I → V →L[ℝ] ℝ) {u : I → ℝ} {b : ℝ} (h : ∀ i, |u i| ≤ b) :
    ‖weighted w u‖ ≤ (∑ i, ‖w i‖) * b := by
  rw [weighted,Finset.sum_mul]
  apply (norm_sum_le _ _).trans
  refine Finset.sum_le_sum fun i _ => ?_
  rw [norm_smul,Real.norm_eq_abs,mul_comm]
  exact mul_le_mul_of_nonneg_left (h i) (norm_nonneg _)

theorem weighted_diff {I V : Type} [Fintype I] [NormedAddCommGroup V] [NormedSpace ℝ V]
    (w : I → V →L[ℝ] ℝ) (u v : I → ℝ) :
    weighted w u - weighted w v = weighted w (fun i => u i - v i) := by
  unfold weighted
  rw [← Finset.sum_sub_distrib]
  refine Finset.sum_congr rfl fun i _ => ?_
  ext x
  simp only [ContinuousLinearMap.sub_apply,ContinuousLinearMap.smul_apply,smul_eq_mul,sub_mul]

/-- Local, finite raw inputs. Each bill ranges over the entire occupied word
at one end of the comparison. Orientation is included in dK. The linear
forms row already contain quadrature and the inverse number of old copies.
The old releases contribute a separate normalized covector. -/
structure Panel (F : Family) (t : F.Tape) (k j : ℕ) (C : ℝ) where
  bills : Index F t k → Bool → Bill
  stops : ∀ i e, firstStop (bills i e) ∧ secondStop (bills i e)
  copies : ℝ
  Γ : ℝ
  oldCount : 0 < copies
  clock : 0 < Γ
  units : (F.stage t k).gain = 2 * copies * Γ
  U : ℝ
  posU : 0 < U
  dK : Index F t k → ℝ
  places : ∀ i, 0 < (ask F t k i).last.card
  unitSize : ∀ i, 16 * ((ask F t k i).last.card : ℝ) / U = C / width j
  delta : ∀ i, |dK i| =
    16 * |((ask F t k i).left.card : ℝ) - ((ask F t k i).right.card : ℝ)|
  row : Index F t k → (F.stage t k).V →L[ℝ] ℝ
  old : (F.stage t k).V →L[ℝ] ℝ
  signed : Index F t k → ℝ
  receipt : (∀ i e, literal (bills i e)) →
    (F.stage t k).paid =
      (2 * copies * Γ) • (weighted row (fun i => dK i / U) + old)
  stencil : (F.stage t k).pull = weighted row signed
  lift : ∀ w, (F.stage t k).project ((F.stage t k).lift w) = w

variable {F : Family} {t : F.Tape} {k j : ℕ} {C : ℝ}

theorem calibrated (p : Panel F t k j C) :
    0 < (F.stage t k).gain ∧ (F.stage t k).normalized =
      weighted p.row (fun i => p.dK i / p.U) + p.old := by
  have a := p.oldCount
  have b := p.clock
  rw [Stage.normalized,p.units,p.receipt (fun i e => (first_and_second _).mp (p.stops i e))]
  exact ⟨by positivity,inv_smul_smul₀ (by positivity) _⟩

theorem magnitude (p : Panel F t k j C) (i : Index F t k) :
    |p.dK i / p.U| = score C j (ask F t k i) := by
  have h : (0:ℝ) < ((ask F t k i).last.card : ℝ) := by exact_mod_cast p.places i
  have w := width_pos j
  have u := p.posU
  have e := p.unitSize i
  rw [abs_div,abs_of_pos u,p.delta,score]
  let a := |((ask F t k i).left.card : ℝ) - ((ask F t k i).right.card : ℝ)|
  calc
    _ = (16 * ((ask F t k i).last.card : ℝ) / p.U) *
        (a / ((ask F t k i).last.card : ℝ)) := by
      unfold a
      field_simp
    _ = _ := by rw [e]; unfold a; ring

theorem below_peak (p : Panel F t k j C) (i : Index F t k) :
    |p.dK i / p.U| ≤ peak C j F t k := by
  rw [magnitude p, peak]
  exact Finset.le_sup' (fun i : Index F t k => score C j (ask F t k i)) (Finset.mem_univ i)

def factor (F : Family) (t : F.Tape) (k : ℕ) := 1 + ‖(F.stage t k).lift‖

def weight (p : Panel F t k j C) := factor F t k * ∑ i, ‖p.row i‖

def previous (p : Panel F t k j C) := factor F t k * ‖p.old‖

theorem panel_bound (p : Panel F t k j C) {A b : ℝ} {u : Index F t k → ℝ}
    (bound : weight p ≤ A) (nonneg : 0 ≤ b) (cols : ∀ i, |u i| ≤ b) :
    factor F t k * ‖weighted p.row u + p.old‖ ≤ A * b + previous p := by
  have h : 0 ≤ factor F t k := by unfold factor; positivity
  have a := (norm_add_le _ p.old).trans (add_le_add_left (weighted_le p.row cols) _)
  apply (mul_le_mul_of_nonneg_left a h).trans
  rw [mul_add,← mul_assoc]
  exact add_le_add_left (mul_le_mul_of_nonneg_right bound nonneg) _

theorem panel_estimates (p : Panel F t k j C) {A e : ℝ}
    (bound : weight p ≤ A) (nonneg : 0 ≤ e)
    (cols : ∀ i, |p.dK i / p.U - p.signed i| ≤ e) :
    factor F t k * ‖(F.stage t k).normalized‖ ≤ A * peak C j F t k + previous p ∧
    factor F t k * ‖(F.stage t k).normalized - (F.stage t k).pull‖ ≤ A * e + previous p := by
  rw [(calibrated p).2,p.stencil,add_sub_right_comm,weighted_diff]
  have m := (abs_nonneg _).trans (below_peak p (0,0,false))
  exact ⟨panel_bound p bound m (below_peak p),panel_bound p bound nonneg cols⟩

/-- Sum of the actual old bills, row volume including the lift, and a
pointwise signed consistency estimate BEFORE discarding any direction. -/
structure Sequence (F : Family) (q : ℕ → ℕ) (C : ℝ) where
  panels : ∀ t k, Panel F t k (q k) C
  bounds : ∀ t, ∃ (A : ℝ) (e : ℕ → ℝ), 0 ≤ A ∧ Tendsto e atTop (𝓝 0) ∧
    Tendsto (fun k => previous (panels t k)) atTop (𝓝 0) ∧
    ∀ᶠ k in atTop, weight (panels t k) ≤ A ∧ 0 ≤ e k ∧
      ∀ i, |(panels t k).dK i / (panels t k).U - (panels t k).signed i| ≤ e k

variable {q : ℕ → ℕ}

theorem work (a : Sequence F q C) : F.Work := by
  refine ⟨fun t k => (calibrated (a.panels t k)).1,fun t k => (a.panels t k).lift,?_⟩
  intro t
  obtain ⟨A,e,_,vanish,old,h⟩ := a.bounds t
  have hi : Tendsto (fun k => A * e k + previous (a.panels t k)) atTop (𝓝 0) := by
    simpa using (vanish.const_mul A).add old
  refine tendsto_of_tendsto_of_tendsto_of_le_of_le' tendsto_const_nhds hi
    (Eventually.of_forall fun k => ?_) ?_
  · change 0 ≤ factor F t k * ‖_‖
    unfold factor
    positivity
  · filter_upwards [h] with k hk
    exact (panel_estimates _ hk.1 hk.2.1 hk.2.2).2

theorem measured (a : Sequence F q C) (t : F.Tape) :
    ∃ (A : ℝ) (err : ℕ → ℝ), 0 ≤ A ∧ Tendsto err atTop (𝓝 0) ∧
      ∀ᶠ k in atTop, (1 + ‖(F.stage t k).lift‖) * ‖(F.stage t k).normalized‖ ≤
        A * peak C (q k) F t k + err k := by
  obtain ⟨A,e,b,_,old,h⟩ := a.bounds t
  refine ⟨A,_,b,old,?_⟩
  filter_upwards [h] with k hk
  exact (panel_estimates _ hk.1 hk.2.1 hk.2.2).1

end
end D0.Physical
