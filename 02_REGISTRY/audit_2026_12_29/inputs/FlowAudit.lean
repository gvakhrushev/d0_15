import D0.All
import Lean

/- Syntactic dependency edges through D0 constants (type, body separately).
   This is a reachability diagnostic, not a test of mathematical necessity. -/
open Lean Lean.Elab.Command

private partial def stripLambda (e : Expr) : Expr :=
  match e.consumeMData with
  | .lam _ _ b _ => stripLambda b
  | x => x

private def headShape (env : Environment) (e : Expr) : String × String :=
  let y := stripLambda e
  match y.getAppFn.consumeMData with
  | .bvar _ => (if y.isApp then "applied_arg" else "arg","")
  | .letE .. => ("let","")
  | .proj n i _ => ("projection",toString n ++ "/" ++ toString i)
  | .const n _ =>
      let kind := if env.isProjectionFn n then "field" else if n == ``Eq.refl || n == ``rfl then "refl" else "constant"
      (kind,toString n)
  | _ => ("other","")

private def used (domain : NameSet) (e : Expr) : String :=
  let ns := (e.getUsedConstants.filter (fun x => domain.contains x)).toList
  String.intercalate ";" (ns.map toString)

set_option maxHeartbeats 0 in
run_cmd do
  let env ← getEnv
  let mut names : NameSet := {}
  for mod in env.header.moduleNames do
    if !(`D0).isPrefixOf mod then continue
    let some i := env.getModuleIdx? mod | throwError "Missing module {mod}"
    for n in env.header.moduleData[i]!.constNames do names := names.insert n
  for n in names.toList do
    let some ci := env.find? n | throwError "Unknown constant {n}"
    let fv := match ci with
      | .thmInfo c => some c.value
      | .defnInfo c => some c.value
      | .opaqueInfo c => some c.value
      | _ => none
    let kind := match ci with
      | .thmInfo _ => "theorem"
      | .defnInfo _ => "definition"
      | .opaqueInfo _ => "opaque"
      | .inductInfo _ => "inductive"
      | .axiomInfo _ => "axiom"
      | .ctorInfo _ => "constructor"
      | .recInfo _ => "recursor"
      | _ => "other"
    let head := (fv.map (headShape env)).getD ("none","")
    let mod := (env.getModuleIdxFor? n).map fun j => env.header.moduleNames[j]!.toString
    let fields := [toString n,mod.getD "",kind,head.1,head.2,
                    used names ci.type,(fv.map (used names)).getD ""]
    for f in fields do
      if f.contains "\t" || f.contains "\n" then throwError "Separator in {n}"
    IO.println ("FLOW\t" ++ String.intercalate "\t" fields)
