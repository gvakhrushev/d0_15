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
