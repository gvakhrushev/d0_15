import D0.All
import Lean

/- Walk the elaborated types of every declaration in modules D0.*.
   Look for type binders bearing a standard number-type name. Also list
   all structure projections that return a polymorphic function.
   Merely matching the filter is not a proof of emptiness. -/
open Lean Lean.Elab.Command

private def reserved : List String :=
  ["ℝ", "ℤ", "ℂ", "ℕ", "ℚ", "ℕ+", "ℝ≥0", "ℝ≥0∞", "Real", "Int", "Nat",
   "Rat", "Complex", "NNReal", "ENNReal", "ℍ", "Float", "Bool", "String",
   "Unit", "Empty", "True", "False", "Finset", "Set", "List", "Option", "Matrix"]

private def namedBinder (e : Expr) : Bool :=
  match e with
  | .forallE n d _ _ | .lam n d _ _ => d.isSort && reserved.contains n.eraseMacroScopes.toString
  | _ => false

private partial def postSelfBinders (e : Expr) (seen : Bool := false) : List String :=
  match e.consumeMData with
  | .forallE n d b bi =>
    let more := postSelfBinders b (seen || bi.isExplicit)
    if seen && d.isSort then n.toString :: more else more
  | _ => []

set_option maxHeartbeats 0 in
run_cmd do
  let env ← getEnv
  let mut mods := 0
  let mut decls := 0
  let mut fields := 0
  let mut hits := 0
  for mod in env.header.moduleNames do
    if !(`D0).isPrefixOf mod then continue
    mods := mods + 1
    let some i := env.getModuleIdx? mod | throwError "Missing module {mod}"
    for n in env.header.moduleData[i]!.constNames do
      decls := decls + 1
      let some ci := env.find? n | throwError "Missing declaration {n}"
      let proj := env.isProjectionFn n
      if proj then
        fields := fields + 1
        let extra := postSelfBinders ci.type
        if !extra.isEmpty then
          IO.println s!"AFTER_SELF\t{mod}\t{n}\t{String.intercalate "," extra}"
      if let some e := ci.type.find? namedBinder then
        hits := hits+1
        let sym := match e with
          | .forallE k _ _ _ | .lam k _ _ _ => k.toString
          | _ => "?"
        IO.println s!"SUSPECT\t{mod}\t{n}\t{sym}\t{proj}"
  IO.println s!"TOTAL\t{mods}\t{decls}\t{fields}\t{hits}"
