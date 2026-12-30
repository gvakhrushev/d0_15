import D0.Condensed.TorusDecoderDescent

/-!
# Refinement and the failure of an unlabelled inverse

The compatible discrete readings determine exactly the future. We also
use the zero-past family to rule out any nonconstant table of a finite
future block descending through the point alone. A fixed discrete
register continuous on this family cannot recover all future horizons.
-/

namespace D0.Condensed.TorusDecoder

open Records TwoSidedGoldenSFT
open scoped goldenRatio

noncomputable section

variable {k h H : ℕ}

def restrict (k : ℕ) (v : V h) : V k := takeBits k (extend v)

theorem restrict_block (le : k ≤ h) (w : Word) :
    restrict k (block h w) = block k w := by
  unfold restrict block
  apply (cut_iff _ _).mp
  exact coarsen le ((cut_iff _ _).mpr (take_extend _))

def data (h : ℕ) (w : Word) := (tag (block h w), torusCode w)
abbrev Level (h : ℕ) := ↥(Set.range (data h))
def level (h : ℕ) : Word → Level h := Set.rangeFactorization (data h)

theorem level_surj (h : ℕ) : Function.Surjective (level h) := by
  rintro ⟨_,w,rfl⟩
  exact ⟨w,rfl⟩

def project (le : k ≤ h) (x : Level h) : Level k :=
  ⟨(tag (restrict k (decoder h x.val.1 x.val.2)), x.val.2), by
    obtain ⟨w,rfl⟩ := level_surj h x
    exact ⟨w,Prod.ext (congrArg tag
      ((congrArg (restrict k) (decode_exact h w)).trans (restrict_block le w)).symm) rfl⟩⟩

theorem project_level (le : k ≤ h) (w : Word) : project le (level h w) = level k w := by
  apply Subtype.ext
  exact Prod.ext (congrArg tag
    ((congrArg (restrict k) (decode_exact h w)).trans (restrict_block le w))) rfl

theorem project_self (x : Level h) : project le_rfl x = x := by
  obtain ⟨w,rfl⟩ := level_surj h x
  exact project_level _ w

theorem project_comp (le : k ≤ h) (lt : h ≤ H) (x : Level H) :
    project le (project lt x) = project (le.trans lt) x := by
  obtain ⟨w,rfl⟩ := level_surj H x
  rw [project_level, project_level, project_level]

theorem levels_iff (w v : Word) :
    (∀ h, level h w = level h v) ↔ torusCode w = torusCode v ∧ future w = future v := by
  constructor
  · intro e
    refine ⟨congrArg (fun p : Level 0 => p.val.2) (e 0), Subtype.ext ?_⟩
    funext i
    have d := congrArg (fun p : Level (i+1) => decoder (i+1) p.val.1 p.val.2) (e (i+1))
    have b : block (i+1) w = block (i+1) v :=
      (decode_exact _ _).symm.trans (d.trans (decode_exact _ _))
    exact (take_iff _ _).mp b i (by omega)
  · rintro ⟨eq,e⟩ h
    apply Subtype.ext
    change data h w = data h v
    rw [data, data, block, block, eq, e]

def fromRaw (s : History) := zeroPast (code s)

@[simp] theorem raw_fromRaw (s : History) : raw (fromRaw s) = s := by
  rw [raw, fromRaw, zeroPast_future, parse_code]

theorem equal_plane {s t : History} (e : z s = z t) :
    codePoint (fromRaw s) = codePoint (fromRaw t) := by
  have hp : posCoord (fromRaw s) = posCoord (fromRaw t) := by
    apply mul_left_cancel₀ r_pos.ne'
    rw [← p_raw, ← p_raw, raw_fromRaw, raw_fromRaw, e]
  have hq : negCoord (fromRaw s) = negCoord (fromRaw t) := by simp [fromRaw]
  simp only [codePoint, hp, hq]

theorem adjacent_conflict {a b : V h} (e : idx a + 1 = idx b) : Collide a b := by
  let s := parse (extend a)
  let t := parse (extend b)
  let x := prepend (cut h s) allB
  let y := prepend (cut h t) allA
  have same : z x = z y := adjacent (h := h) (s := s) (t := t) e
  refine ⟨fromRaw x,fromRaw y,?_,?_,congrArg toTorus2 (equal_plane same)⟩
  · apply unpack_inj
    rw [unpack_block, raw_fromRaw]
    exact cut_prepend h s allB
  · apply unpack_inj
    rw [unpack_block, raw_fromRaw]
    exact cut_prepend h t allA

theorem point_only {A : Type*} (f : V h → A) :
    (∃! g : Torus2 → A, ∀ w, g (torusCode w) = f (block h w)) ↔
      ∀ a b, f a = f b := by
  constructor
  · rintro ⟨g,hg,-⟩
    have step {a b : V h} (e : idx a + 1 = idx b) : f a = f b := by
      obtain ⟨w,v,rfl,rfl,eq⟩ := adjacent_conflict e
      rw [← hg, ← hg, eq]
    obtain ⟨a,ha⟩ := idx_exists (h := h) 0 ((Nat.zero_le _).trans_lt (index_lt h allA))
    have chain (n : ℕ) (u : V h) (hu : idx u = n) : f a = f u := by
      induction n generalizing u with
      | zero => rw [idx_inj (ha.trans hu.symm)]
      | succ n ih =>
        obtain ⟨v,hv⟩ := idx_exists (h := h) n (by have := idx_lt u; omega)
        exact (ih v hv).trans (step (by omega))
    exact fun u v => (chain _ u rfl).symm.trans (chain _ v rfl)
  · intro hc
    exact two_verifier_equalizer_descent torusCode torusCode_surjective
      (fun w => f (block h w)) (fun _ _ _ => hc _ _)

theorem no_fixed_tag {T : Type} [TopologicalSpace T] [DiscreteTopology T]
    (b : Word → T) (hb : Continuous (fun s => b (fromRaw s))) :
    ¬ ∀ h, ∃ d : T → Torus2 → V h, ∀ w, d (b w) (torusCode w) = block h w := by
  intro hd
  apply no_continuous_label _ hb
  intro s t he
  have eq : torusCode (fromRaw s) = torusCode (fromRaw t) :=
    congrArg toTorus2 (equal_plane (congrArg Prod.fst he))
  have e : b (fromRaw s) = b (fromRaw t) := congrArg Prod.snd he
  funext n
  obtain ⟨d,hD⟩ := hd (2*(n+1))
  have same : block (2*(n+1)) (fromRaw s) = block (2*(n+1)) (fromRaw t) := by
    rw [← hD, ← hD, e, eq]
  have hc := (block_iff _ _).mp same
  rw [raw_fromRaw,raw_fromRaw] at hc
  exact agree_of_cut (n+1) _ le_rfl hc n (by omega)

/-- The opposite direction on the same point is available for the *coded*
step. This is the map A(x,y)=(y,x+y), without any reversal of time. -/
theorem coded_step (h : ℕ) (w : Word) :
    decoder h (tag (block h (shift w))) (torusCatMap (torusCode w)) = block h (shift w) := by
  rw [torusCatMap_torusCode]
  exact decode_exact _ _

end

end D0.Condensed.TorusDecoder
