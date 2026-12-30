import D0.Condensed.TorusDecoderFour
import D0.Condensed.LightVerificationSheaf

/-!
# Descent of the future block and one decoder for all allowed errors

First the exact conflict criterion for an arbitrary tag alphabet. Then
one six-valued block tag and one decoder for each public horizon. It does
not receive a noise radius. Off the image the default is the zero block.
-/

namespace D0.Condensed.TorusDecoder

open Records TwoSidedGoldenSFT
open scoped goldenRatio

variable {h : ℕ} {T : Type}

/-- R describes all admissible reports, including adversarial errors. -/
def Trial (R : Word → Torus2 → Prop) := { t : Word × Torus2 // R t.1 t.2 }

noncomputable def report (b : V h → T) (R : Word → Torus2 → Prop) (t : Trial R) :
    T × Torus2 := (b (block h t.val.1), t.val.2)

def Safe (b : V h → T) (R : Word → Torus2 → Prop) : Prop :=
  ∀ w v y, R w y → R v y → b (block h w) = b (block h v) → block h w = block h v

def Reads (b : V h → T) (R : Word → Torus2 → Prop) (d : T → Torus2 → V h) : Prop :=
  ∀ w y, R w y → d (b (block h w)) y = block h w

variable {b : V h → T} {R : Word → Torus2 → Prop}

theorem safe_of_reads {d : T → Torus2 → V h} (hd : Reads b R d) : Safe b R := by
  intro w v y hw hv eq
  rw [← hd w y hw, ← hd v y hv, eq]

/-- Apply the owned equalizer theorem to the image, not to an assumed
surjection onto all tag-point pairs. -/
theorem descent (hs : Safe b R) :
    ∃! f : Set.range (report b R) → V h, ∀ t : Trial R,
      f (Set.rangeFactorization (report b R) t) = block h t.val.1 := by
  apply two_verifier_equalizer_descent
  · rintro ⟨_,t,rfl⟩
    exact ⟨t,rfl⟩
  · rintro ⟨⟨w,y⟩,hw⟩ ⟨⟨v,t⟩,hv⟩ he
    have e : (b (block h w),y) = (b (block h v),t) := congrArg Subtype.val he
    obtain ⟨eq,rfl⟩ := Prod.mk.inj e
    exact hs w v y hw hv eq

noncomputable def onImage (hs : Safe b R) : Set.range (report b R) → V h :=
  Classical.choose (descent hs).exists

noncomputable def total (hs : Safe b R) (i : T) (y : Torus2) : V h := by
  classical
  exact if e : (i,y) ∈ Set.range (report b R) then onImage hs ⟨(i,y),e⟩
    else takeBits h (code allA)

theorem reads_total (hs : Safe b R) : Reads b R (total hs) := by
  intro w y hw
  let t : Trial R := ⟨(w,y),hw⟩
  have mem : (b (block h w),y) ∈ Set.range (report b R) := ⟨t,rfl⟩
  rw [total, dif_pos mem]
  exact Classical.choose_spec (descent hs).exists t

theorem reads_iff_safe : (∃ d, Reads b R d) ↔ Safe b R :=
  ⟨fun ⟨_,hd⟩ => safe_of_reads hd,fun hs => ⟨_,reads_total hs⟩⟩

def Accurate (w : Word) (y : Torus2) := y = torusCode w

def Proper (b : V h → T) : Prop :=
  ∀ u v, Collide u v → b u = b v → u = v

theorem exact_iff : (∃ d, Reads b Accurate d) ↔ Proper b := by
  rw [reads_iff_safe]
  constructor
  · rintro hs _ _ ⟨w,v,rfl,rfl,he⟩ hb
    exact hs w v (torusCode w) rfl he hb
  · intro hp w v y hw hv he
    exact hp _ _ ⟨w,v,rfl,rfl,(Eq.symm hw).trans hv⟩ he

/-- Pairwise robustness criterion for *any* block tag and closed tolerance. -/
def Error (ε : ℝ) (w : Word) (y : Torus2) : Prop := Near ε (torusCode w) y

theorem robust_iff (ε : ℝ) : (∃ d, Reads b (Error ε) d) ↔
    ∀ w v, b (block h w) = b (block h v) →
      Near (2*ε) (torusCode w) (torusCode v) → block h w = block h v := by
  rw [reads_iff_safe]
  constructor
  · intro hs w v he e
    obtain ⟨y,a,c⟩ := midpoint_iff.mp e
    exact hs w v y a c he
  · intro hs w v y a c he
    exact hs w v he (midpoint_iff.mpr ⟨y,a,c⟩)

theorem six_needed {K : ℕ} {b : V 4 → Fin K} {d : Fin K → Torus2 → V 4}
    (hd : Reads b Accurate d) : 6 ≤ K := by
  have hp := exact_iff.mp ⟨d,hd⟩
  have inj : Function.Injective (b ∘ clique) := by
    intro i j e
    by_contra ne
    exact ne (clique_inj (hp _ _ (clique_pair ne) e))
  simpa using Fintype.card_le_of_injective _ inj

def Allowed (h : ℕ) (w : Word) (y : Torus2) : Prop :=
  if 5 ≤ h then ∃ ε, 0 ≤ ε ∧ 2*ε < r^(h+1) ∧ Error ε w y else Accurate w y

theorem exact_allowed (h : ℕ) (w : Word) : Allowed h w (torusCode w) := by
  unfold Allowed
  split
  · exact ⟨0,le_rfl,by rw [mul_zero]; exact pow_pos r_pos _,near_zero.mpr rfl⟩
  · rfl

theorem six_safe (h : ℕ) : Safe (tag (h := h)) (Allowed h) := by
  intro w v y hw hv he
  unfold Allowed at hw hv
  by_cases hh : 5 ≤ h
  · rw [if_pos hh] at hw hv
    obtain ⟨a,-,ha,ea⟩ := hw
    obtain ⟨c,-,hc,ec⟩ := hv
    by_contra ne
    exact large_separation hh he ne (show a+c < r^(h+1) by linarith)
      (Near.add ea (Near.symm ec))
  · rw [if_neg hh] at hw hv
    by_cases h4 : h = 4
    · subst h
      exact four_unique he ((Eq.symm hw).trans hv)
    · apply idx_inj
      have ht := congrArg Fin.val he
      simpa only [tag, tagNat, if_pos (show h < 4 by omega)] using ht

noncomputable def decoder (h : ℕ) : Fin 6 → Torus2 → V h := total (six_safe h)

theorem decode_allowed (h : ℕ) : Reads tag (Allowed h) (decoder h) := reads_total (six_safe h)

theorem decode_exact (h : ℕ) (w : Word) :
    decoder h (tag (block h w)) (torusCode w) = block h w :=
  decode_allowed h w _ (exact_allowed h w)

theorem decode_noisy (hh : 5 ≤ h) {ε : ℝ} (he : 0 ≤ ε) (lt : 2*ε < r^(h+1))
    (w : Word) (y : Torus2) (hy : Near ε (torusCode w) y) :
    decoder h (tag (block h w)) y = block h w := by
  apply decode_allowed
  rw [Allowed, if_pos hh]
  exact ⟨ε,he,lt,hy⟩

theorem exact_reads (h : ℕ) : Reads tag Accurate (decoder h) := by
  intro w y hy
  rw [show y = torusCode w from hy]
  exact decode_exact _ _

theorem exact_descent (h : ℕ) :
    ∃! f : Set.range (report (tag (h := h)) Accurate) → V h, ∀ t : Trial Accurate,
      f (Set.rangeFactorization (report tag Accurate) t) = block h t.val.1 :=
  descent (safe_of_reads (exact_reads h))

theorem six_uniform {K : ℕ} :
    (∀ h : ℕ, 1 ≤ h → ∃ b : V h → Fin K, ∃ d, Reads b Accurate d) ↔ 6 ≤ K := by
  constructor
  · intro hs
    obtain ⟨_,_,hd⟩ := hs 4 (by decide)
    exact six_needed hd
  · intro hk h _
    let i : Fin 6 ↪ Fin K := Fin.castLEEmb hk
    refine ⟨i ∘ tag, exact_iff.mpr ?_⟩
    intro u v e he
    exact (exact_iff.mp ⟨_,exact_reads h⟩) u v e (i.injective he)


end D0.Condensed.TorusDecoder
