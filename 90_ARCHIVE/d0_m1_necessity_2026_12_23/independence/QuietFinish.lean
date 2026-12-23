import AnyRecord

/-! Use the actual current letter at a single chosen prefix in the
existing full-family proof. The earlier Mark is now a mathematical
consequence. No conclusive outcome on a retained old hit is assumed. -/
namespace D0.Independent
open Filter Topology D0.GRFinish Paths
noncomputable section

variable {F : Family} {d : Record F} {t : F.Tape} {c : Track d t} {n : ℕ}

namespace Track.Address
variable (a : Address c n)

structure Receipt where
  Y : Type
  E : Type
  [normed : NormedAddCommGroup E]
  [space : NormedSpace ℝ E]
  first : First a.words.X Y
  same : ∀ x, (first.visible a.words.old x).1 = a.words.current a.order x
  release : Release Bool a.words.X
  live : ∀ i x, 0 < release.entry i x
  m : Bool → ℝ
  positive : ∀ i, 0 < m i
  state : Bool → a.words.X → E
  outcome : first.preserved release m state

attribute [instance] Receipt.normed Receipt.space

theorem both (v : Receipt a) : v.release.change = 0 ∧ a.answered := by
  obtain ⟨p,k⟩ := v.first.forward _ _ v.positive v.live v.outcome
  exact ⟨p,(Mark.iff_constant _ _).mpr ⟨a.words.old, fun x =>
    (v.same x).symm.trans (k _ _)⟩⟩

theorem correct (v : Receipt a) : ∀ j, (a.order j).good :=
  (a.words.on_record _).mp (a.both v).2

end Track.Address

def Track.Releases.registered (u : Track.Releases c) :=
  ∃ᶠ j in atTop, ∃ i, Nonempty (Track.Address.Receipt (u.address j i))

theorem Track.Releases.certifies (u : Track.Releases c) (h : u.registered) : u.returns := by
  refine h.mono fun i e => ?_
  obtain ⟨j,⟨v⟩⟩ := e
  exact ⟨j,((u.address i j).both v).2⟩

theorem recorded_finish (d : Record F)
    (history : ∀ t, F.issued t → ∃ c : Track d t, ∃ u : Track.Releases c, u.registered)
    (curved : ∃ x, F.curved x ∧ F.solves x)
    (wrong : ∃ t x, F.tends t x ∧ ¬ F.solves x)
    (reduce : ∀ t x, F.tends t x →
      Tendsto (fun n => ‖(F.stage t n).source‖) atTop (𝓝 0) → F.solves x)
    (recover : ∀ x, F.solves x →
      ∃ t, F.liftCandidate t ∧ F.tends t x ∧ F.tests t Reading.bound)
    (allow : ∀ t, F.liftCandidate t → F.tests t Reading.possible → F.issued t) :
    F.Conclusion := by
  refine one_return d ?_ curved wrong reduce recover allow
  intro t h
  obtain ⟨c,u,k⟩ := history t h
  exact ⟨c,u,u.certifies k⟩

end
end D0.Independent
