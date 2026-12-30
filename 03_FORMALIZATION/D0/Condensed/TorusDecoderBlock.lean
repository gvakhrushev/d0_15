import D0.Condensed.RecordTransfer

/-!
# Future blocks on the two-sided golden shift

All and only length-h binary strings avoiding 11 are included. The finite
label is allowed to see this block. Its extension by zeros serves to compute
the cut and its rank, without selecting an actual past or an actual tail.
-/

namespace D0.Condensed.TorusDecoder

open Records TwoSidedGoldenSFT
open scoped goldenRatio

abbrev Word := TwoSidedGoldenSFT

def future (w : Word) : GoldenSFT :=
  ⟨fun i => w.val i, fun i hi => by simpa using w.property i hi⟩

def raw (w : Word) : History := parse (future w)

def V (h : ℕ) := { u : Fin h → Bool //
  ∀ i j : Fin h, i.val + 1 = j.val → u i = true → u j = false }

def takeBits (h : ℕ) (u : GoldenSFT) : V h :=
  ⟨fun i => u.val i, fun i j e hi => by
    change u.val j.val = false
    rw [← e]
    exact u.property i hi⟩

def block (h : ℕ) (w : Word) : V h := takeBits h (future w)

theorem block_apply (h : ℕ) (w : Word) (j : Fin h) :
    (block h w).val j = w.val j.val := rfl

variable {h : ℕ}

def extend (v : V h) : GoldenSFT :=
  ⟨fun i => if hi : i < h then v.val ⟨i,hi⟩ else false, by
    intro i e
    dsimp only at e ⊢
    split
    · next hi =>
      have lt : i < h := by omega
      rw [dif_pos lt] at e
      exact v.property ⟨i,lt⟩ ⟨i+1,hi⟩ rfl e
    · rfl⟩

@[simp] theorem take_extend (v : V h) : takeBits h (extend v) = v := by
  apply Subtype.ext
  funext i
  simp [takeBits, extend]

theorem take_iff (u v : GoldenSFT) :
    takeBits h u = takeBits h v ↔ Agree h u.val v.val := by
  constructor
  · intro eq i hi
    exact congrFun (congrArg Subtype.val eq) ⟨i,hi⟩
  · intro a
    exact Subtype.ext (funext fun j => a j j.isLt)

theorem cut_iff (u v : GoldenSFT) :
    cut h (parse u) = cut h (parse v) ↔ takeBits h u = takeBits h v := by
  rw [cut_eq_iff_tape, tape_parse, tape_parse, take_iff]

theorem block_iff (w v : Word) :
    block h w = block h v ↔ cut h (raw w) = cut h (raw v) :=
  (cut_iff _ _).symm

def unpack (v : V h) : List Bool := cut h (parse (extend v))

theorem unpack_take (u : GoldenSFT) : unpack (takeBits h u) = cut h (parse u) :=
  (cut_iff _ _).mpr (take_extend _)

@[simp] theorem unpack_block (w : Word) : unpack (block h w) = cut h (raw w) :=
  unpack_take _

theorem unpack_inj : Function.Injective (unpack (h := h)) := by
  intro u v e
  simpa only [take_extend] using (cut_iff (h := h) (extend u) (extend v)).mp e

/-- The same zero-based rank as in the A ↦ 0, B ↦ 10 cut tree. -/
def idx (v : V h) : ℕ := rank h (unpack v)

@[simp] theorem idx_take (u : GoldenSFT) :
    idx (takeBits h u) = index h (parse u) := by rw [idx, unpack_take]; rfl

@[simp] theorem idx_block (w : Word) : idx (block h w) = index h (raw w) :=
  idx_take _

theorem idx_lt (v : V h) : idx v < count h := index_lt h (parse (extend v))

theorem idx_inj : Function.Injective (idx (h := h)) := by
  intro u v e
  apply unpack_inj
  exact (index_eq_iff _ _ _).mp e

theorem idx_exists (i : ℕ) (hi : i < count h) : ∃ v : V h, idx v = i := by
  obtain ⟨s,hs⟩ := index_onto h i hi
  exact ⟨takeBits h (code s), by rw [idx_take, parse_code, hs]⟩

noncomputable def blocks (h : ℕ) : V h ≃ Fin (count h) :=
  Equiv.ofBijective (fun v => ⟨idx v,idx_lt v⟩)
    ⟨fun _ _ e => idx_inj (congrArg Fin.val e), fun j => by
      obtain ⟨v,hv⟩ := idx_exists j j.isLt
      exact ⟨v, Fin.ext hv⟩⟩

theorem card_blocks (h : ℕ) : Nat.card (V h) = Nat.fib (h+2) := by
  rw [Nat.card_congr (blocks h), Nat.card_eq_fintype_card, Fintype.card_fin]
  rfl

/-- Every actually decoded block answers all the original finite programs. -/
theorem run_block (w : Word) (q : Commands) :
    wordReader.profile (unpack (block h w)) q () = source.profile (h,raw w) q () :=
  run_decoded (unpack_block _) _

theorem profile_iff (w v : Word) :
    source.profile (h,raw w) = source.profile (h,raw v) ↔ block h w = block h v := by
  rw [profile_eq_iff, block_iff]

theorem p_raw (w : Word) : z (raw w) = r * posCoord w := by
  unfold z raw
  rw [code_parse, signal_eq_tsum]
  rfl

end D0.Condensed.TorusDecoder
