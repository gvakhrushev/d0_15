import D0IssuedComparison
import D0.Foundation.PopperianBootstrap
import D0.Foundation.VerificationCore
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



/- Fixed-time transfer of the two original signs. The early alphabet
contains the full transcript of the holder who has to commit. -/
open D0.Foundation.VerifiabilityNecessity D0.Foundation.PopperianBootstrap
open D0.Foundation.VerificationCore

abbrev Roots := Bool × Bool

def difference (x : Roots) : Bool := x.1 ^^ x.2

structure Contact (S : Type) where
  early : Roots → S
  last : Roots → Bool
  recover : Function.Injective fun x => (early x, last x)
  live : ∀ x, ∃ y, early x = early y ∧ last x ≠ last y

variable {S : Type}

/-- If a complete test of versions reads only these messages, no two
distinct versions at fixed other data can have the same messages. -/
theorem messages_separate {P : VerificationProtocol} (test : KillingTest P)
    (v : Roots → P.State) (distinct : Function.Injective v)
    (early : Roots → S) (last : Roots → Bool) (read : S × Bool → P.Record)
    (through : ∀ x, read (early x,last x) = P.record (v x)) :
    Function.Injective fun x => (early x,last x) := by
  intro x y h
  apply distinct
  apply killingTest_record_injective test
  rw [← through,← through]
  exact congrArg read h

def sameView (c : Contact S) (f : Roots → Bool) : Prop :=
  ∀ x y, c.early x = c.early y ↔ f x = f y

def changeBy (x r : Roots) : Roots := (x.1 ^^ r.1,x.2 ^^ r.2)

/-- A live one-bit delivery pairs the four histories, even for an
unbounded early alphabet. There is one common nonzero change mask. -/
theorem pairing (c : Contact S) :
    ∃ r : Roots, r ≠ (false,false) ∧
      ∀ x y, c.early x = c.early y ↔ x = y ∨ y = changeBy x r := by
  choose f same diff using c.live
  have distinct (x) : x ≠ f x := fun h => diff x (congrArg c.last h)
  have cell (x y) : c.early x = c.early y ↔ x = y ∨ y = f x := by
    constructor
    · intro eq
      by_cases last : c.last x = c.last y
      · exact Or.inl (c.recover (Prod.ext eq last))
      · right
        apply c.recover
        refine Prod.ext (eq.symm.trans (same x)) ?_
        exact (show ∀ a b d : Bool, a ≠ b → a ≠ d → b = d by decide)
          _ _ _ last (diff x)
    · rintro (rfl|rfl)
      · rfl
      · exact same x
  have inv (x) : f (f x) = x :=
    (((cell (f x) x).mp (same x).symm).resolve_left (distinct x).symm).symm
  have cross (x z) : x = z ↔ f x = f z :=
    ⟨congrArg f,fun h => (inv x).symm.trans ((congrArg f h).trans (inv z))⟩
  have four : ∀ r x y : Roots, (false,false) ≠ r → x ≠ y →
      (x = (false,false) ↔ y = r) → (x = r ↔ y = (false,false)) →
      y = changeBy x r := by decide
  refine ⟨f (false,false),(distinct _).symm,fun x y => ?_⟩
  have other := cross x (f (false,false))
  rw [inv] at other
  rw [cell,four _ _ _ (distinct _) (distinct x) (cross x _) other]

theorem three_views (c : Contact S) :
    sameView c Prod.fst ∨ sameView c Prod.snd ∨ sameView c difference := by
  obtain ⟨⟨o,a⟩,ne,eq⟩ := pairing c
  cases o <;> cases a
  · exact False.elim (ne rfl)
  · left
    exact fun x y => (eq x y).trans ((show ∀ x y : Roots,
      x = y ∨ y = changeBy x (false,true) ↔ x.1 = y.1 by decide) x y)
  · right; left
    exact fun x y => (eq x y).trans ((show ∀ x y : Roots,
      x = y ∨ y = changeBy x (true,false) ↔ x.2 = y.2 by decide) x y)
  · right; right
    exact fun x y => (eq x y).trans ((show ∀ x y : Roots,
      x = y ∨ y = changeBy x (true,true) ↔ difference x = difference y by decide) x y)

def readable {T : Type} (seen : Roots → T) (goal : Roots → Bool) : Prop :=
  ∃ decoder : T → Bool, ∀ x, decoder (seen x) = goal x

theorem one_view {T : Type} (seen : Roots → T) (goal : Roots → Bool) :
    readable seen goal ↔ ∀ x y, seen x = seen y → goal x = goal y := by
  simpa [readable] using one_strategy_iff (fun x (_ : Unit) => seen x) goal

/-- Private side information stays with its own observer. It is not
additional information at the common commitment port. -/
def bilateral (c : Contact S) : Prop :=
  readable (fun x => (x.1,c.early x)) difference ∧
  readable (fun x => (x.2,c.early x)) difference

theorem deadline (c : Contact S) :
    (bilateral c ↔ sameView c difference) ∧
    (readable c.early difference ↔ sameView c difference) ∧
    ((¬ readable c.early Prod.fst ∧ ¬ readable c.early Prod.snd) ↔
      sameView c difference) := by
  have high : sameView c difference → readable c.early difference :=
    fun h => (one_view _ _).mpr fun x y => (h x y).mp
  have both : readable c.early difference → bilateral c := by
    rintro ⟨f,h⟩
    exact ⟨⟨fun z => f z.2,h⟩,⟨fun z => f z.2,h⟩⟩
  have early : bilateral c → sameView c difference := by
    intro h
    rcases three_views c with ho|ha|hd
    · have bad := (one_view _ _).mp h.1 (false,false) (false,true)
        (Prod.ext rfl ((ho _ _).mpr rfl))
      exact False.elim (Bool.false_ne_true bad)
    · have bad := (one_view _ _).mp h.2 (false,false) (true,false)
        (Prod.ext rfl ((ha _ _).mpr rfl))
      exact False.elim (Bool.false_ne_true bad)
    · exact hd
  refine ⟨⟨early,fun h => both (high h)⟩,⟨fun h => early (both h),high⟩,?_,?_⟩
  · intro h
    rcases three_views c with ho|ha|hd
    · exact False.elim (h.1 ((one_view _ _).mpr fun x y => (ho x y).mp))
    · exact False.elim (h.2 ((one_view _ _).mpr fun x y => (ha x y).mp))
    · exact hd
  · intro h
    have eq := (h (false,false) (true,true)).mpr rfl
    exact ⟨fun a => Bool.false_ne_true ((one_view _ _).mp a _ _ eq),
           fun a => Bool.false_ne_true ((one_view _ _).mp a _ _ eq)⟩

/-- Exact D0 verdict on this pair, demanded at this specific deadline. -/
theorem early_verdict {P : VerificationProtocol} (test : KillingTest P)
    (v : Bool → P.State) (distinct : Function.Injective v)
    (line : P.Line) (cat : P.Catalogue) (c : Contact S) :
    readable c.early (fun x => P.compare line cat (P.record (v x.1)) (P.record (v x.2))) ↔
      sameView c difference := by
  have eq : (fun x : Roots => P.compare line cat (P.record (v x.1)) (P.record (v x.2))) =
      difference := by
    funext x
    rw [test.verdict]
    rcases x with ⟨l,r⟩
    cases l <;> cases r <;> simp [difference,distinct.ne]
  rw [eq]
  exact (deadline c).2.1

/-- A fixed early delivery, then the other occupied pair. -/
def serial : Contact Bool where
  early := Prod.fst
  last := Prod.snd
  recover := fun _ _ h => h
  live x := ⟨(x.1,!x.2),rfl,by rcases x with ⟨u,v⟩; cases u <;> cases v <;> decide⟩

/-- A fixed early comparison and the same late pair, not a choice of order. -/
def diagonal : Contact Bool where
  early := difference
  last := Prod.snd
  recover := by
    intro x y eq
    exact (show ∀ x y : Roots, (difference x,x.2) = (difference y,y.2) → x = y
       by decide) x y eq
  live x := ⟨(!x.1,!x.2),by rcases x with ⟨l,r⟩; cases l <;> cases r <;> decide⟩

theorem one_schedule :
    readable serial.early Prod.fst ∧ ¬ readable serial.early Prod.snd ∧
    bilateral diagonal ∧ ¬ readable diagonal.early Prod.fst ∧
    ¬ readable diagonal.early Prod.snd := by
  have h : sameView diagonal difference := fun _ _ => Iff.rfl
  exact ⟨⟨id,fun _ => rfl⟩,fun h' => Bool.false_ne_true
    ((one_view _ _).mp h' (false,false) (false,true) rfl),
    (deadline diagonal).1.mpr h,(deadline diagonal).2.2.mpr h⟩

/-- On an arbitrary occupied private target, the two observers can
execute the two controls in opposite orders. The same retained input
pair is left intact. -/
def hit (x : Roots) (l : Bool) (z : Roots) : Roots :=
  if l then (z.1,(z.2 ^^ x.2) ^^ x.1) else ((z.1 ^^ x.1) ^^ x.2,z.2)

def cellAt (l : Bool) (z : Roots) : Bool := if l then z.2 else z.1

theorem independent_targets :
    ∀ (x z : Roots) (l : Bool),
      hit x l (hit x l z) = z ∧
      hit x l (hit x (!l) z) = hit x (!l) (hit x l z) ∧
      cellAt (!l) (hit x l z) = cellAt (!l) z ∧
      (cellAt l z ^^ cellAt l (hit x l z)) = difference x := by decide

def localTest (z : Roots) : VerificationProtocol where
  State := Bool
  Record := Bool
  Line := Bool
  Catalogue := Roots
  stateDecidableEq := inferInstance
  record := id
  compare := fun l _ x y => cellAt l z ^^ cellAt l (hit (x,y) l z)

/-- Compare on the final transcript on both lines. No line sees
the other one's private target. The old contents may be arbitrary. -/
theorem final_audit (c : Contact S) (z : Roots) :
    KillingTest (localTest z) ∧ FunctionalTuple (localTest z) ∧
    ∀ (l : Bool) (cat : Roots), readable (fun x => (c.early x,c.last x))
      (fun x => (localTest z).compare l cat x.1 x.2) := by
  have K : KillingTest (localTest z) := by
    refine ⟨⟨true,false,Ne.symm Bool.false_ne_true⟩,⟨true,false,Ne.symm Bool.false_ne_true⟩,
      ⟨(true,true)⟩,?_⟩
    intro l _ x y
    change (cellAt l z ^^ cellAt l (hit (x,y) l z)) = decide ((x : Bool) ≠ (y : Bool))
    rw [(independent_targets (x,y) z l).2.2.2]
    exact (show ∀ a b : Bool, difference (a,b) = decide (a ≠ b) by decide) x y
  refine ⟨K,killingTest_forces_functional_tuple K,?_⟩
  intro l cat
  apply (one_view _ _).mpr
  intro x y h
  rw [c.recover h]

/-- A final test cannot force that the second operand could have been
delivered first. This fails even for occupied targets of either sign. -/
theorem no_reverse_order :
    ∃ c : Contact Bool, (∀ z, KillingTest (localTest z) ∧
      ∀ (l : Bool) (cat : Roots), readable (fun x => (c.early x,c.last x))
        (fun x => (localTest z).compare l cat x.1 x.2)) ∧
      readable c.early Prod.fst ∧ ¬ readable c.early Prod.snd := by
  refine ⟨serial,fun z => ⟨(final_audit serial z).1,(final_audit serial z).2.2⟩,
    one_schedule.1,one_schedule.2.1⟩

/-- A recipient with private access to either operand and the early
comparison would already distinguish the two last values. -/
theorem private_breaks_late (c : Contact S) (h : bilateral c) {x y : Roots}
    (same : c.early x = c.early y) (late : c.last x ≠ c.last y) :
    x.1 ≠ y.1 ∧ x.2 ≠ y.2 := by
  have neq : x ≠ y := fun e => late (congrArg c.last e)
  have eq := (((deadline c).1.mp h) x y).mp same
  exact (show ∀ a b : Roots, a ≠ b → difference a = difference b →
     a.1 ≠ b.1 ∧ a.2 ≠ b.2 by decide) _ _ neq eq

def decoded (x : Roots) (u v : List Bool) := arms x.1 x.2 u v

theorem all_changed (c : Contact S) (h : bilateral c) {x y : Roots}
    (same : c.early x = c.early y) (late : c.last x ≠ c.last y) (u v : List Bool) :
    decoded y u v = (decoded x u v).map Bool.not ∧
    changed (decoded x u v) (decoded y u v) = u.length + v.length + 2 := by
  obtain ⟨o,a⟩ := private_breaks_late c h same late
  have flip : ∀ a b : Bool, a ≠ b → b = !a := by decide
  have all : decoded y u v = (decoded x u v).map Bool.not := by
    simp only [decoded,arms,flip _ _ o,flip _ _ a,opposite,List.map_append,List.map_cons]
  refine ⟨all,?_⟩
  rw [all,changed_opposite]
  simp only [decoded,arms,List.length_append,List.length_cons,decoded_size]
  omega

theorem trace_size (w : List Bool) : w.count false + w.count true = w.length := by
  induction w with
  | nil => rfl
  | cons a w ih => cases a <;> simp <;> omega

/-- Offset d denotes d+1 signed steps of a *single* raw coordinate.
A singleton is preserved by the original preparation. Larger headers
use exactly the indicated prefix of one issued path. -/
def available (c : Contact S) (w : List Bool) (d : ℕ) : Prop :=
  d = 0 ∨ ∃ (r s u v : List Bool) (x y : Roots),
    w = r ++ s ∧ u.length = r.count false ∧ v.length = r.count true ∧
    c.early x = c.early y ∧ c.last x ≠ c.last y ∧
    changed (decoded x u v) (decoded y u v) = d + 1

theorem diagonal_range (c : Contact S) (h : bilateral c) (w : List Bool) (d : ℕ) :
    available c w d ↔ d ≤ w.length + 1 := by
  constructor
  · rintro (rfl|⟨r,s,u,v,x,y,rfl,hu,hv,e,l,z⟩)
    · omega
    rw [(all_changed c h e l u v).2,hu,hv,trace_size] at z
    rw [List.length_append]
    omega
  · intro hd
    cases d with
    | zero => exact Or.inl rfl
    | succ d =>
      let r := w.take d
      have len : r.length = d := by simp [r,Nat.min_eq_left (show d ≤ w.length by omega)]
      let u := List.replicate (r.count false) false
      let v := List.replicate (r.count true) false
      obtain ⟨y,e,l⟩ := c.live (false,false)
      right
      refine ⟨r,w.drop d,u,v,(false,false),y,(List.take_append_drop ..).symm,
        List.length_replicate,List.length_replicate,e,l,?_⟩
      rw [(all_changed c h e l u v).2]
      simp only [u,v,List.length_replicate,trace_size,len]


/-- true withholds the second operand, false the first. -/
def kept (late : Bool) (x : Roots) := if late then x.1 else x.2
def flipLate (late : Bool) (x : Roots) : Roots :=
  if late then (x.1,!x.2) else (!x.1,x.2)

theorem one_changed (late : Bool) (x : Roots) (u v : List Bool) :
    changed (decoded x u v) (decoded (flipLate late x) u v)
      = (if late then v.length else u.length) + 1 := by
  cases late with
  | true => exact fixed_socket x.1 x.2 u v
  | false =>
    have initialPart (r s : List Bool) :
        changed (r ++ s) (r.map Bool.not ++ s) = r.length := by
      induction r with
      | nil =>
        simpa only [List.nil_append,List.append_nil,List.map_nil,List.length_nil]
          using common_prefix s [] []
      | cons a r ih => cases a <;> simp [changed,ih,Nat.add_comm]
    change changed (arms x.1 x.2 u v) (arms (!x.1) x.2 u v) = u.length + 1
    rw [arms,arms,opposite]
    have eq := initialPart (x.1 :: fromEdges x.1 u) (x.2 :: fromEdges x.2 v)
    rw [List.length_cons,decoded_size] at eq
    exact eq

theorem serial_range (c : Contact S) (late : Bool) (h : sameView c (kept late))
    (w : List Bool) (d : ℕ) : available c w d ↔ d ≤ w.count late := by
  have flip (x y) (e : c.early x = c.early y) (ne : c.last x ≠ c.last y) :
      y = flipLate late x := by
    have xy : x ≠ y := fun same => ne (congrArg c.last same)
    exact (show ∀ l : Bool, ∀ a b : Roots, kept l a = kept l b →
      a ≠ b → b = flipLate l a by decide) _ _ _ ((h x y).mp e) xy
  constructor
  · rintro (rfl|⟨r,s,u,v,x,y,rfl,hu,hv,e,l,z⟩)
    · omega
    rw [flip x y e l,one_changed,hu,hv] at z
    rw [List.count_append]
    cases late <;> simp at z <;> omega
  · intro hd
    obtain ⟨r,s,rfl,eq⟩ := (subrequest w late d).mpr hd
    obtain ⟨y,e,l⟩ := c.live (false,false)
    refine Or.inr ⟨r,s,List.replicate (r.count false) false,List.replicate (r.count true) false,
      (false,false),y,rfl,List.length_replicate,List.length_replicate,e,l,?_⟩
    rw [flip _ _ e l,one_changed,List.length_replicate,List.length_replicate]
    cases late <;> simp [eq]

/-- Soundness of a single nonempty certificate for equality or
inequality, allowing silence on all other inputs. -/
def oneCertificate (c : Contact S) : Prop :=
  ∃ x, ∀ y, c.early x = c.early y → difference x = difference y

theorem one_certificate_iff (c : Contact S) : oneCertificate c ↔ bilateral c := by
  rw [(deadline c).1]
  constructor
  · rintro ⟨x,ok⟩
    have no (l) (h : sameView c (kept l)) : False := by
      have e : kept l x = kept l (flipLate l x) :=
        (show ∀ a b, kept a b = kept a (flipLate a b) by decide) _ _
      exact (show ∀ a b, difference b ≠ difference (flipLate a b) by decide) l x
        (ok _ ((h _ _).mpr e))
    rcases three_views c with first|second|both
    · exact False.elim (no true first)
    · exact False.elim (no false second)
    · exact both
  · exact fun h => ⟨(false,false),fun y => (h _ y).mp⟩

/-- All actual lengths under a given contact, for every sign and
every component and copy. The comparison bank is that of Series. -/
def issuedAt (c : Contact S) (trace : ℕ → List Bool) (b : Series p q)
    (lib : Library) (t : F.Tape) :=
  ∀ k i (d : Fin (q k + 1)), available c (trace k) d.val → runs lib (b.read t k i d)

theorem one_order_limit (c : Contact S) (h : bilateral c)
    (trace : ℕ → List Bool) (depths : ∀ k, (trace k).length = k)
    (b : Series p Nat.succ) (lib : Library)
    (a : ChartData F) (A : ℝ) (pos : 0 < C) (nonneg : 0 ≤ A) (same : consistent b) :
    (∀ k d, available c (trace k) d ↔ d ≤ k+1) ∧
    issuedAt c trace b lib = (withSeries b lib).issued ∧
    ∃ J : ℕ, ∃ mesh : Mesh Nat.succ C, mesh.A = A ∧
      mesh.h = (fun k => (1/4 : ℝ)^J * (1/4 : ℝ)^k) ∧
      (rounded b a mesh → (withSeries b lib).Limits ∧ (withSeries b lib).Admission ∧
        (withSeries b lib).Work ∧ (withSeries b lib).Conclusion) := by
  have range (k d : ℕ) : available c (trace k) d ↔ d ≤ k+1 := by
    rw [diagonal_range c h,depths]
  refine ⟨range,?_,?_⟩
  · funext t
    exact propext ⟨fun ok k i d => ok k i d ((range k _).mpr (Nat.le_of_lt_succ d.isLt)),
      fun ok k i d _ => ok k i d⟩
  obtain ⟨J,budget⟩ := uniform_start C (2*A) pos (by positivity)
  have go : Tendsto (fun k => width (Nat.succ k)) atTop atTop := by
    apply tendsto_atTop_mono _ (historic_width A).1
    intro k
    simp [width]
  have cut (k : ℕ) : width (Nat.succ k) *
      (A * ((1/4 : ℝ)^J * (1/4 : ℝ)^k)) ≤ C := by
    apply le_trans _ (budget k)
    have w : width (Nat.succ k) ≤ width k * 2 := by
      unfold width
      push_cast
      linarith [(Nat.cast_nonneg (α := ℝ) k)]
    apply le_trans (mul_le_mul_of_nonneg_right w (by positivity))
    exact le_of_eq (by ring)
  let mesh : Mesh Nat.succ C :=
    ⟨go,pos,(fun k => (1/4 : ℝ)^J * (1/4 : ℝ)^k),A,cut⟩
  exact ⟨J,mesh,rfl,rfl,assemble b lib a mesh same⟩


theorem operand_iff (c : Contact S) (l : Bool) :
    readable c.early (kept l) ↔ sameView c (kept l) := by
  rw [one_view]
  refine ⟨fun know x y => ⟨know x y,?_⟩,fun h x y => (h x y).mp⟩
  intro eq
  obtain ⟨z,e,d⟩ := c.live x
  have ne : x ≠ z := fun f => d (congrArg c.last f)
  have two := (show ∀ s : Bool, ∀ a b t : Roots, a ≠ t → kept s a = kept s t →
    kept s a = kept s b → a = b ∨ t = b by intro s; cases s <;> decide) l x y z ne (know _ _ e) eq
  rcases two with rfl|rfl
  · rfl
  · exact e

variable {I : Type}

/-- A plan is selected before the input is disclosed. Every plan is
a right on the *same* prepared record, at the same public deadline. -/
def orders (c : I → Contact S) : Prop :=
  ∀ l : Bool, ∃ plan, readable (c plan).early (kept l)

def sufficient (c : I → Contact S) : Prop :=
  (∃ plan, oneCertificate (c plan)) ∨ orders c

def unionAt (c : I → Contact S) (w : List Bool) (d : ℕ) :=
  ∃ plan, available (c plan) w d

def spanAt (c : I → Contact S) (w : List Bool) : ℕ := by
  classical
  exact if ∃ i, oneCertificate (c i) then w.length + 1 else biggest w

theorem menu_range (c : I → Contact S) (h : sufficient c) (w : List Bool) (d : ℕ) :
    unionAt c w d ↔ d ≤ spanAt c w := by
  classical
  have bound (i : I) (ok : available (c i) w d) :
      d ≤ biggest w ∨ oneCertificate (c i) ∧ d ≤ w.length + 1 := by
    rcases three_views (c i) with first|second|both
    · exact Or.inl (le_trans ((serial_range _ true first w d).mp ok) (le_max_right _ _))
    · exact Or.inl (le_trans ((serial_range _ false second w d).mp ok) (le_max_left _ _))
    · have b := (deadline (c i)).1.mpr both
      exact Or.inr ⟨(one_certificate_iff _).mpr b,(diagonal_range _ b w d).mp ok⟩
  unfold spanAt
  split
  next hit =>
    obtain ⟨i,ok⟩ := hit
    constructor
    · rintro ⟨j,access⟩
      exact (bound j access).elim (fun h' => (h'.trans (both_bounds w).2).trans
        (Nat.le_succ _)) And.right
    · exact fun hd => ⟨i,(diagonal_range _ ((one_certificate_iff _).mp ok) w d).mpr hd⟩
  next missed =>
    have order := h.resolve_left missed
    constructor
    · rintro ⟨j,access⟩
      exact (bound j access).resolve_right (fun a => missed ⟨j,a.1⟩)
    · intro hd
      have each (l) (le : d ≤ w.count l) : unionAt c w d := by
        obtain ⟨j,ok⟩ := order l
        exact ⟨j,(serial_range _ l ((operand_iff _ _).mp ok) _ _).mpr le⟩
      exact (le_max_iff.mp hd).elim (each false) (each true)

/-- If neither resource is present, one fixed growing path defeats
every allowed plan, even when the reader chooses the plan. -/
theorem one_end (c : I → Contact S) (h : ¬ sufficient c) :
    ∃ side : Bool, ∀ k d : ℕ, ∀ plan,
      available (c plan) (List.replicate k side) d ↔ d = 0 := by
  have no : ¬ orders c := fun yes => h (Or.inr yes)
  unfold orders at no
  push Not at no
  obtain ⟨side,blocked⟩ := no
  refine ⟨side,fun k d i => ?_⟩
  have other : sameView (c i) (kept (!side)) := by
    rcases three_views (c i) with first|second|both
    · cases side
      · exact first
      · exact False.elim (blocked i ((operand_iff _ true).mpr first))
    · cases side
      · exact False.elim (blocked i ((operand_iff _ false).mpr second))
      · exact second
    · exact False.elim (h (Or.inl ⟨i,(one_certificate_iff _).mpr ((deadline _).1.mpr both)⟩))
  rw [serial_range _ _ other]
  cases side <;> simp [List.count_replicate]

def growing (w : ℕ → List Bool) : Prop :=
  w 0 = [] ∧ ∀ k, ∃ side, w (k+1) = w k ++ [side]

theorem fixed_rights (c : Contact S) :
    sufficient (fun _ : Unit => c) ↔ bilateral c := by
  constructor
  · rintro (⟨_,hit⟩|order)
    · exact (one_certificate_iff _).mp hit
    · obtain ⟨_,u⟩ := order true
      obtain ⟨_,v⟩ := order false
      obtain ⟨y,e,l⟩ := c.live (false,false)
      have eq : (false,false) = y :=
        Prod.ext ((one_view _ _).mp u _ _ e) ((one_view _ _).mp v _ _ e)
      exact False.elim (l (congrArg c.last eq))
  · exact fun h => Or.inl ⟨(),(one_certificate_iff _).mpr h⟩

/-- Each length uses its original signed change and original last bank.
The comparison stock outside the authorised range is never queried. -/
def widen (q : ℕ → ℕ) (le : ∀ k, q k ≤ k+1) (k : ℕ)
    (d : Fin (q k + 1)) : Fin (Nat.succ k + 1) :=
  ⟨d.val,lt_of_lt_of_le d.isLt (Nat.succ_le_succ (le k))⟩

def restrictSteps (b : Series p Nat.succ) (q : ℕ → ℕ) (le : ∀ k, q k ≤ k+1) :
    Series p q where
  read t k i d := b.read t k i (widen q le k d)
  first t k i := b.first t k i
  last t k i d := b.last t k i (widen q le k d)
  change t k i d := b.change t k i (widen q le k d)
  single t k i := b.single t k i
  count t k i d := b.count t k i (widen q le k d)

/-- Uniform version of (10), with both signs on every copy. -/
def allSteps (b : Series p Nat.succ) :=
  ∀ t, ∃ e : ℕ → ℝ, Tendsto e atTop (𝓝 0) ∧ ∀ᶠ k in atTop, ∀ i d,
    |(p.panels t k).dK i / (p.panels t k).U - rate b t k i d| ≤ e k

def connected (c : I → Contact S) (w : ℕ → List Bool)
    (b : Series p Nat.succ) (lib : Library) : Family := by
  classical
  exact { F with
    issued := fun t => ∀ i, issuedAt (c i) w b lib t
    question := fun t k i j sign =>
      let read := b.read t k (i,j,sign)
      read (((List.finRange (k+2)).find? (fun d =>
        decide (unionAt c (w k) d.val) && fails (read d))).getD 0) }

/-- Same physical rights for all enumerations of the reversible
assignments. This covers the intermediate two-order case as well. -/
def verifierSet (b : Series p Nat.succ) (w : ℕ → List Bool)
    (I S : Type) : CatalogueSystem where
  Candidate := I → Contact S
  Catalogue := Library
  Output := F.Tape → Prop
  eval plans lib := (connected plans w b lib).issued

theorem menu_independent (c : I → Contact S) (b : Series p Nat.succ)
    (w : ℕ → List Bool) : M1ClassAdmissible (verifierSet b w I S) c := by
  intro left right
  change Library at left right
  have eq : runs left = runs right := by
    funext x
    exact congrArg (· = true) (schedule_invariant x _ _ (left.complete _) (right.complete _))
  change (fun t => ∀ i, issuedAt (c i) w b left t) =
    (fun t => ∀ i, issuedAt (c i) w b right t)
  unfold issuedAt
  rw [eq]

theorem span_bounds (c : I → Contact S) (w : ℕ → List Bool) (grow : growing w)
    (k : ℕ) : k ≤ 2 * spanAt c (w k) ∧ spanAt c (w k) ≤ k + 1 := by
  have len : (w k).length = k := by
    induction k with
    | zero => rw [grow.1]; rfl
    | succ k ih =>
      obtain ⟨side,eq⟩ := grow.2 k
      rw [eq,List.length_append,ih]
      rfl
  obtain ⟨l,r⟩ := both_bounds (w k)
  unfold spanAt
  split <;> omega

theorem union_paid (c : I → Contact S) (yes : sufficient c)
    (w : ℕ → List Bool) (grow : growing w)
    (b : Series p Nat.succ) (lib : Library) :
    (connected c w b lib).issued =
      (withSeries (restrictSteps b (fun k => spanAt c (w k))
        (fun k => (span_bounds c w grow k).2)) lib).issued := by
  funext tape
  apply propext
  constructor
  · intro all k i d
    have access := (menu_range c yes (w k) d.val).mpr (Nat.le_of_lt_succ d.isLt)
    obtain ⟨plan,ok⟩ := access
    exact all plan k i (widen _ (fun k => (span_bounds c w grow k).2) k d) ok
  · intro all plan k i d ok
    have le := (menu_range c yes (w k) d.val).mp ⟨plan,ok⟩
    exact all k i ⟨d.val,Nat.lt_succ_of_le le⟩

/-- The actual list and the representative used by GRFinish accept the
same tapes, including those off shell. No test is silently discarded. -/
theorem connected_iff [Nonempty I] (c : I → Contact S) (w : ℕ → List Bool)
    (b : Series p Nat.succ) (lib : Library) (t : F.Tape) :
    (connected c w b lib).tests t Reading.possible ↔ (connected c w b lib).issued t := by
  classical
  have pos (k) : unionAt c (w k) 0 := by
    obtain ⟨i⟩ := ‹Nonempty I›
    exact ⟨i,Or.inl rfl⟩
  have partialResult (k) (i : Index F t k) :
      ((connected c w b lib).question t k i.1 i.2.1 i.2.2).possible ↔
        ∀ d, unionAt c (w k) d.val → (b.read t k i d).possible := by
    let r := b.read t k i
    let f := fun d : Fin (k+2) => decide (unionAt c (w k) d.val) && fails (r d)
    change (r (((List.finRange (k+2)).find? f).getD 0)).possible ↔ _
    cases e : (List.finRange (k+2)).find? f with
    | none =>
      refine ⟨fun _ d ok => ?_,fun all => all 0 (pos k)⟩
      by_contra bad
      have hit : f d = true := Bool.and_eq_true_iff.mpr
        ⟨decide_eq_true ok,(fails_iff _).mpr bad⟩
      exact (List.find?_eq_none.mp e) d (List.mem_finRange d) hit
    | some d =>
      have found := List.find?_some e
      unfold f at found
      have yes := Bool.and_eq_true_iff.mp found
      have ok := of_decide_eq_true yes.1
      have no := (fails_iff _).mp yes.2
      exact ⟨fun h => False.elim (no h),fun all => all d ok⟩
  constructor
  · intro h j k i d ok
    exact (executable _ _ (lib.complete _)).mpr
      ((partialResult k i).mp (h k i.1 i.2.1 i.2.2) d ⟨j,ok⟩)
  · intro h k m n s
    apply (partialResult k (m,n,s)).mpr
    rintro d ⟨j,ok⟩
    exact (executable _ _ (lib.complete _)).mp (h j k (m,n,s) d ok)

/-- Transfer the original full price and both limits to the list of
actual rights. The target family itself is passed to sameFamily. -/
theorem actual_assembly [Nonempty I] (c : I → Contact S) (w : ℕ → List Bool)
    (b : Series p Nat.succ) (lib : Library) (z : Series p q)
    (a : ChartData F) (m : Mesh q C) (same : consistent z) (lift : rounded z a m)
    (equal : (connected c w b lib).issued = (withSeries z lib).issued) :
    (connected c w b lib).Limits ∧ (connected c w b lib).Admission ∧
      (connected c w b lib).Work ∧ (connected c w b lib).Conclusion := by
  let M := connected c w b lib
  let Z := withSeries z lib
  have ad : M.Admission := ⟨fun t => (connected_iff c w b lib t).mpr,
    fun t _ => (connected_iff c w b lib t).mp⟩
  have bill := work p
  have paid : M.Work := ⟨bill.positive,bill.right,bill.residual⟩
  have lim := two_limits z lib a m same lift
  have both : M.Limits := by
    refine ⟨lim.inhabited,lim.offShell,?_,lim.forward,?_⟩
    · intro t ok
      have issued := (connected_iff c w b lib t).mp ((M.capacity t).mpr ok)
      rw [equal] at issued
      exact lim.count t ((Z.capacity t).mp ((series_admission z lib).required t issued))
    · intro y sol
      obtain ⟨t,ok,conv,pass⟩ := lim.backward y sol
      have issued := (series_admission z lib).allowed t ok ((Z.capacity t).mpr pass)
      rw [← equal] at issued
      exact ⟨t,ok,conv,(M.capacity t).mp (ad.required t issued)⟩
  exact ⟨both,ad,paid,M.sameFamily both ad paid⟩

/-- Analytic estimates and rounded recoveries restrict to a shorter
initial interval, without replacing the signed data or their payment. -/
theorem restricted_data (b : Series p Nat.succ) (a : ChartData F) (mesh : Mesh Nat.succ C)
    (same : allSteps b) (lift : rounded b a mesh) (r : ℕ → ℕ) (le : ∀ k, r k ≤ k+1)
    (go : Tendsto (fun k => width (r k)) atTop atTop) :
    ∃ m : Mesh r C, consistent (restrictSteps b r le) ∧ rounded (restrictSteps b r le) a m := by
  let z := restrictSteps b r le
  have cut (k) : width (r k) * (mesh.A * mesh.h k) ≤ C := by
    rcases le_total 0 (mesh.A * mesh.h k) with h|h
    · apply le_trans _ (mesh.budget k)
      exact mul_le_mul_of_nonneg_right (add_le_add_left (Nat.cast_le.mpr (le k)) _) h
    · exact (mul_nonpos_of_nonneg_of_nonpos (width_pos _).le h).trans mesh.positive.le
  let m : Mesh r C := ⟨go,mesh.positive,mesh.h,mesh.A,cut⟩
  have approx : consistent z := by
    intro tape
    obtain ⟨e,lim,close⟩ := same tape
    refine ⟨e,lim,?_⟩
    filter_upwards [close] with k h
    exact fun i => h i (widen r le k (Fin.last (r k)))
  have recovery : rounded z a m := by
    intro field sol
    obtain ⟨u,ok,conv,err⟩ := lift field sol
    exact ⟨u,ok,conv,fun k i d => err k i (widen r le k d)⟩
  exact ⟨m,approx,recovery⟩

/-- Transfer the full source and the two limits along any actually
accessible initial interval. No lower bound on its rate of growth. -/
theorem window_assembly [Nonempty I] (c : I → Contact S) (w : ℕ → List Bool)
    (b : Series p Nat.succ) (lib : Library) (a : ChartData F) (mesh : Mesh Nat.succ C)
    (same : allSteps b) (lift : rounded b a mesh) (r : ℕ → ℕ) (le : ∀ k, r k ≤ k+1)
    (go : Tendsto (fun k => width (r k)) atTop atTop)
    (equal : (connected c w b lib).issued = (withSeries (restrictSteps b r le) lib).issued) :
    (connected c w b lib).Limits ∧ (connected c w b lib).Admission ∧
      (connected c w b lib).Work ∧ (connected c w b lib).Conclusion := by
  obtain ⟨m,approx,recovery⟩ := restricted_data b a mesh same lift r le go
  exact actual_assembly c w b lib (restrictSteps b r le) a m approx recovery equal

/-- Exact criterion for the two GR limits on every continuation of the
same record in the fixed-plan class. The chart estimates, the rounded
recovery, and a single bad tape for the loose clock are explicit inputs. -/
theorem observers_and_gr [Nonempty I] (c : I → Contact S) (lib : Library)
    (b : Series p Nat.succ) (a : ChartData F) (mesh : Mesh Nat.succ C)
    (same : allSteps b) (lift : rounded b a mesh)
    (t : F.Tape) (x : F.Field) (candidate : F.liftCandidate t)
    (tx : F.tends t x) (bad : ∃ i u, a.E x i u ≠ 0)
    (small : ∀ k i, |(p.panels t k).dK i / (p.panels t k).U| ≤ C) :
    (∀ i z, KillingTest (localTest z) ∧
      ∀ (l : Bool) (cat : Roots), readable (fun y => ((c i).early y,(c i).last y))
        (fun y => (localTest z).compare l cat y.1 y.2)) ∧
    (∀ w, M1ClassAdmissible (verifierSet b w I S) c) ∧
    (sufficient c ↔ ∀ w, growing w → (connected c w b lib).Conclusion) := by
  refine ⟨fun i z => ⟨(final_audit (c i) z).1,(final_audit (c i) z).2.2⟩,
    menu_independent c b,?_,?_⟩
  · intro yes w grow
    let r := fun k => spanAt c (w k)
    have le : ∀ k, r k ≤ k+1 := fun k => (span_bounds c w grow k).2
    have go : Tendsto (fun k => width (r k)) atTop atTop := by
      refine tendsto_atTop_mono (f := fun k : ℕ => (k : ℝ) / 2) (fun k => ?_)
        (tendsto_natCast_atTop_atTop.atTop_div_const (by norm_num))
      have u : (k : ℝ) ≤ 2 * (r k : ℝ) := by
        exact_mod_cast (span_bounds c w grow k).1
      unfold width
      linarith
    exact (window_assembly c w b lib a mesh same lift r le go
      (union_paid c yes w grow b lib)).2.2.2
  · intro every
    by_contra h
    obtain ⟨side,one⟩ := one_end c h
    let w := fun k => List.replicate k side
    have grow : growing w := ⟨rfl,fun k => ⟨side,List.replicate_succ' ..⟩⟩
    obtain ⟨ok,nonstat,_,_⟩ := loose p mesh.positive a lib t x candidate tx bad small
    apply nonstat
    apply (every w grow).2.1 t
    intro plan k i d hd
    have e : d = 0 := Fin.ext ((one k d.val plan).mp hd)
    rw [e,b.first]
    exact ok k i.1 i.2.1 i.2.2

/-- No adaptive relabelling of the transcript can obtain the second
operand before that input arrives. Arbitrary plans may have arbitrary
private data fixed in this comparison. -/
theorem sealed_strategies {Strategy Signal : Type}
    (view : Roots → Strategy → Signal)
    (sealedInput : ∀ plan, view (false,false) plan = view (false,true) plan) :
    ¬ ∃ plan, ∃ decode : Signal → Bool, ∀ x, decode (view x plan) = x.2 := by
  intro h
  obtain ⟨plan,ok⟩ := (one_strategy_iff view Prod.snd).mp h
  exact Bool.false_ne_true (ok _ _ (sealedInput plan))

/-- On an identical trace, with every final comparison correct, one
physical connection issues a nonstationary tape, the other yields GR
in both directions. Neither connection permits both delivery orders. -/
theorem same_record (b : Series p Nat.succ) (lib : Library)
    (a : ChartData F) (mesh : Mesh Nat.succ C)
    (same : allSteps b) (lift : rounded b a mesh)
    (t : F.Tape) (x : F.Field) (candidate : F.liftCandidate t)
    (tx : F.tends t x) (bad : ∃ i u, a.E x i u ≠ 0)
    (small : ∀ k i, |(p.panels t k).dK i / (p.panels t k).U| ≤ C) :
    let w := fun k => List.replicate k false
    let s := fun _ : Unit => serial
    let d := fun _ : Unit => diagonal
    ¬ orders s ∧ ¬ orders d ∧
    (connected s w b lib).issued t ∧ ¬ (connected s w b lib).Conclusion ∧
    ¬ (connected d w b lib).issued t ∧ (connected d w b lib).Conclusion := by
  intro w s d
  have grow : growing w := ⟨rfl,fun k => ⟨false,List.replicate_succ' ..⟩⟩
  have yes := ((observers_and_gr d lib b a mesh same lift t x candidate tx bad small).2.2.mp
    ((fixed_rights diagonal).mpr one_schedule.2.2.1)) w grow
  obtain ⟨ok,no,_,_⟩ := loose p mesh.positive a lib t x candidate tx bad small
  have working : (connected s w b lib).issued t := by
    intro i k j r access
    have le := (serial_range serial true (fun _ _ => Iff.rfl) (w k) r.val).mp access
    have eq : r = 0 := Fin.ext (by simpa [w,List.count_replicate] using le)
    rw [eq,b.first]
    exact ok k j.1 j.2.1 j.2.2
  refine ⟨?_,?_,working,fun h => no (h.2.1 t working),fun h => no (yes.2.1 t h),yes⟩
  · intro h
    obtain ⟨_,read⟩ := h false
    exact one_schedule.2.1 read
  · intro h
    obtain ⟨_,read⟩ := h true
    exact one_schedule.2.2.2.1 read



/-- Interchange just the two input signs in the early indistinguishability
relation. Neither a wire nor a name for a message is specified. The two
strategies can be identical. The already issued path is held fixed. -/
def reflected (c : I → Contact S) : Prop :=
  ∃ i j, ∀ x y, (c i).early x = (c i).early y ↔
    (c j).early (Prod.swap x) = (c j).early (Prod.swap y)

theorem exchange_criterion (c : I → Contact S) : reflected c ↔ sufficient c := by
  constructor
  · rintro ⟨i,j,swap⟩
    rcases three_views (c i) with ho|ha|hd
    · right
      have other : sameView (c j) Prod.snd :=
        fun x y => (swap x.swap y.swap).symm.trans (ho x.swap y.swap)
      intro side
      cases side
      · exact ⟨j,(operand_iff _ false).mpr other⟩
      · exact ⟨i,(operand_iff _ true).mpr ho⟩
    · right
      have other : sameView (c j) Prod.fst :=
        fun x y => (swap x.swap y.swap).symm.trans (ha x.swap y.swap)
      intro side
      cases side
      · exact ⟨i,(operand_iff _ false).mpr ha⟩
      · exact ⟨j,(operand_iff _ true).mpr other⟩
    · exact Or.inl ⟨i,(one_certificate_iff _).mpr ((deadline _).1.mpr hd)⟩
  · rintro (⟨i,hit⟩|both)
    · have h := (deadline _).1.mp ((one_certificate_iff _).mp hit)
      have symm (x : Roots) : difference x.swap = difference x :=
        (show ∀ a : Roots, difference a.swap = difference a by decide) x
      refine ⟨i,i,fun x y => ?_⟩
      rw [h,h,symm,symm]
    · obtain ⟨i,hi⟩ := both true
      obtain ⟨j,hj⟩ := both false
      exact ⟨i,j,fun x y => ((operand_iff _ _).mp hi x y).trans
        (((operand_iff _ _).mp hj x.swap y.swap).symm)⟩

/-- The bit h names the side already at the open port. It is fixed by
the incidence of the old record, not an action available to the recipient. -/
def prior (h : Bool) : Contact Bool where
  early := kept h
  last := kept (!h)
  recover := by
    intro x y eq
    have inj : ∀ l : Bool, ∀ a b : Roots,
        (kept l a,kept (!l) a) = (kept l b,kept (!l) b) → a = b := by decide
    exact inj _ _ _ eq
  live x := ⟨flipLate h x,(show ∀ l : Bool, ∀ a : Roots, kept l a = kept l (flipLate l a) ∧
    kept (!l) a ≠ kept (!l) (flipLate l a) by decide) h x⟩

/-- A purely causal obstruction, independent of any analytic estimate.
The two orders become available if the history label is incorrectly
treated as a control. They are not available at either fixed history. -/
theorem fixed_incidence :
    (∀ h y, ((prior h).early y,(prior h).last y) =
      ((prior (!h)).early y.swap,(prior (!h)).last y.swap)) ∧
    orders prior ∧ ∀ h,
      ¬ reflected (fun _ : Unit => prior h) ∧ ¬ orders (fun _ : Unit => prior h) := by
  refine ⟨?_,fun side => ⟨side,id,fun _ => rfl⟩,?_⟩
  · intro h y
    cases h <;> rfl
  · intro h
    have no : ¬ reflected (fun _ : Unit => prior h) := by
      rintro ⟨_,_,swap⟩
      have eq := swap (false,false) (false,true)
      cases h <;> simp [prior,kept] at eq
    exact ⟨no,fun order => no ((exchange_criterion _).mpr (Or.inr order))⟩

/-- The whole rule commutes with renaming the observers, including
their old ports. At each individual record the reverse order is
unavailable. The identical internal law extends the open side. -/
theorem physical_exchange_and_gr [Nonempty I] (c : I → Contact S) (lib : Library)
    (b : Series p Nat.succ) (a : ChartData F) (mesh : Mesh Nat.succ C)
    (same : allSteps b) (lift : rounded b a mesh)
    (t : F.Tape) (x : F.Field) (candidate : F.liftCandidate t)
    (tx : F.tends t x) (bad : ∃ i u, a.E x i u ≠ 0)
    (small : ∀ k i, |(p.panels t k).dK i / (p.panels t k).U| ≤ C) :
    (reflected c ↔ ∀ w, growing w → (connected c w b lib).Conclusion) ∧
    (∀ h y, ((prior h).early y,(prior h).last y) =
      ((prior (!h)).early y.swap,(prior (!h)).last y.swap)) ∧
    ∀ h, let family := fun _ : Unit => prior h
         let w := fun k => List.replicate k (!h)
         growing w ∧ ¬ reflected family ∧ ¬ orders family ∧
           (∀ k d, available (prior h) (w k) d ↔ d = 0) ∧
           (connected family w b lib).issued t ∧ ¬ (connected family w b lib).Conclusion := by
  have law := (exchange_criterion c).trans
    (observers_and_gr c lib b a mesh same lift t x candidate tx bad small).2.2
  refine ⟨law,fixed_incidence.1,?_⟩
  intro h family w
  have grow : growing w := ⟨rfl,fun k => ⟨!h,List.replicate_succ' ..⟩⟩
  have one (k d : ℕ) : available (prior h) (w k) d ↔ d = 0 := by
    rw [serial_range _ h (fun _ _ => Iff.rfl)]
    cases h <;> simp [w,List.count_replicate]
  obtain ⟨ok,no,_,_⟩ := loose p mesh.positive a lib t x candidate tx bad small
  have issued : (connected family w b lib).issued t := by
    intro _ k j r access
    have e : r = 0 := Fin.ext ((one k r.val).mp access)
    rw [e,b.first]
    exact ok k j.1 j.2.1 j.2.2
  have fail : ¬ (connected family w b lib).Conclusion := fun result => no (result.2.1 t issued)
  exact ⟨grow,(fixed_incidence.2.2 h).1,(fixed_incidence.2.2 h).2,one,issued,fail⟩


/-- At the input cut, h can contain the whole retained history.
A reliable nonconstant comparison invariant under simultaneous
renaming is impossible even on one class if the mate is still legal
with the same evidence. The identity is just the input coordinates. -/
theorem early_claim_iff {Y E Z : Type*}
    (legal : (Bool × Y) × Bool → Prop) (e : (Bool × Y) × Bool → E)
    (q : Bool → Bool → Z) (rename : ∀ a b, q (!a) (!b) = q a b)
    (live : ∃ a b c d, q a b ≠ q c d)
    (x : (Bool × Y) × Bool) (hx : legal x) :
    (∃ b, ∀ t, legal t → e t = e x → t.1 = x.1 → q t.1.1 t.2 = b) ↔
      ¬ (legal (x.1,!x.2) ∧ e (x.1,!x.2) = e x) :=
  D0.TwoQuestions.unmarked_iff id (fun _ => rfl) legal e q rename live x hx

/-- Include any extra early signals in S. Preserving the first
operand and a genuine last input excludes even a partial verdict. -/
theorem no_early_issue (c : Contact S) (raw : readable c.early (kept true)) :
    ¬ oneCertificate c := by
  rintro ⟨x,ok⟩
  let e := fun t : (Bool × Unit) × Bool => c.early (t.1.1,t.2)
  let z := ((x.1,()),x.2)
  have test := early_claim_iff (fun _ => True) e (fun a b => a ^^ b)
    (by decide) ⟨false,false,true,false,by decide⟩ z trivial
  have heard : ∃ b, ∀ t, True → e t = e z → t.1 = z.1 → (t.1.1 ^^ t.2) = b :=
    ⟨difference x,fun t _ he _ => (ok (t.1.1,t.2) he.symm).symm⟩
  exact (test.mp heard) ⟨trivial,((operand_iff c true).mp raw (x.1,!x.2) x).mpr rfl⟩

/-- Joint mass of the two possible announcements, with silence
represented by the unused mass. Rates may depend on the full
early view. Split each pair into correct and incorrect announcements. -/
theorem risk_at_cut (c : Contact S) (raw : readable c.early (kept true))
    (prob : S → Bool → ℝ) (mass : ℝ) (o : Bool) :
    let answer := fun a verdict => mass * prob (c.early (o,a)) verdict
    let right := answer false (o ^^ false) + answer true (o ^^ true)
    let wrong := answer false (!(o ^^ false)) + answer true (!(o ^^ true))
    let total := answer false false + answer false true + answer true false + answer true true
    right = wrong ∧ 2 * wrong = total ∧ (wrong = 0 ↔ total = 0) := by
  have h := ((operand_iff c true).mp raw (o,true) (o,false)).mpr rfl
  dsimp only
  rw [h]
  have split (u v w : ℝ) (a : u = v) (b : 2 * v = w) :
      u = v ∧ 2 * v = w ∧ (v = 0 ↔ w = 0) := by
    refine ⟨a,b,?_⟩
    rw [← b]
    simp
  apply split <;> cases o <;> simp <;> ring

/-- Every plan can use the entire common past. If it still exposes
the first letter and genuinely leaves the last open, all plans give
the same actual paid interval, even for a sparse extension. -/
theorem raw_range [Nonempty I] (c : I → Contact S)
    (raw : ∀ i, readable (c i).early (kept true)) (w : List Bool) (d : ℕ) :
    unionAt c w d ↔ d ≤ w.count true := by
  have step (i : I) :=
    serial_range (c i) true ((operand_iff _ _).mp (raw i)) w d
  constructor
  · rintro ⟨i,h⟩
    exact (step i).mp h
  · obtain ⟨i⟩ := ‹Nonempty I›
    exact fun h => ⟨i,(step i).mpr h⟩

/-- Additional evidence is its support at a fixed early transcript.
It may be stochastic, depend on the prefix and both occupied tails,
or disclose the last operand completely. We retain the first sign.
The old unit probe is independent of the extra receipt. -/
abbrev Evidence := List Bool → List Bool → List Bool → Roots → Prop

def afterEvidence (w : List Bool) (d : ℕ) (e : Evidence) : Prop :=
  d = 0 ∨ ∃ (r s u v : List Bool) (x y : Roots),
    w = r ++ s ∧ u.length = r.count false ∧ v.length = r.count true ∧
    x.1 = y.1 ∧ x ≠ y ∧ e r u v x ∧ e r u v y ∧
    changed (decoded x u v) (decoded y u v) = d + 1

/-- Any new transcript preserving the first operand is a restriction
of the old pairs. A conclusive transcript contributes no pair at all.
Neither binary final communication nor liveness of the refinement
is required. -/
theorem evidence_bound (w : List Bool) (d : ℕ) :
    ((∃ e, afterEvidence w d e) ↔ available serial w d) ∧
    ∀ e : Evidence, (∀ r u v x y, e r u v x → e r u v y → x.1 = y.1 →
      difference x = difference y) → (afterEvidence w d e ↔ d = 0) := by
  constructor
  · constructor
    · rintro ⟨e,rfl|⟨r,s,u,v,x,y,h,a,b,f,ne,_,_,size⟩⟩
      · exact Or.inl rfl
      exact Or.inr ⟨r,s,u,v,x,y,h,a,b,f,fun eq => ne (Prod.ext f eq),size⟩
    · intro ok
      refine ⟨fun _ _ _ _ => True,?_⟩
      rcases ok with rfl|⟨r,s,u,v,x,y,h,a,b,f,ne,size⟩
      · exact Or.inl rfl
      exact Or.inr ⟨r,s,u,v,x,y,h,a,b,f,fun eq => ne (congrArg serial.last eq),
        trivial,trivial,size⟩
  · intro e sound
    refine ⟨?_,Or.inl⟩
    rintro (eq|⟨r,s,u,v,x,y,_,_,_,f,ne,l,t,_⟩)
    · exact eq
    have unique := (show ∀ a b : Roots, a.1 = b.1 → difference a = difference b →
      a = b by decide) x y f (sound r u v x y l t f)
    exact False.elim (ne unique)

/-- Even allowing every support separately at every tape, level,
coordinate and sign, keeping the same price per comparison, does not
increase the test set. An actual extra signal need only realise a subset. -/
def everyEvidence (w : ℕ → List Bool) (b : Series p Nat.succ) (lib : Library)
    (t : F.Tape) :=
  ∀ k i d (e : Evidence), afterEvidence (w k) d.val e → runs lib (b.read t k i d)

theorem evidence_unchanged [Nonempty I] (c : I → Contact S)
    (raw : ∀ i, readable (c i).early (kept true)) (w : ℕ → List Bool)
    (b : Series p Nat.succ) (lib : Library) :
    (connected c w b lib).issued = everyEvidence w b lib := by
  have transfer (k d : ℕ) :
      (∃ e, afterEvidence (w k) d e) ↔ unionAt c (w k) d := by
    rw [(evidence_bound _ _).1,raw_range c raw,serial_range serial true (fun _ _ => Iff.rfl)]
  funext t
  apply propext
  constructor
  · intro ok k i d e access
    obtain ⟨plan,yes⟩ := (transfer k d.val).mp ⟨e,access⟩
    exact ok plan k i d yes
  · intro ok plan k i d access
    obtain ⟨e,yes⟩ := (transfer k d.val).mpr ⟨plan,access⟩
    exact ok k i d e yes

theorem raw_limits [Nonempty I] (c : I → Contact S)
    (raw : ∀ i, readable (c i).early (kept true))
    (w : ℕ → List Bool) (grow : growing w)
    (go : Tendsto (fun k => width ((w k).count true)) atTop atTop)
    (b : Series p Nat.succ) (lib : Library) (a : ChartData F) (mesh : Mesh Nat.succ C)
    (same : allSteps b) (lift : rounded b a mesh) :
    (connected c w b lib).Limits ∧ (connected c w b lib).Admission ∧
      (connected c w b lib).Work ∧ (connected c w b lib).Conclusion := by
  let r := fun k => (w k).count true
  have le : ∀ k, r k ≤ k+1 := by
    intro k
    induction k with
    | zero => simp [r,grow.1]
    | succ k ih =>
      obtain ⟨side,eq⟩ := grow.2 k
      change (w k).count true ≤ k+1 at ih
      cases side <;> simp [r,eq] <;> omega
  refine window_assembly c w b lib a mesh same lift r le go ?_
  funext tape
  apply propext
  constructor
  · intro all k i d
    have access := (raw_range c raw (w k) d.val).mpr (Nat.le_of_lt_succ d.isLt)
    obtain ⟨plan,ok⟩ := access
    exact all plan k i (widen r le k d) ok
  · intro all plan k i d ok
    have h := (raw_range c raw (w k) d.val).mp ⟨plan,ok⟩
    exact all k i ⟨d.val,Nat.lt_succ_of_le h⟩

/-- The same contact, with every plan retaining the first input.
No early certificate is possible on either growth history. Both
final readers work. One continuation admits the bad tape and the
other has the full two limits with the same source. -/
theorem early_and_gr [Nonempty I] (c : I → Contact S)
    (raw : ∀ i, readable (c i).early (kept true))
    (b : Series p Nat.succ) (lib : Library)
    (a : ChartData F) (mesh : Mesh Nat.succ C)
    (same : allSteps b) (lift : rounded b a mesh)
    (t : F.Tape) (x : F.Field) (candidate : F.liftCandidate t)
    (tx : F.tends t x) (bad : ∃ i u, a.E x i u ≠ 0)
    (small : ∀ k i, |(p.panels t k).dK i / (p.panels t k).U| ≤ C) :
    let w := fun side k => List.replicate k side
    let M := fun side => connected c (w side) b lib
    (∀ i, ¬ oneCertificate (c i)) ∧
    (∀ i z, KillingTest (localTest z) ∧ FunctionalTuple (localTest z) ∧
      ∀ (l : Bool) (cat : Roots), readable (fun y => ((c i).early y,(c i).last y))
        (fun y => (localTest z).compare l cat y.1 y.2)) ∧
    (∀ path, M1ClassAdmissible (verifierSet b path I S) c) ∧
    (∀ side, growing (w side)) ∧
    (∀ path, (connected c path b lib).issued = everyEvidence path b lib) ∧
    everyEvidence (w false) b lib t ∧
    (M false).issued t ∧ ¬ (M false).Conclusion ∧
    ¬ (M true).issued t ∧ (M true).Limits ∧ (M true).Admission ∧
      (M true).Work ∧ (M true).Conclusion := by
  intro w M
  have grow (side) : growing (w side) := ⟨rfl,fun k => ⟨side,List.replicate_succ' ..⟩⟩
  have go : Tendsto (fun k => width ((w true k).count true)) atTop atTop := by
    refine tendsto_atTop_mono (f := fun k : ℕ => (k : ℝ)) (fun k => ?_)
      tendsto_natCast_atTop_atTop
    simp [width,w]
  have yes := raw_limits c raw (w true) (grow _) go b lib a mesh same lift
  obtain ⟨ok,no,_,_⟩ := loose p mesh.positive a lib t x candidate tx bad small
  have working : (M false).issued t := by
    intro plan k j d access
    have le := (raw_range c raw (w false k) d.val).mp ⟨plan,access⟩
    have eq : d = 0 := Fin.ext (by simpa [w,List.count_replicate] using le)
    rw [eq,b.first]
    exact ok k j.1 j.2.1 j.2.2
  exact ⟨fun i => no_early_issue (c i) (raw i),fun i => final_audit (c i),
    menu_independent c b,grow,fun path => evidence_unchanged c raw path b lib,
    (evidence_unchanged c raw (w false) b lib) ▸ working,working,fun h => no (h.2.1 t working),
    fun h => no (yes.2.2.2.2.1 t h),yes⟩


/-- What is forced on a single growing chain: convergence iff the
retained late component actually receives infinitely many new vertices. -/
theorem one_chain (w : ℕ → List Bool) (g : growing w) :
    Tendsto (fun k => (w k).count true) atTop atTop ↔
      ∀ n, ∃ k ≥ n, w (k+1) = w k ++ [true] := by
  have mono : Monotone (fun k => (w k).count true) := by
    apply monotone_nat_of_le_succ
    intro k
    obtain ⟨e,h⟩ := g.2 k
    cases e <;> simp [h]
  constructor
  · intro go n
    by_contra! never
    have flat : ∀ k ≥ n, (w k).count true = (w n).count true := by
      intro k large
      induction k,large using Nat.le_induction with
      | base => rfl
      | succ k kl ih =>
        obtain ⟨e,h⟩ := g.2 k
        cases e
        · simp [h,ih]
        · exact False.elim (never k kl h)
    obtain ⟨k,kn,big⟩ := ((eventually_ge_atTop n).and
      (go.eventually (eventually_ge_atTop ((w n).count true + 1)))).exists
    change (w n).count true + 1 ≤ (w k).count true at big
    rw [flat k kn] at big
    omega
  · intro often
    have hit (d : ℕ) : ∃ k, d ≤ (w k).count true := by
      induction d with
      | zero => exact ⟨0,Nat.zero_le _⟩
      | succ d ih =>
        obtain ⟨n,b⟩ := ih
        obtain ⟨k,kn,late⟩ := often n
        have h : d ≤ (w k).count true := b.trans (mono kn)
        exact ⟨k+1,by simpa [late] using h⟩
    apply tendsto_atTop.mpr
    intro d
    obtain ⟨n,hn⟩ := hit d
    filter_upwards [eventually_ge_atTop n] with k hk
    exact hn.trans (mono hk)

/-- The maximum is taken *within* the questions at each signed address.
No averaging of independent field copies. -/
def peak {X : Type} (w : X → ℕ → List Bool) (r : ℕ → ℕ) : Prop :=
  ∀ k, (∀ h, (w h k).count true ≤ r k) ∧ ∃ h, (w h k).count true = r k

theorem bank_criterion {X : Type} (w : X → ℕ → List Bool) (g : ∀ h, growing (w h))
    (r : ℕ → ℕ) (bound : peak w r) :
    (∀ k, r k ≤ k) ∧ (Tendsto (fun k => width (r k)) atTop atTop ↔
      ∀ d, ∃ k h, d ≤ (w h k).count true) := by
  have step (k : ℕ) : r k ≤ r (k+1) ∧ r (k+1) ≤ r k + 1 := by
    constructor
    · obtain ⟨h,e⟩ := (bound k).2
      obtain ⟨u,m⟩ := (g h).2 k
      have v := (bound (k+1)).1 h
      cases u <;> simp [m,e] at v <;> omega
    · obtain ⟨h,e⟩ := (bound (k+1)).2
      obtain ⟨u,m⟩ := (g h).2 k
      have v := (bound k).1 h
      cases u <;> simp [m] at e <;> omega
  have mono : Monotone r := monotone_nat_of_le_succ (fun k => (step k).1)
  constructor
  · intro k
    induction k with
    | zero =>
      obtain ⟨h,e⟩ := (bound 0).2
      rw [← e,(g h).1]
      simp
    | succ k ih => exact (step k).2.trans (Nat.succ_le_succ ih)
  · constructor
    · intro go d
      obtain ⟨k,le⟩ := (go.eventually (eventually_ge_atTop (width d))).exists
      obtain ⟨h,e⟩ := (bound k).2
      exact ⟨k,h,by simpa [width,e] using le⟩
    · intro hit
      have big : Tendsto r atTop atTop := by
        apply tendsto_atTop.mpr
        intro d
        obtain ⟨n,h,a⟩ := hit d
        filter_upwards [eventually_ge_atTop n] with k hk
        exact a.trans (((bound n).1 h).trans (mono hk))
      exact tendsto_atTop_mono (f := fun k => (r k : ℝ)) (fun k => by simp [width])
        ((tendsto_natCast_atTop_atTop (R := ℝ)).comp big)

/-- A question may have more than one header. The common carrier,
preparation, old data and signed fields live in Series, not in X. -/
structure Questions (X : Type) where
  path : X → ℕ → List Bool
  grows : ∀ h, growing (path h)

variable {X : Type} [Nonempty X]

def maximumAt (w : Questions X) (k : ℕ) :=
  sSup (Set.range fun h => (w.path h k).count true)

theorem has_peak (w : Questions X) : peak w.path (maximumAt w) := by
  intro k
  have bound : BddAbove (Set.range fun h => (w.path h k).count true) := by
    refine ⟨k,?_⟩
    rintro j ⟨h,rfl⟩
    induction k with
    | zero => simp [(w.grows h).1]
    | succ k ih =>
      obtain ⟨e,eq⟩ := (w.grows h).2 k
      change (w.path h k).count true ≤ k at ih
      cases e <;> simp [eq] <;> omega
  exact ⟨fun h => le_csSup bound ⟨h,rfl⟩, Nat.sSup_mem (Set.range_nonempty _) bound⟩

theorem maximum_le (w : Questions X) (k : ℕ) : maximumAt w k ≤ k+1 :=
  ((bank_criterion w.path w.grows _ (has_peak w)).1 k).trans (Nat.le_succ _)

theorem routed_steps (w : Questions X) (k d : ℕ) :
    (∃ h, available serial (w.path h k) d) ↔ d ≤ maximumAt w k := by
  have u (h : X) := serial_range serial true (fun _ _ => Iff.rfl) (w.path h k) d
  constructor
  · rintro ⟨h,seen⟩
    exact ((u h).mp seen).trans ((has_peak w k).1 h)
  · intro small
    obtain ⟨h,eq⟩ := (has_peak w k).2
    exact ⟨h,(u h).mpr (small.trans_eq eq.symm)⟩

def perHeader (w : Questions X) (b : Series p Nat.succ) (lib : Library) (t : F.Tape) :=
  ∀ h, issuedAt serial (w.path h) b lib t

def headerBank (w : Questions X) (b : Series p Nat.succ) (lib : Library) : Family :=
  { F with
    issued := perHeader w b lib
    question := fun t k c j s => representative
      (restrictSteps b (maximumAt w) (maximum_le w)) t k (c,j,s) }

theorem header_bank_eq (w : Questions X) (b : Series p Nat.succ) (lib : Library) :
    headerBank w b lib =
      withSeries (restrictSteps b (maximumAt w) (maximum_le w)) lib := by
  have eq : perHeader w b lib =
      (withSeries (restrictSteps b (maximumAt w) (maximum_le w)) lib).issued := by
    funext t
    apply propext
    constructor
    · intro ok k i d
      obtain ⟨h,a⟩ := (routed_steps w k d.val).mpr (Nat.le_of_lt_succ d.isLt)
      exact ok h k i (widen _ (maximum_le w) k d) a
    · intro ok h k i d a
      have bound := (routed_steps w k d.val).mp ⟨h,a⟩
      exact ok k i ⟨d.val,Nat.lt_succ_of_le bound⟩
  unfold headerBank
  rw [eq]
  rfl

theorem header_M1 (w : Questions X) (b : Series p Nat.succ) (l z : Library) :
    (headerBank w b l).issued = (headerBank w b z).issued := by
  have eq : runs l = runs z := by
    funext x
    exact congrArg (· = true) (schedule_invariant x _ _ (l.complete _) (z.complete _))
  change perHeader w b l = perHeader w b z
  unfold perHeader issuedAt
  rw [eq]

/-- All signed probes needed for a rounded recovery were already
paid on the same tape. No single header must work at every depth. -/
theorem header_limits (w : Questions X)
    (hit : ∀ d, ∃ k h, d ≤ (w.path h k).count true)
    (b : Series p Nat.succ) (lib : Library)
    (a : ChartData F) (mesh : Mesh Nat.succ C)
    (same : allSteps b) (lift : rounded b a mesh) :
    (headerBank w b lib).Limits ∧ (headerBank w b lib).Admission ∧
      (headerBank w b lib).Work ∧ (headerBank w b lib).Conclusion := by
  rw [header_bank_eq]
  have go := (bank_criterion w.path w.grows _ (has_peak w)).2.mpr hit
  obtain ⟨m,approx,recovery⟩ :=
    restricted_data b a mesh same lift (maximumAt w) (maximum_le w) go
  exact assemble (restrictSteps b (maximumAt w) (maximum_le w)) lib a m approx recovery

/-- An explicit bad tape inside a bounded acceptance window
disproves the forward conclusion on this very same family. -/
theorem bounded_failure (w : Questions X) (B : ℕ)
    (bound : ∀ k h, (w.path h k).count true ≤ B)
    (b : Series p Nat.succ) (lib : Library) (a : ChartData F)
    (t : F.Tape) (x : F.Field) (tx : F.tends t x)
    (bad : ∃ i u, a.E x i u ≠ 0)
    (interior : ∀ k i d, d.val ≤ B → width B * |rate b t k i d| ≤ C) :
    (headerBank w b lib).issued t ∧ ¬ F.stationary t ∧ ¬ (headerBank w b lib).Conclusion := by
  have no : ¬ F.stationary t := by
    intro stat
    have sol := (eliminate a t x tx (F.recoverSource (work p) t stat)).2
    obtain ⟨i,u,h⟩ := bad
    exact h ((a.names x i).mp (sol i) u)
  have issued : (headerBank w b lib).issued t := by
    intro h k i d seen
    have le : d.val ≤ B :=
      ((serial_range serial true (fun _ _ => Iff.rfl) (w.path h k) _).mp seen).trans (bound k h)
    apply (executable _ _ (lib.complete _)).mpr
    apply (actual_gap b t k i d).mpr
    exact (mul_le_mul_of_nonneg_right (show width d.val ≤ width B from
      add_le_add_left (Nat.cast_le.mpr le) _) (abs_nonneg _)).trans (interior k i d le)
  exact ⟨issued,no,fun valid => no (valid.2.1 t issued)⟩

/-- The next block has r+1 positions. i have already been processed.
The clock adds one occupied comparison at every transition. -/
def advanceBlock (s : ℕ × ℕ) : ℕ × ℕ :=
  if s.2 = s.1 then (s.1+1,0) else (s.1,s.2+1)

def block : ℕ → ℕ × ℕ
  | 0 => (0,0)
  | k+1 => advanceBlock (block k)

theorem block_time (k : ℕ) :
    (block k).2 ≤ (block k).1 ∧
      2*k = (block k).1 * ((block k).1+1) + 2*(block k).2 := by
  induction k with
  | zero => simp [block]
  | succ k ih =>
    rw [block,advanceBlock]
    split <;> simp only <;> constructor
    · omega
    · nlinarith [ih.2]
    · omega
    · nlinarith [ih.2]

theorem header_room (k : ℕ) : (block k).1+2 ≤ k+2 := by
  obtain ⟨_,e⟩ := block_time k
  have b : (block k).1 ≤ (block k).1 * (block k).1 := by
    by_cases z : (block k).1 = 0
    · simp [z]
    · exact Nat.le_mul_of_pos_left _ (by omega)
  nlinarith

theorem blocks_grow : Tendsto (fun k => (block k).1) atTop atTop := by
  refine tendsto_atTop.2 fun b => ?_
  filter_upwards [eventually_ge_atTop ((b+2)^2)] with k large
  obtain ⟨i,e⟩ := block_time k
  by_contra! h
  nlinarith

/-- The ordered selected positions already appear in the issued
question. Digit j is the rank of position j+1 among the first j+2.
It takes j+2 values; the first (singleton) rank is omitted. -/
abbrev Stream := ∀ j : ℕ, Fin (j+2)

def cylinder (h : Stream) (r i : ℕ) : Prop :=
  i ≤ r ∧ (∀ j < r, (h j).val = 0) ∧ (h r).val = 1 ∧ (h (r+1)).val = i

theorem unique_cell {h : Stream} {r i s j : ℕ}
    (a : cylinder h r i) (b : cylinder h s j) : (r,i) = (s,j) := by
  have eq : r = s := by
    rcases lt_trichotomy r s with u|u|u
    · exact False.elim (Nat.zero_ne_one ((b.2.1 r u).symm.trans a.2.2.1))
    · exact u
    · exact False.elim (Nat.zero_ne_one ((a.2.1 s u).symm.trans b.2.2.1))
  subst s
  exact Prod.ext rfl (a.2.2.2.symm.trans b.2.2.2)

def mark (r i : ℕ) : Stream := fun j =>
  if j = r then ⟨1,by omega⟩
  else if j = r+1 then ⟨i % (j+2), Nat.mod_lt _ (by omega)⟩ else 0

theorem cell_present (r i : ℕ) (hi : i ≤ r) : cylinder (mark r i) r i := by
  refine ⟨hi,fun j h => ?_,by simp [mark],?_⟩
  · simp [mark,ne_of_lt h,ne_of_lt (show j < r+1 by omega)]
  · simp [mark,Nat.mod_eq_of_lt (show i < r+1+2 by omega)]

/-- A fixed position (true) or the current position (false). -/
def targetSlot (keep : Bool) (s : ℕ × ℕ) : ℕ × ℕ :=
  (s.1, if keep then 0 else s.2)

def directs (keep : Bool) (h : Stream) (k : ℕ) : Bool := by
  classical
  let s := targetSlot keep (block k)
  exact decide (cylinder h s.1 s.2)

theorem directs_iff (keep : Bool) (h : Stream) (k : ℕ) :
    directs keep h k = true ↔ cylinder h (block k).1 (if keep then 0 else (block k).2) := by
  simp [directs,targetSlot]

theorem causal_growth (keep : Bool) (k : ℕ) (x y : Stream)
    (same : ∀ j < k+2, x j = y j) : directs keep x k = directs keep y k := by
  have room := header_room k
  have m : x (block k).1 = y (block k).1 := same _ (by omega)
  apply Bool.eq_iff_iff.mpr
  rw [directs_iff,directs_iff]
  unfold cylinder
  rw [m,same ((block k).1+1) (by omega)]
  refine and_congr_right fun _ => and_congr ?_ Iff.rfl
  exact forall_congr' fun j => forall_congr' fun h => by rw [same j (by omega)]

/-- Only the actual order of the occupied positions is used. This
rank is available at the time position j+1 appears. -/
def ranksOf (x : ℕ → ℕ) : Stream := fun j =>
  ⟨((Finset.range (j+1)).filter fun u => x u < x (j+1)).card,by
    have b := Finset.card_filter_le (Finset.range (j+1)) (fun u => x u < x (j+1))
    rw [Finset.card_range] at b
    omega⟩

def occupied (x : ℕ → ℕ) (n : ℕ) :=
  Set.InjOn x ↑(Finset.range n) ∧ ∀ j < n, x j < n

/-- Insert at a prescribed rank. Earlier entries retain all comparisons.
No independent auxiliary input is needed to realise any finite demand. -/
theorem physical_orders (h : Stream) (n : ℕ) :
    ∃ x, occupied x (n+1) ∧ ∀ j < n, ranksOf x j = h j := by
  induction n with
  | zero => exact ⟨id,⟨fun _ _ _ _ e => e,fun _ b => b⟩,by simp⟩
  | succ n ih =>
    obtain ⟨x,⟨inj,small⟩,rank⟩ := ih
    let a := (h n).val
    have cap : a < n+2 := (h n).isLt
    let y := fun j => if j = n+1 then a else if x j < a then x j else x j+1
    have older (i j : ℕ) (u : i < n+1) (v : j < n+1) :
        y i < y j ↔ x i < x j := by
      simp only [y,ne_of_lt u,ne_of_lt v,if_false]
      split_ifs <;> omega
    have full : (Finset.range (n+1)).image x = Finset.range (n+1) := by
      refine Finset.eq_of_subset_of_card_le ?_ (by rw [Finset.card_image_of_injOn inj])
      intro z hz
      obtain ⟨j,hj,rfl⟩ := Finset.mem_image.mp hz
      exact Finset.mem_range.mpr (small j (Finset.mem_range.mp hj))
    refine ⟨y,⟨?_,?_⟩,?_⟩
    · intro i hi j hj e
      have ui := Finset.mem_range.mp hi
      have uj := Finset.mem_range.mp hj
      by_cases u : i = n+1
      · simp only [y,u,if_true] at e
        split_ifs at e <;> omega
      by_cases v : j = n+1
      · simp only [y,v,if_true] at e
        split_ifs at e <;> omega
      apply inj (Finset.mem_range.mpr (by omega)) (Finset.mem_range.mpr (by omega))
      simp only [y,u,v,if_false] at e
      split_ifs at e <;> omega
    · intro i hi
      by_cases u : i = n+1
      · simp only [y,u,if_true]; omega
      have b := small i (by omega)
      simp only [y,u,if_false]
      split <;> omega
    · intro j hj
      by_cases here : j = n
      · subst j
        let S := (Finset.range (n+1)).filter fun u => y u < y (n+1)
        have image : S.image x = Finset.range a := by
          ext z
          constructor
          · intro hz
            obtain ⟨u,hu,rfl⟩ := Finset.mem_image.mp hz
            obtain ⟨early,lt⟩ := Finset.mem_filter.mp hu
            have v := Finset.mem_range.mp early
            simp only [y,ne_of_lt v,if_false,if_true] at lt
            apply Finset.mem_range.mpr
            split_ifs at lt <;> omega
          · intro hz
            have lt := Finset.mem_range.mp hz
            have mem : z ∈ (Finset.range (n+1)).image x := by
              rw [full]
              exact Finset.mem_range.mpr (by omega)
            obtain ⟨u,hu,rfl⟩ := Finset.mem_image.mp mem
            refine Finset.mem_image.mpr ⟨u,Finset.mem_filter.mpr ⟨hu,?_⟩,rfl⟩
            simp [y,ne_of_lt (Finset.mem_range.mp hu),lt]
        have sub : Set.InjOn x ↑S := inj.mono (fun _ v => (Finset.mem_filter.mp v).1)
        apply Fin.ext
        change S.card = a
        rw [← Finset.card_image_of_injOn sub,image,Finset.card_range]
      · rw [← rank j (by omega)]
        apply Fin.ext
        unfold ranksOf
        simp only
        congr 1
        exact Finset.filter_congr fun i hi => older i (j+1)
          (by have b := Finset.mem_range.mp hi; omega) (by omega)

/-- Transpose two possible ranks at the single relevant digit.
An involution on the occupied orders, internal to each prefix length. -/
def swapSlot (r : ℕ) (i : Fin (r+1+2)) (h : Stream) : Stream :=
  Function.update h (r+1) (Equiv.swap 0 i (h (r+1)))

theorem same_marginals (k : ℕ) :
    let r := (block k).1
    let i : Fin (r+1+2) := ⟨(block k).2,by have h := (block_time k).1; dsimp [r]; omega⟩
    r+1 < k+2 ∧ Function.Involutive (swapSlot r i) ∧
    ∀ h, directs false h k = directs true (swapSlot r i h) k := by
  intro r i
  have room : r+2 ≤ k+2 := header_room k
  have hi : i.val ≤ r := (block_time k).1
  refine ⟨by omega,?_,?_⟩
  · intro h
    funext j
    by_cases e : j = r+1
    · subst j; simp [swapSlot]
    · simp [swapSlot,e]
  · intro h
    apply Bool.eq_iff_iff.mpr
    rw [directs_iff,directs_iff]
    change cylinder h r i.val ↔ cylinder (swapSlot r i h) r 0
    have pre : (∀ j < r, (swapSlot r i h j).val = 0) ↔ (∀ j < r, (h j).val = 0) :=
      forall_congr' fun j => forall_congr' fun lt => by
        simp [swapSlot,ne_of_lt (show j < r+1 by omega)]
    unfold cylinder
    rw [pre]
    have e : (swapSlot r i h (r+1)).val = 0 ↔ (h (r+1)).val = i.val := by
      change (swapSlot r i h (r+1)).val = (0 : Fin (r+1+2)).val ↔ _
      rw [← Fin.ext_iff,← Fin.ext_iff]
      simp [swapSlot,Equiv.swap_apply_eq_iff]
    rw [e]
    simp [swapSlot,hi]

/-- An order can request A only in one block. The unused cell (0,1)
also describes streams with no matching prefix. This classification
is for the proof and is never used to decide a finite transition. -/
theorem stream_cell (h : Stream) :
    ∃ c : ℕ × ℕ, ∀ keep k,
      directs keep h k = true ↔ c = targetSlot keep (block k) := by
  by_cases hit : ∃ r i, cylinder h r i
  · obtain ⟨r,i,yes⟩ := hit
    refine ⟨(r,i),fun keep k => ?_⟩
    rw [directs_iff]
    exact ⟨fun g => unique_cell yes g,fun e => by
      have t : cylinder h (r,i).1 (r,i).2 := yes
      rw [e] at t
      exact t⟩
  · refine ⟨(0,1),fun keep k => ?_⟩
    rw [directs_iff]
    refine ⟨fun g => False.elim (hit ⟨_,_,g⟩),?_⟩
    have bound := (block_time k).1
    intro e
    have u := congrArg Prod.fst e
    have v := congrArg Prod.snd e
    cases keep <;> simp [targetSlot] at u v
    omega

def route (keep : Bool) (h : Stream) : ℕ → List Bool
  | 0 => []
  | k+1 => route keep h k ++ [directs keep h k]

theorem extends_route (keep : Bool) (h : Stream) : growing (route keep h) :=
  ⟨rfl,fun k => ⟨directs keep h k,rfl⟩⟩

def visits (keep : Bool) (c s : ℕ × ℕ) : ℕ :=
  if keep then
    if c.2 = 0 then
      if c.1 < s.1 then c.1+1 else if c.1 = s.1 then s.2 else 0
    else 0
  else if c.2 ≤ c.1 ∧ (c.1 < s.1 ∨ (c.1 = s.1 ∧ c.2 < s.2)) then 1 else 0

theorem visits_step (c s : ℕ × ℕ) (bound : s.2 ≤ s.1) (keep : Bool) :
    visits keep c (advanceBlock s) =
      visits keep c s + if c = targetSlot keep s then 1 else 0 := by
  rcases c with ⟨r,i⟩
  rcases s with ⟨n,j⟩
  cases keep <;> simp only [advanceBlock,visits,targetSlot,Prod.mk.injEq,
    Bool.false_eq_true,if_true,if_false] at * <;> split_ifs <;> simp only at * <;> omega

theorem exact_visits (h : Stream) (c : ℕ × ℕ)
    (known : ∀ keep k, directs keep h k = true ↔ c = targetSlot keep (block k))
    (keep : Bool) (k : ℕ) :
    (route keep h k).count true = visits keep c (block k) := by
  induction k with
  | zero => cases keep <;> simp [block,route,visits]
  | succ k ih =>
    rw [route,List.count_append,ih,block,visits_step c _ (block_time k).1]
    apply congrArg (visits keep c (block k) + ·)
    split
    next h1 =>
      rw [(known keep k).mpr h1]
      rfl
    next h1 =>
      have en : directs keep h k = false := Bool.eq_false_iff.mpr
        (fun e => h1 ((known keep k).mp e))
      rw [en]
      rfl

/-- Each comparison bank has a finite maximal offset. The first
unit comparison has offset zero. -/
def ceiling (keep : Bool) (k : ℕ) :=
  if keep then (block k).1 else if k = 0 then 0 else 1

theorem late_visits_stop (h : Stream) :
    (∀ k, (route false h k).count true ≤ 1) ∧
    ∃ N, ∀ keep k, N ≤ k → directs keep h k = false := by
  obtain ⟨c,known⟩ := stream_cell h
  constructor
  · intro k
    rw [exact_visits h c known]
    simp [visits]
    split <;> omega
  · obtain ⟨N,sub⟩ := eventually_atTop.1 (blocks_grow.eventually
      (eventually_ge_atTop (c.1+1)))
    refine ⟨N,fun keep k le => ?_⟩
    have bound : c.1+1 ≤ (block k).1 := sub k le
    cases eq : directs keep h k with
    | false => rfl
    | true =>
      have e := congrArg Prod.fst ((known keep k).mp eq)
      change c.1 = (block k).1 at e
      omega

theorem next_side_live (keep : Bool) (k : ℕ) :
    (∃ h, directs keep h k = true) ∧ (∃ h, directs keep h k = false) := by
  constructor
  · exact ⟨_,(directs_iff _ _ _).mpr
      (cell_present _ _ (by cases keep <;> simp [(block_time k).1]))⟩
  · refine ⟨fun _ => 0,?_⟩
    cases eq : directs keep (fun _ => 0) k with
    | false => rfl
    | true => exact False.elim (Nat.zero_ne_one ((directs_iff _ _ _).mp eq).2.2.1)

theorem reaches_ceiling (keep : Bool) (k : ℕ) :
    (∀ h, (route keep h k).count true ≤ ceiling keep k) ∧
    ∃ h, (route keep h k).count true = ceiling keep k := by
  obtain ⟨bound,time⟩ := block_time k
  have z : (block k).1 = 0 ↔ k = 0 := by
    constructor
    · intro e
      rw [e] at time
      simp at time
      omega
    · rintro rfl
      rfl
  constructor
  · intro h
    obtain ⟨c,known⟩ := stream_cell h
    rw [exact_visits h c known]
    cases keep <;> simp only [ceiling,visits,Bool.false_eq_true,if_false,if_true] <;>
      split_ifs <;> omega
  · let r := (block k).1 - 1
    let h := mark r 0
    have cell : cylinder h r 0 := cell_present r 0 (Nat.zero_le _)
    have known (keep j) : directs keep h j = true ↔ (r,0) = targetSlot keep (block j) := by
      rw [directs_iff]
      refine ⟨fun g => unique_cell cell g,fun e => ?_⟩
      have t : cylinder h (r,0).1 (r,0).2 := cell
      rw [e] at t
      exact t
    refine ⟨h,?_⟩
    rw [exact_visits h (r,0) known]
    cases keep <;> simp [ceiling,visits,r] <;> split_ifs <;> omega

def schedule (keep : Bool) : Questions Stream :=
  ⟨route keep,extends_route keep⟩

theorem observed_maximum (keep : Bool) (k : ℕ) :
    maximumAt (schedule keep) k = ceiling keep k := by
  obtain ⟨upper,⟨i,hit⟩⟩ := has_peak (schedule keep) k
  obtain ⟨cap,⟨j,reach⟩⟩ := reaches_ceiling keep k
  exact le_antisymm (hit ▸ cap i) (reach ▸ upper j)

theorem grows_without_recurrence :
    Tendsto (fun k => width (ceiling true k)) atTop atTop ∧
    ∀ h, ∃ N, ∀ k, N ≤ k → directs true h k = false := by
  refine ⟨?_,fun h => ?_⟩
  · have go := (tendsto_natCast_atTop_atTop (R := ℝ)).comp blocks_grow
    refine tendsto_atTop_mono (f := fun k => ((block k).1 : ℝ)) (fun k => ?_) go
    simp [width,ceiling]
  · obtain ⟨N,stop⟩ := (late_visits_stop h).2
    exact ⟨N,stop true⟩

/-- Restriction to *physical* lists at stage k. The order is determined
before reading the signs. No limit-ordering of the natural numbers is
needed as a physical input. -/
def onLists (keep : Bool) (b : Series p Nat.succ) (lib : Library) (t : F.Tape) :=
  ∀ k x, occupied x (k+2) → ∀ i (d : Fin (k+2)),
    available serial (route keep (ranksOf x) k) d.val → runs lib (b.read t k i d)

theorem finite_route (keep : Bool) (k : ℕ) (x y : Stream)
    (same : ∀ j < k+1, x j = y j) : route keep x k = route keep y k := by
  induction k with
  | zero => rfl
  | succ k ih =>
    rw [route,route,causal_growth keep k x y same,ih (fun j h => same j (by omega))]

theorem list_admission (keep : Bool) (b : Series p Nat.succ) (lib : Library) :
    (headerBank (schedule keep) b lib).issued = onLists keep b lib := by
  funext t
  apply propext
  constructor
  · exact fun ok k x _ i d seen => ok (ranksOf x) k i d seen
  · intro ok h k i d seen
    obtain ⟨x,ready,same⟩ := physical_orders h (k+1)
    apply ok k x ready i d
    rw [finite_route keep k _ h same]
    exact seen
/-- The same occupied input test at every signed address. For both laws
each step has a live late continuation somewhere, and each fixed stream
eventually ceases to extend that side. The regular two-step witness
separates the actual GR conclusions. -/
theorem growth_and_gr (b : Series p Nat.succ) (lib : Library)
    (a : ChartData F) (mesh : Mesh Nat.succ C)
    (same : allSteps b) (lift : rounded b a mesh)
    (t : F.Tape) (x : F.Field) (tx : F.tends t x)
    (bad : ∃ i u, a.E x i u ≠ 0)
    (interior : ∀ k i d, d.val ≤ 1 → |rate b t k i d| ≤ C/2) :
    (∀ keep, (headerBank (schedule keep) b lib).issued = onLists keep b lib) ∧
    (∀ keep h, growing (route keep h)) ∧
    (∀ keep k, (∃ h, directs keep h k = true) ∧ (∃ h, directs keep h k = false)) ∧
    (∀ h, ∃ N, ∀ keep k, N ≤ k → directs keep h k = false) ∧
    (∀ keep w, (headerBank (schedule keep) b lib).issued = (headerBank (schedule keep) b w).issued) ∧
    (headerBank (schedule false) b lib).issued t ∧ ¬ (headerBank (schedule false) b lib).Conclusion ∧
    ¬ (headerBank (schedule true) b lib).issued t ∧
    (headerBank (schedule true) b lib).Limits ∧ (headerBank (schedule true) b lib).Admission ∧
      (headerBank (schedule true) b lib).Work ∧ (headerBank (schedule true) b lib).Conclusion := by
  have hit := (bank_criterion _ (extends_route true) _ (reaches_ceiling true)).2.mp
    grows_without_recurrence.1
  have yes := header_limits (schedule true) hit b lib a mesh same lift
  have failure := bounded_failure (schedule false) 1
    (fun k h => (late_visits_stop h).1 k) b lib a t x tx bad (by
      intro k i d le
      have step := interior k i d le
      norm_num [width]
      linarith)
  exact ⟨fun keep => list_admission keep b lib,extends_route,next_side_live,fun h => (late_visits_stop h).2,
    fun keep w => header_M1 (schedule keep) b lib w,failure.1,failure.2.2,
    fun ok => failure.2.1 (yes.2.2.2.2.1 t ok),yes⟩


end Internal

section PhysicalWidth

/-! One ordered question, the two old exchanges and 148 signed addresses.
The nominal threshold counter grows in both schedules. The parameter in
a Panel counts *additional* quadratic blocks, so its real ratio is width q. -/

/-- L counts the steps after the first issue in the common part. -/
def heldWidth (J L k : ℕ) := standardWidth J (min k L)

def fieldScale (J k : ℕ) : ℝ := ((4:ℝ)^(J+k))^6

def thresholdSize (J : ℕ) (sched : ℕ → ℕ) (k : ℕ) :=
  (fieldScale J k)^2 * width (sched k)

def amplitude2 (J L : ℕ) : ℝ := ((2:ℝ)^(J+L+1))⁻¹

theorem count_ratio (J : ℕ) (sched : ℕ → ℕ) (k : ℕ) :
    thresholdSize J sched k / (fieldScale J k)^2 = width (sched k) := by
  have a : fieldScale J k ≠ 0 := by unfold fieldScale; positivity
  rw [thresholdSize, mul_div_cancel_left₀ _ (pow_ne_zero 2 a)]

theorem exact_cap (J L k : ℕ) :
    width (heldWidth J L k) = (2:ℝ)^(J + min k L) := usual_width J _

/-- In the concrete apparatus the ceiling is the initial 2 M, with no
index of a later issue supplied. -/
theorem initial_denominator (J k : ℕ) :
    width (heldWidth J (11*J+1) k) =
      min (width (standardWidth J k)) (2*fieldScale J 0) := by
  have e : 2*fieldScale J 0 = (2:ℝ)^(J+(11*J+1)) := by
    rw [fieldScale, Nat.add_zero, show (4:ℝ) = 2^2 by norm_num, ← pow_mul, ← pow_mul,
      show J+(11*J+1) = 2*J*6+1 by omega, pow_succ, mul_comm, Nat.mul_assoc]
  rw [exact_cap, usual_width, e]
  rcases le_total k (11*J+1) with h|h
  · rw [min_eq_left h, min_eq_left (pow_le_pow_right₀ (by norm_num) (by omega))]
  · rw [min_eq_right h, min_eq_right (pow_le_pow_right₀ (by norm_num) (by omega))]

theorem same_width_prefix (J L : ℕ) :
    (∀ k ≤ L, heldWidth J L k = standardWidth J k ∧
      thresholdSize J (heldWidth J L) k = thresholdSize J (standardWidth J) k) ∧
    (∀ k ≥ L, thresholdSize J (heldWidth J L) (k+1) =
      (4:ℝ)^12 * thresholdSize J (heldWidth J L) k) ∧
    (∀ k, thresholdSize J (standardWidth J) (k+1) =
      2 * (4:ℝ)^12 * thresholdSize J (standardWidth J) k) := by
  refine ⟨fun k h => by simp [thresholdSize, heldWidth, min_eq_left h],?_,?_⟩
  · intro k h
    simp only [thresholdSize,fieldScale,exact_cap,min_eq_right h,
      min_eq_right (show L ≤ k+1 by omega),← Nat.add_assoc,pow_succ (4:ℝ) (J+k)]
    ring
  · intro k
    simp only [thresholdSize,fieldScale,usual_width,← Nat.add_assoc,
      pow_succ (4:ℝ) (J+k),pow_succ (2:ℝ) (J+k)]
    ring

theorem ratio_fork (J L : ℕ) :
    Tendsto (thresholdSize J (heldWidth J L)) atTop atTop ∧
    ¬ Tendsto (fun k => width (heldWidth J L k)) atTop atTop ∧
    Tendsto (fun k => width (standardWidth J k)) atTop atTop := by
  have go : Tendsto (fun k => J+k) atTop atTop :=
    tendsto_atTop_mono (fun k => show k ≤ J+k by omega) tendsto_id
  constructor
  · have huge : Tendsto (fun k => (4:ℝ)^(J+k)) atTop atTop :=
      (tendsto_pow_atTop_atTop_of_one_lt (by norm_num : (1:ℝ) < 4)).comp go
    refine tendsto_atTop_mono (fun k => ?_) huge
    rw [thresholdSize,fieldScale,← pow_mul,← pow_mul]
    calc
      _ ≤ (4:ℝ)^((J+k)*(6*2)) := pow_le_pow_right₀ (by norm_num) (by omega)
      _ ≤ _ := le_mul_of_one_le_right (by positivity) (width_ge (heldWidth J L k))
  constructor
  · intro unbounded
    obtain ⟨k,hk⟩ := (unbounded.eventually (eventually_gt_atTop ((2:ℝ)^(J+L)))).exists
    rw [exact_cap] at hk
    exact (not_lt.mpr (pow_le_pow_right₀ (by norm_num : (1:ℝ) ≤ 2)
      (Nat.add_le_add_left (min_le_right k L) J))) hk
  · simp only [usual_width]
    exact (tendsto_pow_atTop_atTop_of_one_lt (by norm_num : (1:ℝ) < 2)).comp go

/-- No sound finite positive certificate of divergence may fire on the
reviewed schedule when the admissible extensions include all held schedules.
The output can encode all the evidence issued by that point. -/
theorem finite_width_evidence {X : Type} (J : ℕ) (reports : (ℕ → ℕ) → ℕ → X)
    (prefix_only : ∀ q r k, (∀ j ≤ k, q j = r j) → reports q k = reports r k)
    (accept : ℕ → X → Prop) (allowed : (ℕ → ℕ) → Prop)
    (extensions : ∀ L, allowed (heldWidth J L))
    (sound : ∀ q, allowed q → ∀ k, accept k (reports q k) →
      Tendsto (fun i => width (q i)) atTop atTop) :
    ∀ k, ¬ accept k (reports (standardWidth J) k) := by
  intro k yes
  have eq := prefix_only (heldWidth J k) (standardWidth J) k
    (fun j hj => ((same_width_prefix J k).1 j hj).1)
  exact (ratio_fork J k).2.1 (sound _ (extensions k) k (by rwa [eq]))

/-- The square of the fixed expansion parameter is chosen only after the
two widths are specified, and never changes along the history. -/
theorem first_power (J L : ℕ) :
    0 < amplitude2 J L ∧
    (2:ℝ)^(J+L) * amplitude2 J L = 1/2 ∧
    width (standardWidth J (L+1)) * amplitude2 J L = 1 := by
  unfold amplitude2
  rw [usual_width,← Nat.add_assoc]
  refine ⟨by positivity,?_,mul_inv_cancel₀ (by positivity)⟩
  rw [pow_succ]
  field_simp

def isScale (i : Fin 74) : Prop := i = 64 ∨ i = 65

def density {q : ℕ → ℕ} (p : Sequence F q (9/8)) (t : F.Tape) (k : ℕ) (i : Index F t k) :=
  (p.panels t k).dK i / (p.panels t k).U

/-- Independent analytic inputs, before any approval or allocation.
The bounds are on the unscaled densities, with a common O(h) remainder.
They apply separately to both signs of every raw row, including the links. -/
structure ExpansionData (J L : ℕ) {q : ℕ → ℕ} (p : Sequence F q (9/8)) (t : F.Tape) where
  D : ℝ
  nonneg : 0 ≤ D
  start : D ≤ (2:ℝ)^J/16
  limit : ∀ k (i : Index F t k), ∃ a : ℝ,
    |density p t k i - a| ≤ D * standardMesh J k ∧
    |a| ≤ 2 * amplitude2 J L ∧
    (isScale i.2.1 → a ≤ -(7/4) * amplitude2 J L) ∧
    (¬ isScale i.2.1 → |a| ≤ amplitude2 J L)

variable {J L : ℕ} {seq : ℕ → ℕ} {pp : Sequence F seq (9/8)} {tape : F.Tape}

theorem test_density (p : Sequence F seq (9/8)) (t : F.Tape) (k : ℕ) (i : Index F t k) :
    (ask F t k i).possible ↔ width (seq k) * |density p t k i| ≤ 9/8 := by
  rw [density, magnitude]
  exact score_iff _ (by norm_num) _ _ ((p.panels t k).places i)

theorem scaled_accuracy (w : ExpansionData J L pp tape)
    (k : ℕ) (hw : width (seq k) ≤ (2:ℝ)^(J+k)) :
    width (seq k) * (w.D * standardMesh J k) ≤ 1/16 := by
  have mesh : 0 ≤ standardMesh J k := by unfold standardMesh; positivity
  calc
    _ ≤ (2:ℝ)^(J+k) * (w.D * standardMesh J k) :=
      mul_le_mul_of_nonneg_right hw (mul_nonneg w.nonneg mesh)
    _ = w.D * (1/2:ℝ)^(J+k) := by
      rw [standardMesh,mul_left_comm,← mul_pow]
      norm_num
    _ ≤ ((2:ℝ)^J/16) * (1/2:ℝ)^J :=
      mul_le_mul w.start
        (pow_le_pow_of_le_one (by norm_num) (by norm_num) (by omega)) (by positivity)
        (by positivity)
    _ = 1/16 := by rw [one_div, inv_pow]; field_simp

theorem all_before (w : ExpansionData J L pp tape)
    (k : ℕ) (hw : width (seq k) ≤ (2:ℝ)^(J+k)) (hc : width (seq k) ≤ (2:ℝ)^(J+L)) :
    atLevel F tape k := by
  intro c i s
  let j : Index F tape k := (c,i,s)
  apply (test_density pp tape k j).mpr
  obtain ⟨a,err,upper,_⟩ := w.limit k j
  have gain := (width_pos (seq k)).le
  have h := (abs_sub_abs_le_abs_sub (density pp tape k j) a).trans err
  have bound := (mul_le_mul_of_nonneg_left h gain).trans (scaled_accuracy w k hw)
  have peak := mul_le_mul_of_nonneg_left upper gain
  have half := (mul_le_mul_of_nonneg_right hc (first_power J L).1.le).trans_eq
    (first_power J L).2.1
  rw [mul_sub] at bound
  linarith

theorem split_at_next {p : Sequence F (standardWidth J) (9/8)}
    (w : ExpansionData J L p tape) :
    (∀ k ≤ L, atLevel F tape k) ∧
    (∀ c i side, (F.question tape (L+1) c i side).possible ↔ ¬ isScale i) := by
  constructor
  · intro k hk
    exact all_before w k (usual_width J k).le
      ((usual_width J k).le.trans (pow_le_pow_right₀ (by norm_num) (by omega)))
  intro c i side
  let j : Index F tape (L+1) := (c,i,side)
  rw [show F.question tape (L+1) c i side = ask F tape (L+1) j from rfl,
    test_density p]
  obtain ⟨a,err,_,neg,other⟩ := w.limit (L+1) j
  have gain := (width_pos (standardWidth J (L+1))).le
  have good := (mul_le_mul_of_nonneg_left err gain).trans
    (scaled_accuracy w _ (usual_width J _).le)
  have exact_one := (first_power J L).2.2
  constructor
  · intro pass scale
    have low := mul_le_mul_of_nonneg_left (neg scale) gain
    have close := (mul_le_mul_of_nonneg_left
      (le_abs_self (density p tape (L+1) j - a)) gain).trans good
    have lo := (mul_le_mul_of_nonneg_left (neg_le_abs (density p tape (L+1) j)) gain).trans pass
    rw [mul_sub] at close
    linarith
  · intro ns
    have close := (mul_le_mul_of_nonneg_left
      (abs_sub_abs_le_abs_sub (density p tape (L+1) j) a) gain).trans good
    have small := mul_le_mul_of_nonneg_left (other ns) gain
    rw [mul_sub] at close
    linarith

/-- A fixed nonnegative scalar probe after quadrature and averaging.
It tests a single channel. Its integral stays positive. No value for the
price, field equation, source limit or decision is specified here. -/
structure ScalarTest (p : Sequence F seq (9/8)) (t : F.Tape) where
  v : ∀ k, (F.stage t k).V
  B : ℝ
  b : ℝ
  pos : 0 < b
  bounded : ∀ᶠ k in atTop, ‖v k‖ ≤ B
  support : ∀ᶠ k in atTop, ∀ (i : Index F t k),
    0 ≤ (p.panels t k).row i (v k) ∧
    (i.2.1 ≠ 64 → (p.panels t k).row i (v k) = 0)
  volume : ∀ᶠ k in atTop, b ≤ ∑ i, (p.panels t k).row i (v k)

/-- The sign on the raw scalar row survives the conversion to the
unrounded source. This uses the consistency estimate of the whole panel. -/
theorem scalar_stencil (w : ExpansionData J L pp tape) :
    ∀ᶠ k in atTop, ∀ (i : Index F tape k), i.2.1 = 64 →
      (pp.panels tape k).signed i ≤ -amplitude2 J L := by
  have pos := (first_power J L).1
  have mesh : Tendsto (fun k => w.D * standardMesh J k) atTop (𝓝 0) := by
    have go : Tendsto (fun k : ℕ => J+k) atTop atTop :=
      tendsto_atTop_mono (fun k => show k ≤ J+k by omega) tendsto_id
    simpa [standardMesh] using
      ((tendsto_pow_atTop_nhds_zero_of_lt_one (r := (1/4:ℝ))
        (by norm_num) (by norm_num)).comp go).const_mul w.D
  obtain ⟨_,err,_,toZero,_,bound⟩ := pp.bounds tape
  have part : 0 < amplitude2 J L / 4 := by positivity
  filter_upwards [bound,mesh.eventually (gt_mem_nhds part),
    toZero.eventually (gt_mem_nhds part)] with k bk small close
  intro i hi
  obtain ⟨a,diff,_,scalar,_⟩ := w.limit k i
  have a1 := (le_abs_self _).trans diff
  have a2 := (neg_le_abs _).trans (bk.2.2 i)
  unfold density at a1
  linarith [scalar (Or.inl hi)]

theorem scalar_pull (w : ExpansionData J L pp tape) (v : ScalarTest pp tape) :
    ∀ᶠ k in atTop, (F.stage tape k).pull (v.v k) ≤ -(amplitude2 J L * v.b) := by
  filter_upwards [scalar_stencil w,v.support,v.volume] with k neg support total
  rw [(pp.panels tape k).stencil,weighted,ContinuousLinearMap.sum_apply]
  simp only [ContinuousLinearMap.smul_apply,smul_eq_mul]
  calc
    _ ≤ ∑ i, -amplitude2 J L * ((pp.panels tape k).row i (v.v k)) := by
      refine Finset.sum_le_sum fun i _ => ?_
      by_cases hi : i.2.1 = 64
      · exact mul_le_mul_of_nonneg_right (neg i hi) (support i).1
      · rw [(support i).2 hi,mul_zero,mul_zero]
    _ ≤ _ := by
      rw [← Finset.mul_sum,neg_mul]
      exact neg_le_neg (mul_le_mul_of_nonneg_left total (first_power J L).1.le)

/-- Downstream check on a scalar pairing. The required identification is
weak convergence on this test, without assuming a nonzero limiting value. -/
theorem scalar_violation (w : ExpansionData J L pp tape) (v : ScalarTest pp tape)
    (a : ChartData F) (x : F.Field) (i : Fin 42) (u : a.Test)
    (pairing : Tendsto (fun k => (F.stage tape k).pull (v.v k)) atTop (𝓝 (a.E x i u))) :
    ¬ F.solves x := by
  have limit := le_of_tendsto pairing (scalar_pull w v)
  intro sol
  rw [(a.names x i).mp (sol i) u] at limit
  exact (not_lt.mpr limit) (neg_neg_of_pos (mul_pos (first_power J L).1 v.pos))

/-- The full price on the original history is nonstationary even without a
choice of continuum representation. -/
theorem not_stationary_width (w : ExpansionData J L pp tape) (v : ScalarTest pp tape) :
    ¬ F.stationary tape := by
  intro ok
  have h := (F.transfer (work pp) tape).mp ok
  have lim : Tendsto (fun k => ‖(F.stage tape k).pull‖) atTop (𝓝 0) := by
    refine squeeze_zero (fun k => norm_nonneg _) (fun k => ?_) h
    exact le_mul_of_one_le_left (norm_nonneg _) (by simp)
  have van : Tendsto (fun k => ‖(F.stage tape k).pull‖ * v.B) atTop (𝓝 0) := by
    simpa using lim.mul_const v.B
  have lower : amplitude2 J L * v.b ≤ 0 := by
    apply ge_of_tendsto van
    filter_upwards [scalar_pull w v,v.bounded] with k paid bounded
    calc
      _ ≤ -((F.stage tape k).pull (v.v k)) := by linarith
      _ ≤ ‖(F.stage tape k).pull (v.v k)‖ := by rw [Real.norm_eq_abs]; exact neg_le_abs _
      _ ≤ _ := ((F.stage tape k).pull.le_opNorm (v.v k)).trans
        (mul_le_mul_of_nonneg_left bounded (norm_nonneg _))
  exact (not_lt.mpr lower) (mul_pos (first_power J L).1 v.pos)

/-- The same library test at every width. All extra names are paid by
their own Panel. The catalogue has no input in the choice of width. -/
def widthComparison (F : Family) : CatalogueSystem where
  Candidate := F.Tape
  Catalogue := Library
  Output := Prop
  eval t lib := (served F lib).issued t

theorem width_m1 (F : Family) (t : F.Tape) :
    M1ClassAdmissible (widthComparison F) t :=
  fun l r => congrFun (unchanged F l r) t

theorem capped_application {p : Sequence F (heldWidth J L) (9/8)}
    (w : ExpansionData J L p tape) (v : ScalarTest p tape)
    (lib : Library) :
    (served F lib).Admission ∧ (served F lib).Work ∧
    (served F lib).issued tape ∧ ¬ F.stationary tape ∧
    ¬ (served F lib).Limits ∧ ¬ (served F lib).Conclusion := by
  have all : F.tests tape Reading.possible := by
    intro k
    apply all_before w k
    · rw [exact_cap]
      exact pow_le_pow_right₀ (by norm_num) (Nat.add_le_add_left (min_le_left k L) J)
    · rw [exact_cap]
      exact pow_le_pow_right₀ (by norm_num) (Nat.add_le_add_left (min_le_right k L) J)
  have issued : (served F lib).issued tape := fun k c i s =>
    (executable _ _ (lib.complete _)).mpr (all k c i s)
  have g : (served F lib).Work :=
    ⟨(work p).positive,(work p).right,(work p).residual⟩
  have no := not_stationary_width w v
  exact ⟨admission F lib,g,issued,no,
    fun limits => no ((F.transfer (work p) tape).mpr
      (limits.count tape ((F.capacity tape).mp all))),
    fun conclusion => no (conclusion.2.1 tape issued)⟩

/-- Derive both the divergent ratio and the recovery budget for the
reviewed sequence. A bounds the rounding error divided by h on the
regular solution class. The starting exponent is fixed before the test. -/
def reviewedMesh (J : ℕ) (A : ℝ) (pos : 0 ≤ A)
    (start : A ≤ (9/8:ℝ) * 2^J) : Mesh (standardWidth J) (9/8) where
  go := (ratio_fork J 0).2.2
  positive := by norm_num
  h := standardMesh J
  A := A
  budget := by
    intro k
    rw [usual_width, standardMesh, mul_left_comm, ← mul_pow]
    norm_num
    calc
      _ ≤ (9/8 * (2:ℝ)^J) * (1/2:ℝ)^J := mul_le_mul start
        (pow_le_pow_of_le_one (by norm_num) (by norm_num) (by omega))
        (by positivity) (pos.trans start)
      _ = 9/8 := by rw [one_div, inv_pow]; field_simp

/-- Both realizations use a single first-return request, with their own
paid clocks. The analytic hypotheses refer to the same expansion scale.
Physical identity of the supplied field data is checked at instantiation.
There is no assumption of a verdict, a field violation or stationarity. -/
theorem width_and_gr {G : Family} {u : G.Tape}
    {p : Sequence F (heldWidth J L) (9/8)}
    {r : Sequence G (standardWidth J) (9/8)}
    (w : ExpansionData J L p tape) (v : ScalarTest p tape)
    (w' : ExpansionData J L r u)
    (a : ChartData G) (A : ℝ) (nonneg : 0 ≤ A)
    (large : A ≤ (9/8:ℝ) * 2^J)
    (lift : sampling r a (reviewedMesh J A nonneg large)) (lib : Library) :
    (∀ k ≤ L, heldWidth J L k = standardWidth J k ∧
      thresholdSize J (heldWidth J L) k = thresholdSize J (standardWidth J) k) ∧
    Tendsto (thresholdSize J (heldWidth J L)) atTop atTop ∧
    ¬ Tendsto (fun k => width (heldWidth J L k)) atTop atTop ∧
    Tendsto (fun k => width (standardWidth J k)) atTop atTop ∧
    M1ClassAdmissible (widthComparison F) tape ∧ M1ClassAdmissible (widthComparison G) u ∧
    ((served F lib).Admission ∧ (served F lib).Work ∧
      (served F lib).issued tape ∧ ¬ F.stationary tape ∧
      ¬ (served F lib).Limits ∧ ¬ (served F lib).Conclusion) ∧
    (∀ k ≤ L, atLevel G u k) ∧
    (∀ c i s, (G.question u (L+1) c i s).possible ↔ ¬ isScale i) ∧
    ¬ (served G lib).issued u ∧
    (served G lib).Limits ∧ (served G lib).Admission ∧ (served G lib).Work ∧
    (served G lib).Conclusion := by
  obtain ⟨grow,stop,go⟩ := ratio_fork J L
  obtain ⟨before,after⟩ := split_at_next w'
  refine ⟨(same_width_prefix J L).1,grow,stop,go,width_m1 F tape,width_m1 G u,
    capped_application w v lib,before,after,?_,compiled r a (reviewedMesh J A nonneg large) lift lib⟩
  intro h
  have read := (admission G lib).required u h (L+1) 0 64 false
  exact (after 0 64 false).mp read (Or.inl rfl)

end PhysicalWidth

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
#print axioms D0.Tower.messages_separate
#print axioms D0.Tower.pairing
#print axioms D0.Tower.three_views
#print axioms D0.Tower.one_view
#print axioms D0.Tower.deadline
#print axioms D0.Tower.early_verdict
#print axioms D0.Tower.one_schedule
#print axioms D0.Tower.independent_targets
#print axioms D0.Tower.final_audit
#print axioms D0.Tower.no_reverse_order
#print axioms D0.Tower.private_breaks_late
#print axioms D0.Tower.all_changed
#print axioms D0.Tower.trace_size
#print axioms D0.Tower.diagonal_range
#print axioms D0.Tower.one_changed
#print axioms D0.Tower.serial_range
#print axioms D0.Tower.one_certificate_iff
#print axioms D0.Tower.one_order_limit
#print axioms D0.Tower.operand_iff
#print axioms D0.Tower.menu_range
#print axioms D0.Tower.one_end
#print axioms D0.Tower.fixed_rights
#print axioms D0.Tower.menu_independent
#print axioms D0.Tower.span_bounds
#print axioms D0.Tower.union_paid
#print axioms D0.Tower.connected_iff
#print axioms D0.Tower.actual_assembly
#print axioms D0.Tower.restricted_data
#print axioms D0.Tower.window_assembly
#print axioms D0.Tower.observers_and_gr
#print axioms D0.Tower.sealed_strategies
#print axioms D0.Tower.same_record
#print axioms D0.Tower.exchange_criterion
#print axioms D0.Tower.fixed_incidence
#print axioms D0.Tower.physical_exchange_and_gr
#print axioms D0.Tower.early_claim_iff
#print axioms D0.Tower.no_early_issue
#print axioms D0.Tower.risk_at_cut
#print axioms D0.Tower.raw_range
#print axioms D0.Tower.evidence_bound
#print axioms D0.Tower.evidence_unchanged
#print axioms D0.Tower.raw_limits
#print axioms D0.Tower.early_and_gr
#print axioms D0.Tower.one_chain
#print axioms D0.Tower.bank_criterion
#print axioms D0.Tower.has_peak
#print axioms D0.Tower.maximum_le
#print axioms D0.Tower.routed_steps
#print axioms D0.Tower.header_bank_eq
#print axioms D0.Tower.header_M1
#print axioms D0.Tower.header_limits
#print axioms D0.Tower.bounded_failure
#print axioms D0.Tower.block_time
#print axioms D0.Tower.header_room
#print axioms D0.Tower.blocks_grow
#print axioms D0.Tower.unique_cell
#print axioms D0.Tower.cell_present
#print axioms D0.Tower.directs_iff
#print axioms D0.Tower.causal_growth
#print axioms D0.Tower.physical_orders
#print axioms D0.Tower.same_marginals
#print axioms D0.Tower.stream_cell
#print axioms D0.Tower.extends_route
#print axioms D0.Tower.visits_step
#print axioms D0.Tower.exact_visits
#print axioms D0.Tower.late_visits_stop
#print axioms D0.Tower.next_side_live
#print axioms D0.Tower.reaches_ceiling
#print axioms D0.Tower.observed_maximum
#print axioms D0.Tower.grows_without_recurrence
#print axioms D0.Tower.finite_route
#print axioms D0.Tower.list_admission
#print axioms D0.Tower.growth_and_gr
#print axioms D0.Tower.count_ratio
#print axioms D0.Tower.exact_cap
#print axioms D0.Tower.initial_denominator
#print axioms D0.Tower.same_width_prefix
#print axioms D0.Tower.ratio_fork
#print axioms D0.Tower.finite_width_evidence
#print axioms D0.Tower.first_power
#print axioms D0.Tower.test_density
#print axioms D0.Tower.scaled_accuracy
#print axioms D0.Tower.all_before
#print axioms D0.Tower.split_at_next
#print axioms D0.Tower.scalar_stencil
#print axioms D0.Tower.scalar_pull
#print axioms D0.Tower.scalar_violation
#print axioms D0.Tower.not_stationary_width
#print axioms D0.Tower.width_m1
#print axioms D0.Tower.capped_application
#print axioms D0.Tower.width_and_gr
