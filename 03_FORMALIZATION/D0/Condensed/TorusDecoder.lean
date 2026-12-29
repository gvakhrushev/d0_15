import D0.Condensed.TorusDecoderJoint
import D0.Condensed.TorusDecoderLoss
import D0.Condensed.TorusDecoderRate
import D0.Condensed.TorusDecoderReadout

/-!
# Recovery of the observable future on the D0 archive

The observer receives a known horizon, an exact tag of the block and a
point of the quotient. The actual past and continuation can be arbitrary.
At a fixed horizon it suffices to match the visible block, even when the
two full histories differ. The archive action is checked at that horizon.
-/

namespace D0.Condensed.TorusDecoder

open Records TwoSidedGoldenSFT
open scoped goldenRatio

open D0.Foundation

noncomputable section

variable {h K : ℕ} {T : Type} {U : D0Continuum → D0Continuum}

def archiveBlock (h : ℕ) (x : D0Continuum) := takeBits h (code (beta x))

theorem archive_unpack (h : ℕ) (x : D0Continuum) :
    unpack (archiveBlock h x) = cut h (beta x) := by
  rw [archiveBlock, unpack_take, parse_code]

theorem archive_word (x : D0Continuum) :
    ∃ w, negCoord w = 0 ∧ ∀ h, block h w = archiveBlock h x :=
  ⟨zeroPast (code (beta x)), zeroPast_q _, fun _ => by rw [block, zeroPast_future]; rfl⟩

theorem archive_of_word (h : ℕ) (w : Word) :
    block h w = archiveBlock h (embed (raw w)) := by
  rw [archiveBlock, beta_embed, raw, code_parse]; rfl

/-- Exact check of the physical interface retained in the application. -/
theorem compatible_iff (law : VisibleDeletion U h) (x : D0Continuum) (w : Word) :
    block h w = archiveBlock h x ↔
      ∀ q, wordReader.profile (unpack (block h w)) q () = (archiveSource U).profile (h,x) q () := by
  rw [← unpack_inj.eq_iff, archive_unpack, unpack_block, ← profile_eq_iff]
  constructor
  · intro e q
    rw [(sameAnswers_iff U h).mpr law x q, ← e]
    exact run_decoded rfl q
  · intro e
    funext q t
    cases t
    exact (run_decoded (h := h) (s := raw w) rfl q).symm.trans
      ((e q).trans ((sameAnswers_iff U h).mpr law x q))

def Programs (U : D0Continuum → D0Continuum) (b : V h → T) (R : Word → Torus2 → Prop) : Prop :=
  ∃ F : T → Torus2 → Commands → Answer, ∀ x w y, block h w = archiveBlock h x → R w y →
    ∀ q, F (b (archiveBlock h x)) y q = (archiveSource U).profile (h,x) q ()

theorem run_archive {b : V h → T} {R : Word → Torus2 → Prop} {d : T → Torus2 → V h}
    (law : VisibleDeletion U h) (hd : Reads b R d)
    (x : D0Continuum) (w : Word) (y : Torus2) (hw : block h w = archiveBlock h x)
    (hy : R w y) (q : Commands) :
    wordReader.profile (unpack (d (b (archiveBlock h x)) y)) q () =
      (archiveSource U).profile (h,x) q () := by
  rw [← hw, hd w y hy]
  exact (compatible_iff law x w).mp hw q

/-- The decoder criterion is also necessary even if only answers are requested.
The section of the actual archive realizes every witness to a collision. -/
theorem programs_iff_reads (law : VisibleDeletion U h) (b : V h → T)
    (R : Word → Torus2 → Prop) :
    Programs U b R ↔ ∃ d, Reads b R d := by
  constructor
  · rintro ⟨F,hF⟩
    have pass (w : Word) (y : Torus2) (hy : R w y) (q : Commands) :
        F (b (block h w)) y q = source.profile (h,raw w) q () := by
      have he := archive_of_word h w
      have e := hF _ w y he hy q
      rwa [← he, (sameAnswers_iff U h).mpr law _ q, beta_embed] at e
    apply reads_iff_safe.mpr
    intro w v y hw hv eq
    apply (profile_iff w v).mp
    funext q t
    cases t
    rw [← pass w y hw q, ← pass v y hv q, eq]
  · rintro ⟨d,hd⟩
    exact ⟨fun i y q => wordReader.profile (unpack (d i y)) q (),run_archive law hd⟩

theorem exact_archive (law : VisibleDeletion U h) (x : D0Continuum) (w : Word)
    (hw : block h w = archiveBlock h x) (q : Commands) :
    wordReader.profile (unpack (decoder h (tag (archiveBlock h x)) (torusCode w))) q () =
      (archiveSource U).profile (h,x) q () :=
  run_archive law (exact_reads h) x w _ hw rfl q

theorem noisy_archive (law : VisibleDeletion U h) (hh : 5 ≤ h) {ε : ℝ} (he : 0 ≤ ε)
    (lt : 2*ε < r^(h+1)) (x : D0Continuum) (w : Word) (y : Torus2)
    (hw : block h w = archiveBlock h x) (hy : Near ε (torusCode w) y) (q : Commands) :
    wordReader.profile (unpack (decoder h (tag (archiveBlock h x)) y)) q () =
      (archiveSource U).profile (h,x) q () :=
  run_archive law (b := tag) (R := Error ε) (d := decoder h)
    (decode_noisy hh he lt) x w y hw hy q

/-- Discharge the action hypothesis on the explicit clipped archive update. -/
theorem clipped_application (h : ℕ) :
    Programs (clipped h) (tag (h := h)) (Allowed h) :=
  (programs_iff_reads (clipped_visible h) _ _).mpr ⟨_,decode_allowed h⟩

theorem archive_six (law : VisibleDeletion U 4) :
    (∃ b : V 4 → Fin K, Programs U b Accurate) ↔ 6 ≤ K := by
  constructor
  · rintro ⟨b,hb⟩
    obtain ⟨_,hd⟩ := (programs_iff_reads law b _).mp hb
    exact six_needed hd
  · intro hk
    obtain ⟨b,d,hd⟩ := six_uniform.mpr hk 4 (by decide)
    exact ⟨b,(programs_iff_reads law b _).mpr ⟨d,hd⟩⟩

theorem archive_sharp_for_tag (law : VisibleDeletion U h) (hh : 5 ≤ h)
    {ε : ℝ} (he : 0 ≤ ε) :
    Programs U (tag (h := h)) (Error ε) ↔ 2*ε < r^(h+1) :=
  (programs_iff_reads law tag _).trans (sharp_for_tag hh he)

theorem archive_precision_cap (law : VisibleDeletion U h) {b : V h → Fin K} {ε : ℝ}
    (ok : Programs U b (Error ε)) (hk : 0 < K) (ho : 1 < occupancy h K) :
    2*ε < φ^2 / (Real.sqrt 5 * ((occupancy h K - 1 : ℕ) : ℝ)) :=
  precision_cap ((programs_iff_reads law _ _).mp ok) hk ho


/-- An actual survivor of the finite nine-lift search executes the requested
archive commands. No exact representative is passed to the observer. -/
theorem finite_archive (law : VisibleDeletion U h) (hh : 0 < h)
    {ε : ℝ} (hc : Calibrated h ε) {a : ℝ × ℝ} (ha : UnitSquare a)
    {x : D0Continuum} {w : Word} (hw : block h w = archiveBlock h x)
    (he : Near ε (torusCode w) (toTorus2 a)) {u : V h}
    (ht : tag u = tag (archiveBlock h x)) (hit : ∃ m n, Nine m n ∧ Test ε a m n u)
    (q : Commands) :
    wordReader.profile (unpack u) q () = (archiveSource U).profile (h,x) q () := by
  rw [← hw] at ht
  rw [(finite_readout hh hc ha he u).mp ⟨ht,hit⟩]
  exact (compatible_iff law x w).mp hw q

/-- Two constants independent of h, for the same archive programs. -/
theorem archive_scale (law : VisibleDeletion U h) (hh : 5 ≤ h) :
    Programs U (tag (h := h)) (Error ((r/4)*r^h)) ∧
    ∀ ε : ℝ, 0 ≤ ε → ∀ b : V h → Fin 6, Programs U b (Error ε) →
      ε < (φ^2*6/Real.sqrt 5)*r^h := by
  obtain ⟨a,b⟩ := six_scale hh
  exact ⟨(programs_iff_reads law _ _).mpr a, fun ε he t ok =>
    b ε he t ((programs_iff_reads law _ _).mp ok)⟩

end

end D0.Condensed.TorusDecoder
