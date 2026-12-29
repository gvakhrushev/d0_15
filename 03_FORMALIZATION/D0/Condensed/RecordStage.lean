import D0.Condensed.RecordPrograms

/-!
# Earliest sufficient archive coordinate

At the transition for letter n, the lower lift 0 and the upper lift M
project to 0. The first n answers can all be A in both preparations.
The next program therefore distinguishes these lifts at budget n+1.
-/

namespace D0.Condensed.Records

open D0.Foundation Function

noncomputable section

private theorem modes_pos (j : ℕ) : 0 < (archiveTower j).modes := by
  change 0 < (j + 2)^4
  positivity

private theorem zero_below {x : D0Continuum} {j k : ℕ} (le : j ≤ k)
    (hz : (archiveStageProj k x).val = 0) : (archiveStageProj j x).val = 0 := by
  induction le with
  | refl => exact hz
  | @step k _ ih =>
    apply ih
    rw [← archiveStageProj_compat]
    change (archiveStageProj (k + 1) x).val % (archiveTower k).modes = 0
    rw [hz, Nat.zero_mod]

private theorem before_lift {n : ℕ} {x : D0Continuum}
    (hz : (archiveStageProj (threshold n) x).val = 0) :
    ∀ j < n, beta x j = true := by
  intro j hj
  have le : threshold j + 1 ≤ threshold n :=
    (stage_succ j).symm.le.trans ((stage_strict.monotone hj).trans (before_threshold n).le)
  change decide ((archiveStageProj (threshold j + 1) x).val < (archiveTower (threshold j)).modes)
    = true
  rw [decide_eq_true_eq, zero_below le hz]
  exact modes_pos _

private theorem last_answer (n : ℕ) (s : History) (hs : ∀ j < n, s j = true) :
    source.profile (n+1,s) (List.replicate n ()) () = some (s n) := by
  induction n generalizing s with
  | zero => rfl
  | succ n ih =>
    rw [source_play, cut_succ, hs 0 (by omega)]
    have h := ih (drop s) (fun j hj => hs (j+1) (by omega))
    rw [source_play] at h
    simpa only [play, List.length_replicate, cost, if_true, Nat.add_sub_cancel,
      List.getElem?_cons_succ, drop] using h

/-- Equality at the last insufficient stage, with an explicit distinguishing
program. The two archive points are provided by coordinate surjectivity. -/
theorem last_lift (n : ℕ) :
    ∃ x y, archiveStageProj (threshold n) x = archiveStageProj (threshold n) y ∧
      source.profile (n+1,beta x) (List.replicate n ()) () = some true ∧
      source.profile (n+1,beta y) (List.replicate n ()) () = some false := by
  let t := threshold n
  have onto : Surjective (archiveStageProj (t+1)) := archive_coordinate_surjective _
  obtain ⟨x,hx⟩ := onto ⟨0, modes_pos _⟩
  obtain ⟨y,hy⟩ := onto ⟨(archiveTower t).modes, spectral_modes_strictly_increase t⟩
  have hx0 : (archiveStageProj t x).val = 0 := by
    rw [← archiveStageProj_compat, hx]
    exact Nat.zero_mod _
  have hy0 : (archiveStageProj t y).val = 0 := by
    rw [← archiveStageProj_compat, hy]
    exact Nat.mod_self _
  refine ⟨x,y,Fin.ext (hx0.trans hy0.symm), ?_, ?_⟩
  · rw [last_answer n _ (before_lift hx0)]
    change some (decide ((archiveStageProj (t+1) x).val < (archiveTower t).modes)) = some true
    rw [hx]
    exact congrArg some (decide_eq_true (modes_pos t))
  · rw [last_answer n _ (before_lift hy0)]
    change some (decide ((archiveStageProj (t+1) y).val < (archiveTower t).modes)) = some false
    rw [hy]
    simp

theorem first_stage_iff {U : D0Continuum → D0Continuum}
    (law : ∀ x, beta (U x) = drop (beta x)) (n j : ℕ) :
    ReadsAt j (fun x (w : Commands) => (archiveSource U).profile (n+1,x) w ()) ↔
      stage (n+1) ≤ j := by
  refine ⟨fun read => ?_, (archive_stage_programs U law (n+1)).mono⟩
  by_contra! early
  rw [stage_succ] at early
  obtain ⟨g,hg⟩ := read.mono (Nat.le_of_lt_succ early)
  obtain ⟨x,y,he,hx,hy⟩ := last_lift n
  have eq := congrFun ((hg x).symm.trans ((congrArg g he).trans (hg y))) (List.replicate n ())
  change (archiveSource U).profile (n+1,x) _ () = (archiveSource U).profile (n+1,y) _ () at eq
  rw [archive_source_profile U law, archive_source_profile U law] at eq
  exact Bool.false_ne_true (Option.some.inj (hy.symm.trans (eq.symm.trans hx)))

end
end D0.Condensed.Records
