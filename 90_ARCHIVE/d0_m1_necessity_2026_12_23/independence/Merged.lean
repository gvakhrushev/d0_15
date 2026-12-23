import Signal

/-! On the same exact apparatus, one new registered flag can replace the
sheet, all its reprints and its surviving pairs. -/
namespace D0.Independent
open Filter Topology
noncomputable section

variable {X : Type} [NormedAddCommGroup X] (s : Sample X)

theorem Sample.matching {v : ℕ → Flag}
    (strong : s.strong) (k : Tendsto (fun l => (v l).c) atTop (𝓝 1)) :
    s.good (Flag.miss v) := by
  obtain ⟨⟨z,q⟩,w⟩ := strong
  let P := (atTop : Filter ℕ) ×ˢ (atTop : Filter ℕ)
  have f : Tendsto Prod.fst P atTop := tendsto_fst
  have g : Tendsto Prod.snd P atTop := tendsto_snd
  have d : Tendsto (fun i : ℕ × ℕ => s.difference i.1 i.2) P (𝓝 0) := by
    simpa only [Function.comp_def,dist_self,zero_pow (by decide : 2 ≠ 0),add_zero,
      Sample.difference] using
      ((w.comp f).add (w.comp g)).add (((q.comp f).dist (q.comp g)).pow 2)
  have a : Tendsto (fun i : ℕ × ℕ => Flag.miss v i.1 i.2) P (𝓝 0) := by
    simpa only [one_mul,sub_self,zero_div] using
      ((tendsto_const_nhds (x := (1:ℝ))).sub ((k.comp f).mul (k.comp g))).div_const 2
  have c := (a.const_mul 4).add d
  rw [mul_zero,zero_add] at c
  exact fun δ h => (c.eventually (gt_mem_nhds h)).curry.frequently

namespace Signal
variable {J : ℕ → Type} [∀ n, Fintype (J n)] {y : ∀ n, J n → ℝ}
  {z : ∀ n, Volume (J n) (y n)} (e : ∀ n, Layout (z n))

def passes :=
  ∃ (p : ∀ n, (z n).Plan) (f : ∀ n, (e n).Listener),
    let u := fun n => (e n).flag (p n) (f n)
    Flag.live u ∧ s.good (Flag.pair u)

theorem observed {m : ℕ → ℕ → ℝ} (w : s.size m) : passes s e ↔
    ∃ (p : ∀ n, (z n).Plan) (f : ∀ n, (e n).Listener),
      let u := fun n => (e n).flag (p n) (f n)
      Flag.live u ∧ s.pooled m (Flag.pair u) := by
  constructor
  · rintro ⟨p,f,h,k⟩
    exact ⟨p,f,h,(s.pool_iff w (fun _ _ => Flag.nonneg _ _)).mpr k⟩
  rintro ⟨p,f,h,k⟩
  exact ⟨p,f,h,(s.pool_iff w (fun _ _ => Flag.nonneg _ _)).mp k⟩

theorem exact [CompleteSpace X] : passes s e ↔ Volume.robust z ∧ s.strong := by
  constructor
  · rintro ⟨p,f,h,k⟩
    let u := fun n => (e n).flag (p n) (f n)
    have g := (Flag.decoded u s).mp ⟨h,k⟩
    have t := Flag.maximal u s g
    refine ⟨(Volume.threshold z).mpr ?_,s.converge g (fun _ _ => Flag.err_nonneg _ _)⟩
    have h₁ : Tendsto (fun n => (1-|(u n).c|)/|(u n).c|) atTop (𝓝 0) := by
      simpa only [sub_self,zero_div] using
        (((tendsto_const_nhds (x := (1:ℝ))).sub t).div t one_ne_zero)
    apply squeeze_zero' (Eventually.of_forall fun n => show 0 ≤ (z n).load by
      unfold Volume.load; positivity) _ h₁
    filter_upwards [t.eventually (lt_mem_nhds zero_lt_one)] with n pos
    exact (le_div_iff₀' pos).mpr ((e n).variation (p n) (f n))
  rintro ⟨h,strong⟩
  choose p sorted using fun n i => ((z n).probe i).load
  let f := fun n => (e n).decoder (p n)
  let u := fun n => (e n).flag (p n) (f n)
  have t : Tendsto (fun n => (u n).c) atTop (𝓝 1) := by
    have eq (n) : (u n).c = (e n).available (p n) := (e n).optimal _
    simp_rw [eq]
    have left := (tendsto_const_nhds (x := (1:ℝ))).sub (Volume.small z h)
    rw [sub_zero] at left
    exact tendsto_of_tendsto_of_tendsto_of_le_of_le left tendsto_const_nhds
      (fun n => sub_le_comm.mp ((e n).cover (p n) (sorted n)))
      (fun n => ((e n).limits _).2.1)
  exact ⟨p,f,(Flag.decoded u s).mpr (s.matching strong t)⟩

end Signal
end
end D0.Independent
