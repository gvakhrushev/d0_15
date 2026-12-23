import D0InvariantPair
import D0Constant
import D0OpenClock
import Mathlib.LinearAlgebra.Matrix.SchurComplement
import D0.Foundation.M1ClassAdmissibility

/-!
Changes to the physical questions, with all old prices retained.
These lemmas do not assert that the questions must be wired.
-/
namespace D0.Tower
open D0.GRFinish D0.Resolution D0.Physical Filter Topology
open scoped Matrix
noncomputable section

section Clock
variable {X Y Z : Type} [Fintype X] [Fintype Y] [DecidableEq X] [DecidableEq Y]

/-- Resetting the entire autonomous input forbids further evolution
that would distinguish this period from the next one. -/
theorem full_reset (u : Matrix X X ℝ) (L : Matrix X Z ℝ) (d : ℕ)
    (reset : u ^ d * L = L) (k : ℕ) : u ^ (k + d) * L = u ^ k * L := by
  rw [pow_add, Matrix.mul_assoc, reset]

/-- Equality at every old time uses the agreement of the two maps on
the launched prefix. One-step intertwining alone would not suffice. -/
theorem old_times (u : Matrix X X ℝ) (U : Matrix Y Y ℝ)
    (T W : Matrix Y X ℝ) (L : Matrix X Z ℝ) (d : ℕ)
    (step : U*T = W*u)
    (visible : ∀ j < d, T*(u^j*L) = W*(u^j*L)) :
    ∀ j ≤ d, U^j*(W*L) = W*(u^j*L) := by
  intro j
  induction j with
  | zero => intro _; simp
  | succ j ih =>
    intro h
    rw [pow_succ', Matrix.mul_assoc, ih (by omega), ← visible j (by omega),
      ← Matrix.mul_assoc, step, Matrix.mul_assoc, ← Matrix.mul_assoc u, ← pow_succ']

/-- Simultaneously preserve the two old operators and every receipt up to
the specified time. The output is pulled back by the chronological map. -/
theorem one_extension (u p q : Matrix X X ℝ) (U P Q : Matrix Y Y ℝ)
    (T W : Matrix Y X ℝ) (L : Matrix X Z ℝ) (d : ℕ)
    (step : U*T = W*u) (left : Uᴴ*U = 1) (right : u*uᴴ = 1)
    (sp : pᴴ=p) (sq : qᴴ=q) (sP : Pᴴ=P) (sQ : Qᴴ=Q)
    (seen : P*T=T*p) (old : Q*W=W*q)
    (before : Q*T=W*q) (after : T*q=W*q)
    (iso : Wᴴ*W = 1) (visible : ∀ j < d, T*(u^j*L) = W*(u^j*L)) :
    let B := Q*U*P
    let b := q*u*p
    Tᴴ*B = b*Tᴴ ∧ Tᴴ*(Bᴴ*B) = (bᴴ*b)*Tᴴ ∧
      ∀ j ≤ d, Wᴴ*(U^j*(W*L)) = u^j*L := by
  obtain ⟨a,e⟩ := D0GRExecution.continued_detector u p q U P Q T W step left right
    sp sq sP sQ seen old before after
  refine ⟨a,e,fun j h => ?_⟩
  rw [old_times u U T W L d step visible j h, ← Matrix.mul_assoc, iso, Matrix.one_mul]

end Clock

/-- When the early receipt is handed out jointly, an isometric upper bound
on each branch plus zero wrong mass fixes the transfer on *both* arms. -/
theorem branches {X : Type} [Fintype X] (μ b e : X → ℝ)
    (mass : ∀ i, 0 < μ i) (total : ∑ i, μ i = 1)
    (positive : ∀ i, 0 < b i) (bounded : ∀ i, b i ≤ 1)
    (early : 1 ≤ ∑ i, μ i * (b i)^2) (late : ∑ i, μ i * (b i-e i)^2 = 0) :
    ∀ i, b i = 1 ∧ e i = 1 := by
  have pos (i : X) (_ : i ∈ Finset.univ) : 0 ≤ μ i * (1-(b i)^2) :=
    mul_nonneg (mass i).le (sub_nonneg.mpr (by nlinarith [positive i, bounded i]))
  have z : ∑ i, μ i * (1-(b i)^2) = 0 := by
    apply le_antisymm _ (Finset.sum_nonneg pos)
    simp only [mul_sub, mul_one, Finset.sum_sub_distrib, total]
    linarith
  intro i
  have a := (Finset.sum_eq_zero_iff_of_nonneg pos).mp z i (Finset.mem_univ i)
  have r := (mul_eq_zero.mp a).resolve_left (mass i).ne'
  have f : b i = 1 := by nlinarith [positive i]
  have s := (Finset.sum_eq_zero_iff_of_nonneg
    (fun j _ => mul_nonneg (mass j).le (sq_nonneg (b j-e j)))).mp late i (Finset.mem_univ i)
  have q := (mul_eq_zero.mp s).resolve_left (mass i).ne'
  exact ⟨f, (sub_eq_zero.mp (sq_eq_zero_iff.mp q)).symm.trans f⟩

variable {F : Family} {C : ℝ}

/-- On the loose single-contact clock, a strict interior counterexample
violates the count implication in the very same GR consumer. -/
theorem loose (p : Sequence F (fun _ => 0) C) (positive : 0 < C)
    (a : ChartData F) (lib : Library) (t : F.Tape) (x : F.Field)
    (candidate : F.liftCandidate t) (tx : F.tends t x)
    (bad : ∃ i u, a.E x i u ≠ 0)
    (small : ∀ k i, |(p.panels t k).dK i / (p.panels t k).U| ≤ C) :
    (served F lib).issued t ∧ ¬ F.stationary t ∧
    ¬ (served F lib).Limits ∧ ¬ (served F lib).Conclusion := by
  have pass : F.tests t Reading.possible := by
    intro k c i s
    let j : Index F t k := (c,i,s)
    apply (score_iff C positive 0 _ ((p.panels t k).places j)).mpr
    simpa only [width, Nat.cast_zero, zero_add, one_mul, magnitude] using
      (show width 0 * |(p.panels t k).dK j / (p.panels t k).U| ≤ C by
        simpa [width] using small k j)
  have issued := (admission F lib).allowed t candidate pass
  have no : ¬ F.stationary t := by
    intro stat
    have sol := (eliminate a t x tx (F.recoverSource (work p) t stat)).2
    obtain ⟨i,u,h⟩ := bad
    exact h ((a.names x i).mp (sol i) u)
  exact ⟨issued,no,fun l => no ((F.transfer (work p) t).mpr
    (l.count t ((F.capacity t).mp pass))),fun h => no (h.2.1 t issued)⟩


/-- No change to the paid infinitesimal probes. For each such probe there
are finite comparisons with step d+1, sharing one bank per comparison.
The old comparison is literally the first member of the list. -/
structure Series (p : Sequence F (fun _ => 0) C) (q : ℕ → ℕ) where
  read : ∀ t k, Index F t k → Fin (q k + 1) → Reading
  first : ∀ t k i, read t k i 0 = ask F t k i
  last : ∀ t k i d, (read t k i d).last.card = (ask F t k i).last.card
  change : ∀ t k, Index F t k → Fin (q k + 1) → ℝ
  single : ∀ t k i, change t k i 0 = (p.panels t k).dK i
  count : ∀ t k i d, |change t k i d| =
    16 * |((read t k i d).left.card : ℝ) - ((read t k i d).right.card : ℝ)|

variable {p : Sequence F (fun _ => 0) C} {q : ℕ → ℕ}

def rate (b : Series p q) (t : F.Tape) (k : ℕ) (i : Index F t k) (d : Fin (q k + 1)) :=
  b.change t k i d / (p.panels t k).U / width d.val

theorem actual_gap (b : Series p q) (t : F.Tape) (k : ℕ) (i : Index F t k)
    (d : Fin (q k + 1)) :
    (b.read t k i d).possible ↔ width d.val * |rate b t k i d| ≤ C := by
  have r := (p.panels t k).unitSize i
  simp only [width, Nat.cast_zero, zero_add, div_one] at r
  have v := (p.panels t k).posU
  have w := width_pos d.val
  rw [gap, b.last, rate, abs_div, abs_of_pos w, mul_div_cancel₀ _ w.ne',
    abs_div, abs_of_pos v, b.count]
  conv_rhs => rhs; rw [← r]
  rw [div_le_div_iff_of_pos_right v]
  exact (mul_le_mul_iff_right₀ (by norm_num : (0:ℝ) < 16)).symm

def fails (r : Reading) : Bool :=
  decide (¬ (r.left.card ≤ r.right.card + r.last.card ∧
              r.right.card ≤ r.left.card + r.last.card))

theorem fails_iff (r : Reading) : fails r = true ↔ ¬ r.possible := by
  rw [access]
  exact decide_eq_true_iff

/-- The consumer needs one Reading per address. Report the first failing
member if there is one. This is a summary of outcomes, never used to
choose the input, the program or the price. -/
def representative (b : Series p q) (t : F.Tape) (k : ℕ) (i : Index F t k) : Reading :=
  b.read t k i (((List.finRange (q k + 1)).find? (fun d => fails (b.read t k i d))).getD 0)

theorem representative_iff (b : Series p q) (t : F.Tape) (k : ℕ) (i : Index F t k) :
    (representative b t k i).possible ↔ ∀ d, (b.read t k i d).possible := by
  unfold representative
  cases h : (List.finRange (q k + 1)).find? (fun d => fails (b.read t k i d)) with
  | none =>
    refine ⟨fun _ d => ?_,fun all => all _⟩
    exact by_contra fun no => (List.find?_eq_none.mp h) d (List.mem_finRange d)
      ((fails_iff _).mpr no)
  | some d =>
    have found := List.find?_some h
    have no := (fails_iff (b.read t k i d)).mp found
    exact ⟨fun yes => False.elim (no yes),fun all => all _⟩

/-- All new requests are served. Only the report to GRFinish is
compressed. No stage, lift, price or field has been changed. -/
def withSeries (b : Series p q) (lib : Library) : Family :=
  { F with
    issued := fun t => ∀ k i d, runs lib (b.read t k i d)
    question := fun t k c j s => representative b t k (c,j,s) }

theorem series_admission (b : Series p q) (lib : Library) :
    (withSeries b lib).Admission := by
  constructor
  · intro t h k c j s
    apply (representative_iff b t k (c,j,s)).mpr
    intro d
    exact (executable _ _ (lib.complete _)).mp (h k (c,j,s) d)
  · intro t _ h k i d
    exact (executable _ _ (lib.complete _)).mpr
      ((representative_iff b t k i).mp (h k i.1 i.2.1 i.2.2) d)

/-- The issued series contains every previously asked singleton. -/
theorem keeps_singles (b : Series p q) (lib : Library) (t : F.Tape)
    (h : (withSeries b lib).issued t) : (served F lib).issued t := by
  intro k c j s
  have r := h k (c,j,s) 0
  rw [b.first] at r
  exact r

/-- Signed secant consistency on arbitrary tapes, before checking any
old return. The last legal step is sufficient for the forward limit. -/
def consistent (b : Series p q) :=
  ∀ t, ∃ e : ℕ → ℝ, Tendsto e atTop (𝓝 0) ∧ ∀ᶠ k in atTop, ∀ i,
    |(p.panels t k).dK i / (p.panels t k).U - rate b t k i (Fin.last (q k))| ≤ e k

theorem whole_source (b : Series p q) (lib : Library)
    (go : Tendsto (fun k => width (q k)) atTop atTop) (same : consistent b)
    (t : F.Tape) (checked : (withSeries b lib).tests t Reading.possible) :
    F.stationary t := by
  obtain ⟨A,z,nonneg,zero,measure⟩ := measured p t
  obtain ⟨e,ez,approx⟩ := same t
  have lim : Tendsto (fun k => A*e k + z k) atTop (𝓝 0) := by
    simpa using (ez.const_mul A).add zero
  refine raw_upper (C := C) (A := A) go lim
    (Eventually.of_forall fun _ => by positivity) ?_
  filter_upwards [measure,approx] with k h a
  have pk : peak C 0 F t k ≤ C / width (q k) + e k := by
    rw [peak,Finset.sup'_le_iff]
    intro i _
    have all := (representative_iff b t k i).mp (checked k i.1 i.2.1 i.2.2)
    have top := (actual_gap b t k i (Fin.last (q k))).mp (all _)
    have r : |rate b t k i (Fin.last (q k))| ≤ C / width (q k) :=
      (le_div_iff₀ (width_pos _)).mpr ((mul_comm ..).trans_le top)
    change score C 0 (ask F t k i) ≤ _
    rw [← magnitude (p.panels t k)]
    have m := add_le_add (a i) r
    rw [add_comm] at m
    have triangle := abs_add_le (rate b t k i (Fin.last (q k)))
      ((p.panels t k).dK i / (p.panels t k).U - rate b t k i (Fin.last (q k)))
    rw [add_sub_cancel] at triangle
    exact triangle.trans (m.trans (add_comm _ _).le)
  exact h.trans ((add_le_add_left (mul_le_mul_of_nonneg_left pk nonneg) _).trans
    (by rw [mul_add,add_assoc]))

/-- Error budget on rounded solutions, including short steps and both signs. -/
def rounded (b : Series p q) (a : ChartData F) (m : Mesh q C) :=
  ∀ x, (∀ i u, a.E x i u = 0) → ∃ t, F.liftCandidate t ∧ F.tends t x ∧
    ∀ k i d, |rate b t k i d - (p.panels t k).signed i| +
      |(p.panels t k).signed i| ≤ m.A * m.h k

theorem two_limits (b : Series p q) (lib : Library) (a : ChartData F) (m : Mesh q C)
    (same : consistent b) (lift : rounded b a m) : (withSeries b lib).Limits := by
  constructor
  · obtain ⟨x,h,e⟩ := a.curved
    exact ⟨x,h,fun i => (a.names x i).mpr (e i)⟩
  · obtain ⟨t,x,i,u,tx,bad⟩ := a.probe
    exact ⟨t,x,tx,fun sol => bad ((a.names x i).mp (sol i) u)⟩
  · intro t pass
    exact (F.transfer (work p) t).mp (whole_source b lib m.go same t
      (((withSeries b lib).capacity t).mpr pass))
  · intro t x tx h
    exact (eliminate a t x tx h).2
  · intro x sol
    obtain ⟨t,ok,tx,err⟩ := lift x (fun i => (a.names x i).mp (sol i))
    refine ⟨t,ok,tx,((withSeries b lib).capacity t).mp ?_⟩
    intro k c j s
    let i : Index F t k := (c,j,s)
    apply (representative_iff b t k i).mpr
    intro d
    apply (actual_gap b t k i d).mpr
    apply le_trans _ (m.budget k)
    have le : width d.val ≤ width (q k) := by
      unfold width
      exact add_le_add_left (Nat.cast_le.mpr (Nat.le_of_lt_succ d.isLt)) _
    apply le_trans (mul_le_mul_of_nonneg_right le (abs_nonneg _))
    apply mul_le_mul_of_nonneg_left _ (width_pos _).le
    apply le_trans _ (err k i d)
    simpa only [sub_add_cancel] using
      abs_add_le (rate b t k i d - (p.panels t k).signed i) ((p.panels t k).signed i)

/-- Use the original consumer, with exactly the singleton paid covector
and the new physical requests. No width growth of the clock is used. -/
theorem assemble (b : Series p q) (lib : Library) (a : ChartData F) (m : Mesh q C)
    (same : consistent b) (lift : rounded b a m) :
    (withSeries b lib).Limits ∧ (withSeries b lib).Admission ∧
    (withSeries b lib).Work ∧ (withSeries b lib).Conclusion := by
  have prev := work p
  have w : (withSeries b lib).Work := ⟨prev.positive,prev.right,prev.residual⟩
  have l := two_limits b lib a m same lift
  have ad := series_admission b lib
  exact ⟨l,ad,w,(withSeries b lib).sameFamily l ad w⟩


open D0.Foundation.M1ClassAdmissibility

/-- The catalogue can reorder the complete list of candidate reversible
assignments. It cannot change which comparisons were physically requested. -/
def schedules (b : Series p q) : CatalogueSystem where
  Candidate := Bool
  Catalogue := Library
  Output := F.Tape → Prop
  eval active lib := if active then (withSeries b lib).issued else (served F lib).issued

theorem independent (b : Series p q) (mode : Bool) :
    M1ClassAdmissible (schedules b) mode := by
  intro l r
  change Library at l r
  cases mode with
  | false => exact unchanged F l r
  | true =>
    have eq : runs l = runs r := by
      funext x
      exact congrArg (· = true) (schedule_invariant x _ _ (l.complete _) (r.complete _))
    change (fun t => ∀ k i d, runs l (b.read t k i d)) =
      (fun t => ∀ k i d, runs r (b.read t k i d))
    rw [eq]

/-- A differing verdict on a paid tape. Both protocols are independent of
all complete enumerations. This is a necessity test, not a comparison
between a new tape and an old tape standing for different fields. -/
theorem separate (b : Series p q) (a : ChartData F)
    (positive : 0 < C) (go : Tendsto (fun k => width (q k)) atTop atTop)
    (same : consistent b) (t : F.Tape) (x : F.Field)
    (candidate : F.liftCandidate t) (tx : F.tends t x)
    (bad : ∃ i u, a.E x i u ≠ 0)
    (small : ∀ k i, |(p.panels t k).dK i / (p.panels t k).U| ≤ C) :
    (∀ mode : Bool, M1ClassAdmissible (schedules b) mode) ∧
    ∀ lib, (served F lib).issued t ∧ ¬ (withSeries b lib).issued t ∧
      ¬ (served F lib).Limits ∧ ¬ (served F lib).Conclusion := by
  refine ⟨independent b,fun lib => ?_⟩
  obtain ⟨pass,no,notLim,notCon⟩ := loose p positive a lib t x candidate tx bad small
  exact ⟨pass,fun h => no (whole_source b lib go same t
    ((series_admission b lib).required t h)),notLim,notCon⟩

/-- The full limit with no multiplier of T beyond M^2. Each new issue
adds one possible length to the request. The only general asymptotic
inputs left here are chart data and signed consistency and sampling. -/
theorem depth (b : Series p id) (lib : Library) (a : ChartData F) (A : ℝ)
    (pos : 0 < C) (nonneg : 0 ≤ A) (same : consistent b) :
    ∃ J : ℕ, ∃ mesh : Mesh id C, mesh.A = A ∧
    mesh.h = (fun k => (1/4 : ℝ)^J * (1/4 : ℝ)^k) ∧
    (rounded b a mesh → (withSeries b lib).Conclusion) := by
  obtain ⟨J,budget⟩ := uniform_start C A pos nonneg
  let m : Mesh id C := ⟨(historic_width A).1,pos,(fun k => (1/4 : ℝ)^J * (1/4 : ℝ)^k),
    A,budget⟩
  exact ⟨J,m,rfl,rfl,fun h => (assemble b lib a m same h).2.2.2⟩

/-- On a component already satisfying the mixed, scale, and current
equations, just one actual comparison per issue is sufficient.
No test at any other address is used to eliminate the last constant. -/
theorem one_scalar {X : Type} (r : Component X) (x : X)
    (b : Series p q) (t : F.Tape) {D L : ℝ} (volume : 0 < D) (ruler : 0 < L)
    (growth : cofinal (Set.range q))
    (read : ∀ᶠ k in atTop, (b.read t k (scaleIndex F t k) (Fin.last (q k))).possible)
    (law : Tendsto (fun k => rate b t k (scaleIndex F t k) (Fin.last (q k)))
      atTop (𝓝 (3*D*r.b₀ x/L))) :
    r.c = 0 ∧ ∀ y, r.b₀ y = 0 ∧ r.b₁₅ y = 0 ∧ ∀ i j, r.E y i j = 0 := by
  let y := 3*D*r.b₀ x/L
  let f := fun k => rate b t k (scaleIndex F t k) (Fin.last (q k))
  have err : Tendsto (fun k => |y| - |f k|) atTop (𝓝 0) := by
    simpa [y,f] using (tendsto_const_nhds (x := |y|)).sub law.abs
  have pass : ∀ᶠ k in atTop, width (q k) * |f k| ≤ C := by
    filter_upwards [read] with k good
    exact (actual_gap b t k _ _).mp good
  have vanish : 3*D*r.b₀ x/L = 0 := abs_eq_zero.mp
    (single_sound growth (abs_nonneg y) err (Eventually.of_forall fun k => by linarith) pass)
  have u := (div_eq_zero_iff.mp vanish).resolve_right ruler.ne'
  have atx := (mul_eq_zero.mp u).resolve_left (by positivity)
  have z := scale_row r x
  rw [atx,mul_zero,eq_comm] at z
  have c : r.c = 0 :=
    (mul_eq_zero.mp ((mul_eq_zero.mp z).resolve_right (r.nz x).ne')).resolve_left
      (by norm_num)
  refine ⟨c,fun t' => ?_⟩
  have h : r.lam t' = 0 := by rw [r.connected,c,zero_mul]
  exact ⟨by linarith [r.localScale t',r.relative t'],
    by linarith [r.localScale t',r.relative t'],fun i j => by rw [r.mixed,h,zero_mul]⟩


/-- Truncation at a coarser unit is a literal projection even for
negative entries. Nodes use a factor 4096 and raw spatial links 1024. -/
theorem prefix_digits (x : ℝ) (m : ℕ) (pos : 0 < m) :
    ⌊x * (m:ℝ)⌋ / (m:ℤ) = ⌊x⌋ := by
  rw [← Int.floor_div_natCast, mul_div_cancel_right₀ _ (by positivity)]

/-- Exact area of the last positions and the price unit, side 1/16.
The common number of questions and D₂ are included in a. -/
theorem scales (n s a : ℝ) (hn : 0 < n) (hs : 0 < s) (ha : 0 < a) :
    let T := s*n^12
    let G := 576*a*(16*T)^3*(n/16)^4
    let U := 32*a*(2*T)^4/n^8
    G = 36*a*s^3*n^40 ∧ U = 512*a*s^4*n^40 ∧
    16*G/U = 9/(8*s) ∧ 16/U = 1/(32*a*s^4*n^40) := by
  dsimp
  constructor
  · ring
  constructor
  · field_simp
    ring
  constructor <;> field_simp <;> ring

/-- The width of the word need not impose a vanishing contact tolerance.
Only the gap in *reporting* a normalized reading is forced to shrink. -/
theorem resolution (n a : ℕ → ℝ) (go : Tendsto n atTop atTop)
    (hn : ∀ k, 0 < n k) (ha : ∀ k, 1 ≤ a k) :
    let T := fun k => n k ^ 12
    let G := fun k => 576*a k*(16*T k)^3*(n k/16)^4
    let U := fun k => 32*a k*(2*T k)^4/n k^8
    Tendsto (fun k => 16/U k) atTop (𝓝 0) ∧
      (∀ k, 16*G k/U k = 9/8) ∧ ¬ Tendsto (fun k => 16*G k/U k) atTop (𝓝 0) := by
  intro T G U
  have eq (k : ℕ) : 16*G k/U k = 9/8 ∧ 16/U k = 1/(32*a k*n k^40) := by
    have pos : 0 < a k := lt_of_lt_of_le zero_lt_one (ha k)
    simpa only [G,U,T,one_mul,mul_one,one_pow] using
      (scales (n k) 1 (a k) (hn k) one_pos pos).2.2
  have const : (fun k => 16*G k/U k) = (fun _ => (9:ℝ)/8) := funext fun k => (eq k).1
  refine ⟨?_,fun k => (eq k).1,?_⟩
  · have big : Tendsto (fun k => 32*a k*n k^40) atTop atTop := by
      have pow := (tendsto_pow_atTop (α := ℝ) (n := 40) (by decide)).comp go
      apply tendsto_atTop_mono _ pow
      intro k
      change n k^40 ≤ 32*a k*n k^40
      have z := hn k
      exact le_mul_of_one_le_left (by positivity) (by linarith [ha k])
    simp_rw [fun k => (eq k).2,one_div]
    exact big.inv_tendsto_atTop
  · rw [const]
    intro lim
    have h : (9:ℝ)/8 = 0 := tendsto_nhds_unique tendsto_const_nhds lim
    norm_num at h


section Pins
variable {I : Type} [DecidableEq I]

/-- Same set of controlled exchanges. The control pin is c and is never
a target. The physical input bit j is delivered last. -/
def wire (c : I) (mask x : I → Bool) : I → Bool :=
  fun i => x i ^^ (x c && mask i)

def flipAt (j : I) (x : I → Bool) : I → Bool :=
  fun i => if i = j then !(x i) else x i

omit [DecidableEq I] in
theorem reversible (c : I) (mask : I → Bool) (hc : mask c = false) :
    Function.Involutive (wire c mask) := by
  intro x
  funext i
  simp [wire,hc]

theorem early_pin (c j : I) (mask x : I → Bool) (hc : mask c = false)
    (early : c ≠ j) :
    wire c mask (flipAt j (wire c mask x)) = flipAt j x := by
  funext i
  by_cases h : i = j
  · subst i
    simp only [wire,flipAt,if_neg early,hc]
    cases x j <;> cases x c <;> cases mask j <;> rfl
  · simp [wire,flipAt,h,early,hc]

theorem late_pin (j : I) (mask x : I → Bool) (hj : mask j = false) :
    wire j mask (flipAt j (wire j mask x)) =
      fun i => if i = j then !(x i) else x i ^^ mask i := by
  funext i
  by_cases h : i = j
  · subst i
    simp [wire,flipAt,hj]
  · simp only [wire,flipAt,if_neg h,hj]
    cases x j <;> cases x i <;> cases mask i <;> rfl

/-- The earlier and later controls give genuinely distinct pairs in the
same input space even though both preserve the equality count. -/
theorem two_wirings (c j : I) (mask x : I → Bool)
    (hc : mask c = false) (hj : mask j = false) (early : c ≠ j)
    (nonempty : ∃ i, mask i = true) :
    (∀ y, (wire j mask y = wire j mask x ↔ y = x) ∧
      (wire c mask y = wire c mask x ↔ y = x)) ∧
    wire j mask (flipAt j (wire j mask x)) ≠ wire c mask (flipAt j (wire c mask x)) := by
  refine ⟨fun y => ⟨(reversible j mask hj).injective.eq_iff,
    (reversible c mask hc).injective.eq_iff⟩,?_⟩
  obtain ⟨i,hi⟩ := nonempty
  have ne : i ≠ j := by intro eq; rw [eq,hj] at hi; contradiction
  rw [early_pin c j mask x hc early, late_pin j mask x hj]
  intro h
  have f := congrFun h i
  simp [ne,hi,flipAt] at f

end Pins


section Cost
open D0.OpenClock Matrix
variable {I : Type} [Fintype I] [DecidableEq I]

/-- Express the determinant using the delayed-to-delayed block alone.
All unobserved columns are retained. The projector is not conjugated. -/
theorem delayed_block (P U : Op I) (z : ℂ)
    (star : Pᴴ = P) (proj : P*P=P) (unit : U*Uᴴ=1) :
    let Q := 1-P
    feedback z P U = (1-z • (Q-(Q*U*Q)*(Q*U*Q)ᴴ)).det := by
  let Q := 1-P
  have self : Qᴴ = Q := by simp [Q,star]
  have square : Q*Q=Q := by
    unfold Q
    rw [Matrix.sub_mul, Matrix.one_mul, Matrix.mul_sub, Matrix.mul_one,proj,sub_self,sub_zero]
  have r : Q*U*P*Uᴴ*Q = Q-(Q*U*Q)*(Q*U*Q)ᴴ := by
    have h : P = 1-Q := by simp [Q]
    have a : Q*U*Uᴴ*Q = Q := by
      rw [Matrix.mul_assoc Q U, unit, Matrix.mul_one, square]
    rw [h, Matrix.mul_sub (Q*U) 1 Q, Matrix.mul_one,
      Matrix.sub_mul (Q*U) (Q*U*Q) Uᴴ, Matrix.sub_mul (Q*U*Uᴴ) (Q*U*Q*Uᴴ) Q, a]
    simp only [conjTranspose_mul,self]
    rw [← Matrix.mul_assoc (Q*U*Q), Matrix.mul_assoc (Q*U) Q Q, square,
      Matrix.mul_assoc (Q*U*Q) Uᴴ Q]
  change feedback z P U = (1-z • (Q-(Q*U*Q)*(Q*U*Q)ᴴ)).det
  have l : (z • (P*Uᴴ*Q)) * (Q*U*P) = z • (P * Uᴴ * Q * U * P) := by
    rw [Matrix.smul_mul, ← Matrix.mul_assoc, ← Matrix.mul_assoc,
      Matrix.mul_assoc (P*Uᴴ) Q Q, square]
  have g : (Q*U*P) * (z • (P*Uᴴ*Q)) = z • (Q*U*P*Uᴴ*Q) := by
    rw [Matrix.mul_smul, ← Matrix.mul_assoc, ← Matrix.mul_assoc,
      Matrix.mul_assoc (Q*U) P P, proj]
  unfold feedback
  change (1-z • (P * Uᴴ * Q * U * P)).det = _
  rw [← l,det_one_sub_mul_comm,g,r]

/-- Same scene and gain, same tariff on the whole clock. A rearrangement
on the open passages can change a first delivery even when the block
on delayed names is exactly fixed. No invariance of P under e is assumed. -/
theorem equal_cost (e : Equiv.Perm I) (B C : Op (Fin 33)) (β z : ℝ) (copies : ℕ)
    (P U : Op I) (star : Pᴴ=P) (proj : P*P=P) (unit : U*Uᴴ=1)
    (same : (1-P)*move e U*(1-P) = (1-P)*U*(1-P)) :
    price B C β z copies P (move e U) = price B C β z copies P U := by
  have u : move e U * (move e U)ᴴ = 1 := by
    rw [D0.OpenClock.adjoint, ← map_mul, unit, map_one]
  rw [price,price,heat,delayed_block _ _ _ star proj u,delayed_block _ _ _ star proj unit]
  rw [same]

end Cost

section Internal

/-- A chain consists only of comparisons of adjacent occupied bits.
The first input is an occupied endpoint, with neither value prescribed. -/
def edges (r : Bool) : List Bool → List Bool
  | [] => []
  | a :: as => (r ^^ a) :: edges a as

def fromEdges (r : Bool) : List Bool → List Bool
  | [] => []
  | b :: bs => (r ^^ b) :: fromEdges (r ^^ b) bs

theorem orientations (r : Bool) (xs : List Bool) :
    edges (!r) (xs.map Bool.not) = edges r xs := by
  induction xs generalizing r with
  | nil => rfl
  | cons a as ih =>
    simp only [List.map_cons, edges, ih]
    cases r <;> cases a <;> rfl

theorem recover_all (r : Bool) (xs : List Bool) :
    fromEdges r (edges r xs) = xs ∧ edges r (fromEdges r xs) = xs := by
  induction xs generalizing r with
  | nil => exact ⟨rfl,rfl⟩
  | cons a as ih =>
    have h : (r ^^ (r ^^ a)) = a := by cases r <;> cases a <;> rfl
    simp only [fromEdges,edges,h,(ih a).1,(ih (r ^^ a)).2,and_self]

theorem complete_comparison (r : Bool) (x y : List Bool) :
    edges r x = edges r y ↔ x = y := by
  constructor
  · intro h
    simpa only [(recover_all r x).1,(recover_all r y).1] using congrArg (fromEdges r) h
  · rintro rfl
    rfl

theorem opposite (r : Bool) (w : List Bool) :
    fromEdges (!r) w = (fromEdges r w).map Bool.not := by
  induction w generalizing r with
  | nil => rfl
  | cons a as ih =>
    have h : ((!r) ^^ a) = !(r ^^ a) := by cases r <;> cases a <;> rfl
    simp only [fromEdges,h,ih,List.map_cons]

theorem decoded_size (r : Bool) (w : List Bool) :
    (fromEdges r w).length = w.length := by
  induction w generalizing r <;> simp [fromEdges, *]

def changed : List Bool → List Bool → ℕ
  | a :: as, b :: bs => (if a = b then 0 else 1) + changed as bs
  | _, _ => 0

theorem changed_opposite (w : List Bool) :
    changed w (w.map Bool.not) = w.length := by
  induction w with
  | nil => rfl
  | cons a as ih => cases a <;> simp [changed,ih,Nat.add_comm]

/-- Exact size of the component cut off by the last comparison. -/
theorem component_size (r a : Bool) (pre post : List Bool) :
    changed (fromEdges r (pre ++ a :: post)) (fromEdges r (pre ++ (!a) :: post))
      = post.length + 1 := by
  induction pre generalizing r with
  | nil =>
    have h : (r ^^ (!a)) = !(r ^^ a) := by cases r <;> cases a <;> rfl
    have ne : (r ^^ a) ≠ !(r ^^ a) := by cases r <;> cases a <;> decide
    simp only [List.nil_append,fromEdges,h,opposite,changed,if_neg ne,changed_opposite,
      decoded_size,Nat.add_comm 1]
  | cons a' as ih =>
    simp [fromEdges,changed,ih]

/-- Every changed position can point in the same direction.
The reverse prepared orientation supplies the other sign. -/
theorem aligned (r v : Bool) (n : ℕ) :
    fromEdges r ((r ^^ v) :: List.replicate n false) = List.replicate (n+1) v := by
  have h (m : ℕ) : fromEdges v (List.replicate m false) = List.replicate m v := by
    induction m with
    | zero => rfl
    | succ m ih => simp [List.replicate_succ,fromEdges,ih]
  have e : (r ^^ (r ^^ v)) = v := by cases r <;> cases v <;> rfl
  simp only [fromEdges,e,h,List.replicate_succ]


/-- Append a comparison to either end of the growing path. Every
previously decoded request survives as the actual prefix. -/
theorem fromEdges_prefix (r : Bool) (xs ys : List Bool) :
    (fromEdges r (xs ++ ys)).take xs.length = fromEdges r xs := by
  induction xs generalizing r with
  | nil => rfl
  | cons a as ih => simp [fromEdges,ih]

theorem common_prefix (u v w : List Bool) :
    changed (u ++ v) (u ++ w) = changed v w := by
  induction u <;> simp [changed, *]

/-- The same old socket a is always delivered last. The reference is
the common occupied vertex. Its neighbours have relative values o and a. -/
def arms (o a : Bool) (pre post : List Bool) :=
  (o :: fromEdges o pre) ++ (a :: fromEdges a post)

theorem fixed_socket (o a : Bool) (pre post : List Bool) :
    changed (arms o a pre post) (arms o (!a) pre post) = post.length + 1 := by
  rw [arms,arms,common_prefix]
  simpa only [List.nil_append,fromEdges,Bool.false_xor] using
    component_size false a [] post

/-- Each prefix of the receipt list can index a chain. Both variants
keep the same two original neighbours and the same withheld comparison.
The integer d is the offset from the single step. -/
def present (first : Bool) (n : ℕ) (d : Fin (n+1)) : Prop :=
  ∃ (r a : Bool) (pre post : List Bool), pre.length + post.length ≤ n ∧
    (if first then pre = [] else post = []) ∧
    changed (arms r a pre post) (arms r (!a) pre post)
      = d.val + 1

theorem access_ends (first : Bool) (n : ℕ) (d : Fin (n+1)) :
    present first n d ↔ first = true ∨ d = 0 := by
  constructor
  · rintro ⟨r,a,pre,post,_,side,eq⟩
    rw [fixed_socket] at eq
    cases first with
    | true => exact Or.inl rfl
    | false =>
      right
      have h : post = [] := side
      simp [h] at eq
      exact eq
  · rintro (h|h)
    · subst first
      exact ⟨false,false,[],List.replicate d.val false,by simpa using Nat.le_of_lt_succ d.isLt,
        rfl,by rw [fixed_socket,List.length_replicate]⟩
    · subst d
      exact ⟨false,false,[],[],by simp,by cases first <;> rfl,fixed_socket false false [] []⟩

def inside (b : Series p q) (first : Bool) (lib : Library) : Family :=
  { F with
    issued := fun t => ∀ k i d, present first (q k) d → runs lib (b.read t k i d)
    question := fun t k c j s =>
      if first then representative b t k (c,j,s) else ask F t k (c,j,s) }

theorem head_family (b : Series p q) (lib : Library) :
    inside b true lib = withSeries b lib := by
  simp only [inside,withSeries,access_ends,true_or,true_implies,if_true]

theorem tail_family (b : Series p q) (lib : Library) :
    inside b false lib = served F lib := by
  have eq : (fun t => ∀ k i d, present false (q k) d → runs lib (b.read t k i d)) =
      (fun t => F.tests t (runs lib)) := by
    funext t
    apply propext
    constructor
    · intro all k c j s
      have h := all k (c,j,s) 0 ((access_ends _ _ _).mpr (Or.inr rfl))
      rw [b.first] at h
      exact h
    · intro all k i d hd
      have e : d = 0 := ((access_ends _ _ _).mp hd).resolve_left (by decide)
      rw [e,b.first]
      exact all k i.1 i.2.1 i.2.2
  simp only [inside,eq,served,Bool.false_eq_true,if_false]

/-- Same paid family, opposite verdict on the nonstationary tape.
For the other endpoint every part of the original conclusion holds. -/
theorem closed_comparison (b : Series p q) (a : ChartData F) (m : Mesh q C)
    (same : consistent b) (lift : rounded b a m)
    (t : F.Tape) (x : F.Field) (candidate : F.liftCandidate t)
    (tx : F.tends t x) (bad : ∃ i u, a.E x i u ≠ 0)
    (small : ∀ k i, |(p.panels t k).dK i / (p.panels t k).U| ≤ C) :
    ∀ lib, (inside b false lib).issued t ∧ ¬ (inside b false lib).Conclusion ∧
      ¬ (inside b true lib).issued t ∧ (inside b true lib).Conclusion := by
  intro lib
  obtain ⟨pass,fail,_,no⟩ := (separate b a m.positive m.go same t x candidate tx bad small).2 lib
  refine ⟨?_,by rw [tail_family]; exact no,?_,by
    rw [head_family]
    exact (assemble b lib a m same lift).2.2.2⟩
  · intro k i d hd
    have h : d = 0 := ((access_ends _ _ _).mp hd).resolve_left (by decide)
    rw [h,b.first]
    exact pass k i.1 i.2.1 i.2.2
  · intro all
    exact fail (fun k i d => all k i d ((access_ends _ _ _).mpr (Or.inl rfl)))


/-- Keep the two changes from the same centre. The Fin 74 entries
number 40 belong to the temporal boost of the second ruler. -/
def even40 (b : Series p q) (t : F.Tape) (k : ℕ) (d : Fin (q k + 1)) :=
  width d.val * rate b t k (0,40,true) d + width d.val * rate b t k (0,40,false) d

theorem paired_cap (b : Series p q) (lib : Library) (t : F.Tape)
    (issued : (withSeries b lib).issued t) (k : ℕ) (d : Fin (q k + 1)) :
    |even40 b t k d| ≤ 2*C := by
  have h (s : Bool) : |width d.val * rate b t k (0,40,s) d| ≤ C := by
    rw [abs_mul,abs_of_pos (width_pos d.val)]
    exact (actual_gap b t k (0,40,s) d).mp
      ((executable _ _ (lib.complete _)).mp (issued k (0,40,s) d))
  rw [even40,two_mul]
  exact (abs_add_le _ _).trans (add_le_add (h true) (h false))

open D0.FrameTest in
/-- In the 1/16 box s=1. On the expanding solution, no choice of a
regular local Lorentz frame can absorb a distance asymptotic to ρ*n^3
with ρ>9/4. The geometric convergence estimate is an explicit input. -/
theorem distance_cap {p' : Sequence F (fun _ => 0) (9/8)}
    (b : Series p' q) (lib : Library) (t : F.Tape)
    (issued : (withSeries b lib).issued t)
    (K : ℕ → ℕ) (d : ∀ j, Fin (q (K j) + 1)) (L : Mat) (hl : lorentz L)
    (ρ : ℝ)
    (limit : Tendsto (fun j => even40 b t (K j) (d j)) atTop
      (𝓝 (ρ^2 * temporal (block L)))) :
    ρ ≤ 9/4 := by
  have z : |ρ^2 * temporal (block L)| ≤ 2*((9:ℝ)/8) :=
    le_of_tendsto limit.abs (Eventually.of_forall fun j => paired_cap b lib t issued _ (d j))
  rw [abs_mul,abs_of_nonneg (sq_nonneg ρ)] at z
  nlinarith [mul_le_mul_of_nonneg_left (lower L hl) (sq_nonneg ρ)]

open D0.FrameTest in
/-- If every convergent tape for this solution has such a subsequence,
both the backward obligation and the final equivalence are false. -/
theorem no_unlimited_replay {p' : Sequence F (fun _ => 0) (9/8)}
    (b : Series p' q) (lib : Library) (x : F.Field) (sol : F.solves x)
    (all : ∀ t, F.tends t x → ∃ (K : ℕ → ℕ) (d : ∀ j, Fin (q (K j) + 1))
      (L : Mat) (ρ : ℝ), lorentz L ∧ 9/4 < ρ ∧
      Tendsto (fun j => even40 b t (K j) (d j)) atTop (𝓝 (ρ^2 * temporal (block L)))) :
    ¬ (inside b true lib).Limits ∧ ¬ (inside b true lib).Conclusion := by
  rw [head_family]
  have ban (t : F.Tape) (tx : F.tends t x) (ok : (withSeries b lib).issued t) : False := by
    obtain ⟨K,d,L,ρ,hl,large,h⟩ := all t tx
    exact not_lt_of_ge (distance_cap b lib t ok K d L hl ρ h) large
  constructor
  · intro l
    obtain ⟨t,c,tx,tests⟩ := l.backward x sol
    exact ban t tx ((series_admission b lib).allowed t c
      (((withSeries b lib).capacity t).mpr tests))
  · intro h
    obtain ⟨t,ok,tx,_⟩ := (h.2.2.2.2 x).mp sol
    exact ban t tx ok

/-- All descendants of an old comparison stay this far apart. Euclidean
division agrees with the physical truncation on both signed half-lines. -/
theorem retained_gap {i j x y L : ℤ} (pos : 0 < L) (hx : x / L = i) (hy : y / L = j) :
    (j-i-1)*L+1 ≤ y-x := by
  have l := (Int.ediv_eq_iff_of_pos pos).mp hx
  have r := (Int.ediv_eq_iff_of_pos pos).mp hy
  rw [sub_mul,sub_mul,one_mul]
  omega

theorem nearest_extensions (i j L : ℤ) (pos : 0 < L) :
    ∃ x y : ℤ, x / L = i ∧ y / L = j ∧ y-x = (j-i-1)*L+1 := by
  refine ⟨i*L+L-1,j*L,?_,?_,by ring⟩
  · rw [Int.ediv_eq_iff_of_pos pos]
    omega
  · rw [Int.ediv_eq_iff_of_pos pos]
    omega

/-- Even if different fine witnesses may be used at each accuracy, an
old pair can only persist as an infinitesimal at distance at most one. -/
def closeExtensions (i j : ℤ) : Prop :=
  ∀ b : ℕ, ∃ L x y : ℤ, 0 < L ∧ x / L = i ∧ y / L = j ∧ (b:ℤ)*|y-x| < L

theorem refinable_iff {i j : ℤ} (lt : i < j) : closeExtensions i j ↔ j-i = 1 := by
  constructor
  · intro h
    obtain ⟨L,x,y,pos,hx,hy,near⟩ := h 1
    rw [Nat.cast_one,one_mul] at near
    have lower := retained_gap pos hx hy
    by_contra ne
    have big : 1 ≤ j-i-1 := by omega
    have w := mul_le_mul_of_nonneg_right big pos.le
    rw [one_mul] at w
    exact (not_le_of_gt near) (le_trans (by omega : L ≤ y-x) (le_abs_self _))
  · intro eq b
    have pos : 0 < (b:ℤ)+1 := by omega
    obtain ⟨x,y,hx,hy,dist⟩ := nearest_extensions i j _ pos
    refine ⟨_,x,y,pos,hx,hy,?_⟩
    simp only [dist,eq,sub_self,zero_mul,zero_add,abs_one,mul_one]
    omega

/-- The contact of largest distance at each issue is itself required
to reappear as a small perturbation on finer versions of the same value.
Re-reading a receipt at its old scale is a different operation. -/
def inherited (q : ℕ → ℕ) : Prop :=
  ∀ k, ∃ i j : ℤ, j-i = (q k : ℤ)+1 ∧ closeExtensions i j

theorem inherited_single (persistence : inherited q) (k : ℕ) : q k = 0 := by
  obtain ⟨i,j,gap,near⟩ := persistence k
  have h := (refinable_iff (i := i) (j := j) (by omega)).mp near
  omega

/-- The stronger interpretation of retention cannot restore the
count implication or the original GR conclusion on the loose clock. -/
theorem inherited_fails (b : Series p q) (persistence : inherited q)
    (positive : 0 < C) (a : ChartData F) (lib : Library) (t : F.Tape) (x : F.Field)
    (candidate : F.liftCandidate t) (tx : F.tends t x)
    (bad : ∃ i u, a.E x i u ≠ 0)
    (small : ∀ k i, |(p.panels t k).dK i / (p.panels t k).U| ≤ C) :
    (withSeries b lib).issued t ∧ ¬ (withSeries b lib).Limits ∧
      ¬ (withSeries b lib).Conclusion := by
  obtain ⟨pass,no,_,_⟩ := loose p positive a lib t x candidate tx bad small
  have ok : (withSeries b lib).issued t := by
    intro k i d
    have eq : d = 0 := by
      apply Fin.ext
      have e := inherited_single persistence k
      have h := d.isLt
      change d.val = 0
      omega
    rw [eq,b.first]
    exact pass k i.1 i.2.1 i.2.2
  refine ⟨ok,?_,fun h => no (h.2.1 t ok)⟩
  intro limits
  exact no ((F.transfer (work p) t).mpr (limits.count t
    (((withSeries b lib).capacity t).mp ((series_admission b lib).required t ok))))

/-- A prefix of the already issued trace realizes each intermediate count.
The trace itself can be arbitrary. -/
theorem subrequest (w : List Bool) (side : Bool) (n : ℕ) :
    (∃ u v, w = u ++ v ∧ u.count side = n) ↔ n ≤ w.count side := by
  constructor
  · rintro ⟨u,v,rfl,rfl⟩
    simp [List.count_append]
  · intro h
    induction w generalizing n with
    | nil =>
      have e : n = 0 := by simpa using h
      exact ⟨[],[],rfl,by simp [e]⟩
    | cons a w ih =>
      by_cases eq : a = side
      · subst a
        rw [List.count_cons_self] at h
        cases n with
        | zero => exact ⟨[],_,rfl,rfl⟩
        | succ n =>
          obtain ⟨u,v,rfl,eq⟩ := ih n (by omega)
          exact ⟨side :: u,v,rfl,by rw [List.count_cons_self,eq]⟩
      · rw [List.count_cons_of_ne eq] at h
        obtain ⟨u,v,rfl,e⟩ := ih n h
        exact ⟨a :: u,v,rfl,by rw [List.count_cons_of_ne eq,e]⟩

/-- Either of the two ORIGINAL edges can be withheld, one at a time,
on the same path. The first list is the already accessible side.
No other edge is made available as a late input. -/
def offered (w : List Bool) (d : ℕ) : Prop :=
  ∃ (late : Bool) (u v : List Bool) (o a : Bool) (xs ys : List Bool),
    w = u ++ v ∧ xs.length = u.count (!late) ∧ ys.length = u.count late ∧
    changed (arms o a xs ys) (arms o (!a) xs ys) = d+1

def biggest (w : List Bool) := max (w.count false) (w.count true)

theorem either_edge (w : List Bool) (d : ℕ) : offered w d ↔ d ≤ biggest w := by
  rw [biggest,le_max_iff]
  have eq : (d ≤ w.count false ∨ d ≤ w.count true) ↔ ∃ e : Bool, d ≤ w.count e := by
    constructor
    · rintro (h|h)
      · exact ⟨false,h⟩
      · exact ⟨true,h⟩
    · rintro ⟨e,h⟩
      cases e <;> simp_all
  rw [eq]
  constructor
  · rintro ⟨e,u,v,o,a,xs,ys,h,_,y,z⟩
    rw [fixed_socket,y] at z
    exact ⟨e,(subrequest w e d).mp ⟨u,v,h,by omega⟩⟩
  · rintro ⟨e,h⟩
    obtain ⟨u,v,shaped,num⟩ := (subrequest w e d).mpr h
    refine ⟨e,u,v,false,false,List.replicate (u.count (!e)) false,
      List.replicate d false,shaped,List.length_replicate,?_,?_⟩
    · rw [List.length_replicate,num]
    · rw [fixed_socket,List.length_replicate]

theorem both_bounds (w : List Bool) :
    w.length ≤ 2 * biggest w ∧ biggest w ≤ w.length := by
  have size : w.length = w.count false + w.count true := by
    induction w with
    | nil => rfl
    | cons a w ih =>
      cases a <;> simp [ih] <;> omega
  unfold biggest
  omega

/-- A two-sided request removes even the asymptotic hypothesis on the
attachment schedule. The regular analytic inputs are those of assemble. -/
theorem either_limit (trace : ℕ → List Bool) (depths : ∀ k, (trace k).length = k)
    (b : Series p (fun k => biggest (trace k))) (lib : Library)
    (a : ChartData F) (A : ℝ) (pos : 0 < C) (nonneg : 0 ≤ A) (same : consistent b) :
    (∀ k d, offered (trace k) d ↔ d ≤ biggest (trace k)) ∧
    ∃ J : ℕ, ∃ mesh : Mesh (fun k => biggest (trace k)) C, mesh.A = A ∧
      mesh.h = (fun k => (1/4 : ℝ)^J * (1/4 : ℝ)^k) ∧
      (rounded b a mesh → (withSeries b lib).Conclusion) := by
  refine ⟨fun k => either_edge (trace k),?_⟩
  have go : Tendsto (fun k => width (biggest (trace k))) atTop atTop := by
    refine tendsto_atTop_mono (f := fun k : ℕ => (k : ℝ) / 2) (fun k => ?_)
      (tendsto_natCast_atTop_atTop.atTop_div_const (by norm_num))
    have less := (both_bounds (trace k)).1
    rw [depths] at less
    have h : (k : ℝ) ≤ 2 * (biggest (trace k) : ℝ) := by exact_mod_cast less
    unfold width
    linarith
  obtain ⟨J,budget⟩ := uniform_start C A pos nonneg
  have cut (k : ℕ) : width (biggest (trace k)) *
      (A * ((1/4 : ℝ)^J * (1/4 : ℝ)^k)) ≤ C := by
    have u := (both_bounds (trace k)).2
    rw [depths] at u
    apply le_trans _ (budget k)
    apply mul_le_mul_of_nonneg_right _ (by positivity)
    exact add_le_add_left (Nat.cast_le.mpr u) _
  let m : Mesh (fun k => biggest (trace k)) C :=
    ⟨go,pos,(fun k => (1/4 : ℝ)^J * (1/4 : ℝ)^k),A,cut⟩
  exact ⟨J,m,rfl,rfl,fun h => (assemble b lib a m same h).2.2.2⟩


end Internal


end
end D0.Tower

#print axioms D0.Tower.full_reset
#print axioms D0.Tower.old_times
#print axioms D0.Tower.one_extension
#print axioms D0.Tower.branches
#print axioms D0.Tower.loose
#print axioms D0.Tower.actual_gap
#print axioms D0.Tower.fails_iff
#print axioms D0.Tower.representative_iff
#print axioms D0.Tower.series_admission
#print axioms D0.Tower.keeps_singles
#print axioms D0.Tower.whole_source
#print axioms D0.Tower.two_limits
#print axioms D0.Tower.assemble
#print axioms D0.Tower.independent
#print axioms D0.Tower.separate
#print axioms D0.Tower.depth
#print axioms D0.Tower.one_scalar
#print axioms D0.Tower.prefix_digits
#print axioms D0.Tower.scales
#print axioms D0.Tower.resolution
#print axioms D0.Tower.reversible
#print axioms D0.Tower.early_pin
#print axioms D0.Tower.late_pin
#print axioms D0.Tower.two_wirings
#print axioms D0.Tower.delayed_block
#print axioms D0.Tower.equal_cost
#print axioms D0.Tower.orientations
#print axioms D0.Tower.recover_all
#print axioms D0.Tower.complete_comparison
#print axioms D0.Tower.opposite
#print axioms D0.Tower.decoded_size
#print axioms D0.Tower.changed_opposite
#print axioms D0.Tower.component_size
#print axioms D0.Tower.aligned
#print axioms D0.Tower.fromEdges_prefix
#print axioms D0.Tower.common_prefix
#print axioms D0.Tower.fixed_socket
#print axioms D0.Tower.access_ends
#print axioms D0.Tower.head_family
#print axioms D0.Tower.tail_family
#print axioms D0.Tower.closed_comparison
#print axioms D0.Tower.paired_cap
#print axioms D0.Tower.distance_cap
#print axioms D0.Tower.no_unlimited_replay
#print axioms D0.Tower.retained_gap
#print axioms D0.Tower.nearest_extensions
#print axioms D0.Tower.refinable_iff
#print axioms D0.Tower.inherited_single
#print axioms D0.Tower.inherited_fails
#print axioms D0.Tower.subrequest
#print axioms D0.Tower.either_edge
#print axioms D0.Tower.both_bounds
#print axioms D0.Tower.either_limit
