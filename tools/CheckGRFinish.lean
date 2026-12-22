import GRFinish

/- A declaration count, an import or a name in a comment cannot satisfy this check.
Follow constants in the elaborated proof. A reference does not prove necessity. -/
open Lean D0.GRFinish

-- Check the end statement independently of changes to the Conclusion alias.
example (F : Family) : F.Limits → F.Admission → F.Work →
    (∀ t n, 0 < (F.stage t n).gain) ∧
    (∀ t, F.issued t → F.stationary t) ∧
    (∃ t x, F.tends t x ∧ ¬ F.solves x ∧ ¬ F.stationary t) ∧
    (∃ t x, F.issued t ∧ F.tends t x ∧ F.curved x ∧ F.solves x) ∧
    ∀ x, F.solves x ↔ ∃ t, F.issued t ∧ F.tends t x ∧ F.stationary t :=
  Family.sameFamily F

-- Fix the actual input types as well as the names. Extra assumptions inside a
-- field must not silently make the same conclusion cheaper to prove.
example (F : Family) :
    (∃ x, F.curved x ∧ F.solves x) →
    (∃ t x, F.tends t x ∧ ¬ F.solves x) →
    (∀ t, F.tests t Reading.bound → F.small t (fun n => (F.stage t n).pull)) →
    (∀ t x, F.tends t x →
       Filter.Tendsto (fun n => ‖(F.stage t n).source‖) Filter.atTop (nhds 0) → F.solves x) →
    (∀ x, F.solves x →
       ∃ t, F.liftCandidate t ∧ F.tends t x ∧ F.tests t Reading.bound) → F.Limits :=
  @Family.Limits.mk F

example (F : Family) :
    (∀ t, F.issued t → F.tests t Reading.possible) →
    (∀ t, F.liftCandidate t → F.tests t Reading.possible → F.issued t) → F.Admission :=
  @Family.Admission.mk F

example (F : Family) :
    (∀ t n, 0 < (F.stage t n).gain) →
    (∀ t n, Function.RightInverse (F.stage t n).lift (F.stage t n).project) →
    (∀ t, F.small t (fun n => (F.stage t n).normalized - (F.stage t n).pull)) → F.Work :=
  @Family.Work.mk F

example (F : Family) : F.Limits → F.Admission →
    (∀ t n, 0 < (F.stage t n).gain) →
    (∀ t n, Function.RightInverse (F.stage t n).lift (F.stage t n).project) →
    ∀ error : F.Tape → ℕ → ℝ,
      (∀ t n, PaidInterval (F.stage t n) (error t n)) →
      (∀ t, Filter.Tendsto (fun n => (1 + ‖(F.stage t n).lift‖) * error t n)
         Filter.atTop (nhds 0)) → F.Conclusion :=
  Family.fromPaidCalls F

private partial def dependencies (env : Environment) (modules : Array ModuleIdx)
    (todo : List Name) (seen : NameSet := {}) : NameSet := Id.run do
  let n :: rest := todo | return seen
  if seen.contains n then return dependencies env modules rest seen
  let some c := env.find? n | return dependencies env modules rest seen
  let used := c.getUsedConstantsAsSet.toList.filter fun m =>
    (env.getModuleIdxFor? m).any modules.contains
  return dependencies env modules (used ++ rest) (seen.insert n)

run_cmd do
  let env ← getEnv
  let some src := env.getModuleIdx? `D0GRExecution | throwError "missing §7"
  let some dst := env.getModuleIdx? `GRFinish | throwError "missing consumer"
  -- An extra premise may also be hidden inside an input structure.
  for (n, fields) in #[(``Family.Limits, #[`inhabited, `offShell, `count, `forward, `backward]),
                         (``Family.Admission, #[`required, `allowed]),
                         (``Family.Work, #[`positive, `right, `residual])] do
    unless getStructureFields env n == fields do
      throwError "changed §7 inputs in {n}"
  let root := ``Family.sameFamily
  -- Allow a stronger application of the same theorem on a concrete family.
  -- Its type must remove at least one physical premise without adding another.
  let application := `D0.GRFinish.realization
  let mut entry := root
  if let some c := env.find? application then
    let family := mkConst `D0.GRFinish.selected
    let mut ty := c.type
    let mut remaining := #[]
    for field in #[``Family.Limits, ``Family.Admission, ``Family.Work] do
      if let .forallE _ premise next _ := ty then
        if premise == mkApp (mkConst field) family then
          remaining := remaining.push field
          ty := next
    unless ty == mkApp (mkConst ``Family.Conclusion) family &&
        !(remaining.contains ``Family.Admission && remaining.contains ``Family.Work) do
      throwError "realization must specialize sameFamily with fewer physical premises"
    entry := application
    IO.println s!"GR_REMAINS {remaining}"
  let paid := ``Family.fromPaidCalls
  for proof in #[entry, paid] do
    for ax in (← collectAxioms proof) do
      unless #[``propext, ``Classical.choice, ``Quot.sound].contains ax do
        throwError "{proof} depends on {ax}"
  let mainUsed := dependencies env #[src, dst] [entry]
  unless mainUsed.contains root && mainUsed.contains ``D0GRExecution.first_reading_iff do
    throwError "the consumer lost the actual first-reading criterion"
  let paidUsed := dependencies env #[src, dst] [paid]
  for n in #[root, ``D0GRExecution.two_paid_calls, ``D0GRExecution.paid_interval,
             ``D0GRExecution.hidden_child] do
    unless paidUsed.contains n do throwError "the paid application lost {n}"
  let used := dependencies env #[src, dst] [paid] mainUsed
  for i in #[src, dst] do
    for c in env.header.moduleData[i]!.constants do
      if let .axiomInfo _ := c then throwError "new axiom {c.name}"
      let .thmInfo t := c | continue
      let name := privateToUserName t.name
      -- Generated congruence and constructor facts have no source range.
      let some loc ← findDeclarationRanges? t.name | continue
      if used.contains t.name then
        IO.println s!"GR_USED {name}"
      else if i == dst then
        throwError "{name} is disconnected from {root}"
      else
        IO.println s!"GR_PRIOR {name} {loc.range.pos.line} {loc.range.endPos.line}"
  IO.println s!"GR_CHECKED {root}"
