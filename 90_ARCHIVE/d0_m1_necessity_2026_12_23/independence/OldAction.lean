import ExtraName
import AtTheCut

/-! A single available observable which does not act on the prefix
alone. No codebook, decoding rule or unsignalled label is needed. -/
namespace D0.Independent
open Matrix D0.GRFinish Filter Topology
noncomputable section
open LocalCode

variable {F : Family} {d : Record F} {t : F.Tape} {c : Track d t}
  {u : Track.Releases c} {n : ℕ} (p : FirstPort u n)

/-- A and S are the extended and old operators. B and C are mathematical
maps on the missing component, commuting with the local continuation.
The two compressed entries must use the same rows as the signed test. -/
structure FirstPort.Compare [DecidableEq p.I] where
  Y : Type
  [finite : Fintype Y]
  L : Matrix Y (p.I × Bool) ℂ
  A : Matrix Y Y ℂ
  S : Act p.I
  B : Matrix Y Y ℂ
  C : Matrix Y Y ℂ
  iso : Lᴴ * L = 1
  old : Lᴴ * A = S * Lᴴ
  energy : Matrix.trace ((A * L)ᴴ * (A * L)) = Matrix.trace (Sᴴ * S)
  top : A * B = B * A
  back : A * C = C * A
  cross : Lᴴ * B * L = side (weight p.r) true false
  reverse : Lᴴ * C * L = side (weight p.r) false true
  signal : ¬ prefixOnly S

attribute [instance] FirstPort.Compare.finite

theorem FirstPort.somewhere [DecidableEq p.I] (a : p.Compare) :
    ∃ i, weight p.r i = 0 := by
  have h := remote a.iso a.old a.energy a.top
  have k := remote a.iso a.old a.energy a.back
  rw [a.cross] at h
  rw [a.reverse] at k
  by_contra! bad
  exact a.signal (blind _ _ h k fun i => lt_of_le_of_ne (nonneg _ i) (bad i).symm)

theorem FirstPort.observable [DecidableEq p.I] (a : p.Compare) :
    ∃ i, (u.address n i).answered := by
  obtain ⟨i,h⟩ := p.somewhere a
  exact ⟨p.index i,p.good u i h⟩

theorem Track.Releases.by_test (q : ∃ᶠ m in atTop,
    ∃ (z : FirstPort u m) (_inst : DecidableEq z.I), Nonempty z.Compare) :
    u.returns := by
  refine q.mono ?_
  rintro m ⟨z,_,⟨a⟩⟩
  exact z.observable a

end
end D0.Independent
