import D0Four

/- Synchronous -/
namespace D0.Condensed.Exchange.Aligned
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function Reversible TwoSidedGoldenSFT Four Live
open scoped goldenRatio

noncomputable section

/-- Exact start of a command, with no restriction on the remaining past. -/
def Start (w : Word) : Prop := w.val (-1) = false

theorem q_short {w : Word} (a : Start w) : negCoord w ∈ Set.Icc (-(r^2)) r := by
  refine ⟨?_,(q_bounds w).2⟩
  have hb : bit (shiftInv w) 0 = 0 := by simp [bit,shiftInv,show w.val (-1) = false from a]
  have eq := negCoord_shift (shiftInv w)
  rw [shift_shiftInv,hb,mul_zero,zero_add] at eq
  rw [eq]
  nlinarith [mul_le_mul_of_nonneg_left (q_bounds (shiftInv w)).2 r_pos.le]

def splitBit {h : ℕ} (u : V h) := decide (idx (takeBits 4 (extend u)) < 4)

theorem split_on_block {h : ℕ} (hh : 4 ≤ h) (w : Word) :
    splitBit (block h w) = decide (idx (block 4 w) < 4) := by
  have eq : takeBits 4 (extend (block h w)) = block 4 w := by
    apply (take_iff _ _).mpr
    intro i hi
    simp [TorusDecoder.extend,block,takeBits,show i < h by omega]
  rw [splitBit,eq]

theorem halves (w : Word) :
    (idx (block 4 w) < 4 → posCoord w ∈ Set.Icc 0 (1-r^4)) ∧
    (¬ idx (block 4 w) < 4 → posCoord w ∈ Set.Icc (1-r^4) φ) := by
  have bound : idx (block 4 w) < 8 := (idx_lt _).trans_le (by decide)
  let i : Fin 8 := ⟨_,bound⟩
  have box := (bounds_four w i rfl).1
  change (i.val < 4 → _) ∧ (¬ i.val < 4 → _)
  clear_value i
  obtain ⟨l,t⟩ := box
  have a := r_bounds
  have b := r_phi
  have c := r4
  norm_num at a b c
  fin_cases i <;> norm_num [edge] at l t ⊢ <;> constructor <;> linarith

theorem narrow {h : ℕ} (hh : 4 ≤ h) {w v : Word}
    (e : splitBit (block h w) = splitBit (block h v)) :
    |posCoord w - posCoord v| ≤ 1-r^4 := by
  rw [split_on_block hh,split_on_block hh,decide_eq_decide] at e
  by_cases lo : idx (block 4 w) < 4
  · exact delta_bound ((halves w).1 lo) ((halves v).1 (e.mp lo)) (by simp)
  exact delta_bound ((halves w).2 lo) ((halves v).2 (fun x => lo (e.mpr x)))
    (by linarith [r_phi,r4,r_bounds])

theorem narrow_shift {m n : ℤ} (left : |r*m+n| < 1) (right : |φ*m-n| < φ) :
    m = 0 ∧ n = 0 := by
  rw [abs_lt] at left right
  have m0 : m = 0 := by
    rcases lt_trichotomy m 0 with lo|mid|hi
    · have t : (m:ℝ) ≤ -1 := by exact_mod_cast (show m ≤ -1 by omega)
      have u : (0:ℝ) ≤ n := by
        by_contra! v
        have vn : n < 0 := by exact_mod_cast v
        have t' : (n:ℝ) ≤ -1 := by exact_mod_cast (show n ≤ -1 by omega)
        linarith [mul_le_mul_of_nonneg_left t r_pos.le,r_pos]
      linarith [mul_le_mul_of_nonneg_left t Real.goldenRatio_pos.le]
    · exact mid
    · have t : (1:ℝ) ≤ m := by exact_mod_cast (show 1 ≤ m by omega)
      have u : (n:ℝ) ≤ 0 := by
        by_contra! v
        have vn : 0 < n := by exact_mod_cast v
        have t' : (1:ℝ) ≤ n := by exact_mod_cast (show 1 ≤ n by omega)
        linarith [mul_le_mul_of_nonneg_left t r_pos.le,r_pos]
      linarith [mul_le_mul_of_nonneg_left t Real.goldenRatio_pos.le]
  rw [m0,Int.cast_zero,mul_zero,zero_add] at left
  have n0 : n = 0 := by
    have : |n| < 1 := by exact_mod_cast abs_lt.mpr left
    rw [abs_lt] at this
    omega
  exact ⟨m0,n0⟩

/-- At a command boundary the two shorter strips suffice. This argument
also includes h = 4 where the coarse, unaligned lattice bound is too weak. -/
theorem local_gap {w v : Word} {δ : ℝ} (sw : Start w) (sv : Start v)
    (p : |posCoord w-posCoord v| ≤ 1-r^4) (d : Near δ (torusCode w) (torusCode v))
    (pmax : φ*δ < r^4) (qmax : (φ+1)*δ < r) :
    |posCoord w-posCoord v| ≤ φ*δ := by
  have q : |negCoord w-negCoord v| ≤ 1 :=
    delta_bound (q_short sw) (q_short sv) (by linarith [r_law])
  obtain ⟨m,n,a,b⟩ := inv_error d
  have left : |r*m+n| < 1 := by
    rw [abs_le] at p a
    rw [abs_lt]
    constructor <;> linarith
  have right : |φ*m-n| < φ := by
    rw [abs_le] at q b
    rw [abs_lt]
    constructor <;> linarith [r_phi]
  obtain ⟨m0,n0⟩ := narrow_shift left right
  simpa only [m0,n0,Int.cast_zero,mul_zero,zero_add,sub_zero] using a

def signal {h : ℕ} (u : V h) : Fin 4 := ⟨2*(splitBit u).toNat + idx u % 2,
  by cases splitBit u <;> simp only [Bool.toNat_true,Bool.toNat_false] <;> omega⟩

theorem parts {h : ℕ} {u v : V h} (eq : signal u = signal v) :
    splitBit u = splitBit v ∧ idx u % 2 = idx v % 2 := by
  have e := congrArg Fin.val eq
  simp only [signal] at e
  refine ⟨?_,by omega⟩
  · cases i : splitBit u <;> cases j : splitBit v <;>
      simp only [i,j,Bool.toNat_false,Bool.toNat_true] at e <;> first | rfl | omega

theorem separated {h : ℕ} (hh : 4 ≤ h) {w v : Word} (a : Start w) (b : Start v)
    (eq : signal (block h w) = signal (block h v)) {δ : ℝ}
    (small : δ < r^(h+1)) (hit : Near δ (torusCode w) (torusCode v)) :
    block h w = block h v := by
  obtain ⟨bit,parity⟩ := parts eq
  have hp := (mul_lt_mul_of_pos_left small Real.goldenRatio_pos).trans_eq (scale_p h)
  have hq := (mul_lt_mul_of_pos_left small (by positivity : 0 < φ+1)).trans_eq
    (scale_q (by omega : 0 < h))
  have p := local_gap a b (narrow hh bit) hit
    (hp.trans_le (pow_le_pow_of_le_one r_pos.le r_lt.le hh))
    (hq.trans_le (by simpa only [pow_one] using
      pow_le_pow_of_le_one r_pos.le r_lt.le (by omega : 1 ≤ h-1)))
  by_contra ne
  exact (parity_spacing ne parity).not_gt (p.trans_lt hp)

end
end D0.Condensed.Exchange.Aligned

/- FourLow -/
namespace D0.Condensed.Exchange.Aligned
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function Reversible TwoSidedGoldenSFT Four Live
open scoped goldenRatio

noncomputable section

def flank (a : Bool) (s : History) :=
  if a then put true (put true s) else put false s

def cornerAt (n : ℕ) (i : Bool × Bool) :=
  join (flank i.1 (padA n (twin i.2))) (fourPast i.1)

theorem low_visible (n : ℕ) (i : Bool × Bool) : Start (cornerAt n i) := join_prev _ _

theorem low_p (n : ℕ) (i : Bool × Bool) :
    posCoord (cornerAt n i) = r^(n+2) + if i.1 then 0 else 1 := by
  apply mul_left_cancel₀ r_pos.ne'
  rw [← p_raw,cornerAt,join_raw,flank,pow_add]
  cases h : i.1 <;> simp only [Bool.false_eq_true,if_true,if_false,z_A,z_B,z_padA,
    twin_equal] <;> ring

theorem low_q (n : ℕ) (i : Bool × Bool) :
    negCoord (cornerAt n i) = r - if i.1 then 0 else 1 := by
  rw [cornerAt,rear]
  exact back_values i

theorem low_equal (n : ℕ) (i : Bool × Bool) :
    torusCode (cornerAt n i) = torusCode (cornerAt n (false,true)) := by
  apply (lattice_iff _ _).mpr
  refine ⟨0,if i.1 then -1 else 0,?_⟩
  rw [low_p,low_p,low_q,low_q]
  cases h : i.1 <;> simp

theorem small_index (n : ℕ) (b : Bool) :
    index (n+1) (padA n (twin b)) = if b then 0 else 1 := by
  rw [add_comm,index_padA]
  cases b <;> simp [twin,index_zero]

theorem low_index (n : ℕ) (i : Bool × Bool) :
    idx (block (n+3) (cornerAt n i)) =
    (if i.1 then 0 else count (n+2)) + (if i.2 then 0 else 1) := by
  rw [idx_block,cornerAt,join_raw,flank]
  cases h : i.1 <;> simp only [Bool.false_eq_true,if_true,if_false,index_A,index_B,
    show n+2-1=n+1 by omega,small_index,zero_add]

theorem low_distinct (n : ℕ) : Injective (fun i => block (n+3) (cornerAt n i)) := by
  rintro ⟨a,b⟩ ⟨c,d⟩ e
  have x := congrArg idx e
  change idx (block (n+3) (cornerAt n (a,b))) = idx (block (n+3) (cornerAt n (c,d))) at x
  rw [low_index,low_index] at x
  have := count_lower (n+2)
  cases a <;> cases b <;> cases c <;> cases d <;>
    simp only [Bool.false_eq_true,if_true,if_false] at x <;> first | rfl | omega

def outer (n : ℕ) := put false (padA n splitR)

theorem outer_word (n : ℕ) :
    ∃ v : Word, Start v ∧ raw v = outer n ∧ negCoord v = r-1+r^(n+6) := by
  have bit : (code (outer n)).val 0 = true := rfl
  have lo : r-1+r^(n+6) ∈ Set.Icc (leftQ ((code (outer n)).val 0)) r := by
    rw [bit,leftQ,if_pos rfl]
    exact ⟨by linarith [r_law,pow_pos r_pos (n+6)],
      by linarith [show r^(n+6) ≤ 1 from pow_le_one₀ r_pos.le r_lt.le]⟩
  obtain ⟨v,e,p⟩ := realize_past _ _ lo
  refine ⟨v,prev_zero v ?_,by rw [raw,e,parse_code],p⟩
  exact (congrArg (fun u : GoldenSFT => u.val 0) e).trans bit

end
end D0.Condensed.Exchange.Aligned

/- Fifth -/
namespace D0.Condensed.Exchange.Aligned
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function Reversible TwoSidedGoldenSFT Four Live
open scoped goldenRatio

noncomputable section

theorem outer_index (n : ℕ) {v : Word} (e : raw v = outer n) :
    idx (block (n+4) v) = count (n+3) + 2 := by
  rw [idx_block,e,outer,index_B]
  have q := index_padA n 2 splitR
  rw [show 2+n = n+3-1 by omega,splitR,index_B,index_allA] at q
  rw [splitR,q]
  rfl

theorem step_diagonal (n : ℕ) {v : Word} (e : raw v = outer n)
    (q : negCoord v = r-1+r^(n+6)) :
    Near (r^(n+5)) (torusCode v) (torusCode (cornerAt (n+1) (false,true))) := by
  have p : posCoord v = 1 + r^(n+2) := by
    apply mul_left_cancel₀ r_pos.ne'
    rw [← p_raw,e,outer,z_B,z_padA,splitR,z_B,z_allA,pow_add]
    ring
  apply diagonal (pow_pos r_pos _).le
  · rw [p,low_p,show r+1=φ by linarith [r_phi],scale_p (n+4)]
    simp only [Bool.false_eq_true,if_false]
    rw [pow_succ r (n+2),pow_add r (n+2) 2]
    linear_combination -(r^(n+2))*r_law
  · rw [q,low_q,← r_phi,pow_succ' r (n+5)]
    simp

theorem distinct_fifth (n : ℕ) {v : Word} (e : raw v = outer n) (i : Bool × Bool) :
    block (n+4) v ≠ block (n+4) (cornerAt (n+1) i) := by
  intro hit
  have a := congrArg idx hit
  rw [outer_index n e,low_index (n+1) i,show n+1+2=n+3 by omega] at a
  split_ifs at a <;> omega

abbrev Five := Option (Bool × Bool)
def family (n : ℕ) (v : Word) : Five → Word
  | none => v
  | some i => cornerAt (n+1) i

theorem pairwise_five (n : ℕ) {v : Word} (e : raw v = outer n) :
    Injective (fun i => block (n+4) (family n v i)) := by
  intro i j same
  cases i <;> cases j
  · rfl
  · exact (distinct_fifth _ e _ same).elim
  · exact (distinct_fifth _ e _ same.symm).elim
  · exact congrArg some (low_distinct (n+1) same)

/-- All five distinct observations have the SAME admissible report.
No assumptions about the encoder, including its access to the past. -/
theorem five_at_limit {h : ℕ} (hh : 4 ≤ h) {ε : ℝ} (wide : r^(h+1) ≤ 2*ε) :
    ∃ (f : Five → Word) (y : Torus2), (∀ i, Start (f i)) ∧
      (∀ i, Error ε (f i) y) ∧ Injective (fun i => block h (f i)) := by
  obtain ⟨n,e⟩ := Nat.exists_eq_add_of_le hh
  rw [add_comm] at e
  subst h
  obtain ⟨v,a,b,c⟩ := outer_word n
  obtain ⟨y,j,k⟩ := midpoint_iff.mp ((step_diagonal n b c).mono wide)
  refine ⟨family n v,y,?_,?_,pairwise_five n b⟩
  · rintro (_|i)
    · exact a
    · exact low_visible _ _
  · rintro (_|i)
    · exact j
    · change Near ε (torusCode (cornerAt (n+1) i)) y
      rw [low_equal]
      exact k

end
end D0.Condensed.Exchange.Aligned

/- Conference -/
namespace D0.Condensed.Exchange.Aligned
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function Reversible TwoSidedGoldenSFT Four Live
open scoped goldenRatio

noncomputable section

variable {U : Act} {d : Charge} {h K : ℕ} {ε : ℝ}

def Works (U : Act) (d : Charge) (h : ℕ) (ε : ℝ) (b : X → Fin K) :=
  ∃ codebook : Fin K → Torus2 → Commands → Answer, ∀ x y,
    Near ε (readout x) y → ∀ w, codebook (b x) y w = ask U d h x w

def Possible (U : Act) (d : Charge) (h : ℕ) (ε : ℝ) (K : ℕ) :=
  ∃ b : X → Fin K, Works U d h ε b

theorem full_start (x : X) : Start (full x) := join_prev _ _

def place (z : Sheet 0) (w : Word) := point (z,raw w,backwards w)

theorem prepared (z : Sheet 0) (w : Word) (a : Start w) : full (place z w) = w := by
  rw [place,full,beta_point,past_point]
  exact at_boundary a

theorem all_calls (a : Law U) (h : ℕ) (x : X) :
    ask U refFee h x = play (unpack (block h (full x))) := by
  rw [unpack_block,full,join_raw]
  funext w
  exact (archive_source_profile U a h x w).trans (source_play _ _ _)

/-- The same common argument works even with the lower coordinate
given for free. Its value is held fixed across all preparations. -/
theorem mandatory {J : Type} [Fintype J] (a : Law U) (ok : Possible U refFee h ε K)
    (f : J → Word) (y : Torus2) (boundary : ∀ i, Start (f i))
    (reports : ∀ i, Error ε (f i) y) (inj : Injective (fun i => block h (f i))) :
    Fintype.card J ≤ K := by
  obtain ⟨b,k,p⟩ := ok
  let z : Sheet 0 := ⟨0,by decide⟩
  let x (i : J) := place z (f i)
  have recover (i : J) : k (b (x i)) y = play (unpack (block h (f i))) := by
    have e : full (x i) = f i := prepared z _ (boundary i)
    have hit : Near ε (readout (x i)) y := by rw [readout,e]; exact reports i
    exact (funext (p _ _ hit)).trans ((all_calls a h _).trans (by rw [e]))
  have apart : Injective (fun i => b (x i)) := by
    intro i j eq
    apply inj
    apply unpack_inj
    apply play_injective
    change play (unpack (block h (f i))) = play (unpack (block h (f j)))
    rw [← recover,← recover,show b (x i) = b (x j) from eq]
  simpa using Fintype.card_le_of_injective _ apart

theorem four_lower (a : Law U) (hh : 3 ≤ h) (he : 0 ≤ ε) (ok : Possible U refFee h ε K) :
    4 ≤ K := by
  simpa using mandatory a ok corner _ (fun _ => join_prev _ _)
    (fun i => (near_zero.mpr (same_corner i)).mono he) (corner_inj hh)

theorem fifth_lower (a : Law U) (hh : 4 ≤ h) (wide : r^(h+1) ≤ 2*ε)
    (ok : Possible U refFee h ε K) : 5 ≤ K := by
  obtain ⟨f,y,b,e,i⟩ := five_at_limit hh wide
  simpa [Five] using mandatory a ok f y b e i

def allowed (h : ℕ) (w : Word) (y : Torus2) :=
  Start w ∧ ∃ ε : ℝ, 2*ε < r^(h+1) ∧ Error ε w y

theorem safe (hh : 4 ≤ h) : Safe (signal (h:=h)) (allowed h) := by
  rintro w v y ⟨a,s,hs,hw⟩ ⟨b,t,ht,hv⟩ e
  exact separated hh a b e (by linarith : s+t < r^(h+1)) (hw.add (Near.symm hv))

def send (h : ℕ) (x : X) := signal (archiveBlock h x)

theorem send_readable (h : ℕ) : ReadsAt (stage h) (send h) := by
  apply read_of_prefix h (f:=fun s => signal (takeBits h (code s)))
  intro s t eq
  apply congrArg signal
  apply (cut_iff _ _).mp
  rw [parse_code,parse_code]
  exact cut_of_agree h eq

theorem sent (h : ℕ) (x : X) : send h x = signal (block h (full x)) := by
  rw [block,full,join_front]; rfl

def hear (h : ℕ) (hh : 4 ≤ h) (i : Fin 4) (y : Torus2) := play (unpack (total (safe hh) i y))

theorem recover (a : Law U) (hh : 4 ≤ h) (small : 2*ε < r^(h+1)) (x : X) (y : Torus2)
    (e : Near ε (readout x) y) :
    hear h hh (send h x) y = ask U refFee h x := by
  rw [all_calls a,hear,sent,reads_total (safe hh) _ _ ⟨full_start x,ε,small,e⟩]

theorem optimum (a : Law U) (hh : 4 ≤ h) :
    Possible U refFee h ε 4 ↔ 2*ε < r^(h+1) := by
  constructor
  · intro ok
    by_contra! ge
    exact absurd (fifth_lower a hh ge ok) (by decide)
  · intro low
    exact ⟨send h,hear h hh,fun x y e w => congrFun (recover a hh low x y e) w⟩

theorem bank (a : Law U) (hh : 4 ≤ h) (he : 0 ≤ ε) (small : 2*ε < r^(h+1)) (K : ℕ) :
    Possible U refFee h ε K ↔ 4 ≤ K := by
  constructor
  · exact four_lower a (by omega) he
  · intro le
    let t := Fin.castLE le
    have inj : Injective t := fun _ _ e => Fin.ext (congrArg (fun u : Fin K => u.val) e)
    refine ⟨t ∘ send h,fun i => hear h hh (invFun t i),fun x y e w => ?_⟩
    simp only [comp_apply,leftInverse_invFun inj _,recover a hh small x y e]

theorem checked {k m l : ℕ} {C : Wire.Board k m} {G : Wire.Gates k m l}
    {S : Lab.Setup k} {f : Lab.Instrument k} {L : List (Wire.Visit k)}
    (R : Wire.Runs S C G U d) (book : Wire.Packet S U d l L f)
    (pass : Wire.judge C l L f = true) (hh : 4 ≤ h) (he : 0 ≤ ε) :
    (Possible U d h ε 4 ↔ 2*ε < r^(h+1)) ∧
    (2*ε < r^(h+1) → Works U d h ε (send h) ∧ ∀ K, Possible U d h ε K ↔ 4 ≤ K) := by
  obtain ⟨rfl,a⟩ := (criterion U d).mp (Wire.protocol R book pass)
  exact ⟨optimum a hh,fun e => ⟨⟨hear h hh,fun x y p w => congrFun (recover a hh e x y p) w⟩,
    bank a hh he e⟩⟩

end
end D0.Condensed.Exchange.Aligned
