import D0Advice
open D0.Condensed.Exchange D0.Condensed.Exchange.Reversible
open D0.Condensed.Exchange.Port D0.Condensed.Exchange.Sensor D0.Condensed.Exchange.Timing
open D0.Condensed.Exchange.Palette D0.Condensed.Exchange.Receiver D0.Condensed.Exchange.Gauge
open D0.Condensed.Exchange.Advice

def transport (h v : ℕ) (p : 0 < h) :=
  let z := trimAt h v
  let i := emit8 h v
  let y := report8 h p z i
  let a := quickTag h (h-1) z
  let data := receive (quick h (h-1)) 1 h (requested h (h-1)) a (onGrid y)
  (z,i.val,a.val,bins8 h,y.1.val,y.2.val,
    data == some (h,Paid.restore h (sparse false h z),Paid.restore (h-1) (sparse true h z)))

def eightRows :=
  let heads := [[],[true,true,false,false,true,true,true,true],
    [false,true,true,true,true,false,false,true],List.replicate 8 false]
  let sides := [true::List.replicate 7 false,List.replicate 8 false]
  (heads ×ˢ sides).map fun u =>
    let s := finiteStream (List.replicate 4 true ++ u.1)
    let t := finiteStream (List.replicate 4 true ++ u.2)
    transport 4 (raw (⟨43,by decide⟩,s,t) 20) (by decide)

#eval eightRows
#eval transport 22 709713147877409659981 (by decide)
#eval transport 22 43 (by decide)
#eval transport 128 709713147877409659981 (by decide)
