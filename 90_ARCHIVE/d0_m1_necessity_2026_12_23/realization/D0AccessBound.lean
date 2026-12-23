import D0AccessPrice

/-! Book 00 §00.3c on the two actual signals. The two preparations
correspond to the two equal-weight orientations AB and BA. Quantitative
cost is counted separately, without fitting a distribution to the action. -/
namespace D0.Response.Access
open D0GRExecution D0.GRFinish Filter Topology

/-- Joint law concentrated on the two equal reports, with probability
p of the positive report. J - 2 M + K uses four repetitions. -/
def defect (p : ℚ) :=
  (p^2+(1-p)^2) - 2*(p^3+(1-p)^3) + (p^2+(1-p)^2)^2

theorem from_diagonal (p : ℚ) : defect p = 4*p^2*(1-p)^2 := by unfold defect; ring

def measured (l : Bool) (u v : Names) (a b : Bool) : ℚ :=
  ((if report l u (both.act a u) then 1 else 0) +
   (if report l v (both.act b v) then 1 else 0)) / 2

theorem balanced (l : Bool) (u v : Names) (a b : Bool) :
    4 * defect (measured l u v a b) = if a = b then 0 else 1 := by
  rw [measured,report_actual,report_actual]
  cases a <;> cases b <;> norm_num [defect]

variable (q : Reading) (s : Mask) (g : Layout)
  (p r : Equiv.Perm (Fin q.size))

def audit (l : Bool) (u v : Fin q.size → Names) (early : Fin q.size → Bool) : ℚ :=
  ∑ x : Fin q.size, if x ∈ q.last then 0 else
    4 * defect (measured l (u x) (v x)
      (delivered (q.left.image p) x (early x)) (delivered (q.right.image r) x (early x)))

theorem audit_eq (l : Bool) (u v : Fin q.size → Names) (early : Fin q.size → Bool) :
    audit q p r l u v early = ((changed q p r).card : ℚ) := by
  have ones (S : Finset (Fin q.size)) : (S.card : ℚ) = ∑ _i ∈ S, (1 : ℚ) := by simp
  rw [ones,changed,Finset.sum_filter,audit]
  refine Finset.sum_congr rfl fun x _ => ?_
  simp only [balanced,signal]
  by_cases hx : x ∈ q.last
  · simp [hx]
  · simp [hx]

variable {F : Family} {s' : Mask} (P : Schedule F s') (t : F.Tape)

/-- Both a linked and an unlinked rate are counted inside the same
original allowance. Each modified rank is counted at most once. -/
noncomputable def restricted := (covered s g q.size) \ q.last

theorem cover_sum : (free q s g).card + q.last.card + (restricted q s g).card =
    (q.last ∪ s q.size).card := by
  have h : Disjoint (q.last ∪ minus s (covered s g) q.size) (restricted q s g) := by
    rw [Finset.disjoint_left]
    intro i a b
    obtain ⟨yes,no⟩ := Finset.mem_sdiff.mp b
    rcases Finset.mem_union.mp a with e|e
    · exact no e
    · exact (Finset.mem_sdiff.mp e).2 yes
  have union : (q.last ∪ minus s (covered s g) q.size) ∪ restricted q s g = q.last ∪ s q.size := by
    ext x
    simp only [restricted,minus,Finset.mem_union,Finset.mem_sdiff,mem_covered]
    tauto
  unfold free
  rw [Finset.card_sdiff_add_card_eq_card Finset.subset_union_left,
    ← Finset.card_union_of_disjoint h,union]

/-- Exact rate on the doubling schedule of the paid wave. -/
theorem block_width (e : Example P t) (k : ℕ) (c i sign) :
    (((F.question t k c i sign).last ∪ s' (F.question t k c i sign).size).card : ℝ)
      = (9/256) * (P.read t k c i sign).unit := by
  rw [P.count, Nat.cast_mul, P.last, e.slot,e.doubling,allowance,steps,pow_add]
  push_cast
  field_simp
  ring

theorem rate (z : Scale q) (ok : offers q s g) :
    |z.response| * z.unit + (restricted q s g).card ≤ ((q.last ∪ s q.size).card : ℝ) := by
  have cap := (exact_capacity q s g).mp ok
  unfold excess at cap
  have total := cover_sum q s g
  have up : q.right.card + (restricted q s g).card ≤ q.left.card + (q.last ∪ s q.size).card := by omega
  have down : q.left.card + (restricted q s g).card ≤ q.right.card + (q.last ∪ s q.size).card := by omega
  have r₀ : (q.right.card : ℝ) + (restricted q s g).card ≤ q.left.card + (q.last ∪ s q.size).card :=
    by exact_mod_cast up
  have r₁ : (q.left.card : ℝ) + (restricted q s g).card ≤ q.right.card + (q.last ∪ s q.size).card :=
    by exact_mod_cast down
  rw [Scale.response,abs_div,abs_of_pos z.pos,div_mul_cancel₀ _ z.pos.ne',← le_sub_iff_add_le,abs_le]
  constructor <;> linarith

/-- If more than one ninth of the original total allowance is linked,
the positive-volume wave cannot retain even the required row-5 response.
This does not claim every smaller wave has also been excluded. -/
theorem ninth (a : Window P t) (e : Example P t)
    (k : ℕ) (c : Fin (F.extraCopies t k + 1)) (pos : 0 < a.weight k c)
    (ok : offers (F.question t k c 5 true) s' g) :
    let v := F.question t k c 5 true
    9 * (restricted v s' g).card ≤ (v.last ∪ s' v.size).card := by
  dsimp only
  have lim := rate _ s' g (P.read t k c 5 true) ok
  have b := block_width P t e k c 5 true
  obtain ⟨z,r,lo,nonneg,exact⟩ := a.wave k c pos
  have fixed : (1:ℝ)/32 ≤ |(P.read t k c 5 true).response| := by
    apply le_trans _ (le_abs_self _)
    rw [exact]
    nlinarith
  have lb := mul_le_mul_of_nonneg_right fixed (P.read t k c 5 true).pos.le
  have result : 9 * ((restricted (F.question t k c 5 true) s' g).card : ℝ) ≤
      (((F.question t k c 5 true).last ∪ s' (F.question t k c 5 true).size).card : ℝ) :=
    by linarith
  exact_mod_cast result

/-- Admission on the shared-input graph at every actual paid question
is compatible with a full norm bounded away from zero. -/
theorem survives (a : Window P t) (e : Example P t)
    (gain : ∀ k, 0 < (F.stage t k).gain) :
    (∀ k c i sign, offers (F.question t k c i sign) s' oneSource) ∧
    (route F s').issued t ∧ ¬ (route F s').stationary t ∧
    ∀ᶠ k in atTop, a.mass / 32 ≤ ‖(F.stage t k).normalized‖ :=
  ⟨fun k c i sign => (native _ _).mpr (example_issued P t e k c i sign),
    example_issued P t e,nonstationary P t a gain,measured_lower P t a gain⟩


/-- For any implementation whose legal words are translated into actual
panel words on the two observed records, relabelling cannot create the
missing effective command. Even pointwise (not uniform) simulation suffices. -/
theorem transport {Trigger : Type} (x : Names) (read : Trigger → Names)
    (sim : ∀ f, ∃ w, read f = run w x) (a b : Bool) (diff : a ≠ b) :
    ¬ ∃ f, read f = (hit a x.1,hit b x.2) := by
  rintro ⟨f,eq⟩
  obtain ⟨w,h⟩ := sim f
  exact impossible w x a b diff (h.symm.trans eq)

/-- Keep all operations in the original application except for the list
of admissible two-sided local trials on paired addresses. Their physical
implementation and tariff still have to be supplied. -/
noncomputable def placed (F : Family) : Family :=
  { route F (minus s (covered s g)) with
    issued := fun t => ∀ k c i z, offers (F.question t k c i z) s g }

theorem same_issues (F : Family) :
    (placed s g F).issued = (route F (minus s (covered s g))).issued := by
  funext t
  apply propext
  exact forall_congr' fun k => forall_congr' fun c => forall_congr' fun i =>
    forall_congr' fun z => (offers_iff _ _ _).trans (crossed_iff _ _ _)

theorem same_family (F : Family) : placed s g F = route F (minus s (covered s g)) := by
  exact congrArg (fun issued : F.Tape → Prop =>
    {route F (minus s (covered s g)) with issued := issued}) (same_issues s g F)

/-- A full block on each rank isn't needed. For the schedules of §7
the field image needs only arbitrarily late small residual capacity,
while stationarity for all varying centres needs a limit. -/
theorem both_limits (R : Schedule F (minus s (covered s g)))
    (ctrl : R.Control) (links : R.Links) (work : F.Work)
    (waves : R.Waves) (recovery : R.Recovery) (gap : R.Gap)
    (curved : ∃ x, F.curved x ∧ F.solves x)
    (equations : ∀ t x, F.tends t x →
        Tendsto (fun k => ‖(F.stage t k).source‖) atTop (𝓝 0) → F.solves x) :
    ((∀ x, F.solves x ↔ ∃ t, (placed s g F).issued t ∧ F.tends t x) ↔ R.tight) ∧
    ((placed s g F).Conclusion ↔ Tendsto R.band atTop (𝓝 0)) := by
  constructor
  · simp only [same_issues]
    exact R.image_iff recovery gap waves
  · rw [same_family]
    exact R.conclusion_iff ctrl links work waves recovery curved equations

end D0.Response.Access
