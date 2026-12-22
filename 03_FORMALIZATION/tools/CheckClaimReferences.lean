import D0.All

/-!
Resolve claim references and inspect registered assumption uses after the build.
This checks names occurring in Lean terms. It cannot establish that a premise
is necessary, that the mathematics fits its interpretation, or that every
physical input has been registered.
-/

open Lean

private def fields (s : String) : List String :=
  ((s.splitOn ";").map (·.trimAscii.toString)).filter (!·.isEmpty)

/-- Follow names in the elaborated type and body through local declarations.
    A reference is syntactic evidence. It does not imply necessity. -/
private partial def uses (env : Environment) (target : Name)
    (pending : List Name) (seen : NameSet := {}) : Bool := Id.run do
  let n :: rest := pending | return false
  if n == target then return true
  if seen.contains n then return uses env target rest seen
  let some c := env.find? n | return uses env target rest seen
  let more := c.getUsedConstantsAsSet.toList.filter fun m => (`D0).isPrefixOf m
  return uses env target (more ++ rest) (seen.insert n)

open Lean.Elab.Command in
private def resolve (env : Environment) (id : String) (mods : List String)
    (entries : String) : CommandElabM (Array Name) := do
  let mut exports : Array Name := #[]
  for mod in mods.eraseDups do
    let some i := env.getModuleIdx? mod.toName
      | throwError "{id}: module {mod} missing from D0.All"
    exports := exports ++ env.header.moduleData[i]!.constNames
  let mut names := #[]
  for entry in fields entries do
    let found := exports.filter fun n =>
      !isPrivateName n && (n.toString == entry || n.toString.endsWith ("." ++ entry))
    unless found.size == 1 do
      throwError "{id}: {entry} in {mods} resolves to {found}"
    names := names ++ found
  return names

run_cmd do
  let env ← getEnv
  let mut checked := 0
  let mut sites : Std.HashMap String (Array Name) := {}
  for row in D0.claimMap do
    let names ← resolve env row.claimId (fields row.moduleName) row.theoremName
    sites := sites.insert row.claimId names
    checked := checked + names.size
  if checked == 0 then throwError "The claim map contained no declaration references"
  logInfo m!"Checked {checked} declaration references in {D0.claimMap.length} rows with Lean modules."

  if D0.assumptionBindings.isEmpty then throwError "Empty assumption ledger"
  let mut named := 0
  let mut consumers := 0
  for ((id, mod, decl), owner, entries, claims) in D0.assumptionBindings do
    let some i := env.getModuleIdx? mod.toName
      | throwError "{id}: assumption module {mod} missing from D0.All"
    let target := decl.toName
    unless env.header.moduleData[i]!.constNames.contains target do
      throwError "{id}: no declaration {decl} in {mod}"
    if entries.isEmpty && claims.isEmpty then continue
    -- Some cited lemmas merely unpack an assumption in its own module.
    let row := D0.claimMap.find? (·.claimId == owner)
    let mods := mod :: (row.map (fields ·.moduleName)).getD []
    for name in ← resolve env id mods entries do
      unless name != target && uses env target [name] do
        throwError "{id}: {name} has no D0 dependency on {decl}"
      named := named + 1
    -- A claim can list independent facts as well as the conditional theorem.
    for claim in fields claims do
      let some names := sites[claim]? | throwError "{id}: no Lean claim {claim}"
      unless names.any (fun n => n != target && uses env target [n]) do
        throwError "{id}: none of the declarations in {claim} refers to {decl}"
      consumers := consumers + 1
  logInfo m!"Checked {D0.assumptionMap.length} assumptions, {named} named uses, {consumers} conditional claim links."
