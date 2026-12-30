import D0Receiver

/- Axial -/
namespace D0.Condensed.Exchange.Gauge
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function Reversible TwoSidedGoldenSFT Four Live Aligned Device Timing Sensor Port Palette Receiver
open D0.Foundation.EmpiricalTheoryFactorization D0.Foundation.VerifiabilityNecessity
open D0.Foundation.VerificationCore D0.Foundation.TheoryTransfer
open Device.PhiQ
open scoped goldenRatio

section

variable {m n h l j k price N : ℕ} {s t v w : History} {ε δ : ℝ} {R : Paid.Rig}


noncomputable def breadth (n m : ℕ) := (φ^2 * r^n + r * r^m)/(φ+r)

theorem denom : 0 < φ+r := by positivity
theorem widths (n m : ℕ) : (φ+r) * breadth n m = φ^2 * r^n + r * r^m :=
  mul_div_cancel₀ _ denom.ne'

theorem above (n m : ℕ) : r^n < breadth n m := by
  apply (mul_lt_mul_iff_right₀ denom).mp
  rw [widths,Real.goldenRatio_sq]
  have a := mul_lt_mul_of_pos_right r_lt (pow_pos r_pos n)
  linarith [mul_pos r_pos (pow_pos r_pos m)]

theorem below : breadth (n+1) (n+1) < (9/10)*r^n := by
  apply (mul_lt_mul_iff_right₀ denom).mp
  rw [widths,pow_succ' r n,Real.goldenRatio_sq]
  have c : (φ+1)*r+r*r < 9/10*(φ+r) := by
    rw [add_mul,one_mul,mul_comm φ,r_mul_phi,← sq]
    have p : 20/9 < φ+r := by
      apply (sq_lt_sq₀ (by norm_num) denom.le).mp
      rw [add_sq,Real.goldenRatio_sq,mul_assoc,mul_comm φ,r_mul_phi]; linarith [r_law,r_phi]
    linarith [r_law]
  linarith [mul_lt_mul_of_pos_right c (pow_pos r_pos n)]

theorem shorter (h : n ≤ m) : breadth n m ≤ breadth n n := by
  apply (mul_le_mul_iff_right₀ denom).mp
  rw [widths,widths]
  exact add_le_add le_rfl (mul_le_mul_of_nonneg_left (power h) r_pos.le)

theorem tiny (hn : 3 ≤ n) (hm : n ≤ m) : breadth n m < 1/2 := by
  obtain ⟨j,rfl⟩ := Nat.exists_eq_add_of_le hn
  rw [add_comm 3 j] at hm ⊢
  apply lt_of_le_of_lt (shorter hm)
  have e := (power (show 2 ≤ j+2 by omega)).trans (le_of_eq r2)
  linarith [below (n:=j+2),r_bounds]

noncomputable def atPlane (s t : History) := codePoint (join s t)

theorem fwd (s t : History) :
    (φ+r) * (atPlane s t).1 = φ*u false s + (u true t-r^2) := by
  have a : φ*u false s = posCoord (join s t) := by
    change φ*z s = _
    rw [← unscaled s t,← mul_assoc,mul_comm φ,r_mul_phi,one_mul]
  have b : u true t-r^2 = negCoord (join s t) := by rw [u,if_pos rfl,rear,add_sub_cancel_right]
  rw [a,b,inv_p,inv_q,atPlane]
  ring

theorem rev (s t : History) :
    (φ+r) * (atPlane s t).2 = φ^2*u false s - r*(u true t-r^2) := by
  have a : φ*u false s = posCoord (join s t) := by
    change φ*z s = _
    rw [← unscaled s t,← mul_assoc,mul_comm φ,r_mul_phi,one_mul]
  have b : u true t-r^2 = negCoord (join s t) := by rw [u,if_pos rfl,rear,add_sub_cancel_right]
  rw [sq,mul_assoc φ φ,a,b,inv_p,inv_q,atPlane]
  ring

end
end D0.Condensed.Exchange.Gauge

/- Levels -/
namespace D0.Condensed.Exchange.Gauge
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function Reversible TwoSidedGoldenSFT Four Live Aligned Device Timing Sensor Port Palette Receiver
open D0.Foundation.EmpiricalTheoryFactorization D0.Foundation.VerifiabilityNecessity
open D0.Foundation.VerificationCore D0.Foundation.TheoryTransfer
open Device.PhiQ
open scoped goldenRatio

section

variable {m n h l j k price N : ℕ} {s t v w : History} {ε δ : ℝ} {R : Paid.Rig}


structure Opened (n m j : ℕ) : Prop where
  lower : stage n ≤ j
  upper : j < stage (n+1)
  second : (m = n ∧ j ≤ inside n) ∨ (m = n+1 ∧ inside n < j)

theorem opened (n : ℕ) : Opened n n (stage n) :=
  ⟨le_rfl,stage_strict (by omega),Or.inl ⟨rfl,(space n).1⟩⟩

theorem after_mid (n : ℕ) : Opened n (n+1) (inside n+1) :=
  ⟨(space n).1.trans (by omega),by rw [stage_succ]; exact Nat.lt_succ_of_le (space n).2.1,
    Or.inr ⟨rfl,by omega⟩⟩

theorem ordered (p : Opened n m j) : n ≤ m := by rcases p.second with a|a <;> omega

theorem read_front (p : stage n ≤ j) (x : X) :
    letters n (archiveStageProj j x).val = prefixOf n (beta x) := by
  apply congrArg List.ofFn
  funext i
  rw [beta_at]
  exact congrArg (fun k => decide (k < slots (threshold i.val)))
    (residue_ok ((stage_strict.monotone i.isLt).trans p) x)

theorem read_rear (p : Opened n m j) (x : X) :
    extraBits m (archiveStageProj j x).val = prefixOf m (tap x) := by
  apply congrArg List.ofFn
  funext i
  have le : inside i.val+1 ≤ j := by
    by_cases small : i.val < n
    · apply le_trans _ ((stage_strict.monotone small).trans p.lower)
      rw [stage_succ]
      exact (space _).2.1.trans (Nat.le_succ _)
    rcases p.second with a|a
    · omega
    · rw [show i.val = n by omega]
      exact a.2
  exact congrArg (fun k => decide (k < slots (inside i.val))) (residue_ok le x)

noncomputable def prep (s t : History) := loadPair (scene s t)
theorem prep_view (s t : History) : Palette.report (prep s t) = tor s t := by
  rw [Palette.report,prep,load_beta,load_tap]
  rfl

theorem middle_low (d : Triple) (n : ℕ) :
    (archiveStageProj (inside n) (loadPair d)).val = (writePair d n).val := by
  have e := quiet (space n).2.1 (fits n (writePair d n) (!(d.2.2 n))).1 (lower_middle d n)
  rw [← archiveStageProj_compat]
  change (archiveStageProj (inside n+1) (loadPair d)).val % slots (inside n) = _
  have lt : (writePair d n).val < slots (inside n) :=
    (show (writePair d n).val < slots (stage n) from (writePair d n).isLt).trans_le
      (more_slots.monotone (space n).1)
  rw [e]
  cases d.2.2 n <;> simp [middle,Nat.mod_eq_of_lt lt]

theorem identical (p : Opened n m j) (a : Agree n s v) (b : Agree m t w) :
    archiveStageProj j (prep s t) = archiveStageProj j (prep v w) := by
  have e := write_agree (d:=scene s t) (e:=scene v w) n rfl a
    (fun i h => b i (h.trans_le (ordered p)))
  unfold prep
  rcases p.second with ⟨_,le⟩|⟨eq,_⟩
  · apply proj_back le
    apply Fin.ext
    rw [middle_low,middle_low,e]
  · have h := p.upper
    rw [stage_succ] at h
    apply proj_back (Nat.le_of_lt_succ h)
    apply Fin.ext
    rw [lower_middle,lower_middle,e]
    change middle _ _ (!(t n)) = middle _ _ (!(w n))
    rw [b n (by omega)]

end
end D0.Condensed.Exchange.Gauge

/- Worst -/
namespace D0.Condensed.Exchange.Gauge
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function Reversible TwoSidedGoldenSFT Four Live Aligned Device Timing Sensor Port Palette Receiver
open D0.Foundation.EmpiricalTheoryFactorization D0.Foundation.VerifiabilityNecessity
open D0.Foundation.VerificationCore D0.Foundation.TheoryTransfer
open Device.PhiQ
open scoped goldenRatio

section

variable {m n h l j k price N : ℕ} {s t v w : History} {ε δ : ℝ} {R : Paid.Rig}


theorem ends (b : Bool) (h : ℕ) :
    ∃ s v, Agree h s v ∧ u b s-u b v = r^h := by
  induction h with
  | zero =>
    obtain ⟨s,a⟩ := onto_unit b (by norm_num : (0:ℝ) ≤ 1) le_rfl
    obtain ⟨v,c⟩ := onto_unit b le_rfl (by norm_num : (0:ℝ) ≤ 1)
    exact ⟨s,v,agree_zero _ _,by rw [a,c,sub_zero,pow_zero]⟩
  | succ h ih =>
    obtain ⟨s,v,e,p⟩ := ih
    have f : Agree (h+1) (put true s) (put true v) := by
      intro i h'
      cases i with
      | zero => rfl
      | succ i => exact e i (by omega)
    cases b
    · exact ⟨_,_,f,by rw [uA,uA,if_neg (by decide),if_neg (by decide),← mul_sub,p,pow_succ']⟩
    · exact ⟨put true v,put true s,fun i hi => (f i hi).symm,by
        rw [uA,uA,if_pos rfl,if_pos rfl,← mul_sub,sub_sub_sub_cancel_left,p,pow_succ']⟩

theorem worst (p : Opened n m j) :
    ∃ s t v w, archiveStageProj j (prep s t) = archiveStageProj j (prep v w) ∧
      (atPlane s t).2 - (atPlane v w).2 = breadth n m := by
  obtain ⟨s,v,a,e⟩ := ends false n
  obtain ⟨w,t,b,f⟩ := ends true m
  refine ⟨s,t,v,w,identical p a (fun i hi => (b i hi).symm),?_⟩
  apply mul_left_cancel₀ denom.ne'
  rw [mul_sub,rev,rev,widths,← e,← f]
  ring

theorem wrap {a ε : ℝ} {i : ℤ} (small : a < 1/2)
    (bound : |a-i| ≤ ε) : a ≤ ε := by
  by_contra! h
  rw [abs_le] at bound
  have p : 0 < (i:ℝ) := by linarith
  have q : (i:ℝ) < 1 := by linarith
  have lo : 0 < i := by exact_mod_cast p
  have up : i < 1 := by exact_mod_cast q
  omega

def Measures (j : ℕ) (ε : ℝ) :=
  ∃ g : X → Torus2, ReadsAt j g ∧ ∀ x, Near ε (Palette.report x) (g x)

theorem mandatory (p : Opened n m j) (hn : 3 ≤ n) (obs : Measures j ε) :
    breadth n m ≤ 2*ε := by
  obtain ⟨g,d,e⟩ := obs
  obtain ⟨s,t,v,w,eq,z⟩ := worst p
  have a := e (prep s t)
  rw [read_equal d eq] at a
  have b := a.add (e (prep v w)).symm
  rw [prep_view,prep_view,← two_mul] at b
  obtain ⟨_,i,_,r⟩ := (near_mk _ (atPlane s t) (atPlane v w)).mp b
  rw [z] at r
  exact wrap (tiny hn (ordered p)) r

end
end D0.Condensed.Exchange.Gauge

/- Centres -/
namespace D0.Condensed.Exchange.Gauge
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function Reversible TwoSidedGoldenSFT Four Live Aligned Device Timing Sensor Port Palette Receiver
open D0.Foundation.EmpiricalTheoryFactorization D0.Foundation.VerifiabilityNecessity
open D0.Foundation.VerificationCore D0.Foundation.TheoryTransfer
open Device.PhiQ
open scoped goldenRatio

section

variable {m n h l j k price N : ℕ} {s t v w : History} {ε δ : ℝ} {R : Paid.Rig}


def midValue (b : Bool) : List Bool → PhiQ
  | [] => lift (1/2)
  | true::w => ratio.mul (if b then (lift 1).sub (midValue b w) else midValue b w)
  | false::w => ratio.plus ((ratio.mul ratio).mul (midValue b w))

theorem middle_eval (b : Bool) (a : List Bool) (p : u b s = 1/2) :
    (midValue b a).ev = u b (prepend a s) := by
  induction a with
  | nil => norm_num [midValue,prepend,p]
  | cons c w ih =>
    cases c
    · rw [midValue,plus_ev,mul_ev,mul_ev,ratio_ev,ih,prepend,uB,sq]
    · rw [midValue,mul_ev,ratio_ev,prepend,uA]
      cases b <;> simp [ih]

theorem halfway (b : Bool) (s : History) (n : ℕ) :
    |u b s - (midValue b (prefixOf n s)).ev| ≤ r^n/2 := by
  obtain ⟨v,p⟩ := onto_unit b (p:=1/2) (by norm_num) (by norm_num)
  rw [middle_eval b _ p]
  induction n generalizing s with
  | zero =>
    change |u b s-u b v| ≤ r^0/2
    rw [p,pow_zero,abs_le]
    constructor <;> linarith [unit b s]
  | succ n ih =>
    obtain ⟨a,t,rfl⟩ := split_history s
    rw [prefix_cons,put_zero,drop_put,prepend,pow_succ',mul_div_assoc]
    cases a
    · rw [gapB]
      exact mul_le_mul (by linarith [r_law,r_bounds] : r^2 ≤ r) (ih t) (abs_nonneg _) r_pos.le
    · rw [gapA]
      exact (mul_le_mul_of_nonneg_left (ih t) r_pos.le)

def centre (a b : List Bool) : PhiQ × PhiQ :=
  let p := golden.mul (midValue false a)
  let q := (midValue true b).sub (ratio.mul ratio)
  let x := (p.plus q).mul inverseRoot
  (x,p.sub (ratio.mul x))

theorem centre_eq (a b : List Bool) :
    ∃ s t, toPair (centre a b) = atPlane s t ∧
      u false s = (midValue false a).ev ∧ u true t = (midValue true b).ev := by
  obtain ⟨s,e⟩ := onto_unit false (p:=1/2) (by norm_num) (by norm_num)
  obtain ⟨t,f⟩ := onto_unit true (p:=1/2) (by norm_num) (by norm_num)
  let v := prepend a s
  let w := prepend b t
  refine ⟨v,w,?_,(middle_eval false _ e).symm,(middle_eval true _ f).symm⟩
  have x : (centre a b).1.ev = (atPlane v w).1 := by
    apply mul_left_cancel₀ denom.ne'
    rw [fwd]
    simp only [centre,mul_ev,plus_ev,sub_ev,golden_ev,ratio_ev,middle_eval _ _ e,
      middle_eval _ _ f]
    rw [← sq,← mul_assoc,mul_comm (φ+r),mul_assoc,
      show φ+r=Real.sqrt 5 by linarith [root_sum],root_inverse,mul_one]
  refine Prod.ext x ?_
  change ((golden.mul (midValue false a)).sub (ratio.mul (centre a b).1)).ev = _
  rw [sub_ev,mul_ev,golden_ev,middle_eval _ _ e,mul_ev,ratio_ev,x]
  change φ*z v - r*(codePoint (join v w)).1 = (codePoint (join v w)).2
  rw [← unscaled v w,← mul_assoc,mul_comm φ,r_mul_phi,one_mul,inv_p]
  ring

end
end D0.Condensed.Exchange.Gauge

/- Attainment -/
namespace D0.Condensed.Exchange.Gauge
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function Reversible TwoSidedGoldenSFT Four Live Aligned Device Timing Sensor Port Palette Receiver
open D0.Foundation.EmpiricalTheoryFactorization D0.Foundation.VerifiabilityNecessity
open D0.Foundation.VerificationCore D0.Foundation.TheoryTransfer
open Device.PhiQ
open scoped goldenRatio

section

variable {m n h l j k price N : ℕ} {s t v w : History} {ε δ : ℝ} {R : Paid.Rig}


theorem enclosure (le : n ≤ m) (a : |u false s-u false v| ≤ r^n/2)
    (b : |u true t-u true w| ≤ r^m/2) : Near (breadth n m/2) (tor s t) (tor v w) := by
  apply (near_mk _ (atPlane s t) (atPlane v w)).mpr
  rw [abs_le] at a b
  have p := mul_le_mul_of_nonneg_left a.1 Real.goldenRatio_pos.le
  have q := mul_le_mul_of_nonneg_left a.2 Real.goldenRatio_pos.le
  have x := mul_le_mul_of_nonneg_left a.1 (sq_nonneg φ)
  have y := mul_le_mul_of_nonneg_left a.2 (sq_nonneg φ)
  have z := mul_le_mul_of_nonneg_left b.1 r_pos.le
  have t' := mul_le_mul_of_nonneg_left b.2 r_pos.le
  have u := widths n m
  have c : φ*r^n+r^m ≤ (φ+r)*breadth n m := by
    rw [u,Real.goldenRatio_sq]
    linarith [power le,mul_pos r_pos (pow_pos r_pos m)]
  refine ⟨0,0,?_,?_⟩
  · rw [Int.cast_zero,sub_zero,abs_le]
    constructor <;> apply (mul_le_mul_iff_right₀ denom).mp <;>
      linarith [fwd s t,fwd v w]
  · rw [Int.cast_zero,sub_zero,abs_le]
    constructor <;> apply (mul_le_mul_iff_right₀ denom).mp <;>
      linarith [rev s t,rev v w]

def dial (n m z : ℕ) := centre (letters n z) (extraBits m z)

noncomputable def display (n m z : ℕ) := toTorus2 (toPair (dial n m z))

theorem midpoint (p : Opened n m j) (x : X) :
    Near (breadth n m/2) (Palette.report x) (display n m (archiveStageProj j x).val) := by
  obtain ⟨s,t,e,f,g⟩ := centre_eq (prefixOf n (beta x)) (prefixOf m (tap x))
  rw [display,dial,read_front p.lower,read_rear p,e]
  exact enclosure (ordered p) (f.symm ▸ halfway false (beta x) n) (g.symm ▸ halfway true (tap x) m)

theorem attained (p : Opened n m j) (le : breadth n m ≤ 2*ε) : Measures j ε :=
  ⟨_,⟨fun a => display n m a.val,fun _ => rfl⟩,fun x => (midpoint p x).mono (by linarith)⟩

theorem minimax (p : Opened n m j) (hn : 3 ≤ n) :
    Measures j ε ↔ breadth n m ≤ 2*ε := ⟨mandatory p hn,attained p⟩

end
end D0.Condensed.Exchange.Gauge

/- Reachable -/
namespace D0.Condensed.Exchange.Gauge
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function Reversible TwoSidedGoldenSFT Four Live Aligned Device Timing Sensor Port Palette Receiver
open D0.Foundation.EmpiricalTheoryFactorization D0.Foundation.VerifiabilityNecessity
open D0.Foundation.VerificationCore D0.Foundation.TheoryTransfer
open Device.PhiQ
open scoped goldenRatio

section

variable {m n h l j k price N : ℕ} {s t v w : History} {ε δ : ℝ} {R : Paid.Rig}


theorem weaken {i : ℕ} (e : Measures i ε) (le : i ≤ j) : Measures j ε := by
  obtain ⟨g,a,b⟩ := e
  exact ⟨g,a.mono le,b⟩

theorem force_depth (hk : 3 ≤ k) (e : Measures j ε) (small : 2*ε < r^k) :
    stage (k+1) ≤ j := by
  by_contra! low
  rw [stage_succ] at low
  have d : Opened k (k+1) (threshold k) :=
    ⟨(space k).1.trans ((Nat.le_succ _).trans (space k).2.1),
      by rw [stage_succ]; omega,Or.inr ⟨rfl,(space k).2.1⟩⟩
  have bound := mandatory d hk (weaken e (Nat.le_of_lt_succ low))
  exact (not_lt_of_ge bound) (small.trans (above _ _))

theorem available (le : stage (k+1) ≤ j) :
    Measures j (breadth (k+1) (k+1)/2) :=
  weaken (attained (opened _) (by linarith)) le

theorem enough (k : ℕ) : 2*(breadth (k+1) (k+1)/2) < r^k := by
  linarith [below (n:=k),pow_pos r_pos k]

theorem precision (hk : 3 ≤ k) :
    (∃ ε, Measures j ε ∧ 2*ε < r^k) ↔ stage (k+1) ≤ j :=
  ⟨fun ⟨_,a,b⟩ => force_depth hk a b,fun le => ⟨_,available le,enough k⟩⟩

/-- Independent acquisition and decoding. A code tailored to a single
sensor may use the quantisation error itself as extra information.
The comparison here must succeed for *every* reading within tolerance. -/
def IndependentRead (R : Paid.Rig) (h j n : ℕ) :=
  ∃ ε, 0 ≤ ε ∧ Measures n ε ∧ Answers R h j ε 4

theorem separate_access (pass : Paid.Suite R price h) (hh : 4 ≤ h)
    (fit : ∀ ε, 0 ≤ ε → stage h ≤ j → 2*ε < r^(requested h (h-price)) →
      Answers R h j ε 4) :
    IndependentRead R h j n ↔ stage h ≤ j ∧ stage (requested h (h-price)+1) ≤ n := by
  constructor
  · rintro ⟨ε,a,b,c⟩
    obtain ⟨d,f⟩ := required pass hh a c
    exact ⟨d,force_depth (by unfold requested; omega) b f⟩
  · rintro ⟨a,b⟩
    have p : 0 ≤ breadth (requested h (h-price)+1) (requested h (h-price)+1)/2 :=
      div_nonneg ((pow_pos r_pos _).trans (above _ _)).le (by norm_num)
    exact ⟨_,p,available b,fit _ p a (enough _)⟩

theorem sharp (pass : Paid.Suite R price h) (hh : 6 ≤ h) (ok : price ≠ 2 ∨ h%3 ≠ 2) :
    IndependentRead R h j n ↔ stage h ≤ j ∧ stage (requested h (h-price)+1) ≤ n :=
  separate_access pass (by omega) (fun _ he a b => (full_price pass hh he ok).mpr ⟨a,b⟩)

theorem two_levels (pass : Paid.Suite R 1 22) :
    IndependentRead R 22 j n ↔ stage 22 ≤ j ∧ stage 25 ≤ n :=
  sharp pass (by decide) (.inl (by decide))

end
end D0.Condensed.Exchange.Gauge

/- GridPoint -/
namespace D0.Condensed.Exchange.Gauge
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function Reversible TwoSidedGoldenSFT Four Live Aligned Device Timing Sensor Port Palette Receiver
open D0.Foundation.EmpiricalTheoryFactorization D0.Foundation.VerifiabilityNecessity
open D0.Foundation.VerificationCore D0.Foundation.TheoryTransfer
open Device.PhiQ
open scoped goldenRatio

section

variable {m n h l j k price N : ℕ} {s t v w : History} {ε δ : ℝ} {R : Paid.Rig}


def gridShot (n m N : ℕ) (pos : 0 < N) (z : ℕ) : Pixel N :=
  let a := dial n m z
  (quant N pos a.1,quant N pos a.2)

theorem rounded (n m z : ℕ) (pos : 0 < N) :
    Near (halfCell N) (display n m z) (represented (onGrid (gridShot n m N pos z))) := by
  obtain ⟨s,t,a,_,_⟩ := centre_eq (letters n z) (extraBits m z)
  change toPair (dial n m z) = atPlane s t at a
  have u := small_rep (show Start (join s t) from join_prev _ _)
  rw [← show toPair (dial n m z) = codePoint (join s t) from a] at u
  obtain ⟨⟨l,h⟩,⟨v,w⟩⟩ := u
  unfold toPair at *
  dsimp only at *
  obtain ⟨i,hi⟩ := rounding N pos (dial n m z).1 (by linarith) (by linarith)
  obtain ⟨j,hj⟩ := rounding N pos (dial n m z).2 (by linarith) (by linarith)
  exact (near_mk _ (toPair (dial n m z)) _).mpr ⟨i,j,hi,hj⟩

def pixels (k : ℕ) := 10*divisions k
theorem pixels_pos (hk : 0 < k) : 0 < pixels k :=
  Nat.mul_pos (by decide) (divisions_pos hk)

noncomputable def totalError (k : ℕ) :=
  breadth (k+1) (k+1)/2 + halfCell (pixels k)

theorem grid_margin (hk : 0 < k) : 2*totalError k < r^k := by
  have good := (fine_iff hk (divisions_pos hk)).mpr le_rfl
  have p : (0:ℝ) < divisions k := by exact_mod_cast divisions_pos hk
  have d : 10*halfCell (pixels k) = halfCell (divisions k) := by
    simp only [halfCell,pixels,Nat.cast_mul,Nat.cast_ofNat]
    field_simp
  unfold totalError
  linarith [below (n:=k)]

def capture (k : ℕ) (hk : 0 < k) (v : ℕ) :=
  gridShot (k+1) (k+1) (pixels k) (pixels_pos hk) v

theorem physical (hk : 0 < k) (x : X) :
    Near (totalError k) (Palette.report x)
      (represented (onGrid (capture k hk (lower x (k+1)).val))) :=
  (midpoint (opened _) x).add (rounded _ _ _ _)

end
end D0.Condensed.Exchange.Gauge

/- Instrument -/
namespace D0.Condensed.Exchange.Gauge
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function Reversible TwoSidedGoldenSFT Four Live Aligned Device Timing Sensor Port Palette Receiver
open D0.Foundation.EmpiricalTheoryFactorization D0.Foundation.VerifiabilityNecessity
open D0.Foundation.VerificationCore D0.Foundation.TheoryTransfer
open Device.PhiQ
open scoped goldenRatio

section

variable {m n h l j k price N : ℕ} {s t v w : History} {ε δ : ℝ} {R : Paid.Rig}


def sampleTag (h l v : ℕ) :=
  scanTag h l (Port.residue (stage h) v).1

theorem sample_tag (h l : ℕ) (x : X) :
    sampleTag h l (lower x (requested h l+1)).val = scanTag h l (lower x h).val := by
  have h' : h ≤ requested h l+1 := by unfold requested; omega
  unfold sampleTag
  exact congrArg (scanTag h l) (residue_ok (stage_strict.monotone h') x)

def packet (h l v : ℕ) :=
  (sampleTag h l v,capture (requested h l) (by unfold requested; omega) v)

def playback (price h l : ℕ) (msg : Fin 4 × Pixel (pixels (requested h l))) :=
  solve price h l msg.1 (onGrid msg.2)

theorem end_to_end (pass : Paid.Suite R price h) (hh : 4 ≤ h) (fit : FitsBudget h l)
    (low : h-price ≤ l) (high : l ≤ h) (x : X) :
    let data := packet h l (lower x (requested h l+1)).val
    Near (totalError (requested h l)) (Palette.report x) (represented (onGrid data.2)) ∧
    2*totalError (requested h l) < r^(requested h l) ∧
    playback price h l data = Paid.live R h x := by
  have hk : 0 < requested h l := by unfold requested; omega
  refine ⟨physical hk x,grid_margin hk,?_⟩
  simp only [playback,packet,sample_tag]
  exact ready pass hh fit low high (in_range _) (grid_margin hk) (physical hk x)

theorem trial22 (pass : Paid.Suite R 1 22) (x : X) :
    let data := packet 22 21 (lower x 25).val
    Near (totalError 24) (Palette.report x) (represented (onGrid data.2)) ∧
    2*totalError 24 < r^24 ∧
    playback 1 22 21 data = Paid.live R 22 x :=
  end_to_end pass (by decide) (primary 22 1 (by decide)) le_rfl (by decide) x

end
end D0.Condensed.Exchange.Gauge

/- Line -/
namespace D0.Condensed.Exchange.Gauge
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function Reversible TwoSidedGoldenSFT Four Live Aligned Device Timing Sensor Port Palette Receiver
open D0.Foundation.EmpiricalTheoryFactorization D0.Foundation.VerifiabilityNecessity
open D0.Foundation.VerificationCore D0.Foundation.TheoryTransfer
open Device.PhiQ
open scoped goldenRatio

section

variable {m n h l j k price N : ℕ} {s t v w : History} {ε δ : ℝ} {R : Paid.Rig}


/-- All intermediate coordinates along a long cell can be chosen,
without changing the first n letters. The old stream can be reversed. -/
theorem segment (b rev : Bool) (n : ℕ) :
    ∃ s, ∀ q ∈ Set.Icc (0:ℝ) 1, ∃ v, Agree n v s ∧
      u b v-u b s = if rev then -(r^n*q) else r^n*q := by
  induction n generalizing rev with
  | zero =>
    obtain ⟨s,p⟩ := onto_unit b (p:=if rev then 1 else 0) (by split <;> norm_num)
      (by split <;> norm_num)
    refine ⟨s,?_⟩
    rintro a ⟨x,y⟩
    obtain ⟨v,e⟩ := onto_unit b (p:=if rev then 1-a else a) (by split <;> linarith)
      (by split <;> linarith)
    refine ⟨v,agree_zero _ _,?_⟩
    rw [p,e,pow_zero,one_mul]
    split <;> ring
  | succ n ih =>
    obtain ⟨s,k⟩ := ih (rev != b)
    refine ⟨put true s,fun a h => ?_⟩
    obtain ⟨v,e,t⟩ := k a h
    refine ⟨put true v,?_,?_⟩
    · intro i q
      cases i with
      | zero => rfl
      | succ i => exact e i (by omega)
    · rw [uA,uA,← mul_sub,pow_succ']
      cases b <;> cases rev <;> simp only [show (true != false) = true from rfl,
        show (false != true) = true from rfl,show (true != true) = false from rfl,
        show (false != false) = false from rfl,Bool.false_eq_true,if_false,if_true] at t ⊢ <;>
        first | linear_combination r*t | linear_combination -r*t

theorem interval_bound {x d : ℝ} (cl : ε < 1/2)
    (cover : ∀ t ∈ Set.Icc (0:ℝ) 1, ∃ i : ℤ, |x+d*t-i| ≤ ε) :
    d ≤ 2*ε := by
  obtain ⟨i,a⟩ := cover 0 ⟨le_rfl,zero_le_one⟩
  have nonneg : 0 ≤ ε := le_trans (abs_nonneg _) a
  rw [mul_zero,add_zero,abs_le] at a
  by_contra! big
  have pos : 0 < d := by linarith
  have gap : (i:ℝ)+ε < min ((i:ℝ)+1-ε) (x+d) := lt_min (by linarith) (by linarith)
  obtain ⟨v,p,w⟩ := exists_between gap
  rw [lt_min_iff] at w
  obtain ⟨j,r⟩ := cover ((v-x)/d) ⟨div_nonneg (by linarith) pos.le,
      (div_le_one pos).mpr (by linarith)⟩
  rw [mul_div_cancel₀ _ pos.ne',abs_le] at r
  have lo : (i:ℝ) < j := by linarith
  have up : (j:ℝ) < (i:ℝ)+1 := by linarith
  have low : i < j := by exact_mod_cast lo
  have high : j < i+1 := by exact_mod_cast up
  omega

end
end D0.Condensed.Exchange.Gauge

/- AllLevels -/
namespace D0.Condensed.Exchange.Gauge
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function Reversible TwoSidedGoldenSFT Four Live Aligned Device Timing Sensor Port Palette Receiver
open D0.Foundation.EmpiricalTheoryFactorization D0.Foundation.VerifiabilityNecessity
open D0.Foundation.VerificationCore D0.Foundation.TheoryTransfer
open Device.PhiQ
open scoped goldenRatio

section

variable {m n h l j k price N : ℕ} {s t v w : History} {ε δ : ℝ} {R : Paid.Rig}


theorem long_axis (p : Opened n m j) (cl : ε < 1/2) (obs : Measures j ε) :
    breadth n m ≤ 2*ε := by
  obtain ⟨g,d,ok⟩ := obs
  obtain ⟨s,a⟩ := segment false false n
  obtain ⟨t,b⟩ := segment true true m
  obtain ⟨y,ey⟩ := rep (g (prep s t))
  apply interval_bound (x:=(atPlane s t).2-y.2) cl
  intro c hc
  obtain ⟨v,x,e⟩ := a c hc
  obtain ⟨w,z,f⟩ := b c hc
  have h := ok (prep v w)
  rw [prep_view,read_equal d (identical p x z),← ey] at h
  obtain ⟨_,i,_,q⟩ := (near_mk _ (atPlane v w) y).mp h
  have shift : (atPlane v w).2 - (atPlane s t).2 = breadth n m * c := by
    rw [if_neg (by decide)] at e
    rw [if_pos rfl] at f
    apply mul_left_cancel₀ denom.ne'
    rw [mul_sub,rev,rev,← mul_assoc (φ+r) (breadth _ _),widths]
    linear_combination φ^2 * e - r * f
  refine ⟨i,?_⟩
  rw [← shift,show (atPlane s t).2 - y.2 + ((atPlane v w).2 - (atPlane s t).2) =
    (atPlane v w).2 - y.2 by ring]
  exact q

theorem universal (j : ℕ) (h : 1 ≤ 2*ε) : Measures j ε := by
  refine ⟨fun _ => represented (onGrid ((0,0):Pixel 1)),⟨fun _ => _,fun _ => rfl⟩,?_⟩
  intro x
  obtain ⟨p,hit⟩ := round_torus (by decide : 0 < 1) (Palette.report x)
  rw [show p = (0,0) from Subsingleton.elim _ _] at hit
  exact hit.mono (by rw [halfCell,Nat.cast_one]; linarith)

theorem exact_error (p : Opened n m j) : Measures j ε ↔ min 1 (breadth n m) ≤ 2*ε := by
  constructor
  · intro ok
    by_cases high : 1 ≤ 2*ε
    · exact (min_le_left _ _).trans high
    exact (min_le_right _ _).trans (long_axis p (by linarith) ok)
  · intro h
    exact (min_le_iff.mp h).elim (universal _) (attained p)

theorem early (le : j ≤ stage 0) : Measures j ε ↔ 1 ≤ 2*ε := by
  refine ⟨fun e => ?_,universal j⟩
  have u := (exact_error (opened 0)).mp (weaken e le)
  rwa [min_eq_left (show 1 ≤ breadth 0 0 by simpa only [pow_zero] using (above 0 0).le)] at u

end
end D0.Condensed.Exchange.Gauge

/- SparseRead -/
namespace D0.Condensed.Exchange.Gauge
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function Reversible TwoSidedGoldenSFT Four Live Aligned Device Timing Sensor Port Palette Receiver
open D0.Foundation.EmpiricalTheoryFactorization D0.Foundation.VerifiabilityNecessity
open D0.Foundation.VerificationCore D0.Foundation.TheoryTransfer
open Device.PhiQ
open scoped goldenRatio

section

variable {m n h l j k price N : ℕ} {s t v w : History} {ε δ : ℝ} {R : Paid.Rig}


/-- A small integer can name a high projection. Do not construct
the tower once its bit length already excludes another letter B. -/
theorem fast_grow (i : ℕ) : 2^(2^i) ≤ stage i := by
  induction i with
  | zero => decide
  | succ i ih =>
    rw [pow_succ (2:ℕ) i,pow_mul,stage_succ,threshold]
    exact (Nat.pow_le_pow_left (ih.trans (Nat.le_add_right _ 2)) 2).trans (by omega)

theorem early_stop {v i : ℕ} (h : v.log2 < 2^i) : v < radix (stage i) := by
  have a : v < 2^(v.log2+1) := Nat.lt_log2_self
  have b := a.trans_le (Nat.pow_le_pow_right (by decide : 0 < 2) h)
  have e := b.trans_le (fast_grow i)
  unfold radix
  exact e.trans_le ((Nat.le_add_right _ 2).trans (Nat.le_self_pow (by decide) _))

def trimAt (h v : ℕ) := if v.log2 < 2^h then v else (Port.residue (stage h) v).1

def sparse (old : Bool) (h v : ℕ) := List.ofFn fun i : Fin h =>
  if v.log2 < 2^i.val then true
  else if old then decide ((Port.residue (inside i.val+1) v).1 < radix (inside i.val))
  else decide ((Port.residue (stage (i.val+1)) v).1 < radix (threshold i.val))

theorem unchanged {i v : ℕ} (p : v < radix i) : (Port.residue i v).1 = v := by
  rw [Port.residue,dif_neg (not_le.mpr p)]

theorem trimAt_eq (h v : ℕ) : trimAt h v = (Port.residue (stage h) v).1 := by
  unfold trimAt
  split
  · rename_i e
    exact (unchanged (early_stop e)).symm
  · rfl

theorem sparse_ok (b : Bool) (h v : ℕ) :
    sparse b h v = if b then extraBits h v else letters h v := by
  cases b
  · rw [if_neg (by decide),sparse,letters]
    apply congrArg List.ofFn
    funext i
    split
    · rename_i small
      have p := (early_stop small).trans_le
        (more_slots.monotone ((space i.val).1.trans ((Nat.le_succ _).trans (space _).2.1)))
      have f := p.trans_le (more_slots.monotone (Nat.le_succ _))
      rw [stage_succ,unchanged f,radix_eq,decide_eq_true p]
    · rfl
  · rw [if_pos rfl,sparse,extraBits]
    apply congrArg List.ofFn
    funext i
    split
    · rename_i small
      have p := (early_stop small).trans_le (more_slots.monotone (space i.val).1)
      have f := p.trans_le (more_slots.monotone (Nat.le_succ _))
      rw [unchanged f,radix_eq,decide_eq_true p]
    · rfl

def quickTag (h l v : ℕ) := number (quick h l (finiteStream (sparse false h v))
  (finiteStream (sparse true h v)))

def quickDial (n v : ℕ) := centre (sparse false n v) (sparse true n v)

def fastPacket (h l v : ℕ) :=
  let k := requested h l
  let p : 0 < pixels k := pixels_pos (by unfold k requested; omega)
  let a := quickDial (k+1) v
  (quickTag h l (trimAt h v),(quant _ p a.1,quant _ p a.2))

theorem quickDial_ok (n v : ℕ) : quickDial n v = dial n n v := by
  simp only [quickDial,sparse_ok,if_true,Bool.false_eq_true,if_false,dial]

theorem fastPacket_ok (h l v : ℕ) : fastPacket h l v = packet h l v := by
  simp only [fastPacket,quickDial_ok,trimAt_eq,quickTag,sparse_ok,Bool.false_eq_true,if_false,if_true]
  rfl

end
end D0.Condensed.Exchange.Gauge
