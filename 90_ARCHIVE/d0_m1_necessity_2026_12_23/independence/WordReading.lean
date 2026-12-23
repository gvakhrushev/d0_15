import MixedCard

/-! Only two commands on a growing record of old labels. The receiver
may use all public ranks. Any successful equality certificate suffices. -/
namespace D0.Independent
open scoped Classical BigOperators
noncomputable section

namespace Two
variable (A : Two)

def proof (d : ℝ) :=
  ∃ (x : A.W) (f : A.both.R → A.W → ℝ), A.both.certifies x f ∧
    ∃ s : A.both.R → A.both.S, d ≤ A.both.rate x f s

theorem verify (h : Nonempty A.W) (d : ℝ) : A.proof d ↔ d ≤ A.a.chance := by
  constructor
  · rintro ⟨x,f,w,s,q⟩
    exact q.trans ((A.both.upper w s).trans_eq A.full)
  intro q
  obtain ⟨x⟩ := h
  refine ⟨x,A.both.check x,A.both.honest x,fun _ => A.both.initial,?_⟩
  rw [A.both.attain,A.full]
  exact q

end Two

namespace Signal
variable {J : ℕ → Type} [∀ n, Fintype (J n)] {y : ∀ n, J n → ℝ}
  {z : ∀ n, Volume (J n) (y n)} (e : ∀ n, Layout (z n)) (g : Meter)
  (Y : ℕ → Type) [∀ n, Nonempty (Y n)] (p : ∀ i, (z i).Plan)

def table (k N : ℕ) : ℕ → Two
  | 0 => g.reference N
  | n+1 => (table k N n).combine ((e (n+k)).simultaneous (p (n+k)) (Y (n+k)))

theorem filled (k N n : ℕ) : Nonempty (table e g Y p k N n).W := by
  induction n with
  | zero => exact ⟨false⟩
  | succ n ih =>
    obtain ⟨x⟩ := ih
    obtain ⟨w⟩ := (inferInstance : Nonempty (Y (n+k)))
    exact ⟨(x,fun _ => false,w)⟩

omit [∀ n, Nonempty (Y n)] in
theorem full_rate (k N n : ℕ) :
    (table e g Y p k N n).a.chance =
    (∏ j ∈ Finset.range n, (e (j+k)).available (p (j+k))) * |g.mark N| := by
  induction n with
  | zero => simp [table,Meter.share]
  | succ n ih =>
    rw [table,Two.multiply,ih,Finset.prod_range_succ]
    change _ * ((e (n+k)).test (p (n+k)) _).chance = _
    rw [Layout.odds]
    ring

def certificate :=
  ∃ (p : ∀ i, (z i).Plan) (k : ℕ) (d : ℝ), 0 < d ∧
    ∀ n, (table e g Y p k (n+k) n).proof d

theorem recovery : certificate e g Y ↔ retained e g := by
  have law (k n : ℕ) (d : ℝ) (u : ∀ i, (z i).Plan) :
      (table e g Y u k (n+k) n).proof d ↔
      d ≤ |(∏ j ∈ Finset.range n, (e (j+k)).available (u (j+k))) * g.mark (n+k)| := by
    rw [Two.verify _ (filled _ _ _ _ _ _ _),full_rate,abs_mul,
      abs_of_nonneg (Finset.prod_nonneg (fun i _ => ((e (i+k)).limits (u (i+k))).1))]
  refine Iff.trans ?_ (borrow e g (fun _ => 1) (fun _ => Nat.one_pos))
  unfold occupied certificate
  refine exists_congr fun u => ?_
  rw [Guess.reading (fun _ => Nat.one_pos : ∀ _ : ℕ, 0 < 1)
    (fun i => ⟨((e i).limits _).1,((e i).limits _).2.1⟩)]
  simp only [law,Meter.response]

theorem calibrated (scale : g.scale) :
    certificate e g.mixed Y ↔ Summable (fun n => (z n).load) ∧ g.finite :=
  (recovery e g.mixed Y).trans (equivalent e g.mixed (g.mixed_scale scale))

end Signal
end
end D0.Independent
