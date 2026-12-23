import Behind
import OneReturn

/-! Matching classical code and exact binding to the actual word,
including the archived consumer of all independent source rows. -/
namespace D0.Independent
open Filter Topology D0.GRFinish
noncomputable section

namespace LocalCode
variable {I T : Type} [Fintype I] [Fintype T] (r : I → T → Row)

abbrev Alphabet := I ⊕ {i // weight r i = 0}

theorem size : Fintype.card (Alphabet r) =
    Fintype.card I + Fintype.card {i // weight r i = 0} := Fintype.card_sum

def send : Alphabet r → I × Bool
  | .inl i => (i,false)
  | .inr i => (i.val,true)

def read (i : I) (t : T) : Alphabet r :=
  if h : weight r i = 0 then
    if (r i t).b then .inr ⟨i,h⟩ else .inl i
  else .inl i

omit [Fintype I] in
theorem decodes (j : Alphabet r) (t : T) (c : Bool)
    (hit : (r (send r j).1 t).origin c = (send r j).2) :
    read r (send r j).1 t = j := by
  cases j with
  | inl i =>
    simp only [send] at *
    unfold read
    split
    · next h =>
      have w := ((fixed r i).mp h t c).symm.trans hit
      simp [w]
    · rfl
  | inr i =>
    simp only [send] at *
    have w := ((fixed r i).mp i.property t c).symm.trans hit
    simp [read,i.property,w]

/-- A bound on the number of simultaneously readable names, on any
fine issue. The code is allowed to change with the issue. -/
structure Gain where
  J : Type
  [finite : Fintype J]
  u : J → I → ℂ
  y : J → I → ℂ
  frame : Binary
  detect : Separate r frame u y
  more : Fintype.card I < Fintype.card J

attribute [instance] Gain.finite

theorem additional (h : Gain r) : ∃ i, ∀ t c, (r i t).origin c = (r i t).b := by
  obtain ⟨i,w⟩ := (compression _ _ h.detect).extra h.more
  exact ⟨i,(fixed r i).mp w⟩

end LocalCode

open LocalCode
variable {F : Family} {d : Record F} {t : F.Tape} {c : Track d t} (u : Track.Releases c)

/-- Pick one old address in each prefix. It is sufficient to have its
map into the same output on all occupied inputs, including refusals. -/
structure FirstPort (n : ℕ) where
  I : Type
  T : Type
  [prefixes : Fintype I]
  [rows : Fintype T]
  r : I → T → Row
  index : I → u.A n
  trace : ∀ i (x : (u.address n (index i)).words.X), ∃ y b,
    let z := u.address n (index i)
    (r i y).origin b = z.words.old ∧ (r i y).b = z.words.current z.order x

attribute [instance] FirstPort.prefixes FirstPort.rows

theorem FirstPort.good {n : ℕ} (p : FirstPort u n) (i : p.I) (h : weight p.r i = 0) :
    (u.address n (p.index i)).answered := by
  refine (Mark.iff_constant _ _).mpr ⟨(u.address n (p.index i)).words.old,?_⟩
  intro x
  obtain ⟨y,b,w,k⟩ := p.trace i x
  exact k.symm.trans ((((fixed p.r i).mp h) y b).symm.trans w)

theorem FirstPort.one {n : ℕ} (p : FirstPort u n) (g : Gain p.r) :
    ∃ i, (u.address n i).answered := by
  obtain ⟨i,h⟩ := additional _ g
  exact ⟨p.index i,p.good u i ((fixed _ _).mpr h)⟩

def Track.Releases.extra : Prop :=
  ∃ᶠ n in atTop, ∃ p : FirstPort u n, Nonempty (Gain p.r)

theorem Track.Releases.holds (h : u.extra) : u.returns := by
  refine h.mono ?_
  rintro n ⟨p,⟨g⟩⟩
  exact p.one u g

theorem Track.Releases.limit (z : c.Z) (nz : c.value z ≠ 0) :
    ∀ᶠ n in atTop, ∀ p : FirstPort u n, IsEmpty (Gain p.r) := by
  refine (u.eventual_failure z nz).mono ?_
  intro n bad p
  exact ⟨fun g => by
    obtain ⟨i,a⟩ := p.one u g
    exact bad i a⟩

theorem extra_finish (d : Record F)
    (history : ∀ t, F.issued t → ∃ c : Track d t, ∃ u : Track.Releases c, u.extra)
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
  exact ⟨c,u,u.holds k⟩

end
end D0.Independent
