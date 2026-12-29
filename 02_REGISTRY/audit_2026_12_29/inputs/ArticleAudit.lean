import D0.Condensed.CoframeCovarianceTower
import D0.Condensed.ColumnFiniteSolidTower
import D0.Condensed.CondensedPhiVacuum
import D0.Condensed.FiberSpectralPropinquity
import D0.Condensed.GoldenMarkovPartition
import D0.Condensed.GoldenRGFlow
import D0.Condensed.GoldenTorusCoding
import D0.Condensed.GoldenTorusSurjectivity
import D0.Condensed.LatremoliereBridgePropinquity
import D0.Condensed.LightLiquidFunctor
import D0.Condensed.LightSolidLiquidBridge
import D0.Condensed.LightVerificationSheaf
import D0.Condensed.MittagLefflerCovariance
import D0.Condensed.OperatorNaturality
import D0.Condensed.ProfiniteSupport
import D0.Condensed.ProjectiveSystem
import D0.Condensed.SolidPhi
import D0.Condensed.TorusMeasureUniqueness
import D0.Condensed.TorusSpectralPropinquity
import D0.GRClosure.Cech0GlobalContinuation
import D0.GRClosure.CliffordSpinLorentz
import D0.GRClosure.CompactCoframeInfSup
import D0.GRClosure.CompactCurvedFamily
import D0.GRClosure.ConnesSpectralTripleTorus
import D0.GRClosure.CoreFamily
import D0.GRClosure.Curved4DRealization
import D0.GRClosure.CurvedLorentzianBianchi
import D0.GRClosure.GRFinishWiring
import D0.GRClosure.GlobalSynthesis
import D0.GRClosure.HeatTraceWeylAsymptotics
import D0.GRClosure.M1InvolutiveReturn
import D0.GRClosure.M1RealizationBoundary
import D0.GRClosure.NonlinearCurved4DGR
import D0.GRClosure.NonlinearMeshLift
import D0.GRClosure.Q8EYMBianchi
import D0.GRClosure.R5CliffordFockDichotomy
import D0.GRClosure.RAW216StencilThreshold
import D0.GRClosure.RealizationPrototype
import D0.GRClosure.SeeleyDeWittCurvature
import D0.GRClosure.TypedBridgeInterfaces
import Lean

open Lean Lean.Elab.Command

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
  for mod in ["D0.Condensed.CoframeCovarianceTower", "D0.Condensed.ColumnFiniteSolidTower", "D0.Condensed.CondensedPhiVacuum", "D0.Condensed.FiberSpectralPropinquity", "D0.Condensed.GoldenMarkovPartition", "D0.Condensed.GoldenRGFlow", "D0.Condensed.GoldenTorusCoding", "D0.Condensed.GoldenTorusSurjectivity", "D0.Condensed.LatremoliereBridgePropinquity", "D0.Condensed.LightLiquidFunctor", "D0.Condensed.LightSolidLiquidBridge", "D0.Condensed.LightVerificationSheaf", "D0.Condensed.MittagLefflerCovariance", "D0.Condensed.OperatorNaturality", "D0.Condensed.ProfiniteSupport", "D0.Condensed.ProjectiveSystem", "D0.Condensed.SolidPhi", "D0.Condensed.TorusMeasureUniqueness", "D0.Condensed.TorusSpectralPropinquity", "D0.GRClosure.Cech0GlobalContinuation", "D0.GRClosure.CliffordSpinLorentz", "D0.GRClosure.CompactCoframeInfSup", "D0.GRClosure.CompactCurvedFamily", "D0.GRClosure.ConnesSpectralTripleTorus", "D0.GRClosure.CoreFamily", "D0.GRClosure.Curved4DRealization", "D0.GRClosure.CurvedLorentzianBianchi", "D0.GRClosure.GRFinishWiring", "D0.GRClosure.GlobalSynthesis", "D0.GRClosure.HeatTraceWeylAsymptotics", "D0.GRClosure.M1InvolutiveReturn", "D0.GRClosure.M1RealizationBoundary", "D0.GRClosure.NonlinearCurved4DGR", "D0.GRClosure.NonlinearMeshLift", "D0.GRClosure.Q8EYMBianchi", "D0.GRClosure.R5CliffordFockDichotomy", "D0.GRClosure.RAW216StencilThreshold", "D0.GRClosure.RealizationPrototype", "D0.GRClosure.SeeleyDeWittCurvature", "D0.GRClosure.TypedBridgeInterfaces"] do
    let some i := env.getModuleIdx? mod.toName | throwError "Missing {mod}"
    for n in env.header.moduleData[i]!.constNames do
      if isPrivateName n then continue
      let some ci := env.find? n | throwError "Unknown {n}"
      let a ← collectAxioms n
      let line ← liftTermElabM do
        let f ← Meta.ppExpr ci.type
        let prop ← Meta.isProp ci.type
        return (toString prop, ((f.pretty 180).replace "\n" " ").replace "\t" " ")
      let m := (env.getModuleIdxFor? n).map fun j => env.header.moduleNames[j]!.toString
      IO.println (String.intercalate "\t" ["TRACK",mod,m.getD "", toString n,
        declKind ci,line.1,String.intercalate ";" (a.toList.map toString),line.2])
