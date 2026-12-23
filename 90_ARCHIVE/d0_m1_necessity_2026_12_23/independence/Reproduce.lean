import Replacement
import Symmetric

/-! The reverse experiment uses the same fixed preparation law, the
same table, and a deterministic representative of an old sheet. -/
namespace D0.Independent
open MeasureTheory Filter Topology Set
noncomputable section

namespace Sample
variable {X : Type} [NormedAddCommGroup X] (s : Sample X)

theorem reproduce (h : s.strong) {e : ℕ → ℕ → ℝ}
    (small : ∀ δ : ℝ, 0 < δ → ∀ᶠ n in atTop, ∀ l, e n l ≤ δ) : s.retains e ∧ s.good e := by
  obtain ⟨⟨z,q⟩,v⟩ := h
  have a : Tendsto s.energy atTop (𝓝 (‖z‖^2)) := by
    simpa only [add_zero] using (q.norm.pow 2).add v
  let P := (atTop : Filter ℕ) ×ˢ (atTop : Filter ℕ)
  have f : Tendsto Prod.fst P atTop := tendsto_fst
  have g : Tendsto Prod.snd P atTop := tendsto_snd
  have d : Tendsto (fun i : ℕ × ℕ => s.difference i.1 i.2) P (𝓝 0) := by
    simpa only [Function.comp_def,dist_self,zero_pow (by decide : 2 ≠ 0),add_zero,difference] using
      ((v.comp f).add (v.comp g)).add (((q.comp f).dist (q.comp g)).pow 2)
  have c : Tendsto (fun i : ℕ × ℕ => s.difference i.1 i.2 + s.energy i.1 - s.energy i.2)
      P (𝓝 0) := by
    simpa only [zero_add,sub_self] using (d.add (a.comp f)).sub (a.comp g)
  constructor
  · intro ε pos
    have k := (c.eventually (gt_mem_nhds pos)).curry
    filter_upwards [small ε pos,k] with n b j
    filter_upwards [j] with l h
    change s.difference n l + s.energy n - s.energy l < ε at h
    linarith only [s.decompose (e := e) n l,h,b l,pos]
  intro δ pos
  apply Eventually.frequently
  have k := (d.eventually (gt_mem_nhds (half_pos pos))).curry
  filter_upwards [small (δ/8) (by positivity),k] with n b j
  filter_upwards [j] with l h
  change s.difference n l < δ/2 at h
  linarith only [h,b l]

end Sample

namespace Printer
open History
variable {J : ℕ → Type} [∀ n, Fintype (J n)] {y : ∀ n, J n → ℝ}
  {z : ∀ n, Volume (J n) (y n)}

theorem different {g j : ℕ} {a b : Old} (h : a j ≠ b j) :
    g / 2^(j+1) ≤ (Volume.differs (fun r : Fin g => a (address r))
      (fun r => b (address r))).card := by
  apply (fraction (g := g) (j := j) a).trans
  refine Finset.card_le_card fun i hi => ?_
  by_cases w : address i = j
  · simp [Volume.differs,w,h]
  simp [Volume.differs,Ask.change,w] at hi

variable (e : ∀ n, Layout (z n)) {u : ∀ n, (z n).Plan} (r : ∀ n, Volume.View (u n))

def representative (n : ℕ) (w : Sheet (z n)) : Old :=
  fun j => decide (∃ i, address i = j ∧ w i = true)

theorem retrieve (n : ℕ) (a : Old) :
    (one (e n) (r n)).word (representative n ((one (e n) (r n)).word a)) =
      (one (e n) (r n)).word a := by
  funext i
  change decide (∃ b : Fin (z n).base, address b = address i ∧ a (address b) = true) =
    a (address i)
  rw [Bool.eq_iff_iff,decide_eq_true_eq]
  constructor
  · rintro ⟨b,h,k⟩
    rwa [← h]
  exact fun k => ⟨i,rfl,k⟩

def recode : Reprint z := fun n l w => (one (e l) (r l)).word (representative n w)

theorem copy (n : ℕ) (a : Old) {m : ℕ} (size : 2^m ≤ (z n).base) :
    ∀ j < m, a j = representative n ((one (e n) (r n)).word a) j := by
  let f := one (e n) (r n)
  let b := representative n (f.word a)
  have eq : f.word b = f.word a := retrieve e r n a
  intro j k
  by_contra bad
  have w : 1 ≤ (z n).base / 2^(j+1) := (Nat.le_div_iff_mul_le (by positivity)).mpr
    (by rw [one_mul]; exact (Nat.pow_le_pow_right (by decide) k).trans size)
  have low : 1 ≤ (Volume.differs (f.word a) (f.word b)).card :=
    w.trans (different bad)
  rw [eq] at low
  simp [Volume.differs] at low

theorem accurate (room : grows z) (μ : Measure Old) [IsProbabilityMeasure μ]
    (δ : ℝ) (pos : 0 < δ) :
    ∀ᶠ n in atTop, ∀ l, loss (fun k => one (e k) (r k)) (recode e r) μ n l ≤ δ := by
  obtain ⟨m,hm⟩ := pow_unbounded_of_one_lt (1/δ) (show (1:ℝ) < 2 by norm_num)
  have large : Tendsto (fun n => 1 / ((z n).base:ℝ) * 2^m) atTop (𝓝 0) :=
    by simpa only [zero_mul] using room.mul_const ((2:ℝ)^m)
  filter_upwards [large.eventually (gt_mem_nhds zero_lt_one)] with n k l
  have p := (show 0 < ((z n).base:ℝ) by exact_mod_cast (z n).occupied)
  rw [div_mul_eq_mul_div,div_lt_iff₀ p,one_mul,one_mul] at k
  have size : 2^m ≤ (z n).base := by exact_mod_cast k.le
  let f := fun k => one (e k) (r k)
  let b := recode e r
  have w : Integrable (errorAt f b n l) μ :=
    (regular f b n l).integrable_of_hasCompactSupport (HasCompactSupport.of_compactSpace _)
  apply le_trans (b := ∫ _ : Old, δ ∂μ) _ (by simp)
  refine integral_mono w (integrable_const _) fun a => ?_
  apply le_of_mul_le_mul_right _ (by positivity : (0:ℝ) < 2^m)
  exact (bound (e l) (r l) (copy e r n a size)).trans ((div_lt_iff₀' pos).mp hm).le

end Printer
end
end D0.Independent
