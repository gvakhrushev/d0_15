import ReaderExample

/-!
The flat parser needs just the original two letters. Its old input
can stop at a packet boundary and can carry any unused text thereafter.
-/
noncomputable section
namespace D0.Origin.Blind
open D0.JointTest D0.Bias

inductive Written : List Bool → Prop where
  | nil : Written []
  | short {w} : Written w → Written (false :: w)
  | long {w} : Written w → Written (true :: false :: w)

theorem join {u v : List Bool} (l : Written u) (r : Written v) : Written (u ++ v) := by
  induction l with
  | nil => exact r
  | short _ ih => exact Written.short ih
  | long _ ih => exact Written.long ih

variable {A : Type} {w v : List Bool} {g : A → Prop} {t : Ticket A}

theorem parts (yes : parse t w = some (g,v)) :
    ∃ h, Written h ∧ w = h ++ v ∧ ∀ tail, parse t (h ++ tail) = some (g,tail) := by
  induction t generalizing w with
  | stop p =>
    simp only [parse,Option.some.injEq,Prod.mk.injEq] at yes
    exact ⟨[],Written.nil,yes.2,fun _ => by simp [parse,yes.1]⟩
  | fork l r ih ij =>
    match w with
    | [] => cases yes
    | false::q =>
      obtain ⟨u,ok,eq,any⟩ := ih (w:=q) yes
      exact ⟨false::u,Written.short ok,by rw [eq]; rfl,fun tail => any tail⟩
    | [true] => cases yes
    | true::true::_ => cases yes
    | true::false::q =>
      obtain ⟨u,ok,eq,any⟩ := ij (w:=q) yes
      exact ⟨true::false::u,Written.long ok,by rw [eq]; rfl,fun tail => any tail⟩

theorem extract (yes : tagged t w = some (g,v)) :
    ∃ h, Written h ∧ w = h ++ v ∧ ∀ tail, tagged t (h ++ tail) = some (g,tail) := by
  match w with
  | [] => cases yes
  | false::_ => cases yes
  | [true] => cases yes
  | true::true::_ => cases yes
  | true::false::q =>
    obtain ⟨u,ok,eq,any⟩ := parts (t:=t) (w:=q) yes
    exact ⟨true::false::u,Written.long ok,by rw [eq]; rfl,fun tail => any tail⟩

theorem funded (yes : ∀ tail, tagged t (w ++ tail) = some (g,tail)) : Written w := by
  obtain ⟨v,ok,eq,_⟩ := extract (yes [])
  simp only [List.append_nil] at eq
  exact eq.symm ▸ ok

theorem list (words : ℕ → List Bool) (n : ℕ) (ok : ∀ i < n, Written (words i)) :
    Written (tape words n) := by
  induction n with
  | zero => exact Written.nil
  | succ n ih =>
    rw [tape_step]
    exact join (ih (fun i hi => ok i (by omega))) (ok _ (by omega))

#print axioms D0.Origin.Blind.join
#print axioms D0.Origin.Blind.parts
#print axioms D0.Origin.Blind.extract
#print axioms D0.Origin.Blind.funded
#print axioms D0.Origin.Blind.list
end D0.Origin.Blind
