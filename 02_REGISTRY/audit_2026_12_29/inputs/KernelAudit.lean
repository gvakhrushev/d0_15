import D0.All
import Lean

/- Independent, read-only checks. For each generated Boolean axiom we ask Lean's
   kernel to accept a fresh theorem with IDENTICAL type and proof Eq.refl true.
   The kernel must unfold the closed computation to compare its result with true.
   No reference to the generated axiom is inserted into the proof term. Every
   check uses the original environment, with the trial result then discarded.
   This inspects proof dependencies. It does not change the imported modules. -/
open Lean Lean.Elab.Command

private def checkBool (env : Environment) (a : AxiomVal) (budget : USize) : String :=
  if !(a.type.isAppOfArity ``Eq 3) || a.type.appArg! != mkConst ``Bool.true ||
        a.type.getAppArgs[0]! != mkConst ``Bool then "OTHER_TYPE"
  else
    let d := Declaration.thmDecl {
        name := `D0StandaloneAudit.recompute
        type := a.type
        levelParams := a.levelParams
        value := mkApp2 (mkConst ``Eq.refl [1]) (mkConst ``Bool) (mkConst ``Bool.true) }
    match env.addDeclCore budget d none true with
    | .ok _ => "KERNEL_OK"
    | .error .deterministicTimeout => "TIME"
    | .error .deepRecursion => "DEPTH"
    | .error .excessiveMemory => "MEM"
    | .error (.declTypeMismatch ..) => "DIFFERENT_OR_STUCK"
    | .error (.other msg) => "OTHER " ++ msg
    | .error _ => "EXCEPTION"

set_option maxHeartbeats 0 in
run_cmd do
  let env ← getEnv
  let budgetStr := (← IO.getEnv "AUDIT_HEARTBEATS").getD "2000000"
  let some budget := budgetStr.toNat? | throwError "bad budget"
  if budget < 1 then throwError "use a positive bound"
  let selection := (← IO.getEnv "AUDIT_NAMES").getD ""
  let mut pending : NameSet := {}
  let mut seen : NameSet := {}
  let mut all : NameSet := {}
  let mut modules := 0
  for mod in env.header.moduleNames do
    if !(`D0).isPrefixOf mod then continue
    let some i := env.getModuleIdx? mod | throwError "Missing module {mod}"
    modules := modules + 1
    let mut count := 0
    let mut thms := 0
    let mut dep := 0
    let mut priv := 0
    for n in env.header.moduleData[i]!.constNames do
      let some ci := env.find? n | throwError "Missing {n}"
      if seen.contains n then continue
      seen := seen.insert n
      count := count + 1
      if isPrivateName n then priv := priv + 1
      if let .thmInfo _ := ci then thms := thms + 1
      if let .axiomInfo _ := ci then pending := pending.insert n
      let ax ← collectAxioms n
      let mut flagged := false
      for key in ax do
        all := all.insert key
        unless [``Classical.choice, ``Quot.sound, ``propext].contains key do
          flagged := true
          pending := pending.insert key
      if flagged then dep := dep + 1
    IO.println (String.intercalate "\t" ["MODULE",toString mod,toString count,toString priv,toString thms,toString dep])
  IO.println s!"SUMMARY\t{modules}\t{seen.toList.length}\t{all.toList.length}\t{pending.toList.length}"
  let stream ← IO.getStdout
  stream.flush
  for n in pending.toList do
    if !selection.isEmpty && !(selection.splitOn "\n").contains n.toString then continue
    let some (.axiomInfo a) := env.find? n | throwError "Expected axiom {n}"
    let mod := (env.getModuleIdxFor? n).map fun j => env.header.moduleNames[j]!.toString
    let mut deps : NameSet := {}
    for c in a.type.getUsedConstants do
      for k in ← collectAxioms c do
        unless [``Classical.choice, ``Quot.sound, ``propext].contains k do deps := deps.insert k
    let line ← liftTermElabM do
      let f ← Meta.ppExpr a.type
      return ((f.pretty 180).replace "\n" " ").replace "\t" " "
    let start ← IO.monoMsNow
    let job ← BaseIO.asTask (prio := Task.Priority.dedicated) do
      let control (b : Name) := checkBool env { a with type := mkApp3 (mkConst ``Eq [1]) (mkConst ``Bool) (mkConst b) (mkConst ``Bool.true) } 2000000
      let pos := control ``Bool.true
      let neg := control ``Bool.false
      if pos != "KERNEL_OK" || neg != "DIFFERENT_OR_STUCK" then return "BAD_CONTROLS " ++ pos ++ " " ++ neg
      let hb ← IO.getNumHeartbeats
      let status := checkBool env a (budget+hb).toUSize
      if status.isEmpty then return "EMPTY"
      return status
    let status := job.get
    if status.startsWith "BAD_CONTROLS" || status == "EMPTY" then throwError "sanity {status} at {n}"
    let stop ← IO.monoMsNow
    IO.println (String.intercalate "\t" ["AX",toString n,mod.getD "",status,budgetStr,toString (stop-start),String.intercalate ";" (deps.toList.map toString),line])
    stream.flush
