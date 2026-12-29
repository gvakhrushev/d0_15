import D0.All
import Lean

/- Read-only audit of the compiled names in D0.claimMap. The lookup convention
   follows tools/CheckClaimReferences.lean. Syntactic dependency is not necessity. -/
open Lean Lean.Elab.Command

private def fields (s : String) : List String :=
  ((s.splitOn ";").map (·.trimAscii.toString)).filter (!·.isEmpty)

private def resolve (env : Environment) (id : String) (mods : List String)
    (entries : String) : CommandElabM (Array Name) := do
  let mut exports : Array Name := #[]
  for mod in mods.eraseDups do
    let some i := env.getModuleIdx? mod.toName
      | throwError "{id}: missing module {mod}"
    exports := exports ++ env.header.moduleData[i]!.constNames
  let mut names := #[]
  for entry in fields entries do
    let found := exports.filter fun n =>
      !isPrivateName n && (n.toString == entry || n.toString.endsWith ("." ++ entry))
    unless found.size == 1 do throwError "{id}: {entry} -> {found}"
    names := names ++ found
  return names

private partial def localReach (env : Environment) (pending : List Name)
    (seen : NameSet := {}) : NameSet := Id.run do
  let n :: rest := pending | return seen
  if seen.contains n then return localReach env rest seen
  let some c := env.find? n | return localReach env rest (seen.insert n)
  let more := c.getUsedConstantsAsSet.toList.filter fun m =>
    (`D0).isPrefixOf m || m.toString.startsWith "_private.D0."
  return localReach env (more ++ rest) (seen.insert n)

private def declKind : ConstantInfo → String
  | .thmInfo _ => "theorem"
  | .defnInfo _ => "definition"
  | .axiomInfo _ => "axiom"
  | .opaqueInfo _ => "opaque"
  | .inductInfo _ => "inductive"
  | .ctorInfo _ => "constructor"
  | .recInfo _ => "recursor"
  | .quotInfo _ => "quotient"

set_option maxHeartbeats 0 in
run_cmd do
  let env ← getEnv
  let mut printed : NameSet := {}
  for row in D0.claimMap do
    let names ← resolve env row.claimId (fields row.moduleName) row.theoremName
    for n in names do
      let some ci := env.find? n | throwError "Unknown {n}"
      let deps := localReach env [n]
      let mut registered : Array String := #[]
      for ((id, _, decl), _, _, _) in D0.assumptionBindings do
        if n != decl.toName && deps.contains decl.toName then
          registered := registered.push id
      let axioms ← collectAxioms n
      let a := String.intercalate ";" (axioms.toList.map toString)
      let b := String.intercalate ";" registered.toList
      let m := (env.getModuleIdxFor? n).map fun i => env.header.moduleNames[i]!.toString
      IO.println (String.intercalate "\t" ["CLAIM", row.claimId, m.getD "", toString n,
        declKind ci, a, b])
      if !printed.contains n then
        printed := printed.insert n
        let line ← liftTermElabM do
          let f ← Meta.ppExpr ci.type
          let prop ← Meta.isProp ci.type
          return (toString prop, ((f.pretty 180).replace "\n" " ").replace "\t" " ")
        IO.println (String.intercalate "\t" ["TYPE", toString n, line.1, line.2])
