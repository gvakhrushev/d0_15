import D0.All

/-!
Validate the generated claim map against actual module exports after the full
build. A unique declaration establishes a location only. Its type and its use
in a physical argument still need review.
-/

open Lean

private def fields (s : String) : List String :=
  ((s.splitOn ";").map (·.trimAscii.toString)).filter (!·.isEmpty)

run_cmd do
  let env ← getEnv
  let mut checked := 0
  for row in D0.claimMap do
    let mut exports : Array Name := #[]
    for mod in fields row.moduleName do
      let some i := env.getModuleIdx? mod.toName
        | throwError "{row.claimId}: module {mod} missing from D0.All"
      exports := exports ++ env.header.moduleData[i]!.constNames
    for entry in fields row.theoremName do
      let found := exports.filter fun n =>
        !isPrivateName n && (n.toString == entry || n.toString.endsWith ("." ++ entry))
      unless found.size == 1 do
        logError m!"{row.claimId}: {entry} in {row.moduleName} resolves to {found}"
      checked := checked + 1
  if D0.assumptionMap.isEmpty then throwError "Empty assumption ledger"
  for (id, mod, decl) in D0.assumptionMap do
    let some i := env.getModuleIdx? mod.toName
      | throwError "{id}: assumption module {mod} missing from D0.All"
    unless env.header.moduleData[i]!.constNames.contains decl.toName do
      logError m!"{id}: no declaration {decl} in {mod}"
  logInfo m!"Checked {D0.assumptionMap.length} assumption declarations."
  if checked == 0 then throwError "The claim map contained no declaration references"
  logInfo m!"Checked {checked} declaration references in {D0.claimMap.length} rows with Lean modules."
