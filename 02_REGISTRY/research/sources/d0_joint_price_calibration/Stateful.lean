import Application

/- What extra measurement is needed if the full flip costs different
   amounts at different starting states? No stationarity is assumed. -/
namespace D0Audit.JointPrice.Stateful

open D0Audit.Calibration
open D0.Foundation.EndogenousActionQuantum
variable {k : ℕ}

def inv (x : State k) := Calibration.flip x Finset.univ
def span (x y : State k) : ℝ := 4 * (hammingDist x y : ℝ)

theorem triangle (x y z : State k) : span x z ≤ span x y + span y z := by
  have h : (hammingDist x z : ℝ) ≤ hammingDist x y + (hammingDist y z : ℝ) := by
    exact_mod_cast hammingDist_triangle x y z
  unfold span
  linarith

theorem both (x y : State k) : span (inv x) (inv y) = span x y := by
  simp [span, inv, hammingDist, Calibration.flip]

theorem transfer (x y : State k) : span (inv x) y = span x (inv y) := by
  simpa [inv, inverse] using both x (inv y)

variable (p : ActionProtocol (protocol k))

def joint (x : State k) := p.action x (inv x)

/-- Only the price field changes. -/
def dynamics : ProspectiveDynamics :=
  { system k false with price := fun x s => p.action x (Calibration.flip x s) }

abbrev total (x : State k) (w : List (Mask k)) : ℝ :=
  (dynamics p).totalPrice x w

theorem total_cons (x : State k) (s : Mask k) (w : List (Mask k)) :
    total p x (s::w) = p.action x (Calibration.flip x s) +
      total p (Calibration.flip x s) w := rfl

theorem joint_pos (x : State k) : 0 < joint p x := by
  apply lt_of_lt_of_le (by norm_num : (0:ℝ) < 1)
  apply p.action_nontrivial
  intro eq
  have h := congrFun (show x = inv x from eq) none
  simp [inv, Calibration.flip] at h

def Local : Prop := ∀ x y : State k, hammingDist x y ≤ k → p.action x y = span x y

/-- Pair cancellation in estimate form. A path either pays at least
    the direct Hamming cost (strictly more if a full flip is present),
    or pays for reaching, executing and leaving one full flip. -/
theorem dichotomy (localPrice : Local p) (x : State k) (w : List (Mask k)) (hw : ok w) :
    (span x (run x w) ≤ total p x w ∧ (Full w → span x (run x w) < total p x w)) ∨
    (Full w ∧ ∃ z, span x z + joint p z + span (inv z) (run x w) ≤ total p x w) := by
  induction w generalizing x with
  | nil => simp [total, ProspectiveDynamics.totalPrice, run, span, Full]
  | cons s w ih =>
    have ht : ok w := fun t h => hw t (List.mem_cons_of_mem _ h)
    have fl : Full (s::w) ↔ s.card = 2*k+1 ∨ Full w := by simp [Full]
    rw [run, total_cons, fl]
    rcases (hw s (by simp)).2 with hs | hs
    · let y := Calibration.flip x s
      have pay := localPrice x y (by unfold y; rw [delta]; exact hs)
      rw [pay]
      rcases ih y ht with ⟨h, strict⟩ | ⟨hf, z, h⟩
      · left
        exact ⟨(triangle x y _).trans (add_le_add_right h _), fun hfull =>
          lt_of_le_of_lt (triangle x y _)
            (add_lt_add_right (strict (hfull.resolve_left (by omega))) _)⟩
      · right
        refine ⟨Or.inr hf, z, ?_⟩
        change span x z + joint p z + span (inv z) (run y w) ≤ span x y + total p y w
        linarith [triangle x y z]
    · have hu : s = Finset.univ := Finset.eq_univ_of_card s (by simpa [Index] using hs)
      subst s
      rcases ih (inv x) ht with ⟨h, _⟩ | ⟨_, z, h⟩
      · right
        refine ⟨Or.inl hs, x, ?_⟩
        change span x x + joint p x + span (inv x) (run (inv x) w) ≤
          joint p x + total p (inv x) w
        rw [show span x x = 0 by simp [span], zero_add]
        exact add_le_add_right h _
      · left
        have tri := triangle x (inv z) (run (inv x) w)
        rw [← transfer] at tri
        have lt : span x (run (inv x) w) < joint p x + total p (inv x) w := by
          linarith [joint_pos p x, joint_pos p z]
        exact ⟨lt.le, fun _ => lt⟩


def Triangle : Prop := ∀ x y z : State k, p.action x z ≤ p.action x y + p.action y z

/-- The bound via a specified starting state of the joint move is
    attainable. This construction also gives the cap when prices are metric. -/
theorem direct (hk : 1 ≤ k) (hl : Local p) (x y : State k) :
    ∃ u, ok u ∧ run x u = y ∧ total p x u = span x y := by
  have build (s : Mask k) :
      ∃ u, ok u ∧ run x u = Calibration.flip x s ∧ total p x u = 4 * (s.card : ℝ) := by
    induction s using Finset.induction_on generalizing x with
    | empty =>
      refine ⟨[], by simp [ok], ?_, by simp [total, ProspectiveDynamics.totalPrice]⟩
      funext j
      simp [run, Calibration.flip]
    | @insert i s hi ih =>
      let z := Calibration.flip x {i}
      obtain ⟨u, hu, ru, cu⟩ := ih z
      have eq : Calibration.flip z s = Calibration.flip x (insert i s) := by
        funext j
        by_cases h : j = i
        · subst j
          simp [z, Calibration.flip, hi]
        · simp [z, Calibration.flip, h]
      have unit : p.action x (Calibration.flip x {i}) = 4 := by
        rw [hl x _ (by rw [delta]; simpa using hk)]
        simp [span, delta]
      refine ⟨{i}::u, ?_, ru.trans eq, ?_⟩
      · intro t ht
        rcases List.mem_cons.mp ht with rfl | mem
        · simp [hk]
        · exact hu t mem
      · rw [total_cons, unit, cu, Finset.card_insert_of_notMem hi, Nat.cast_add, Nat.cast_one]
        ring
  let s := Finset.univ.filter (fun i => x i ≠ y i)
  have recoverY : Calibration.flip x s = y := by
    funext i
    cases a : x i <;> cases b : y i <;> simp [Calibration.flip, s, a, b]
  obtain ⟨u, hu, ru, cu⟩ := build s
  exact ⟨u, hu, ru.trans recoverY, cu⟩

theorem cap (hk : 1 ≤ k) (hl : Local p) (ht : Triangle p) (x y : State k) :
    p.action x y ≤ span x y := by
  have via (w : List (Mask k)) : p.action x (run x w) ≤ total p x w := by
    induction w generalizing x with
    | nil => simp [run, p.action_refl, total, ProspectiveDynamics.totalPrice]
    | cons s w ih =>
      rw [run, total_cons]
      exact (ht _ (Calibration.flip x s) _).trans (add_le_add_right (ih _) _)
  obtain ⟨w, _, r, c⟩ := direct p hk hl x y
  simpa only [r, c] using via w


theorem variation (hk : 1 ≤ k) (hl : Local p) (ht : Triangle p) (x z : State k) :
    joint p x ≤ joint p z + 2 * span x z := by
  have h1 := ht x z (inv x)
  have h2 := ht z (inv z) (inv x)
  have h3 := cap p hk hl ht (inv z) (inv x)
  rw [both, show span z x = span x z by simp [span, hammingDist_comm z x]] at h3
  unfold joint
  linarith [cap p hk hl ht x z]

/-- The two relevant configurations differ only at the retained bit. -/
theorem near (z : State k) :
    span (start k) z + span (inv z) (goal k) =
      2 * min (span (start k) z) (span (inv z) (goal k)) + 4 := by
  rw [transfer, show span z (inv (goal k)) = span (inv (goal k)) z by
      rw [span, span, hammingDist_comm]]
  let a := Finset.univ.filter (fun i => start k i ≠ z i)
  let b := Finset.univ.filter (fun i => inv (goal k) i ≠ z i)
  have diff : a.card = b.card + 1 ∨ b.card = a.card + 1 := by
    cases h : z none
    · right
      have eq : b = insert none a := by
        ext i
        cases i <;> simp [a, b, start, inv, goal, Calibration.flip, h]
      rw [eq, Finset.card_insert_of_notMem (by simp [a, start, h])]
    · left
      have eq : a = insert none b := by
        ext i
        cases i <;> simp [a, b, start, inv, goal, Calibration.flip, h]
      rw [eq, Finset.card_insert_of_notMem (by simp [b, inv, goal, Calibration.flip, h])]
  change 4 * (a.card : ℝ) + 4 * (b.card : ℝ) =
    2 * min (4 * (a.card : ℝ)) (4 * (b.card : ℝ)) + 4
  rcases diff with h | h
  · rw [h, Nat.cast_add, Nat.cast_one, min_eq_right (by linarith)]
    ring
  · rw [h, Nat.cast_add, Nat.cast_one, min_eq_left (by linarith)]
    ring

def cheaper := min (joint p (start k)) (joint p (inv (goal k)))

theorem endpoint_bound (hk : 1 ≤ k) (hl : Local p) (ht : Triangle p) (z : State k) :
    cheaper p + 4 ≤ span (start k) z + joint p z + span (inv z) (goal k) := by
  have a := (min_le_left (joint p (start k)) (joint p (inv (goal k)))).trans
    (variation p hk hl ht (start k) z)
  have b := (min_le_right (joint p (start k)) (joint p (inv (goal k)))).trans
    (variation p hk hl ht (inv (goal k)) z)
  rw [show span (inv (goal k)) z = span (inv z) (goal k) by
    rw [transfer, span, span, hammingDist_comm]] at b
  have h := near z
  unfold cheaper
  rcases le_total (span (start k) z) (span (inv z) (goal k)) with le | le
  · rw [min_eq_left le] at h
    linarith
  · rw [min_eq_right le] at h
    linarith


def other (k : ℕ) : List (Mask k) := [{none}, Finset.univ]

theorem other_ok (hk : 2 ≤ k) :
    ok (other k) ∧ run (start k) (other k) = goal k := by
  constructor
  · have full : (Finset.univ : Mask k).card = 2*k+1 := by simp [Index]
    simp [other, ok, full]
    omega
  · funext i
    cases i <;> simp [other, run, start, Calibration.flip, goal]

theorem prices (hk : 2 ≤ k) (hl : Local p) :
    total p (start k) (A k) = 8 * k ∧
    total p (start k) (B k) = joint p (start k) + 4 ∧
    total p (start k) (other k) = joint p (inv (goal k)) + 4 := by
  have price (x : State k) (s : Mask k) (h : s.card ≤ k) :
      p.action x (Calibration.flip x s) = 4 * (s.card : ℝ) := by
    rw [hl _ _ (by rw [delta]; exact h), span, delta]
  have size (b : Bool) : (half k b).card = k := by
    unfold half
    rw [Finset.card_image_of_injective]
    · simp
    · intro i j e
      simpa using e
  have last (x : State k) : p.action x (Calibration.flip x {none}) = 4 := by
    rw [price _ _ (by rw [Finset.card_singleton]; omega)]
    norm_num
  have bit : Calibration.flip (start k) {none} = inv (goal k) := by
    funext i
    cases i <;> simp [start, Calibration.flip, inv, goal]
  have empty (x : State k) : total p x [] = 0 := rfl
  unfold A B other
  refine ⟨?_, ?_, ?_⟩
  · rw [total_cons, total_cons, empty, price _ _ (size false).le, price _ _ (size true).le,
        size, size]
    ring
  · rw [total_cons, total_cons, empty, last, add_zero]
    rfl
  · rw [total_cons, total_cons, empty, last, bit, add_zero, add_comm]
    rfl

theorem goal_span (k : ℕ) : span (start k) (goal k) = 8 * (k : ℝ) := by
    have tg : goal k = Calibration.flip (start k) ({none}ᶜ : Mask k) := by
      funext i
      cases i <;> simp [start, goal, Calibration.flip]
    rw [span, tg, delta, Finset.card_compl]
    simp [Index]
    ring

theorem categories (hk : 2 ≤ k) (hl : Local p) (ht : Triangle p)
    {w : List (Mask k)} (hw : ok w) (hg : run (start k) w = goal k) :
    (8 * (k : ℝ) ≤ total p (start k) w ∧
      (Full w → 8 * (k : ℝ) < total p (start k) w)) ∨
    (Full w ∧ cheaper p + 4 ≤ total p (start k) w) := by
  have hd := goal_span k
  have h := dichotomy p hl (start k) w hw
  rw [hg, hd] at h
  rcases h with h | ⟨hf, z, hz⟩
  · exact Or.inl h
  · exact Or.inr ⟨hf, (endpoint_bound p (by omega) hl ht z).trans hz⟩

/-- The two quotes are taken at opposite orders of the joint operation
    and the single-bit restoration. They need not be equal. -/
def bestValue := min (8 * (k : ℝ)) (cheaper p + 4)

theorem exact_value (hk : 2 ≤ k) (hl : Local p) (ht : Triangle p)
    {cut : List (Mask k) → Prop} (ha : cut (A k)) (hb : cut (B k)) (hr : cut (other k)) :
    IsLeast {r | ∃ w, Feasible cut w ∧ total p (start k) w = r} (bestValue p) := by
  obtain ⟨fa, fb, fr⟩ := prices p hk hl
  obtain ⟨oa, ob, ga, gb, _⟩ := paths hk
  constructor
  · rcases le_total (8 * (k : ℝ)) (cheaper p + 4) with le | le
    · exact ⟨A k, ⟨oa, ga, ha⟩, fa.trans (min_eq_left le).symm⟩
    · unfold bestValue
      rw [min_eq_right le]
      unfold cheaper
      rcases le_total (joint p (start k)) (joint p (inv (goal k))) with h | h
      · rw [min_eq_left h]
        exact ⟨B k, ⟨ob, gb, hb⟩, fb⟩
      · rw [min_eq_right h]
        exact ⟨other k, ⟨(other_ok hk).1, (other_ok hk).2, hr⟩, fr⟩
  · rintro _ ⟨w, ⟨hw, hg, _⟩, rfl⟩
    rcases categories p hk hl ht hw hg with h | h
    · exact (min_le_left _ _).trans h.1
    · exact (min_le_right _ _).trans h.2

theorem strict_decision (hk : 2 ≤ k) (hl : Local p) (ht : Triangle p)
    {w : List (Mask k)} (hw : ok w) (hg : run (start k) w = goal k)
    (best : total p (start k) w = bestValue p) :
    (cheaper p + 4 < 8 * (k : ℝ) → Full w) ∧
    (8 * (k : ℝ) < cheaper p + 4 → ¬ Full w) := by
  have a := min_le_left (8 * (k : ℝ)) (cheaper p + 4)
  have b := min_le_right (8 * (k : ℝ)) (cheaper p + 4)
  unfold bestValue at best
  rcases categories p hk hl ht hw hg with ⟨h, strict⟩ | ⟨full, h⟩
  · exact ⟨fun lt => by linarith, fun _ hf => by linarith [strict hf]⟩
  · exact ⟨fun _ => full, fun lt => by linarith⟩

theorem interfaces (x : State k) (w : List (Mask k)) :
    ((dynamics p).executable x w ↔ ok w) ∧ (dynamics p).run x w = run x w := by
  induction w generalizing x with
  | nil => simp [ProspectiveDynamics.executable, ProspectiveDynamics.run, run, ok]
  | cons s w ih =>
    have h := ih (Calibration.flip x s)
    refine ⟨?_, h.2⟩
    change ((1 ≤ s.card ∧ (s.card ≤ k ∨ s.card = 2*k+1)) ∧
      (dynamics p).executable (Calibration.flip x s) w) ↔ _
    rw [h.1]
    simp [ok]

def via_joint (z : State k) :=
  span (start k) z + joint p z + span (inv z) (goal k)

theorem realizable (hk : 2 ≤ k) (hl : Local p) (z : State k) :
    ∃ w, ok w ∧ run (start k) w = goal k ∧ Full w ∧ total p (start k) w = via_joint p z := by
  obtain ⟨u, hu, ru, cu⟩ := direct p (by omega) hl (start k) z
  obtain ⟨v, hv, rv, cv⟩ := direct p (by omega) hl (inv z) (goal k)
  have first : (dynamics p).run (start k) u = z := (interfaces p _ _).2.trans ru
  have full : (Finset.univ : Mask k).card = 2*k+1 := by simp [Index]
  refine ⟨u ++ Finset.univ::v, ?_, ?_, ⟨Finset.univ, by simp, full⟩, ?_⟩
  · intro t ht
    rcases List.mem_append.mp ht with mem | mem
    · exact hu t mem
    · rcases List.mem_cons.mp mem with rfl | h
      · simp [full]
      · exact hv t h
  · apply (interfaces p _ _).2.symm.trans
    apply ((dynamics p).run_append (start k) u (Finset.univ::v)).trans
    rw [first]
    exact (interfaces p z (Finset.univ::v)).2.trans rv
  · apply ((dynamics p).totalPrice_append (start k) u (Finset.univ::v)).trans
    rw [first]
    change total p (start k) u + total p z (Finset.univ::v) = _
    rw [cu, total_cons, ← add_assoc]
    change span (start k) z + joint p z + total p (inv z) v = _
    rw [cv]
    rfl

/-- Exact test for *any* proposed lower bound and arbitrary durations.
    The directed triangle law is dispensable. The test ranges over states,
    not histories. For the two quotes use r = bestValue p. -/
theorem exact_gate (hk : 2 ≤ k) (hl : Local p) (r : ℝ) :
    (∀ w, ok w → run (start k) w = goal k → r ≤ total p (start k) w) ↔
      r ≤ 8 * (k : ℝ) ∧ ∀ z, r ≤ via_joint p z := by
  constructor
  · intro h
    obtain ⟨ha, _, ga, _⟩ := paths hk
    refine ⟨(h (A k) ha ga).trans_eq (prices p hk hl).1, fun z => ?_⟩
    obtain ⟨w, hw, gw, _, cw⟩ := realizable p hk hl z
    exact (h w hw gw).trans_eq cw
  · rintro ⟨a, b⟩ w hw gw
    have d := dichotomy p hl (start k) w hw
    rw [gw, goal_span] at d
    rcases d with h | ⟨_, z, h⟩
    · exact a.trans h.1
    · exact (b z).trans h

/-- Equality matters. A tie preserves the direct minimum but gives no
    exclusion of joint histories. -/
theorem exclude_full (hk : 2 ≤ k) (hl : Local p) :
    (∀ w, ok w → run (start k) w = goal k → Full w → 8 * (k : ℝ) < total p (start k) w) ↔
      ∀ z, 8 * (k : ℝ) < via_joint p z := by
  constructor
  · intro h z
    obtain ⟨w, hw, gw, fw, cw⟩ := realizable p hk hl z
    exact (h w hw gw fw).trans_eq cw
  · intro h w hw gw fw
    have d := dichotomy p hl (start k) w hw
    rw [gw, goal_span] at d
    rcases d with a | ⟨_, z, b⟩
    · exact a.2 fw
    · exact (h z).trans_le b


/-- A genuinely two-tick witness is optimal against all finite durations
    in the original, unmodified ProspectiveExecution type. -/
theorem actual (hk : 2 ≤ k) (hl : Local p) (ht : Triangle p) :
    ∃ e : ProspectiveExecution (dynamics p), e.initial = start k ∧
      e.goal = (fun y => y = goal k) ∧ e.chosen.length = 2 ∧
      total p (start k) e.chosen = bestValue p := by
  obtain ⟨w, ⟨hw, hg, time⟩, value⟩ :=
    (exact_value p hk hl ht (cut := fun v => v.length = 2) rfl rfl rfl).1
  have lower := (exact_value p hk hl ht (cut := fun _ => True) trivial trivial trivial).2
  have opt (v : List (Mask k)) (hv : (dynamics p).executable (start k) v)
      (gv : (dynamics p).run (start k) v = goal k) :
      total p (start k) w ≤ total p (start k) v := by
    rw [value]
    obtain ⟨ex, same⟩ := interfaces p (start k) v
    exact lower ⟨v, ⟨ex.mp hv, same.symm.trans gv, trivial⟩, rfl⟩
  exact ⟨⟨start k, fun x => x = goal k, w, (interfaces p _ _).1.mpr hw,
    (interfaces p _ _).2.trans hg, opt⟩, rfl, rfl, time, value⟩

theorem original_local (b : Bool) : Local (meter k b) := by
  intro x y h
  have eq : (meter k b).action x y = (meter k false).action x y := by
    cases b
    · rfl
    · exact (calibrated x y h).symm
  rw [eq]
  change ((4 * hammingDist x y : ℕ) : ℝ) = 4 * (hammingDist x y : ℝ)
  norm_cast

theorem original_triangle (b : Bool) : Triangle (meter k b) := by
  intro x y z
  have hd := hammingDist_triangle x y z
  change (charge k b (hammingDist x z) : ℝ) ≤
    (charge k b (hammingDist x y) : ℝ) + (charge k b (hammingDist y z) : ℝ)
  cases b
  · exact_mod_cast (show charge k false (hammingDist x z) ≤
        charge k false (hammingDist x y) + charge k false (hammingDist y z) by
      simp only [charge, Bool.false_eq_true, if_false]
      omega)
  · exact_mod_cast (metricLaws k _ _ _).2.2.1 hd

#print axioms exact_gate
#print axioms exclude_full
#print axioms actual
#print axioms original_local
#print axioms original_triangle
#print axioms dichotomy
#print axioms variation
#print axioms exact_value
#print axioms strict_decision
end D0Audit.JointPrice.Stateful
