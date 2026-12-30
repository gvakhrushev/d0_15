import D0.Condensed.TorusDecoderRefinement
import Mathlib.Logic.Equiv.Fin.Basic

/-!
# One fixed, possibly discontinuous register

Change one observation rule. The sender may inspect the entire future once.
All horizons must then use the very same digital record. The exact point is
enough with a six-valued discontinuous selector. Even an unrestricted finite
register fails at all sufficiently large horizons with any positive tolerance.
-/

namespace D0.Condensed.TorusDecoder

open Records TwoSidedGoldenSFT
open scoped goldenRatio

noncomputable section

variable {h H K : ℕ} {ε : ℝ}

/-- A selector on the whole future, with no dependence on the past. -/
def globalTag (s : History) : Fin 6 :=
  ⟨2 * group (takeBits 5 (code s)) + (selectorBit s).toNat, by
    have aux : (selectorBit s).toNat ≤ 1 := by cases selectorBit s <;> decide
    unfold group
    split_ifs <;> omega⟩

theorem global_injective {w v : Word} (eq : torusCode w = torusCode v)
    (e : globalTag (raw w) = globalTag (raw v)) : raw w = raw v := by
  have he := congrArg Fin.val e
  change 2 * group (takeBits 5 (code (raw w))) + (selectorBit (raw w)).toNat =
    2 * group (takeBits 5 (code (raw v))) + (selectorBit (raw v)).toNat at he
  have hc (s : Word) : code (raw s) = future s := code_parse _
  rw [hc,hc] at he
  have pair : group (block 5 w) = group (block 5 v) ∧
      selectorBit (raw w) = selectorBit (raw v) := by
    unfold block
    cases a : selectorBit (raw w) <;> cases b : selectorBit (raw v) <;>
      rw [a,b] at he <;> simp only [Bool.toNat_false, Bool.toNat_true] at he <;>
      first | exact ⟨by omega,rfl⟩ | omega
  have ins := same_group (by decide) pair.1
  have hp := inside_excludes ins (exact_shifts eq)
    (by rw [sub_self,abs_zero]; exact pow_pos r_pos _)
    (by rw [sub_self,abs_zero]; exact (pow_pos r_pos _).le)
  have hz : z (raw w) = z (raw v) := by rw [p_raw,p_raw,sub_eq_zero.mp hp]
  exact selector_injective (Prod.ext hz pair.2)

def globalRead (i : Fin 6) (y : Torus2) : History :=
  letI : Nonempty Word := ⟨fromRaw allA⟩
  raw (Function.invFun (fun w : Word => (globalTag (raw w),torusCode w)) (i,y))

theorem global_exact (w : Word) : globalRead (globalTag (raw w)) (torusCode w) = raw w := by
  letI : Nonempty Word := ⟨fromRaw allA⟩
  let f := fun v : Word => (globalTag (raw v),torusCode v)
  obtain ⟨a,b⟩ := Prod.mk.inj (show f (Function.invFun f (f w)) = f w from
    Function.invFun_eq ⟨w,rfl⟩)
  exact global_injective b a

theorem global_block (h : ℕ) (w : Word) :
    takeBits h (code (globalRead (globalTag (raw w)) (torusCode w))) = block h w := by
  rw [global_exact, raw, code_parse]
  rfl

theorem global_discontinuous : ¬ Continuous globalTag := by
  intro hc
  have e : Continuous (fun s => globalTag (raw (fromRaw s))) := by simpa using hc
  apply no_fixed_tag (fun w => globalTag (raw w)) e
  exact fun h => ⟨fun i y => takeBits h (code (globalRead i y)),global_block h⟩

theorem prepend_append (u v : List Bool) (s : History) :
    prepend (u ++ v) s = prepend u (prepend v s) := by
  induction u <;> simp_all [prepend]

theorem next_symbol (u : List Bool) (s : History) : prepend u s u.length = s 0 := by
  induction u with
  | nil => rfl
  | cons a u ih => exact ih

/-- Some colour meets every subcylinder of a cylinder. No regularity of the
colouring is required. Otherwise avoid its colours one by one. -/
theorem dense_colour (b : History → Fin K) :
    ∃ (u : List Bool) (i : Fin K), ∀ v : List Bool, ∃ s, b (prepend u (prepend v s)) = i := by
  by_contra! missing
  have avoid (S : Finset (Fin K)) : ∃ u, ∀ s, b (prepend u s) ∉ S := by
    induction S using Finset.induction_on with
    | empty => exact ⟨[],fun _ => Finset.notMem_empty _⟩
    | @insert i S _ ih =>
      obtain ⟨u,hu⟩ := ih
      obtain ⟨v,hv⟩ := missing u i
      refine ⟨u++v,fun s => ?_⟩
      rw [prepend_append,Finset.mem_insert]
      exact fun h => h.elim (hv s) (hu _)
  obtain ⟨u,hu⟩ := avoid Finset.univ
  exact hu allA (Finset.mem_univ _)

theorem zeroPast_near {s t : History} (he : 0 ≤ ε) (hz : |z s - z t| ≤ r*ε) :
    Near ε (torusCode (fromRaw s)) (torusCode (fromRaw t)) := by
  have hz' : |z (raw (fromRaw s)) - z (raw (fromRaw t))| ≤ r*ε := by simpa using hz
  rw [p_raw,p_raw,← mul_sub,abs_mul,abs_of_pos r_pos] at hz'
  have e := (mul_le_mul_iff_right₀ r_pos).mp hz'
  have hd : 0 < Real.sqrt 5 := by positivity
  have hs : φ ≤ Real.sqrt 5 := by linarith [root_sum,r_pos]
  have hs' := mul_le_mul_of_nonneg_right hs he
  apply (near_mk _ (codePoint (fromRaw s)) (codePoint (fromRaw t))).mpr
  refine ⟨0,0,?_,?_⟩ <;> simp only [codePoint,fromRaw,zeroPast_q,mul_zero,sub_zero,
    add_zero,Int.cast_zero,← sub_div,abs_div,abs_of_pos hd,div_le_iff₀ hd]
  · exact e.trans (le_mul_of_one_le_right he (Real.one_lt_goldenRatio.le.trans hs))
  · rw [← mul_sub,abs_mul,abs_of_pos Real.goldenRatio_pos]
    exact (mul_le_mul_of_nonneg_left e Real.goldenRatio_pos.le).trans
      (hs'.trans_eq (mul_comm _ _))

theorem prefix_near (u : List Bool) {n : ℕ} {s t : History}
    (hc : cut n s = cut n t) (he : 0 ≤ ε) (le : r^n ≤ r*ε) :
    Near ε (torusCode (fromRaw (prepend u s))) (torusCode (fromRaw (prepend u t))) := by
  have hs := z_mem n s
  rw [hc] at hs
  have gap : |z s - z t| ≤ r^n := delta_bound hs (z_mem n t) (by
    rw [hi_eq,add_sub_cancel_left]
    exact pow_le_pow_of_le_one r_pos.le r_lt.le (cut_weight n t).1)
  apply zeroPast_near he
  rw [cylinder_affine, cylinder_affine, add_sub_add_left_eq_sub, ← mul_sub,abs_mul,
    abs_of_pos (pow_pos r_pos _)]
  exact (mul_le_of_le_one_left (abs_nonneg _) (pow_le_one₀ r_pos.le r_lt.le)).trans
    (gap.trans le)

/-- At any specified positive error, each boundary letter can be approximated
inside the chosen colour, keeping a common observed point. -/
theorem approach {b : History → Fin K} {u : List Bool} {i : Fin K}
    (dense : ∀ v : List Bool, ∃ s, b (prepend u (prepend v s)) = i)
    (he : 0 < ε) (s : History) :
    ∃ t, b t = i ∧ t u.length = s 0 ∧
      Near ε (torusCode (fromRaw t)) (torusCode (fromRaw (prepend u s))) := by
  obtain ⟨n,hn⟩ := exists_pow_lt_of_lt_one (mul_pos r_pos he) r_lt
  obtain ⟨t,ht⟩ := dense (cut (n+2) s)
  have same := cut_prepend (n+2) s t
  refine ⟨_,ht,?_,prefix_near u same he.le ?_⟩
  · rw [next_symbol]
    exact agree_of_cut 1 (n+2) (by omega) same 0 (by decide)
  · exact (pow_le_pow_of_le_one r_pos.le r_lt.le (show n ≤ n+2 by omega)).trans hn.le

/-- An error collision at *each* sufficiently large depth, for every
finite fixed record, even if the record may depend on the entire past. -/
theorem fixed_failure (b : Word → Fin K) :
    ∃ N, ∀ h ≥ N, ∀ ε : ℝ, 0 < ε → ∃ w v y,
      b w = b v ∧ Error ε w y ∧ Error ε v y ∧ block h w ≠ block h v := by
  obtain ⟨u,i,dense⟩ := dense_colour (fun s => b (fromRaw s))
  refine ⟨2*(u.length+1),?_⟩
  intro h hh ε he
  obtain ⟨s,bs,as',es⟩ := approach (b := fun t => b (fromRaw t))
    (u := u) (i := i) dense he (put true allB)
  obtain ⟨t,bt,at',et⟩ := approach (b := fun t => b (fromRaw t))
    (u := u) (i := i) dense he (put false allA)
  have same : z (prepend u (put true allB)) = z (prepend u (put false allA)) := by
    rw [cylinder_affine,cylinder_affine,z_A,z_B,z_allB,z_allA]
    ring
  have point : torusCode (fromRaw (prepend u (put true allB))) =
      torusCode (fromRaw (prepend u (put false allA))) := congrArg toTorus2 (equal_plane same)
  rw [point] at es
  refine ⟨fromRaw s,fromRaw t,_,bs.trans bt.symm,es,et,?_⟩
  intro eq
  have cuts := (block_iff _ _).mp eq
  rw [raw_fromRaw,raw_fromRaw] at cuts
  have diff := agree_of_cut (u.length+1) h hh cuts u.length (by omega)
  rw [as',at',put_zero,put_zero] at diff
  contradiction

/-- Same record at every horizon. The point may be measured with a
different tolerance at each horizon. -/
def Fixed (ε : ℕ → ℝ) (b : Word → Fin K) : Prop :=
  ∀ h, ∃ d : Fin K → Torus2 → V h, ∀ w y, Error (ε h) w y → d (b w) y = block h w

theorem eventual_exact {δ : ℕ → ℝ} (he : ∀ h, 0 ≤ δ h) {b : Word → Fin K}
    (ok : Fixed δ b) : ∃ N, ∀ h ≥ N, δ h = 0 := by
  obtain ⟨N,fail⟩ := fixed_failure b
  refine ⟨N,fun h hh => ?_⟩
  by_contra ne
  obtain ⟨w,v,y,same,ew,ev,diff⟩ := fail h hh _ (lt_of_le_of_ne (he h) (Ne.symm ne))
  obtain ⟨d,hd⟩ := ok h
  exact diff (by rw [← hd _ _ ew,same,hd _ _ ev])

def combinedTag (H : ℕ) (s : History) : Fin (count H * 6) :=
  finProdFinEquiv (blocks H (takeBits H (code s)),globalTag s)

theorem fixed_from {δ : ℕ → ℝ} (hz : ∀ h ≥ H, δ h = 0) :
    Fixed δ (fun w => combinedTag H (raw w)) := by
  intro h
  rcases lt_or_ge h H with lt | ge
  · refine ⟨fun i _ => restrict h ((blocks H).symm (finProdFinEquiv.symm i).1),?_⟩
    intro w _ _
    simp only [combinedTag,Equiv.symm_apply_apply,raw,code_parse]
    exact restrict_block lt.le w
  · refine ⟨fun i y => takeBits h (code (globalRead (finProdFinEquiv.symm i).2 y)),?_⟩
    intro w y e
    rw [Error,hz h ge,near_zero] at e
    simp only [← e,combinedTag,Equiv.symm_apply_apply]
    exact global_block _ _

end

end D0.Condensed.TorusDecoder
