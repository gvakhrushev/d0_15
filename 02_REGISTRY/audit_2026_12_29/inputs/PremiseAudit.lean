import D0.All
import Lean

/- Check unused premise deletion for compiled named theorems. The lookup convention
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

open Lean.Meta

private def flat (e : Expr) : MetaM String := do
  let f ← ppExpr e
  return ((f.pretty 180).replace "\n" " ").replace "\t" " "

/- Only delete a proof variable if absent from the proof, the conclusion and
   all other binder types. Keep every data parameter. Reconstruct a closed term
   and check it in the original environment, forgetting the trial afterwards. -/
private def inspectProof (env : Environment) (v : TheoremVal) : MetaM String :=
  lambdaTelescope v.value fun xs body => do
    let mut ty := v.type
    for x in xs do
      if !ty.consumeMData.isForall then ty ← whnf ty
      if !ty.consumeMData.isForall then return "SKIP\t0\t0\t\t"
      ty := ty.consumeMData.bindingBody!.instantiate1 x
    let tys ← xs.mapM inferType
    let mut omitNames := #[]
    let mut proofs := 0
    let mut keep := #[]
    for x in xs, t in tys do
      if ← isProp t then
        proofs := proofs + 1
        let id := x.fvarId!
        unless body.containsFVar id || ty.containsFVar id || tys.any (·.containsFVar id) do
          let nm := (← id.getDecl).userName
          omitNames := omitNames.push (toString nm ++ " : " ++ (← flat t))
          continue
      keep := keep.push x
    if omitNames.isEmpty then return s!"NONE\t{proofs}\t0\t\t"
    let newTy ← mkForallFVars keep ty
    let newProof ← mkLambdaFVars keep body
    unless !newTy.hasFVar && !newProof.hasFVar do throwError "open term"
    let d := Declaration.thmDecl {
      name := `D0StandaloneAudit.erased
      type := newTy
      levelParams := v.levelParams
      value := newProof }
    let hb ← IO.getNumHeartbeats
    let status := match env.addDeclCore (hb+4000000).toUSize d none true with
      | .ok _ => "KERNEL_OK"
      | .error .deterministicTimeout => "TIME"
      | .error _ => "REJECTED"
    return String.intercalate "\t" [status,toString proofs,toString omitNames.size,
      String.intercalate " | " omitNames.toList, ← flat newTy]

private partial def syntacticBoolProp (e : Expr) : Option Bool :=
  match e.consumeMData with
  | .lam _ _ body _ => syntacticBoolProp body
  | .const n _ => if n == ``True then some true else if n == ``False then some false else none
  | _ => none

set_option maxHeartbeats 0 in
run_cmd do
  let env ← getEnv
  let mut printed : NameSet := {}
  let selected := ((← IO.getEnv "PREMISE_NAMES").getD "").splitOn "\n"
  for row in D0.claimMap do
    let names ← resolve env row.claimId (fields row.moduleName) row.theoremName
    for n in names do
      if selected != [""] && !selected.contains n.toString then continue
      if printed.contains n then continue
      printed := printed.insert n
      let some (.thmInfo v) := env.find? n | continue
      let line ← liftTermElabM do inspectProof env v
      IO.println ("CUT\t" ++ toString n ++ "\t" ++ line)
  for mod in env.header.moduleNames do
    if !(`D0).isPrefixOf mod then continue
    let some i := env.getModuleIdx? mod | throwError "Missing module {mod}"
    for n in env.header.moduleData[i]!.constNames do
      let some (.defnInfo v) := env.find? n | continue
      let some b := syntacticBoolProp v.value | continue
      IO.println (String.intercalate "\t" ["LITERAL",toString mod,toString n,toString b])
